"""
Gerador de dados simulados - Calculadora de Reducao de Custos de Frota (Sem Parar Empresas)

Sprint 1 (base para a Sprint 2). Cria os arquivos de ENTRADA brutos, em formatos
diferentes, imitando as fontes dispersas que o gestor de frota recebe:

    data/raw/cadastro_frota.csv   -> cadastro dos veiculos (fonte: sistema interno da frota)
    data/raw/combustivel.csv      -> abastecimentos (fonte: extrato tipo Multiabastece)
    data/raw/manutencao.json      -> ordens de servico (fonte: sistema de oficinas)
    data/raw/pedagio.txt          -> extrato de passagens (fonte: extrato tipo Tag Sem Parar)
    data/raw/multas.csv           -> infracoes (fonte: relatorio tipo Gestor de Multas)
    data/raw/impostos.json        -> IPVA e licenciamento (fonte: planilha do financeiro)

Todos os dados sao FICTICIOS. Placas seguem o padrao Mercosul, mas sao aleatorias.

Inconsistencias e ineficiencias sao inseridas DE PROPOSITO e listadas em
docs/gabarito_dados_simulados.md, para a Sprint 2 provar que as verificacoes
de qualidade e o diagnostico conseguem encontra-las.

Uso:
    python src/gerar_dados_simulados.py
(semente fixa = sempre gera os mesmos arquivos)
"""

import csv
import json
import math
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 2026
random.seed(SEED)

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

INICIO = date(2026, 5, 1)
FIM = date(2026, 10, 31)
MESES = [(2026, m) for m in range(5, 11)]

# --------------------------------------------------------------------------
# 1) Perfis de frota (base do benchmark: grupos comparaveis)
# --------------------------------------------------------------------------
PERFIS = {
    # grupo: (qtd, tipo, porte, uso, combustivel, km/l base, km/mes (min,max), tanque L, preco L)
    "LEVE_URBANO":       (12, "Utilitario leve", "Leve",   "Urbano",     "Gasolina", 10.5, (2200, 3400), 55,  6.29),
    "MEDIO_MISTO":       (10, "Caminhao 3/4 (VUC)", "Medio", "Misto",    "Diesel S10", 6.8, (3800, 5800), 150, 6.05),
    "PESADO_RODOVIARIO": (8,  "Cavalo mecanico", "Pesado", "Rodoviario", "Diesel S10", 2.6, (9000, 13000), 600, 5.89),
}

MODELOS = {
    "LEVE_URBANO": ["Fiat Fiorino", "Renault Kangoo", "Peugeot Partner"],
    "MEDIO_MISTO": ["VW Delivery 9.170", "Mercedes Accelo 815", "Iveco Daily 35-150"],
    "PESADO_RODOVIARIO": ["Volvo FH 460", "Scania R 450", "Mercedes Actros 2651"],
}

# Ineficiencias plantadas (o diagnostico da Sprint 2 deve encontra-las)
FATOR_CONSUMO_PIOR = {"VEI-004": 0.70, "VEI-017": 0.85, "VEI-026": 0.80}  # km/l multiplicado
MANUTENCAO_EXCESSIVA = {"VEI-015", "VEI-026"}
MULTAS_EXCESSIVAS = {"VEI-009"}
PEDAGIO_FORA_DO_PADRAO = {"VEI-019"}


def placa_mercosul():
    L = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    return (random.choice(L) + random.choice(L) + random.choice(L)
            + str(random.randint(0, 9)) + random.choice(L)
            + str(random.randint(0, 9)) + str(random.randint(0, 9)))


def dia_aleatorio(ano, mes):
    ultimo = (date(ano + (mes == 12), (mes % 12) + 1, 1) - timedelta(days=1)).day
    return date(ano, mes, random.randint(1, ultimo))


# --------------------------------------------------------------------------
# 2) Cadastro da frota
# --------------------------------------------------------------------------
veiculos = []
n = 1
for grupo, (qtd, tipo, porte, uso, comb, kml, kmmes, tanque, preco) in PERFIS.items():
    for _ in range(qtd):
        vid = f"VEI-{n:03d}"
        veiculos.append({
            "id_veiculo": vid,
            "placa": placa_mercosul(),
            "modelo": random.choice(MODELOS[grupo]),
            "tipo": tipo,
            "porte": porte,
            "perfil_uso": uso,
            "grupo_benchmark": grupo,
            "combustivel": comb,
            "ano_fabricacao": random.randint(2018, 2024),
            "capacidade_tanque_l": tanque,
            "km_inicial": random.randint(20000, 380000) if porte == "Pesado" else random.randint(15000, 160000),
        })
        n += 1

with open(RAW / "cadastro_frota.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(veiculos[0].keys()))
    w.writeheader()
    w.writerows(veiculos)

por_id = {v["id_veiculo"]: v for v in veiculos}

# --------------------------------------------------------------------------
# 3) Combustivel (CSV, ponto decimal, data ISO)
# --------------------------------------------------------------------------
abastecimentos = []
km_rodado_mes = {}  # (id, ano, mes) -> km (usado em pedagio/manutencao)
for v in veiculos:
    g = PERFIS[v["grupo_benchmark"]]
    kml_base, (kmin, kmax), tanque, preco = g[5], g[6], g[7], g[8]
    kml_real = kml_base * FATOR_CONSUMO_PIOR.get(v["id_veiculo"], 1.0)
    odo = v["km_inicial"]
    for (ano, mes) in MESES:
        km_mes = random.randint(kmin, kmax)
        km_rodado_mes[(v["id_veiculo"], ano, mes)] = km_mes
        autonomia = kml_real * tanque * 0.75
        n_abast = max(1, math.ceil(km_mes / autonomia))
        dias = sorted(dia_aleatorio(ano, mes) for _ in range(n_abast))
        trecho = km_mes / n_abast
        for d in dias:
            km_trecho = trecho * random.uniform(0.9, 1.1)
            odo += km_trecho
            litros = km_trecho / (kml_real * random.uniform(0.95, 1.05))
            p = preco * random.uniform(0.97, 1.04)
            abastecimentos.append({
                "data": d.isoformat(),
                "id_veiculo": v["id_veiculo"],
                "odometro_km": round(odo),
                "litros": round(litros, 2),
                "preco_litro": round(p, 3),
                "valor_total": round(litros * p, 2),
                "posto": random.choice(["Posto Rota 381", "Posto BR Contorno", "Auto Posto Centro",
                                        "Posto Fernao Dias", "Posto Itauna Sul"]),
            })

# ---- inconsistencias plantadas em combustivel ----
abastecimentos.sort(key=lambda r: (r["id_veiculo"], r["data"]))
abastecimentos.append(dict(abastecimentos[10]))                       # C1 duplicado exato
abastecimentos[25]["valor_total"] = -abs(abastecimentos[25]["valor_total"])  # C2 valor negativo
abastecimentos[40]["id_veiculo"] = ""                                  # C3 id vazio
abastecimentos.append({**abastecimentos[60], "id_veiculo": "VEI-099"})  # C4 veiculo inexistente
abastecimentos[80]["litros"] = 980.0                                   # C5 litros > tanque (veiculo leve/medio)
abastecimentos[80]["valor_total"] = round(980.0 * abastecimentos[80]["preco_litro"], 2)
abastecimentos[120]["odometro_km"] = abastecimentos[119]["odometro_km"] - 1500  # C6 odometro voltando
abastecimentos[150]["data"] = "2026-13-05"                             # C7 data invalida

with open(RAW / "combustivel.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(abastecimentos[0].keys()))
    w.writeheader()
    w.writerows(abastecimentos)

# --------------------------------------------------------------------------
# 4) Manutencao (JSON aninhado, datas dd/mm/aaaa)
# --------------------------------------------------------------------------
CUSTO_PREV = {"Leve": (450, 900), "Medio": (1200, 2600), "Pesado": (3500, 7500)}
CUSTO_CORR = {"Leve": (300, 2500), "Medio": (800, 6000), "Pesado": (2000, 18000)}
SERVICOS_CORR = ["Troca de pastilhas", "Reparo na embreagem", "Substituicao de pneus",
                 "Reparo eletrico", "Troca de amortecedores", "Reparo no sistema de arrefecimento"]

ordens = []
os_n = 1
for v in veiculos:
    intervalo = {"Leve": 10000, "Medio": 15000, "Pesado": 30000}[v["porte"]]
    km_acum = 0
    for (ano, mes) in MESES:
        km_acum += km_rodado_mes[(v["id_veiculo"], ano, mes)]
        if km_acum >= intervalo:
            km_acum -= intervalo
            ordens.append({"os": f"OS-{os_n:05d}", "veiculo": v["id_veiculo"],
                           "data": dia_aleatorio(ano, mes).strftime("%d/%m/%Y"),
                           "tipo": "Preventiva", "servico": "Revisao programada",
                           "valor": round(random.uniform(*CUSTO_PREV[v["porte"]]), 2)})
            os_n += 1
        excessiva = v["id_veiculo"] in MANUTENCAO_EXCESSIVA
        prob = 0.85 if excessiva else 0.12
        if random.random() < prob:
            faixa = CUSTO_CORR[v["porte"]]
            if excessiva:  # corretivas mais caras (falta de preventiva)
                faixa = (faixa[1] * 0.5, faixa[1] * 1.2)
            ordens.append({"os": f"OS-{os_n:05d}", "veiculo": v["id_veiculo"],
                           "data": dia_aleatorio(ano, mes).strftime("%d/%m/%Y"),
                           "tipo": "Corretiva", "servico": random.choice(SERVICOS_CORR),
                           "valor": round(random.uniform(*faixa), 2)})
            os_n += 1

# ---- inconsistencias plantadas em manutencao ----
ordens[5]["valor"] = None                                   # M1 campo obrigatorio vazio
ordens.append(dict(ordens[12]))                             # M2 OS duplicada
ordens[20]["tipo"] = "corretiva "                           # M3 categoria fora do padrao (caixa/espaco)
ordens[30]["valor"] = 0.0                                   # M4 valor zero suspeito

with open(RAW / "manutencao.json", "w", encoding="utf-8") as f:
    json.dump({"fonte": "Sistema de oficinas (simulado)", "moeda": "BRL",
               "ordens_servico": ordens}, f, ensure_ascii=False, indent=2)

# --------------------------------------------------------------------------
# 5) Pedagio (TXT tipo extrato: ';' separador, virgula decimal, PLACA no lugar do id)
# --------------------------------------------------------------------------
PRACAS = ["Fernao Dias - Itatiaiucu", "Fernao Dias - Carmopolis", "BR-381 - Igarape",
          "BR-040 - Sete Lagoas", "Rodoanel BH", "BR-262 - Para de Minas"]
TARIFA = {"Leve": (6.5, 12.0), "Medio": (18.0, 32.0), "Pesado": (45.0, 95.0)}
PASSAGENS_MES = {"Urbano": (0, 4), "Misto": (8, 20), "Rodoviario": (30, 60)}

linhas_ped = []
for v in veiculos:
    for (ano, mes) in MESES:
        a, b = PASSAGENS_MES[v["perfil_uso"]]
        qtd = random.randint(a, b)
        if v["id_veiculo"] in PEDAGIO_FORA_DO_PADRAO:
            qtd = random.randint(45, 70)  # misto com volume de rodoviario
        for _ in range(qtd):
            d = dia_aleatorio(ano, mes)
            valor = random.uniform(*TARIFA[v["porte"]])
            linhas_ped.append((d, v["placa"], random.choice(PRACAS), valor))
linhas_ped.sort()

with open(RAW / "pedagio.txt", "w", encoding="utf-8") as f:
    f.write("EXTRATO DE PASSAGENS - TAG EMPRESARIAL (SIMULADO)\n")
    f.write(f"PERIODO: {INICIO.strftime('%d/%m/%Y')} A {FIM.strftime('%d/%m/%Y')}\n")
    f.write("DATA;PLACA;PRACA;VALOR\n")
    for i, (d, placa, praca, valor) in enumerate(linhas_ped):
        if i == 50:
            placa = "ZZZ9Z99"  # P1 placa nao cadastrada
        valor_txt = f"{valor:.2f}".replace(".", ",")
        f.write(f"{d.strftime('%d/%m/%Y')};{placa};{praca};R$ {valor_txt}\n")
    f.write("FIM DO EXTRATO\n")

# --------------------------------------------------------------------------
# 6) Multas (CSV com ';' e colunas em outro padrao, identifica por PLACA)
# --------------------------------------------------------------------------
INFRACOES = [("74550", "Excesso de velocidade ate 20%", 130.16, 4),
             ("74630", "Excesso de velocidade 20% a 50%", 195.23, 5),
             ("60501", "Estacionar em local proibido", 195.23, 5),
             ("60412", "Avancar sinal vermelho", 293.47, 7),
             ("51851", "Transitar em faixa exclusiva", 293.47, 7)]
multas = []
for v in veiculos:
    lam = 3.0 if v["id_veiculo"] in MULTAS_EXCESSIVAS else 0.18
    for (ano, mes) in MESES:
        k = sum(1 for _ in range(10) if random.random() < lam / 10)
        for _ in range(k):
            cod, desc, val, pts = random.choice(INFRACOES)
            multas.append([dia_aleatorio(ano, mes).strftime("%d/%m/%Y"), v["placa"], cod, desc,
                           f"{val:.2f}".replace(".", ","), pts])
multas.append(list(multas[3]))  # MU1 multa duplicada

with open(RAW / "multas.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["Data Infracao", "Placa", "Cod Infracao", "Descricao", "Valor (R$)", "Pontos"])
    w.writerows(multas)

# --------------------------------------------------------------------------
# 7) Impostos (JSON anual -> Sprint 2 rateia por mes)
# --------------------------------------------------------------------------
VALOR_VEICULO = {"Leve": (65000, 95000), "Medio": (180000, 260000), "Pesado": (480000, 720000)}
impostos = []
for v in veiculos:
    venal = random.uniform(*VALOR_VEICULO[v["porte"]])
    aliquota = 0.04 if v["porte"] == "Leve" else 0.01  # MG: 4% leves, 1% caminhoes (simplificado)
    impostos.append({"id_veiculo": v["id_veiculo"], "ano_exercicio": 2026, "tributo": "IPVA",
                     "valor_anual": round(venal * aliquota, 2)})
    impostos.append({"id_veiculo": v["id_veiculo"], "ano_exercicio": 2026, "tributo": "Licenciamento",
                     "valor_anual": 154.28})
impostos.append({"id_veiculo": "VEI-007", "ano_exercicio": 2026, "tributo": "IPVA",
                 "valor_anual": -1200.00})  # I1 valor negativo

with open(RAW / "impostos.json", "w", encoding="utf-8") as f:
    json.dump(impostos, f, ensure_ascii=False, indent=2)

# --------------------------------------------------------------------------
print("Arquivos gerados em", RAW)
for p in sorted(RAW.iterdir()):
    print(f"  {p.name:22s} {p.stat().st_size/1024:7.1f} KB")
