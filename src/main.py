"""
Pipeline completo da Sprint 2 - Calculadora de Reducao de Custos de Frota.

arquivos de entrada -> ingestao e normalizacao -> verificacoes de qualidade
-> indicadores e benchmark -> gap de eficiencia -> diagnostico (regras + modelo)

Uso (a partir da pasta do projeto):
    python src/main.py
Saidas em data/processed/ e graficos em docs/img/.
"""
import pandas as pd

import benchmark
import diagnostico_regras
import graficos
import indicadores
import ingestao
import modelo_eficiencia
import normalizacao as norm
import qualidade
import telemetria
from config import MESES_TESTE, MESES_TREINO, PROCESSED

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)
MESES = MESES_TREINO + MESES_TESTE


def titulo(txt):
    print(f"\n{'=' * 78}\n{txt}\n{'=' * 78}")


def executar(verbose=True):
    out = {}

    # 1. INGESTAO -----------------------------------------------------------
    brutos = ingestao.ingerir_tudo()
    cadastro = brutos["cadastro_frota.csv"]
    out["log"] = pd.read_csv(PROCESSED / "log_processamento.csv")

    # 2. NORMALIZACAO -------------------------------------------------------
    mapa_placa = dict(zip(cadastro["placa"].str.upper(), cadastro["id_veiculo"]))
    padronizados = {
        "combustivel": norm.padronizar_combustivel(brutos["combustivel.csv"]),
        "manutencao": norm.padronizar_manutencao(brutos["manutencao.json"]),
        "pedagio": norm.padronizar_pedagio(brutos["pedagio.txt"], mapa_placa),
        "multas": norm.padronizar_multas(brutos["multas.csv"], mapa_placa),
        "impostos": norm.padronizar_impostos(brutos["impostos.json"]),
    }

    # 3. QUALIDADE ----------------------------------------------------------
    verif, relatorio = qualidade.verificar(padronizados, cadastro)
    imp = verif["impostos"]
    imp_mensal = norm.ratear_impostos(imp[imp["status_qualidade"] != "descartado"], MESES)
    custos = pd.concat([verif["combustivel"], verif["manutencao"], verif["pedagio"], verif["multas"],
                        imp_mensal, imp[imp["status_qualidade"] == "descartado"]], ignore_index=True)
    colunas = norm.COLUNAS + ["status_qualidade", "motivo_qualidade"]
    custos = custos[colunas]
    custos["data"] = custos["data"].dt.strftime("%Y-%m-%d")
    custos.to_csv(PROCESSED / "custos_padronizados.csv", index=False)
    custos.to_json(PROCESSED / "custos_padronizados.json", orient="records", force_ascii=False, indent=1)
    relatorio.to_csv(PROCESSED / "relatorio_inconsistencias.csv", index=False)
    out["custos"], out["relatorio"] = custos, relatorio

    # 4. INDICADORES --------------------------------------------------------
    vm = indicadores.tabela_veiculo_mes(custos, verif["combustivel"], cadastro)
    veic = indicadores.tabela_veiculo(vm)
    vm.to_csv(PROCESSED / "indicadores_veiculo_mes.csv", index=False)
    veic.to_csv(PROCESSED / "indicadores_veiculo.csv", index=False)
    out["vm"], out["veic"] = vm, veic

    # 5. BENCHMARK E GAP ----------------------------------------------------
    stats = benchmark.estatisticas_grupo(veic)
    gaps = benchmark.calcular_gaps(veic)
    rank_v = benchmark.ranking_veiculos(gaps)
    rank_c = benchmark.ranking_categorias(gaps)
    corr = benchmark.correlacoes(vm)
    stats.to_csv(PROCESSED / "benchmark_grupos.csv", index=False)
    gaps.to_csv(PROCESSED / "gaps_veiculo.csv", index=False)
    rank_v.to_csv(PROCESSED / "ranking_gap_veiculos.csv", index=False)
    rank_c.to_csv(PROCESSED / "ranking_gap_categorias.csv", index=False)
    out.update(stats=stats, gaps=gaps, rank_v=rank_v, rank_c=rank_c, corr=corr)

    # 6. DIAGNOSTICO POR REGRAS ---------------------------------------------
    regras = diagnostico_regras.classificar(gaps)
    out["regras"] = regras

    # 7. MODELO SUPERVISIONADO ----------------------------------------------
    base = modelo_eficiencia.montar_base(vm)
    arvore, teste, res = modelo_eficiencia.treinar_avaliar(base)
    nivel_mod = modelo_eficiencia.nivel_modelo_por_veiculo(teste)
    comp = modelo_eficiencia.comparar(regras, nivel_mod)
    base.to_csv(PROCESSED / "base_modelo.csv", index=False)
    teste.to_csv(PROCESSED / "previsoes_teste.csv", index=False)
    comp.to_csv(PROCESSED / "comparacao_regras_modelo.csv", index=False)
    out.update(base=base, teste=teste, res=res, comp=comp, arvore=arvore)

    # 8. TELEMETRIA ---------------------------------------------------------
    tel = telemetria.carregar()
    tel_res = telemetria.resumo(tel)
    tel_res.to_csv(PROCESSED / "resumo_telemetria.csv", index=False)
    out["tel"], out["tel_res"] = tel, tel_res

    # diagnostico final = regras + modelo + evidencia de telemetria
    diag = comp.merge(regras[["id_veiculo", "custo_por_km", "ref_custo_por_km", "gap_custo_km_%",
                              "consumo_km_l", "ref_consumo_km_l", "gap_consumo_%", "excesso_total_R$"]],
                      on="id_veiculo")
    diag = diag.merge(tel_res[["id_veiculo", "pct_anomalia"]], on="id_veiculo", how="left")
    diag.to_csv(PROCESSED / "diagnostico_final.csv", index=False)
    out["diag"] = diag

    # 9. GRAFICOS -----------------------------------------------------------
    graficos.boxplot_consumo(veic, destacar={"VEI-004", "VEI-017", "VEI-026"})
    graficos.ranking_gap(regras)
    graficos.participacao_categorias(veic)
    graficos.matriz_confusao(res["matriz_confusao"], res["acuracia_arvore"])
    graficos.anomalias_telemetria(tel_res)

    if verbose:
        imprimir(out)
    return out


def imprimir(o):
    titulo("1. ARQUIVOS PROCESSADOS")
    print(o["log"][["arquivo", "formato", "linhas_lidas"]].to_string(index=False))

    titulo("2. INCONSISTENCIAS ENCONTRADAS")
    r = o["relatorio"]
    print(r[["regra", "fonte_arquivo", "linha_origem", "id_veiculo", "problema", "tratamento"]].to_string(index=False))
    print(f"\nTotal: {len(r)} | " + " | ".join(f"{k}: {v}" for k, v in
                                               o["custos"]["status_qualidade"].value_counts().items()))

    titulo("3. CUSTO TOTAL DA FROTA (mai-out/2026, sem descartados)")
    c = o["custos"][o["custos"]["status_qualidade"] != "descartado"]
    tot = c.groupby("categoria")["valor_brl"].sum().sort_values(ascending=False)
    for cat, v in tot.items():
        print(f"  {cat:12s} R$ {v:>14,.2f}  ({100 * v / tot.sum():4.1f}%)")
    print(f"  {'TOTAL':12s} R$ {tot.sum():>14,.2f}")

    titulo("4. BENCHMARK (mediana do grupo)")
    s = o["stats"]
    print(s[s["indicador"].isin(["custo_por_km", "consumo_km_l"])]
          .pivot(index="grupo_benchmark", columns="indicador", values=["mediana", "q1", "q3"]).round(3))

    titulo("5. RANKING DE GAPS - VEICULOS (custo/km vs mediana do grupo)")
    print(o["rank_v"].head(10).to_string(index=False))
    titulo("5b. RANKING DE GAPS - CATEGORIAS (excesso em R$ acima da mediana)")
    print(o["rank_c"].head(10).to_string(index=False))

    titulo("6. DIAGNOSTICO POR REGRAS")
    rg = o["regras"].sort_values("gap_custo_km_%", ascending=False)
    print(rg["nivel_regras"].value_counts().to_string())
    print(rg[rg["nivel_regras"] != "Eficiente"][["id_veiculo", "grupo_benchmark", "nivel_regras",
                                                   "motivo_regras"]].to_string(index=False))

    titulo("7. MODELO SUPERVISIONADO (Arvore de Decisao)")
    res = o["res"]
    print(f"Treino: {res['n_treino']} veiculo-mes (mai-ago) | Teste: {res['n_teste']} (set-out)")
    print(f"Acuracia arvore: {res['acuracia_arvore']:.1%} | baseline (sempre a classe mais comum): "
          f"{res['acuracia_baseline']:.1%} | MLP (Ir Alem): {res['acuracia_mlp']:.1%}")
    print("Matriz de confusao [linhas = real 0/1, colunas = previsto 0/1]:\n", res["matriz_confusao"])
    print("\nRegras aprendidas pela arvore:\n" + res["regras_arvore"])
    t = o["teste"]
    cols = ["id_veiculo", "periodo", "custo_por_km", "ref_custo_km_mes", "rotulo", "previsto"]
    print("Exemplos de ACERTOS:\n", t[t["acertou"] & (t["rotulo"] == 1)][cols].head(4).to_string(index=False))
    print("Exemplos de ERROS:\n", t[~t["acertou"]][cols].head(4).to_string(index=False))

    titulo("8. REGRAS x MODELO")
    cp = o["comp"]
    print(f"Concordam no nivel: {cp['concordam'].sum()}/{len(cp)} veiculos")
    print(cp[~cp["concordam"]][["id_veiculo", "nivel_regras", "nivel_modelo", "motivo_regras"]].to_string(index=False))

    titulo("9. TELEMETRIA ESP32 - ANOMALIAS")
    print(o["tel_res"].to_string(index=False))
    print("\nArquivos gerados em data/processed/ e graficos em docs/img/")


if __name__ == "__main__":
    executar()
