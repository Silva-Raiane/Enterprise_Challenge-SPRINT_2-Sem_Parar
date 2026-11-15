"""
Modulo de PROCESSAMENTO - normalizacao.
Converte cada fonte para o PADRAO UNICO definido em docs/padrao_dados.md:
datas ISO, valores em reais com ponto decimal, categorias minusculas,
placa -> id_veiculo e unidades (L / un).
Nada e descartado aqui: valores que nao convertem viram vazio (NaN/NaT)
e sao tratados pelas verificacoes de qualidade.
"""
import re

import numpy as np
import pandas as pd

COLUNAS = ["id_registro", "id_veiculo", "data", "data_original", "periodo", "categoria",
           "subcategoria", "valor_brl", "quantidade", "unidade", "preco_unitario",
           "odometro_km", "fonte_arquivo", "linha_origem"]


def para_numero_br(serie):
    """'R$ 1.234,56' / '195,23' / '260.19' -> float."""
    s = serie.astype(str).str.replace("R$", "", regex=False).str.strip()
    tem_virgula = s.str.contains(",", regex=False)
    s = s.where(~tem_virgula, s.str.replace(".", "", regex=False).str.replace(",", ".", regex=False))
    return pd.to_numeric(s, errors="coerce")


def para_data(serie, formato):
    return pd.to_datetime(serie, format=formato, errors="coerce")


def _finalizar(df, prefixo):
    df["id_registro"] = prefixo + "-" + df["linha_origem"].astype(str)
    df["periodo"] = df["data"].dt.strftime("%Y-%m")
    for c in COLUNAS:
        if c not in df:
            df[c] = np.nan
    return df[COLUNAS].copy()


def padronizar_combustivel(bruto):
    df = pd.DataFrame({
        "id_veiculo": bruto["id_veiculo"].str.strip().replace("", np.nan),
        "data_original": bruto["data"],
        "data": para_data(bruto["data"], "%Y-%m-%d"),
        "categoria": "combustivel",
        "subcategoria": "abastecimento",
        "valor_brl": para_numero_br(bruto["valor_total"]),
        "quantidade": para_numero_br(bruto["litros"]),
        "unidade": "L",
        "preco_unitario": para_numero_br(bruto["preco_litro"]),
        "odometro_km": para_numero_br(bruto["odometro_km"]),
        "fonte_arquivo": bruto["fonte_arquivo"],
        "linha_origem": bruto["linha_origem"],
    })
    return _finalizar(df, "COMB")


def padronizar_manutencao(bruto):
    df = pd.DataFrame({
        "id_veiculo": bruto["veiculo"].str.strip(),
        "data_original": bruto["data"],
        "data": para_data(bruto["data"], "%d/%m/%Y"),
        "categoria": "manutencao",
        "subcategoria": bruto["tipo"],          # padronizado na qualidade (Q8)
        "valor_brl": pd.to_numeric(bruto["valor"], errors="coerce"),
        "quantidade": 1.0,
        "unidade": "un",
        "fonte_arquivo": bruto["fonte_arquivo"],
        "linha_origem": bruto["linha_origem"],
    })
    out = _finalizar(df, "MAN")
    out["os"] = bruto["os"].values
    return out


def padronizar_pedagio(bruto, mapa_placa):
    df = pd.DataFrame({
        "id_veiculo": bruto["placa"].str.strip().str.upper().map(mapa_placa),
        "data_original": bruto["data"],
        "data": para_data(bruto["data"], "%d/%m/%Y"),
        "categoria": "pedagio",
        "subcategoria": bruto["praca"],
        "valor_brl": para_numero_br(bruto["valor"]),
        "quantidade": 1.0,
        "unidade": "un",
        "fonte_arquivo": bruto["fonte_arquivo"],
        "linha_origem": bruto["linha_origem"],
    })
    out = _finalizar(df, "PED")
    out["placa_origem"] = bruto["placa"].values
    return out


def padronizar_multas(bruto, mapa_placa):
    # nomes de coluna com acento/espaco -> snake_case
    b = bruto.rename(columns=lambda c: re.sub(r"[^a-z0-9]+", "_", c.lower()).strip("_"))
    df = pd.DataFrame({
        "id_veiculo": b["placa"].str.strip().str.upper().map(mapa_placa),
        "data_original": b["data_infracao"],
        "data": para_data(b["data_infracao"], "%d/%m/%Y"),
        "categoria": "multas",
        "subcategoria": b["cod_infracao"] + " - " + b["descricao"],
        "valor_brl": para_numero_br(b["valor_r"]),
        "quantidade": 1.0,
        "unidade": "un",
        "fonte_arquivo": b["fonte_arquivo"],
        "linha_origem": b["linha_origem"],
    })
    out = _finalizar(df, "MUL")
    out["placa_origem"] = b["placa"].values
    return out


def padronizar_impostos(bruto):
    """Mantem o valor ANUAL; o rateio mensal e feito depois da verificacao (ratear_impostos)."""
    df = pd.DataFrame({
        "id_veiculo": bruto["id_veiculo"],
        "data_original": bruto["ano_exercicio"].astype(str),
        "data": pd.to_datetime(bruto["ano_exercicio"].astype(str) + "-01-01"),
        "categoria": "impostos",
        "subcategoria": bruto["tributo"],
        "valor_brl": pd.to_numeric(bruto["valor_anual"], errors="coerce"),
        "quantidade": 1.0,
        "unidade": "un",
        "fonte_arquivo": bruto["fonte_arquivo"],
        "linha_origem": bruto["linha_origem"],
    })
    return _finalizar(df, "IMP")


def ratear_impostos(imp, meses):
    """Valor anual / 12 lancado em cada mes do periodo analisado."""
    linhas = []
    for _, r in imp.iterrows():
        for m in meses:
            novo = r.copy()
            novo["data"] = pd.Timestamp(m + "-01")
            novo["periodo"] = m
            novo["valor_brl"] = round(r["valor_brl"] / 12, 2)
            novo["id_registro"] = f"{r['id_registro']}-{m}"
            linhas.append(novo)
    return pd.DataFrame(linhas)
