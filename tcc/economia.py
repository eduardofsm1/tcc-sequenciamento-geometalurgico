"""Avaliação econômica padronizada (Equações 7 e 8 da monografia)."""

import numpy as np
import pandas as pd


def fluxo_caixa(anual, prem):
    """FC_j = Q_j (Sp - Sc) - A_j Cp - L_j Cm - R_j Cr, em US$ (Equação 7)."""
    e = prem["economicas"]
    return (anual["cobre_recuperado_t"] * e["preco_liquido"]
            - anual["alimentacao_t"] * e["custo_processamento_efetivo"]
            - anual["lavra_t"] * e["custo_lavra"]
            - anual["retomada_t"] * e["custo_retomada"])


def fluxo_descontado(anual, prem):
    """FC_j / (1 + i)^j, com desconto no fim de cada ano (termos da Equação 8)."""
    i = prem["operacionais"]["taxa_desconto"]
    return fluxo_caixa(anual, prem) / (1 + i) ** anual["ano"]


def vpl(anual, prem):
    """VPL equalizado (Equação 8), em US$."""
    return float(fluxo_descontado(anual, prem).sum())


def serie_economica(anual, prem):
    """Série anual com fluxo de caixa, fluxo descontado e VPL acumulado, em US$ milhões."""
    fc = fluxo_caixa(anual, prem) / 1e6
    fd = fluxo_descontado(anual, prem) / 1e6
    return pd.DataFrame({"ano": anual["ano"], "fluxo_caixa_USmi": fc, "fluxo_descontado_USmi": fd,
                         "vpl_acumulado_USmi": fd.cumsum()})
