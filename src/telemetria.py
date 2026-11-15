"""
Modulo de DADOS/ANALISE - telemetria do ESP32 (Wokwi).

O sketch (src/esp32/sketch.ino) imprime no Monitor Serial linhas CSV:
    timestamp,id_veiculo,velocidade_kmh,rpm,nivel_combustivel_pct,temperatura_motor_c,anomalia,tipo_anomalia
Linhas que comecam com '#' sao mensagens informativas e sao ignoradas.

Para capturar: rode a simulacao, copie o texto do Monitor Serial e cole em
data/telemetria/telemetria_esp32.csv (o cabecalho ja sai impresso pelo ESP32).

gerar_exemplo() cria um arquivo de EXEMPLO com a MESMA logica de limites do sketch,
so para o pipeline rodar antes da captura real. Substitua pela captura do Wokwi.
"""
import random
from datetime import datetime, timedelta

import pandas as pd

from config import TELEMETRIA

ARQUIVO = TELEMETRIA / "telemetria_esp32.csv"

# mesmos limites do sketch.ino
LIMITES = {"Leve": {"vel": 110, "rpm": 3500}, "Medio": {"vel": 100, "rpm": 2800},
           "Pesado": {"vel": 90, "rpm": 2200}}
TEMP_MAX = 105
QUEDA_COMB = 15        # p.p. entre leituras com o veiculo parado
LEITURAS_LENTA = 5     # leituras seguidas parado com motor ligado


def detectar(vel, rpm, comb, comb_ant, temp, porte, parado_seq):
    tipos = []
    lim = LIMITES[porte]
    if vel > lim["vel"]:
        tipos.append("VELOCIDADE_ALTA")
    if rpm > lim["rpm"]:
        tipos.append("RPM_ALTO")
    if temp > TEMP_MAX:
        tipos.append("TEMPERATURA_ALTA")
    if comb_ant is not None and vel < 5 and comb_ant - comb > QUEDA_COMB:
        tipos.append("QUEDA_COMBUSTIVEL")
    if parado_seq >= LEITURAS_LENTA:
        tipos.append("MARCHA_LENTA")
    return tipos


def gerar_exemplo(seed=7):
    """Cenarios: VEI-026 (pesado, RPM alto), VEI-004 (leve, marcha lenta), VEI-012 (leve, normal),
    VEI-017 (medio, velocidade e temperatura)."""
    random.seed(seed)
    cenarios = {
        "VEI-012": ("Leve", lambda k: (random.randint(30, 70), random.randint(1500, 2600), 0)),
        "VEI-004": ("Leve", lambda k: (0, random.randint(800, 950), 0) if k % 20 < 9
                    else (random.randint(20, 60), random.randint(1600, 2500), 0)),
        "VEI-026": ("Pesado", lambda k: (random.randint(70, 88), random.randint(1900, 2600), 0)),
        "VEI-017": ("Medio", lambda k: (random.randint(60, 108), random.randint(1800, 2700),
                                        8 if k > 45 else 0)),
    }
    linhas = []
    t0 = datetime(2026, 10, 1, 8, 0, 0)
    for vid, (porte, f) in cenarios.items():
        comb, comb_ant, parado = 80.0, None, 0
        for k in range(60):  # 60 leituras a cada 2 s
            vel, rpm, extra_temp = f(k)
            comb -= random.uniform(0.05, 0.25)
            if vid == "VEI-012" and k == 30:
                comb -= 18  # queda brusca parado (cenario de suspeita)
                vel = 0
            temp = round(random.uniform(86, 98) + extra_temp, 1)
            parado = parado + 1 if (vel < 5 and rpm > 700) else 0
            tipos = detectar(vel, rpm, comb, comb_ant, temp, porte, parado)
            linhas.append({"timestamp": (t0 + timedelta(seconds=2 * k)).isoformat(), "id_veiculo": vid,
                           "velocidade_kmh": vel, "rpm": rpm, "nivel_combustivel_pct": round(comb, 1),
                           "temperatura_motor_c": temp, "anomalia": int(bool(tipos)),
                           "tipo_anomalia": "|".join(tipos) if tipos else "NORMAL"})
            comb_ant = comb
    pd.DataFrame(linhas).to_csv(ARQUIVO, index=False)
    return ARQUIVO


def carregar():
    if not ARQUIVO.exists():
        gerar_exemplo()
    linhas = [l for l in ARQUIVO.read_text(encoding="utf-8").splitlines()
              if l.strip() and not l.startswith("#")]
    from io import StringIO
    df = pd.read_csv(StringIO("\n".join(linhas)))
    df = df[df["timestamp"] != "timestamp"]  # cabecalho repetido se o ESP32 reiniciou
    return df


def resumo(df):
    anom = df[df["anomalia"].astype(int) == 1]
    tipos = (anom.assign(tipo=anom["tipo_anomalia"].str.split("|")).explode("tipo")
             .groupby(["id_veiculo", "tipo"]).size().unstack(fill_value=0))
    base = df.groupby("id_veiculo").agg(leituras=("anomalia", "size"),
                                        anomalias=("anomalia", lambda s: s.astype(int).sum()))
    base["pct_anomalia"] = (100 * base["anomalias"] / base["leituras"]).round(1)
    return base.join(tipos).fillna(0).reset_index()


if __name__ == "__main__":
    print(resumo(carregar()).to_string(index=False))
