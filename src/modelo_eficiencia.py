"""
Modulo de DIAGNOSTICO - modelo supervisionado introdutorio (Arvore de Decisao).

Unidade de analise: VEICULO-MES (30 veiculos x 6 meses = 180 registros).

ROTULO (y): 1 = "ineficiente" se o custo/km do veiculo naquele mes ficou mais de 10%
acima da mediana do seu grupo no mesmo mes; 0 = "eficiente" caso contrario.
(definicao de negocio: "gastou mais por km do que veiculos parecidos no mesmo mes")

ATRIBUTOS (X): todos RELATIVOS ao grupo/mes, para um leve e um pesado ficarem na mesma escala.
O custo/km total NAO entra como atributo (seria entregar a resposta ao modelo):
    consumo_rel        km/l do veiculo / mediana do grupo - 1  (negativo = consome mais)
    manutencao_rel     manutencao R$/km - mediana do grupo
    pedagio_rel        pedagio R$/km - mediana do grupo
    multas_rel         multas R$/km - mediana do grupo
    km_rel             km rodado / mediana do grupo - 1
    qtd_corretivas, qtd_multas

DIVISAO TREINO/TESTE: temporal -> treina em mai-ago (120 registros) e testa em set-out
(60 registros). Simula o uso real: aprender com o passado e classificar meses novos.
"""
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text

from config import LIMITE_ROTULO, MESES_TESTE, MESES_TREINO

ATRIBUTOS = ["consumo_rel", "manutencao_rel", "pedagio_rel", "multas_rel", "km_rel",
             "qtd_corretivas", "qtd_multas"]


def montar_base(vm):
    t = vm.copy()
    grp = t.groupby(["grupo_benchmark", "periodo"])
    med = lambda col: grp[col].transform("median")
    t["consumo_rel"] = t["consumo_km_l"] / med("consumo_km_l") - 1
    t["manutencao_rel"] = t["manutencao_por_km"] - med("manutencao_por_km")
    t["pedagio_rel"] = t["pedagio_por_km"] - med("pedagio_por_km")
    t["multas_rel"] = t["multas_por_km"] - med("multas_por_km")
    t["km_rel"] = t["km_rodado"] / med("km_rodado") - 1
    t["ref_custo_km_mes"] = med("custo_por_km")
    t["rotulo"] = (t["custo_por_km"] > (1 + LIMITE_ROTULO) * t["ref_custo_km_mes"]).astype(int)
    return t.round(4)


def treinar_avaliar(base, profundidade=3):
    treino = base[base["periodo"].isin(MESES_TREINO)]
    teste = base[base["periodo"].isin(MESES_TESTE)].copy()
    Xtr, ytr = treino[ATRIBUTOS], treino["rotulo"]
    Xte, yte = teste[ATRIBUTOS], teste["rotulo"]

    arvore = DecisionTreeClassifier(max_depth=profundidade, random_state=42)
    arvore.fit(Xtr, ytr)
    teste["previsto"] = arvore.predict(Xte)
    teste["acertou"] = teste["previsto"] == teste["rotulo"]

    # baseline: chutar sempre a classe mais comum do treino
    baseline = accuracy_score(yte, np.full(len(yte), ytr.mode()[0]))

    # Ir Alem: rede neural MLP com os mesmos dados
    mlp = make_pipeline(StandardScaler(), MLPClassifier(hidden_layer_sizes=(16, 8), max_iter=3000,
                                                        random_state=42))
    mlp.fit(Xtr, ytr)
    acc_mlp = accuracy_score(yte, mlp.predict(Xte))

    resultado = {
        "n_treino": len(treino), "n_teste": len(teste),
        "proporcao_ineficiente_treino": round(ytr.mean(), 3),
        "acuracia_arvore": round(accuracy_score(yte, teste["previsto"]), 3),
        "acuracia_baseline": round(baseline, 3),
        "acuracia_mlp": round(acc_mlp, 3),
        "matriz_confusao": confusion_matrix(yte, teste["previsto"], labels=[0, 1]),
        "regras_arvore": export_text(arvore, feature_names=ATRIBUTOS, decimals=3),
        "importancia": pd.Series(arvore.feature_importances_, index=ATRIBUTOS).sort_values(ascending=False),
    }
    return arvore, teste, resultado


def nivel_modelo_por_veiculo(teste):
    """Agrega os 2 meses de teste: 2/2 ineficiente -> Ineficiente; 1/2 -> Atencao; 0 -> Eficiente."""
    qtd = teste.groupby("id_veiculo")["previsto"].sum()
    return qtd.map({0: "Eficiente", 1: "Atenção", 2: "Ineficiente"}).rename("nivel_modelo")


def comparar(regras, nivel_modelo):
    c = regras[["id_veiculo", "grupo_benchmark", "nivel_regras", "motivo_regras"]].merge(
        nivel_modelo.reset_index(), on="id_veiculo")
    c["concordam"] = c["nivel_regras"] == c["nivel_modelo"]
    alerta = lambda n: n != "Eficiente"
    c["ambos_alertam"] = c["nivel_regras"].map(alerta) & c["nivel_modelo"].map(alerta)
    return c
