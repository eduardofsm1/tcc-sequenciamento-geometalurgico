"""Leitura dos dados do repositório: premissas, modelo de blocos, furos e sequenciamentos padronizados."""

from pathlib import Path

import numpy as np
import pandas as pd
import yaml

RAIZ = Path(__file__).resolve().parents[1]
DADOS = RAIZ / "dados"
RESULTADOS = RAIZ / "resultados"
FIGURAS = RESULTADOS / "figuras"
TABELAS = RESULTADOS / "tabelas"
SOFTWARES = ["A", "B", "C"]


def premissas():
    """Premissas do estudo e grandezas derivadas (custo efetivo e ponto de equilíbrio)."""
    p = yaml.safe_load((DADOS / "premissas.yaml").read_text(encoding="utf-8"))
    e = p["economicas"]
    e["preco_liquido"] = e["preco_cobre"] - e["custo_venda"]                       # US$/t de Cu
    e["custo_processamento_efetivo"] = e["custo_processamento"] * e["recuperacao_lavra"] * e["diluicao"]
    e["ponto_equilibrio_curec"] = e["custo_processamento_efetivo"] / e["preco_liquido"] * 100   # % de Cu recuperável
    return p


def modelo():
    """Modelo de blocos expandido (um bloco por linha, só blocos abaixo da topografia)."""
    return pd.read_csv(DADOS / "modelo_blocos.csv.gz")


def furos():
    """Amostras dos furos de sondagem do banco público de Garrido et al. (2020), formato GSLIB."""
    with open(DADOS / "furos_sondagem.out", encoding="utf-8") as f:
        f.readline()
        n = int(f.readline().split()[0])
        cols = [f.readline().strip() for _ in range(n)]
    return pd.read_csv(DADOS / "furos_sondagem.out", skiprows=n + 2, sep=r"\s+", names=cols)


def sequenciamento(letra):
    """Sequenciamento padronizado de um software: blocos, bancadas lavradas e série anual."""
    pasta = DADOS / "sequenciamentos"
    return {
        "blocos": pd.read_csv(pasta / f"software_{letra}_blocos.csv", dtype={"ano_lavra": "Int64"}),
        "bancadas": pd.read_csv(pasta / f"software_{letra}_bancadas.csv"),
        "anual": pd.read_csv(pasta / f"software_{letra}_anual.csv"),
    }


def salvar_tabela(df, nome):
    TABELAS.mkdir(parents=True, exist_ok=True)
    df.to_csv(TABELAS / f"{nome}.csv", index=False, encoding="utf-8")
    return TABELAS / f"{nome}.csv"


def br(v, casas=2):
    """Número no formato brasileiro (1.234,56)."""
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return "-"
    s = f"{v:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")
