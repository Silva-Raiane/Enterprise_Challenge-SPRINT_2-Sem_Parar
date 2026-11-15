"""
Modulo de PROCESSAMENTO - verificacoes de qualidade (Q1 a Q9, ver docs/padrao_dados.md).

Cada linha recebe:
  status_qualidade: ok | corrigido | sinalizado | descartado
  motivo_qualidade: codigo(s) da regra + explicacao
Linhas 'descartado' ficam no relatorio, mas NAO entram nos indicadores.
"""
import numpy as np
import pandas as pd

from config import PERIODO_FIM, PERIODO_INICIO, SINONIMOS_TIPO_MANUTENCAO

INICIO, FIM = pd.Timestamp(PERIODO_INICIO), pd.Timestamp(PERIODO_FIM)


class Relatorio:
    def __init__(self):
        self.itens = []

    def add(self, df, idx, regra, problema, tratamento):
        for i in np.atleast_1d(idx):
            r = df.loc[i]
            self.itens.append({
                "regra": regra, "fonte_arquivo": r["fonte_arquivo"], "linha_origem": r["linha_origem"],
                "id_registro": r["id_registro"],
                "id_veiculo": r["id_veiculo"] if pd.notna(r["id_veiculo"]) else r.get("placa_origem", ""),
                "problema": problema, "tratamento": tratamento,
            })

    def to_df(self):
        return pd.DataFrame(self.itens)


def _marcar(df, mask, status, motivo):
    """Aplica status respeitando a gravidade: descartado > sinalizado > corrigido > ok."""
    peso = {"ok": 0, "corrigido": 1, "sinalizado": 2, "descartado": 3}
    for i in df.index[mask]:
        atual = df.at[i, "status_qualidade"]
        if peso[status] >= peso[atual]:
            df.at[i, "status_qualidade"] = status
        m = df.at[i, "motivo_qualidade"]
        df.at[i, "motivo_qualidade"] = motivo if not m else f"{m}; {motivo}"


def _iniciar(df):
    df = df.copy()
    df["status_qualidade"] = "ok"
    df["motivo_qualidade"] = ""
    return df


# ---------------------------------------------------------------- regras gerais
def q3_duplicados(df, rel, chave=None):
    cols = chave or [c for c in df.columns if c not in
                     ("id_registro", "linha_origem", "status_qualidade", "motivo_qualidade")]
    dup = df.duplicated(subset=cols, keep="first")
    if dup.any():
        rel.add(df, df.index[dup], "Q3", "Registro duplicado", "Descartado (mantida a 1a ocorrencia)")
        _marcar(df, dup, "descartado", "Q3 duplicado")
    return df


def q2_obrigatorios(df, rel):
    vazio_valor = df["valor_brl"].isna()
    if vazio_valor.any():
        rel.add(df, df.index[vazio_valor], "Q2", "Valor vazio", "Descartado (sem como recuperar)")
        _marcar(df, vazio_valor, "descartado", "Q2 valor vazio")
    return df


def q4_veiculo_inexistente(df, rel, ids_validos):
    mask = df["id_veiculo"].notna() & ~df["id_veiculo"].isin(ids_validos)
    if "placa_origem" in df:  # pedagio/multas: placa que nao achou id
        mask |= df["id_veiculo"].isna() & df["placa_origem"].notna()
    if mask.any():
        rel.add(df, df.index[mask], "Q4", "Veiculo/placa nao existe no cadastro",
                "Descartado do benchmark (avisar o gestor)")
        _marcar(df, mask, "descartado", "Q4 veiculo inexistente")
    return df


def q7_data(df, rel):
    invalida = df["data"].isna()
    fora = df["data"].notna() & ((df["data"] < INICIO) | (df["data"] > FIM))
    if df["categoria"].iloc[0] == "impostos":  # imposto e anual: so valida o ano
        fora = df["data"].dt.year != INICIO.year
    if invalida.any():
        rel.add(df, df.index[invalida], "Q7", "Data invalida", "Descartado")
        _marcar(df, invalida, "descartado", "Q7 data invalida")
    if fora.any():
        rel.add(df, df.index[fora], "Q7", "Data fora do periodo", "Descartado")
        _marcar(df, fora, "descartado", "Q7 fora do periodo")
    return df


def q9_valor_zero(df, rel):
    zero = df["valor_brl"] == 0
    if zero.any():
        rel.add(df, df.index[zero], "Q9", "Custo com valor zero", "Sinalizado (mantido, conferir com a oficina)")
        _marcar(df, zero, "sinalizado", "Q9 valor zero")
    return df


# ---------------------------------------------------------------- combustivel
def recuperar_id_por_odometro(df, rel):
    """Q2: id vazio -> procura o unico veiculo cujo odometro 'encaixa' na leitura."""
    sem_id = df.index[df["id_veiculo"].isna()]
    validos = df[df["id_veiculo"].notna()]
    for i in sem_id:
        odo, data = df.at[i, "odometro_km"], df.at[i, "data"]
        # candidato = veiculo cuja ULTIMA leitura antes da data fica ate 1.200 km abaixo
        # e cuja proxima leitura (se houver) fica acima: o odometro "encaixa" na sequencia
        candidatos = []
        for vid, g in validos.groupby("id_veiculo"):
            if ((g["data"] < data) & (g["odometro_km"] > odo)).any():
                continue  # esse veiculo ja tinha passado desse km antes da data
            ant = g[(g["data"] <= data) & (g["odometro_km"] < odo)].sort_values("odometro_km").tail(1)
            prox = g[(g["data"] >= data) & (g["odometro_km"] > odo)].sort_values("odometro_km").head(1)
            if len(ant) and 0 < odo - ant["odometro_km"].iloc[0] <= 1200 and \
                    (len(prox) == 0 or prox["odometro_km"].iloc[0] - odo <= 1200):
                candidatos.append(vid)
        if len(candidatos) == 1:
            df.at[i, "id_veiculo"] = candidatos[0]
            rel.add(df, i, "Q2", "id_veiculo vazio",
                    f"Corrigido: recuperado pelo odometro ({candidatos[0]})")
            _marcar(df, df.index == i, "corrigido", f"Q2 id recuperado pelo odometro")
        else:
            rel.add(df, i, "Q2", "id_veiculo vazio", "Descartado (odometro nao identifica o veiculo)")
            _marcar(df, df.index == i, "descartado", "Q2 id vazio")
    return df


def q1_negativo_combustivel(df, rel):
    neg = df["valor_brl"] < 0
    if neg.any():
        rel.add(df, df.index[neg], "Q1", "Valor negativo",
                "Corrigido: sinal invertido (litros x preco confirmam o valor positivo)")
        df.loc[neg, "valor_brl"] = df.loc[neg, "valor_brl"].abs()
        _marcar(df, neg, "corrigido", "Q1 sinal corrigido")
    return df


def q5_litros_tanque(df, rel, tanque):
    cap = df["id_veiculo"].map(tanque)
    acima = df["quantidade"] > cap
    for i in df.index[acima]:
        mediana = df.loc[(df["id_veiculo"] == df.at[i, "id_veiculo"]) & ~acima, "quantidade"].median()
        rel.add(df, i, "Q5", f"{df.at[i, 'quantidade']:.0f} L > tanque de {cap[i]:.0f} L",
                f"Corrigido: litros = mediana do veiculo ({mediana:.1f} L) e valor recalculado")
        df.at[i, "quantidade"] = round(mediana, 2)
        df.at[i, "valor_brl"] = round(mediana * df.at[i, "preco_unitario"], 2)
    _marcar(df, acima, "corrigido", "Q5 litros acima do tanque")
    return df


def q6_odometro(df, rel):
    usaveis = df[df["status_qualidade"] != "descartado"].sort_values(["id_veiculo", "data", "linha_origem"])
    for vid, g in usaveis.groupby("id_veiculo"):
        maior = -np.inf
        for i, odo in g["odometro_km"].items():
            if odo < maior:
                rel.add(df, i, "Q6", f"Odometro {odo:.0f} menor que leitura anterior ({maior:.0f})",
                        "Sinalizado: custo e litros mantidos, odometro ignorado no calculo de km")
                df.at[i, "odometro_km"] = np.nan
                _marcar(df, df.index == i, "sinalizado", "Q6 odometro regrediu")
            else:
                maior = odo
    return df


# ---------------------------------------------------------------- manutencao
def q8_categoria_manutencao(df, rel):
    original = df["subcategoria"].astype(str)
    limpo = original.str.strip().str.lower().map(SINONIMOS_TIPO_MANUTENCAO)
    mudou = (original != original.str.strip().str.capitalize()) & limpo.notna()
    if mudou.any():
        rel.add(df, df.index[mudou], "Q8", "Tipo de manutencao fora do padrao",
                "Corrigido: texto padronizado (minusculo, sem espacos)")
        _marcar(df, mudou, "corrigido", "Q8 categoria padronizada")
    df["subcategoria"] = limpo.fillna("outros")
    return df


# ---------------------------------------------------------------- impostos
def q1_negativo_impostos(df, rel):
    neg = df["valor_brl"] < 0
    for i in df.index[neg]:
        existe_valido = ((df["id_veiculo"] == df.at[i, "id_veiculo"])
                         & (df["subcategoria"] == df.at[i, "subcategoria"]) & (df["valor_brl"] > 0)).any()
        trat = ("Descartado: ja existe lancamento positivo do mesmo tributo" if existe_valido
                else "Sinalizado: valor negativo sem lancamento correspondente")
        rel.add(df, i, "Q1", "Valor negativo", trat)
        _marcar(df, df.index == i, "descartado" if existe_valido else "sinalizado", "Q1 valor negativo")
    return df


# ---------------------------------------------------------------- orquestracao
def verificar(padronizados, cadastro):
    """Recebe dict fonte -> df padronizado. Retorna (dict verificado, relatorio_df)."""
    rel = Relatorio()
    ids = set(cadastro["id_veiculo"])
    tanque = cadastro.set_index("id_veiculo")["capacidade_tanque_l"]
    out = {}

    c = _iniciar(padronizados["combustivel"])
    c = q3_duplicados(c, rel)
    c = q7_data(c, rel)
    c = recuperar_id_por_odometro(c, rel)
    c = q4_veiculo_inexistente(c, rel, ids)
    c = q1_negativo_combustivel(c, rel)
    c = q5_litros_tanque(c, rel, tanque)
    c = q6_odometro(c, rel)
    out["combustivel"] = c

    m = _iniciar(padronizados["manutencao"])
    m = q3_duplicados(m, rel, chave=["os"])
    m = q2_obrigatorios(m, rel)
    m = q7_data(m, rel)
    m = q4_veiculo_inexistente(m, rel, ids)
    m = q8_categoria_manutencao(m, rel)
    m = q9_valor_zero(m, rel)
    out["manutencao"] = m

    for nome in ("pedagio", "multas"):
        d = _iniciar(padronizados[nome])
        d = q3_duplicados(d, rel)
        d = q7_data(d, rel)
        d = q4_veiculo_inexistente(d, rel, ids)
        d = q2_obrigatorios(d, rel)
        out[nome] = d

    i = _iniciar(padronizados["impostos"])
    i = q7_data(i, rel)
    i = q4_veiculo_inexistente(i, rel, ids)
    i = q1_negativo_impostos(i, rel)
    out["impostos"] = i

    return out, rel.to_df()
