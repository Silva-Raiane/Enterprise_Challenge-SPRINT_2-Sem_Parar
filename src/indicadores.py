"""
Modulo de ANALISE - indicadores por veiculo-mes e por veiculo (periodo todo).

km rodado  = ultimo odometro valido do periodo - ultimo odometro valido do periodo anterior
             (no 1o mes, o anterior e o km_inicial do cadastro)
km/l       = km rodado / litros abastecidos
custo/km   = custo total / km rodado
"""
import pandas as pd

from config import CATEGORIAS


def _km_por_mes(comb, cadastro):
    validos = comb[(comb["status_qualidade"] != "descartado") & comb["odometro_km"].notna()]
    ult = (validos.sort_values("data").groupby(["id_veiculo", "periodo"])["odometro_km"].last()
           .unstack().sort_index(axis=1))
    km_ini = cadastro.set_index("id_veiculo")["km_inicial"]
    anterior = ult.shift(1, axis=1)
    anterior.iloc[:, 0] = km_ini.reindex(ult.index)
    anterior = anterior.ffill(axis=1)
    km = (ult - anterior).stack().rename("km_rodado").reset_index()
    return km


def tabela_veiculo_mes(custos, comb, cadastro):
    usar = custos[custos["status_qualidade"] != "descartado"]
    pivot = (usar.pivot_table(index=["id_veiculo", "periodo"], columns="categoria",
                              values="valor_brl", aggfunc="sum", fill_value=0)
             .reindex(columns=CATEGORIAS, fill_value=0).add_prefix("custo_").reset_index())
    litros = (usar[usar["categoria"] == "combustivel"].groupby(["id_veiculo", "periodo"])["quantidade"]
              .sum().rename("litros").reset_index())
    multas = (usar[usar["categoria"] == "multas"].groupby(["id_veiculo", "periodo"]).size()
              .rename("qtd_multas").reset_index())
    corr = (usar[(usar["categoria"] == "manutencao") & (usar["subcategoria"] == "corretiva")]
            .groupby(["id_veiculo", "periodo"]).size().rename("qtd_corretivas").reset_index())
    ped = (usar[usar["categoria"] == "pedagio"].groupby(["id_veiculo", "periodo"]).size()
           .rename("qtd_pedagios").reset_index())

    t = pivot
    for extra in (_km_por_mes(comb, cadastro), litros, multas, corr, ped):
        t = t.merge(extra, on=["id_veiculo", "periodo"], how="left")
    t[["qtd_multas", "qtd_corretivas", "qtd_pedagios"]] = t[["qtd_multas", "qtd_corretivas", "qtd_pedagios"]].fillna(0)
    t = t.merge(cadastro[["id_veiculo", "placa", "porte", "perfil_uso", "grupo_benchmark"]], on="id_veiculo")
    return _derivar(t)


def tabela_veiculo(vm):
    somar = [c for c in vm.columns if c.startswith("custo_")] + ["km_rodado", "litros", "qtd_multas",
                                                                  "qtd_corretivas", "qtd_pedagios"]
    t = (vm.groupby(["id_veiculo", "placa", "porte", "perfil_uso", "grupo_benchmark"])[somar]
         .sum().reset_index())
    return _derivar(t)


def _derivar(t):
    t = t.copy()
    custos = [f"custo_{c}" for c in CATEGORIAS]
    t["custo_total"] = t[custos].sum(axis=1)
    t["consumo_km_l"] = t["km_rodado"] / t["litros"]
    t["custo_por_km"] = t["custo_total"] / t["km_rodado"]
    for c in CATEGORIAS:
        t[f"{c}_por_km"] = t[f"custo_{c}"] / t["km_rodado"]
        t[f"part_{c}_%"] = 100 * t[f"custo_{c}"] / t["custo_total"]
    return t.round(4)
