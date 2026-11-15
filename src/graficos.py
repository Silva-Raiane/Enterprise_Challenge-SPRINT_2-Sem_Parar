"""Graficos do benchmark, do diagnostico e da telemetria (salvos em docs/img/)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from config import COR_FUNDO, COR_GRADE, COR_GRUPO, COR_NIVEL, COR_TEXTO, COR_TEXTO_2, IMG

GRUPOS = ["LEVE_URBANO", "MEDIO_MISTO", "PESADO_RODOVIARIO"]
ROTULO_GRUPO = {"LEVE_URBANO": "Leve urbano", "MEDIO_MISTO": "Médio misto",
                "PESADO_RODOVIARIO": "Pesado rodoviário"}

plt.rcParams.update({
    "figure.facecolor": COR_FUNDO, "axes.facecolor": COR_FUNDO, "axes.edgecolor": COR_GRADE,
    "axes.labelcolor": COR_TEXTO_2, "xtick.color": COR_TEXTO_2, "ytick.color": COR_TEXTO_2,
    "text.color": COR_TEXTO, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": COR_GRADE, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "font.size": 10, "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
})


def _salvar(fig, nome):
    caminho = IMG / nome
    fig.savefig(caminho, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return caminho


def boxplot_consumo(veic, destacar=()):
    """Um painel por grupo (escalas de km/l muito diferentes): mediana, quartis e veiculos."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
    for ax, g in zip(axes, GRUPOS):
        d = veic[veic["grupo_benchmark"] == g]
        ax.boxplot(d["consumo_km_l"], widths=0.45, patch_artist=True, showfliers=False,
                   boxprops=dict(facecolor=COR_GRUPO[g] + "33", edgecolor=COR_GRUPO[g], linewidth=1.5),
                   medianprops=dict(color=COR_GRUPO[g], linewidth=2),
                   whiskerprops=dict(color=COR_GRUPO[g]), capprops=dict(color=COR_GRUPO[g]))
        x = 1 + np.random.default_rng(1).uniform(-0.12, 0.12, len(d))
        ax.scatter(x, d["consumo_km_l"], s=36, color=COR_GRUPO[g], edgecolor=COR_FUNDO, linewidth=1.5, zorder=3)
        for xi, (_, r) in zip(x, d.iterrows()):
            if r["id_veiculo"] in destacar:
                ax.annotate(r["id_veiculo"], (xi, r["consumo_km_l"]), xytext=(10, 0),
                            textcoords="offset points", va="center", fontsize=9, color=COR_TEXTO)
        ax.set_title(ROTULO_GRUPO[g])
        ax.set_xticks([])
        ax.set_ylabel("km/l" if g == GRUPOS[0] else "")
        ax.grid(axis="x", visible=False)
    fig.suptitle("Consumo (km/l) por grupo de benchmark — mai a out/2026", x=0.01, ha="left",
                 fontweight="bold", fontsize=13)
    fig.tight_layout()
    return _salvar(fig, "01_boxplot_consumo.png")


def ranking_gap(regras, top=12):
    d = regras.sort_values("gap_custo_km_%", ascending=False).head(top).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    cores = [COR_NIVEL[n] for n in d["nivel_regras"]]
    ax.barh(d["id_veiculo"], 100 * d["gap_custo_km_%"], color=cores, height=0.62,
            edgecolor=COR_FUNDO, linewidth=2)
    for y, (_, r) in enumerate(d.iterrows()):
        v = 100 * r["gap_custo_km_%"]
        ax.text(v + (1 if v >= 0 else -1), y, f"{v:+.0f}%  ·  {r['nivel_regras']}",
                va="center", ha="left" if v >= 0 else "right", fontsize=9, color=COR_TEXTO_2)
    ax.axvline(10, color=COR_TEXTO_2, linewidth=1, linestyle=(0, (3, 3)))
    ax.axvline(25, color=COR_TEXTO_2, linewidth=1, linestyle=(0, (3, 3)))
    ax.text(10, top - 0.3, " 10% atenção", fontsize=8, color=COR_TEXTO_2)
    ax.text(25, top - 0.3, " 25% ineficiente", fontsize=8, color=COR_TEXTO_2)
    ax.set_xlabel("Custo por km acima da mediana do grupo (%)")
    ax.set_title(f"Top {top} gaps de custo por km (cor = nível pelas regras)")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(right=max(100 * d["gap_custo_km_%"].max() * 1.35, 40))
    return _salvar(fig, "02_ranking_gap_custo_km.png")


def participacao_categorias(veic):
    cats = ["combustivel", "manutencao", "pedagio", "multas", "impostos"]
    nomes = ["Combustível", "Manutenção", "Pedágio", "Multas", "Impostos"]
    cores = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"]
    tot = veic.groupby("grupo_benchmark")[[f"custo_{c}" for c in cats]].sum()
    pct = 100 * tot.div(tot.sum(axis=1), axis=0)
    fig, ax = plt.subplots(figsize=(10, 3.4))
    for i, g in enumerate(GRUPOS[::-1]):
        esq = 0
        for c, nome, cor in zip(cats, nomes, cores):
            v = pct.loc[g, f"custo_{c}"]
            ax.barh(i, v, left=esq, color=cor, height=0.6, edgecolor=COR_FUNDO, linewidth=2,
                    label=nome if i == 0 else None)
            if v >= 6:
                ax.text(esq + v / 2, i, f"{v:.0f}%", ha="center", va="center", fontsize=9, color=COR_TEXTO)
            esq += v
    ax.set_yticks(range(3), [ROTULO_GRUPO[g] for g in GRUPOS[::-1]])
    ax.set_xlim(0, 100)
    ax.set_xlabel("% do custo total do grupo")
    ax.set_title("Participação de cada categoria no custo total")
    ax.legend(ncol=5, loc="upper left", bbox_to_anchor=(0, -0.28), frameon=False)
    ax.grid(axis="y", visible=False)
    return _salvar(fig, "03_participacao_categorias.png")


def matriz_confusao(mc, acc):
    fig, ax = plt.subplots(figsize=(4.6, 4))
    ax.imshow(mc, cmap=matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#cde2fb", "#1c5cab"]))
    for i in range(2):
        for j in range(2):
            ax.text(j, i, mc[i, j], ha="center", va="center", fontsize=16, fontweight="bold",
                    color="white" if mc[i, j] > mc.max() / 2 else COR_TEXTO)
    ax.set_xticks([0, 1], ["Eficiente", "Ineficiente"])
    ax.set_yticks([0, 1], ["Eficiente", "Ineficiente"])
    ax.set_xlabel("Previsto pelo modelo")
    ax.set_ylabel("Rótulo real")
    ax.set_title(f"Árvore de decisão — teste set/out\nacurácia {acc:.0%}")
    ax.grid(False)
    return _salvar(fig, "04_matriz_confusao.png")


def anomalias_telemetria(res):
    tipos = [c for c in res.columns if c not in ("id_veiculo", "leituras", "anomalias", "pct_anomalia")]
    cores = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"]
    fig, ax = plt.subplots(figsize=(9, 3.6))
    base = np.zeros(len(res))
    for t, cor in zip(tipos, cores):
        ax.barh(res["id_veiculo"], res[t], left=base, color=cor, height=0.6, edgecolor=COR_FUNDO,
                linewidth=2, label=t.replace("_", " ").lower())
        base += res[t].values
    for y, (_, r) in enumerate(res.iterrows()):
        ax.text(base[y] + 0.5, y, f"{r['pct_anomalia']:.0f}% das leituras", va="center",
                fontsize=9, color=COR_TEXTO_2)
    ax.set_xlabel("Ocorrências de anomalia")
    ax.set_title("Anomalias detectadas pelo ESP32 por veículo")
    ax.legend(ncol=3, loc="upper left", bbox_to_anchor=(0, -0.22), frameon=False)
    ax.grid(axis="y", visible=False)
    ax.set_xlim(right=base.max() * 1.3 + 1)
    return _salvar(fig, "05_anomalias_telemetria.png")
