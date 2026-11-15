"""
Modulo de DADOS - ingestao.
Le cada arquivo bruto (CSV, TXT, JSON) SEM alterar o original, marca a origem de
cada linha (fonte_arquivo + linha_origem) e registra quais arquivos foram processados.
"""
import csv
import hashlib
import json
from datetime import datetime

import pandas as pd

from config import RAW, PROCESSED


def _md5(caminho):
    return hashlib.md5(caminho.read_bytes()).hexdigest()


def ler_cadastro():
    df = pd.read_csv(RAW / "cadastro_frota.csv", dtype=str)
    df["capacidade_tanque_l"] = df["capacidade_tanque_l"].astype(float)
    df["km_inicial"] = df["km_inicial"].astype(float)
    return df


def ler_combustivel():
    df = pd.read_csv(RAW / "combustivel.csv", dtype=str, keep_default_na=False)
    df["fonte_arquivo"] = "combustivel.csv"
    df["linha_origem"] = df.index + 2  # +1 cabecalho, +1 base 1
    return df


def ler_manutencao():
    dados = json.loads((RAW / "manutencao.json").read_text(encoding="utf-8"))
    df = pd.DataFrame(dados["ordens_servico"])
    df["fonte_arquivo"] = "manutencao.json"
    df["linha_origem"] = df.index + 1  # posicao na lista ordens_servico
    return df


def ler_pedagio():
    linhas = (RAW / "pedagio.txt").read_text(encoding="utf-8").splitlines()
    registros = []
    for n, linha in enumerate(linhas, start=1):
        partes = linha.split(";")
        if len(partes) != 4 or partes[0] == "DATA":  # ignora cabecalho, periodo e rodape
            continue
        data, placa, praca, valor = partes
        registros.append({"data": data, "placa": placa, "praca": praca, "valor": valor,
                          "fonte_arquivo": "pedagio.txt", "linha_origem": n})
    return pd.DataFrame(registros)


def ler_multas():
    df = pd.read_csv(RAW / "multas.csv", sep=";", dtype=str)
    df["fonte_arquivo"] = "multas.csv"
    df["linha_origem"] = df.index + 2
    return df


def ler_impostos():
    df = pd.DataFrame(json.loads((RAW / "impostos.json").read_text(encoding="utf-8")))
    df["fonte_arquivo"] = "impostos.json"
    df["linha_origem"] = df.index + 1
    return df


LEITORES = {
    "cadastro_frota.csv": ler_cadastro,
    "combustivel.csv": ler_combustivel,
    "manutencao.json": ler_manutencao,
    "pedagio.txt": ler_pedagio,
    "multas.csv": ler_multas,
    "impostos.json": ler_impostos,
}


def ingerir_tudo():
    """Retorna dict nome_arquivo -> DataFrame bruto e grava o log de processamento."""
    brutos, log = {}, []
    for nome, leitor in LEITORES.items():
        df = leitor()
        brutos[nome] = df
        log.append({"arquivo": nome, "formato": nome.rsplit(".", 1)[1].upper(),
                    "linhas_lidas": len(df), "md5": _md5(RAW / nome),
                    "processado_em": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
    pd.DataFrame(log).to_csv(PROCESSED / "log_processamento.csv", index=False)
    return brutos


if __name__ == "__main__":
    for nome, df in ingerir_tudo().items():
        print(f"{nome:22s} {len(df):5d} linhas")
