# Telemetria simulada — ESP32 no Wokwi

## Como montar no Wokwi (5 minutos)

1. Acesse https://wokwi.com → **New Project → ESP32**.
2. Na aba `sketch.ino`, apague tudo e cole o conteúdo de [`src/esp32/sketch.ino`](../src/esp32/sketch.ino).
3. Na aba `diagram.json`, apague tudo e cole o conteúdo de [`src/esp32/diagram.json`](../src/esp32/diagram.json). O circuito aparece montado.
4. Clique em **▶ Start**. O Monitor Serial mostra uma linha CSV a cada 2 s.
5. Clique em **Save** e cole o link do projeto no README (`[link do Wokwi]`).
6. Tire um print do circuito e salve como `docs/img/circuito_wokwi.png`.

> Se algum fio aparecer fora do lugar, arraste os componentes; as ligações (pinos) continuam corretas.

## Circuito

| Componente | Pino ESP32 | Representa |
|---|---|---|
| Potenciômetro 1 | GPIO 34 | Velocidade (0–140 km/h) |
| Potenciômetro 2 | GPIO 35 | Rotação (600–4000 rpm) |
| Potenciômetro 3 | GPIO 32 | Nível de combustível (0–100 %) |
| Potenciômetro 4 | GPIO 33 | Temperatura do motor (60–120 °C) |
| Botão | GPIO 4 (pull-up) | Troca o veículo: VEI-012 → VEI-004 → VEI-017 → VEI-026 |
| LED verde + 220 Ω | GPIO 25 | Leitura normal |
| LED vermelho + 220 Ω | GPIO 26 | Anomalia |
| Buzzer | GPIO 27 | Bipe na anomalia |

## Limites de anomalia (definidos pelo grupo)

| Anomalia | Condição | Por quê |
|---|---|---|
| `VELOCIDADE_ALTA` | > 110 (leve) / 100 (médio) / 90 km/h (pesado) | Limites de via e de segurança por porte; velocidade alta eleva consumo e multas |
| `RPM_ALTO` | > 3500 (leve) / 2800 (médio) / 2200 rpm (pesado) | Fora da faixa econômica do motor → consumo maior |
| `TEMPERATURA_ALTA` | > 105 °C | Risco de superaquecimento → manutenção corretiva |
| `QUEDA_COMBUSTIVEL` | Queda > 15 p.p. entre leituras com veículo parado | Possível vazamento ou desvio |
| `MARCHA_LENTA` | 5 leituras seguidas parado (< 5 km/h) com motor > 700 rpm | Motor ligado sem rodar = combustível gasto sem km |

A lógica está em estruturas `if` no `loop()`; o mesmo critério foi replicado em `src/telemetria.py`.

## Roteiro de teste (para gravar)

| # | Veículo (botão) | Ação nos potenciômetros | Esperado |
|---|---|---|---|
| 1 | VEI-012 | Velocidade ~50, RPM ~2000, temperatura ~90 | LED verde, `NORMAL` |
| 2 | VEI-026 (pesado) | RPM acima de ~50% do curso (> 2200) | LED vermelho + bipe, `RPM_ALTO` |
| 3 | VEI-004 | Velocidade no zero e RPM baixo (~900); espere 10 s | `MARCHA_LENTA` a partir da 5ª leitura |
| 4 | VEI-017 | Temperatura no máximo | `TEMPERATURA_ALTA` |
| 5 | qualquer | Velocidade 0; gire o combustível de 80% para 50% de uma vez | `QUEDA_COMBUSTIVEL` |

## Exportar as leituras para o diagnóstico

1. Rode os testes acima (≈ 1–2 min de leituras).
2. Selecione todo o texto do Monitor Serial e copie.
3. Cole em `data/telemetria/telemetria_esp32.csv`, **substituindo** o arquivo de exemplo. Linhas que começam com `#` podem ficar: o Python ignora.
4. Rode `python src/main.py`: o resumo de anomalias e o gráfico `05_anomalias_telemetria.png` passam a usar a captura real.

> O arquivo que está no repositório foi gerado por `telemetria.gerar_exemplo()` com a mesma regra do sketch, só para o pipeline rodar antes da captura. Troque pela captura real antes da entrega.
