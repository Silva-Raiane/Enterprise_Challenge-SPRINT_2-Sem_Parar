"""
Modulo de DIAGNOSTICO - classificacao por regras de negocio.

Regra 1 (eficiencia geral): pior gap entre
    - custo por km acima da mediana do grupo  (gap_custo_km_%)
    - consumo km/l abaixo da mediana do grupo (gap_consumo_%)
        gap <= 10%        -> Eficiente
        10% < gap <= 25%  -> Atencao
        gap > 25%         -> Ineficiente

Regra 2 (categoria fora da curva): se alguma categoria tem custo/km mais que o DOBRO
da mediana do grupo (gap > 100%) E esse excesso pesa >= 5% do custo total do veiculo,
o veiculo sobe no minimo para Atencao, com a categoria citada no motivo.

Por que 10% e 25%?
  - 10%: abaixo disso a diferenca cabe na variacao natural de rota, preco do posto e
    clima (na base, a maioria dos veiculos fica entre -15% e +10%).
  - 25%: um quarto acima da referencia ja representa milhares de reais no semestre
    para qualquer porte e deixa de ser explicavel por variacao normal.
  - 5% do custo total: evita alarmar por categorias pequenas (ex.: 1 multa num grupo
    onde a mediana e quase zero vira "+300%", mas e pouco dinheiro).
"""
import numpy as np
import pandas as pd

from config import CATEGORIAS, LIMITE_ATENCAO, LIMITE_CATEGORIA, LIMITE_INEFICIENTE

NOMES = {"combustivel": "combustível", "manutencao": "manutenção", "pedagio": "pedágio",
         "multas": "multas", "impostos": "impostos", "outros": "outros"}


def nivel_por_gap(gap):
    if gap > LIMITE_INEFICIENTE:
        return "Ineficiente"
    if gap > LIMITE_ATENCAO:
        return "Atenção"
    return "Eficiente"


def classificar(gaps):
    t = gaps.copy()
    niveis, motivos = [], []
    ordem = {"Eficiente": 0, "Atenção": 1, "Ineficiente": 2}
    for _, r in t.iterrows():
        motivo = []
        g_custo = r["gap_custo_km_%"]
        g_cons = r["gap_consumo_%"]
        pior = np.nanmax([g_custo, g_cons])
        nivel = nivel_por_gap(pior)
        if g_custo > LIMITE_ATENCAO:
            motivo.append(f"custo/km {g_custo:+.0%} vs grupo")
        if g_cons > LIMITE_ATENCAO:
            motivo.append(f"consumo {g_cons:.0%} pior que o grupo")

        for c in CATEGORIAS:
            gap_c = r.get(f"gap_{c}_km_%")
            peso = r[f"excesso_{c}_R$"] / r["custo_total"] if r["custo_total"] else 0
            if pd.notna(gap_c) and gap_c > LIMITE_CATEGORIA and peso >= 0.05:
                motivo.append(f"{NOMES[c]} {gap_c:+.0%} (excesso R$ {r[f'excesso_{c}_R$']:,.0f})")
                if ordem[nivel] < ordem["Atenção"]:
                    nivel = "Atenção"
        niveis.append(nivel)
        motivos.append("; ".join(motivo) if motivo else "dentro da referência do grupo")
    t["nivel_regras"] = niveis
    t["motivo_regras"] = motivos
    return t
