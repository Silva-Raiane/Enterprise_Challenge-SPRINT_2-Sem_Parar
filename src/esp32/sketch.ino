/*
 * Telemetria simulada de frota - Challenge Sem Parar (Sprint 2)
 * ESP32 no Wokwi
 *
 * Entradas (potenciometros) representam variaveis do veiculo:
 *   POT1 (GPIO 34) -> velocidade      0 a 140 km/h
 *   POT2 (GPIO 35) -> rotacao (RPM)   600 a 4000 rpm
 *   POT3 (GPIO 32) -> nivel de combustivel 0 a 100 %
 *   POT4 (GPIO 33) -> temperatura do motor 60 a 120 C
 *   BOTAO (GPIO 4) -> troca o veiculo monitorado (VEI-012, VEI-004, VEI-017, VEI-026)
 *
 * Saidas:
 *   LED verde (GPIO 25)    -> leitura normal
 *   LED vermelho (GPIO 26) -> anomalia
 *   Buzzer (GPIO 27)       -> bipa na anomalia
 *   Monitor Serial         -> uma linha CSV a cada 2 s (copiar para data/telemetria/telemetria_esp32.csv)
 *
 * Anomalias (limites definidos pelo grupo):
 *   VELOCIDADE_ALTA   acima do limite do porte (leve 110, medio 100, pesado 90 km/h)
 *   RPM_ALTO          acima da faixa economica do porte (leve 3500, medio 2800, pesado 2200 rpm)
 *   TEMPERATURA_ALTA  acima de 105 C
 *   QUEDA_COMBUSTIVEL queda > 15 pontos percentuais entre leituras com o veiculo parado
 *                     (possivel vazamento ou desvio)
 *   MARCHA_LENTA      5 leituras seguidas parado (< 5 km/h) com motor ligado (> 700 rpm)
 */

const int PIN_VEL = 34;
const int PIN_RPM = 35;
const int PIN_COMB = 32;
const int PIN_TEMP = 33;
const int PIN_BOTAO = 4;
const int PIN_LED_OK = 25;
const int PIN_LED_ALERTA = 26;
const int PIN_BUZZER = 27;

const unsigned long INTERVALO_MS = 2000;   // intervalo entre leituras
const float TEMP_MAX = 105.0;
const float QUEDA_COMB_MAX = 15.0;
const int LEITURAS_MARCHA_LENTA = 5;

struct Veiculo {
  const char* id;
  const char* porte;
  int limiteVel;
  int limiteRpm;
};

Veiculo frota[] = {
  {"VEI-012", "Leve", 110, 3500},
  {"VEI-004", "Leve", 110, 3500},
  {"VEI-017", "Medio", 100, 2800},
  {"VEI-026", "Pesado", 90, 2200},
};
const int QTD_VEICULOS = sizeof(frota) / sizeof(frota[0]);

int veiculoAtual = 0;
unsigned long ultimaLeitura = 0;
unsigned long segundosSimulados = 8UL * 3600UL;   // relogio simulado comeca as 08:00:00
float combAnterior = -1;
int leiturasParado = 0;
bool botaoAnterior = HIGH;

float lerFaixa(int pino, float minimo, float maximo) {
  int bruto = analogRead(pino);                   // 0..4095
  float valor = minimo + (maximo - minimo) * bruto / 4095.0;
  return valor;
}

void trocarVeiculo() {
  veiculoAtual = (veiculoAtual + 1) % QTD_VEICULOS;
  combAnterior = -1;
  leiturasParado = 0;
  Serial.print("# Veiculo monitorado: ");
  Serial.print(frota[veiculoAtual].id);
  Serial.print(" (");
  Serial.print(frota[veiculoAtual].porte);
  Serial.println(")");
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_BOTAO, INPUT_PULLUP);
  pinMode(PIN_LED_OK, OUTPUT);
  pinMode(PIN_LED_ALERTA, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);

  Serial.println("# Telemetria de frota - Sem Parar Challenge (Sprint 2)");
  Serial.println("# Gire os potenciometros para mudar as leituras; botao troca o veiculo.");
  Serial.print("# Veiculo monitorado: ");
  Serial.println(frota[veiculoAtual].id);
  Serial.println("timestamp,id_veiculo,velocidade_kmh,rpm,nivel_combustivel_pct,temperatura_motor_c,anomalia,tipo_anomalia");
}

void loop() {
  // botao com deteccao de borda (troca de veiculo)
  bool botao = digitalRead(PIN_BOTAO);
  if (botaoAnterior == HIGH && botao == LOW) {
    trocarVeiculo();
    delay(200);   // debounce simples
  }
  botaoAnterior = botao;

  if (millis() - ultimaLeitura < INTERVALO_MS) return;
  ultimaLeitura = millis();
  segundosSimulados += INTERVALO_MS / 1000;

  Veiculo v = frota[veiculoAtual];
  int vel = (int)lerFaixa(PIN_VEL, 0, 140);
  int rpm = (int)lerFaixa(PIN_RPM, 600, 4000);
  float comb = lerFaixa(PIN_COMB, 0, 100);
  float temp = lerFaixa(PIN_TEMP, 60, 120);

  // ---------------- deteccao de anomalias (estruturas condicionais) ----------------
  String tipos = "";
  if (vel > v.limiteVel) tipos += "VELOCIDADE_ALTA|";
  if (rpm > v.limiteRpm) tipos += "RPM_ALTO|";
  if (temp > TEMP_MAX) tipos += "TEMPERATURA_ALTA|";
  if (combAnterior >= 0 && vel < 5 && (combAnterior - comb) > QUEDA_COMB_MAX) tipos += "QUEDA_COMBUSTIVEL|";

  if (vel < 5 && rpm > 700) leiturasParado++;
  else leiturasParado = 0;
  if (leiturasParado >= LEITURAS_MARCHA_LENTA) tipos += "MARCHA_LENTA|";

  bool anomalia = tipos.length() > 0;
  if (anomalia) tipos.remove(tipos.length() - 1);   // tira o ultimo '|'
  else tipos = "NORMAL";
  combAnterior = comb;

  // ---------------- sinalizacao ----------------
  digitalWrite(PIN_LED_OK, anomalia ? LOW : HIGH);
  digitalWrite(PIN_LED_ALERTA, anomalia ? HIGH : LOW);
  if (anomalia) tone(PIN_BUZZER, 1000, 150);

  // ---------------- linha CSV ----------------
  char hora[9];
  unsigned long s = segundosSimulados % 86400UL;
  sprintf(hora, "%02lu:%02lu:%02lu", s / 3600, (s / 60) % 60, s % 60);

  Serial.print("2026-10-01T"); Serial.print(hora); Serial.print(",");
  Serial.print(v.id); Serial.print(",");
  Serial.print(vel); Serial.print(",");
  Serial.print(rpm); Serial.print(",");
  Serial.print(comb, 1); Serial.print(",");
  Serial.print(temp, 1); Serial.print(",");
  Serial.print(anomalia ? 1 : 0); Serial.print(",");
  Serial.println(tipos);
}
