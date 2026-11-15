"""
Modulo de ANALISE - benchmark por grupo e gap de eficiencia.

Grupo de comparacao = porte + perfil de uso (LEVE_URBANO, MEDIO_MISTO, PESADO_RODOVIARIO).
Referencia = MEDIANA do grupo (nao e puxada por um veiculo muito ruim, ao contrario da media).

gap_abs = indicador do veiculo - mediana do grupo
gap_%   = gap_abs / mediana do grupo
Para km/l, MENOR e pior; o 'gap de ineficiencia' do consumo e invertido (mediana - veiculo).
"""
import numpy as np
import pandas as pd

from config import CATEGORIAS

INDICADORES = ["custo_por_km", "consumo_km_l"] + [f"{c}_por_km" for c in CATEGORIAS] \
    + [f"part_{c}_%" for c in CATEGORIAS]


def estatisticas_grupo(veic):
    linhas = []
    for grupo, g in veic.groupby("grupo_benchmark"):
        for ind in INDICADORES:
            s = g[ind].dropna()
            linhas.append({"grupo_benchmark": grupo, "indicador": ind, "n_veiculos": len(s),
                           "media": s.mean(), "mediana": s.median(), "q1": s.quantile(.25),
                           "q3": s.quantile(.75), "min": s.min(), "max": s.max()})
    return pd.DataFrame(linhas).round(4)


def _gap(valor, mediana, menor_e_pior=False):
    gap_abs = (mediana - valor) if menor_e_pior else (valor - mediana)
    gap_pct = np.where(mediana > 0, gap_abs / mediana, np.nan)
    return gap_abs, gap_pct


def calcular_gaps(veic):
    """Gap do veiculo (periodo todo) contra a mediana do seu grupo."""
    t = veic.copy()
    med = t.groupby("grupo_benchmark")[INDICADORES].transform("median")
    t["ref_custo_por_km"] = med["custo_por_km"]
    t["gap_custo_km_abs"], t["gap_custo_km_%"] = _gap(t["custo_por_km"], med["custo_por_km"])
    t["ref_consumo_km_l"] = med["consumo_km_l"]
    t["gap_consumo_abs"], t["gap_consumo_%"] = _gap(t["consumo_km_l"], med["consumo_km_l"], menor_e_pior=True)
    for c in CATEGORIAS:
        t[f"gap_{c}_km_abs"], t[f"gap_{c}_km_%"] = _gap(t[f"{c}_por_km"], med[f"{c}_por_km"])
        # quanto o veiculo gastou ACIMA do que gastaria se estivesse na mediana do grupo
        t[f"excesso_{c}_R$"] = (t[f"gap_{c}_km_abs"] * t["km_rodado"]).clip(lower=0)
    t["excesso_total_R$"] = t[[f"excesso_{c}_R$" for c in CATEGORIAS]].sum(axis=1)
    return t.round(4)


def ranking_veiculos(gaps):
    cols = ["id_veiculo", "grupo_benchmark", "custo_por_km", "ref_custo_por_km", "gap_custo_km_abs",
            "gap_custo_km_%", "consumo_km_l", "ref_consumo_km_l", "gap_consumo_%", "excesso_total_R$"]
    r = gaps.sort_values("gap_custo_km_%", ascending=False)[cols].reset_index(drop=True)
    r.index += 1
    return r.rename_axis("posicao").reset_index()


def ranking_categorias(gaps):
    """Uma linha por veiculo x categoria, ordenado pelo excesso em R$ acima da mediana do grupo."""
    linhas = []
    for _, r in gaps.iterrows():
        for c in CATEGORIAS:
            if r[f"excesso_{c}_R$"] > 0:
                linhas.append({"id_veiculo": r["id_veiculo"], "grupo_benchmark": r["grupo_benchmark"],
                               "categoria": c, "custo_por_km": r[f"{c}_por_km"],
                               "gap_km_abs": r[f"gap_{c}_km_abs"], "gap_km_%": r[f"gap_{c}_km_%"],
                               "excesso_R$": r[f"excesso_{c}_R$"]})
    r = pd.DataFrame(linhas).sort_values("excesso_R$", ascending=False).reset_index(drop=True)
    r.index += 1
    return r.rename_axis("posicao").reset_index().round(4)


def correlacoes(vm):
    cols = ["km_rodado", "consumo_km_l", "custo_por_km", "manutencao_por_km", "pedagio_por_km",
            "multas_por_km", "qtd_corretivas", "qtd_multas", "qtd_pedagios"]
    return {grupo: g[cols].corr().round(2) for grupo, g in vm.groupby("grupo_benchmark")}
