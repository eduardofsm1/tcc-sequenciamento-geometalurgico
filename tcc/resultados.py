"""Tabelas e indicadores dos resultados (Seção 5 da monografia)."""

import numpy as np
import pandas as pd

from . import economia

L = ["A", "B", "C"]
NOME = {l: f"Software {l}" for l in L}


def media(peso, valor):
    peso, valor = np.asarray(peso, float), np.asarray(valor, float)
    return float((peso * valor).sum() / peso.sum()) if peso.sum() > 0 else np.nan


# ---------------------------------------------------------------- modelo
def teor_por_banco(mod, be):
    """Massa e teor médio do material acima do ponto de equilíbrio por banco do modelo (Figura 13)."""
    acima = mod["curec"] > be
    d = mod[acima]
    g = d.groupby("z")
    out = pd.DataFrame({"massa_acima_equilibrio_Mt": g["ton"].sum() / 1e6,
                        "teor_medio_Cu_pct": (d["ton"] * d["cu"]).groupby(d["z"]).sum() / g["ton"].sum()})
    return out.reindex(np.sort(mod["z"].unique())).fillna({"massa_acima_equilibrio_Mt": 0}).rename_axis("z_m").reset_index()


def bordas(mod, G):
    """Bordas (faces externas) do modelo original e do modelo expandido."""
    o = mod[mod["orig"] == 1]
    original = (o["x"].min() - 10, o["x"].max() + 10, o["y"].min() - 10, o["y"].max() + 10)
    expandido = (G.x0 - 10, G.x0 + (G.nx - 1) * G.d + 10, G.y0 - 10, G.y0 + (G.ny - 1) * G.d + 10)
    return {"original": original, "expandido": expandido}


# ---------------------------------------------------------------- cavas
def cava_final(ctx, mod, be):
    """Tabela 7 (comparação das cavas finais) e indicadores de extensão e borda."""
    M, G = ctx["M"], ctx["G"]
    ton, cu, curec = mod["ton"].to_numpy(float), mod["cu"].to_numpy(float), mod["curec"].to_numpy(float)
    acima = curec > be
    bd = bordas(mod, G)
    xo0, xo1, yo0, yo1 = bd["original"]
    xe0, xe1, ye0, ye1 = bd["expandido"]
    linhas = []
    for l in L:
        sel = ctx["LAV"][l]
        x, y = mod["x"].to_numpy()[sel], mod["y"].to_numpy()[sel]
        S = ctx["SUP"][l][ctx["N"][l]]
        cav = S < M["topo"] - 0.5
        mi = sel & acima
        linhas.append({
            "software": NOME[l], "massa_total_Mt": ton[sel].sum() / 1e6,
            "acima_equilibrio_Mt": ton[mi].sum() / 1e6, "restante_Mt": ton[sel & ~acima].sum() / 1e6,
            "teor_medio_Cu_acima_equilibrio_pct": media(ton[mi], cu[mi]),
            "cota_fundo_m": float(np.nanmin(np.where(cav, S, np.nan))),
            "profundidade_max_m": float(np.nanmax(np.where(cav, M["topo"] - S, np.nan))),
            "extensao_X_m": float(x.max() - x.min() + G.d), "extensao_Y_m": float(y.max() - y.min() + G.d),
            "folga_min_borda_modelo_expandido_m": float(min(x.min() - 10 - xe0, xe1 - x.max() - 10,
                                                            y.min() - 10 - ye0, ye1 - y.max() - 10)),
            "avanco_max_alem_borda_original_m": float(max(0, xo0 - (x.min() - 10), (x.max() + 10) - xo1,
                                                          yo0 - (y.min() - 10), (y.max() + 10) - yo1))})
    return pd.DataFrame(linhas)


def sobreposicao(ctx, mod):
    ton = mod["ton"].to_numpy(float)
    LAV = ctx["LAV"]
    out = []
    for i, a in enumerate(L):
        for b in L[i + 1:]:
            out.append({"par": f"{NOME[a]} x {NOME[b]}", "massa_em_comum_Mt": ton[LAV[a] & LAV[b]].sum() / 1e6,
                        "so_no_primeiro_Mt": ton[LAV[a] & ~LAV[b]].sum() / 1e6,
                        "so_no_segundo_Mt": ton[~LAV[a] & LAV[b]].sum() / 1e6})
    comum = ton[np.logical_and.reduce([LAV[l] for l in L])].sum() / 1e6
    out.append({"par": "Comum aos três", "massa_em_comum_Mt": comum})
    t = pd.DataFrame(out)
    for l in L:
        t.loc[t.index[-1], f"comum_sobre_{l}_pct"] = comum / (ton[LAV[l]].sum() / 1e6) * 100
    return t


def pushbacks(ctx, mod, be):
    """Tabela 8: massa, minério (acima do equilíbrio), estéril e teor por pushback projetado."""
    ton, cu, curec = mod["ton"].to_numpy(float), mod["cu"].to_numpy(float), mod["curec"].to_numpy(float)
    linhas = []
    for l in L:
        F = ctx["FASE"][l]
        for p in range(1, int(F.max()) + 1):
            s = F == p
            mi = s & (curec > be)
            linhas.append({"software": l, "pushback": p, "massa_total_Mt": ton[s].sum() / 1e6,
                           "minerio_Mt": ton[mi].sum() / 1e6, "esteril_Mt": ton[s & ~mi].sum() / 1e6,
                           "teor_Cu_minerio_pct": media(ton[mi], cu[mi])})
    return pd.DataFrame(linhas)


def avanco_vertical(ctx, bancadas, limite):
    """Bancadas novas por pushback e ano (primeiro ano em que cada bancada de cada pushback é lavrada) e maior
    aprofundamento de uma coluna de blocos no ano."""
    M = ctx["M"]
    tabs = []
    for l in L:
        b = bancadas[l]
        b = b[(b["massa_t"] > 0) & (b["ano"] <= ctx["N"][l])]
        prim = b.groupby(["pushback", "cota_m"])["ano"].min().reset_index()
        nb = prim.groupby(["ano", "pushback"]).size().rename("bancadas_novas").reset_index()
        lav = ctx["LAV"][l]
        p = np.clip(ctx["PER"][l][lav].astype(int), 1, ctx["N"][l])
        d = pd.DataFrame({"ix": M["ix"][lav], "iy": M["iy"][lav], "ano": p, "z": M["df"]["z"].to_numpy()[lav],
                          "pushback": ctx["FASE"][l][lav]})
        fundo = d.sort_values("z").groupby(["ix", "iy", "ano"], as_index=False).first()
        S = ctx["SUP"][l]
        fundo["desce_m"] = S[fundo["ano"] - 1, fundo["ix"], fundo["iy"]] - S[fundo["ano"], fundo["ix"], fundo["iy"]]
        g = fundo.groupby(["ano", "pushback"]).agg(avanco_max_coluna_m=("desce_m", "max"),
                                                    n_colunas_acima_limite=("desce_m", lambda s: int((s > limite + 1e-6).sum())))
        t = nb.merge(g.reset_index(), on=["ano", "pushback"], how="outer").fillna(0)
        t.insert(0, "software", NOME[l])
        tabs.append(t.astype({"ano": int, "pushback": int, "bancadas_novas": int, "n_colunas_acima_limite": int})
                     .sort_values(["ano", "pushback"]))
    return pd.concat(tabs, ignore_index=True)


# ---------------------------------------------------------------- séries anuais
def serie_mt(anual):
    """Série anual em Mt, com os nomes usados nos gráficos."""
    return pd.DataFrame({"ano": anual["ano"], "direto_usina_Mt": anual["direto_usina_t"] / 1e6,
                         "entrada_pilha_Mt": anual["entrada_pilha_retomada_t"] / 1e6, "esteril_Mt": anual["esteril_t"] / 1e6,
                         "retomada_Mt": anual["retomada_t"] / 1e6, "alimentacao_Mt": anual["alimentacao_t"] / 1e6,
                         "estoque_fim_ano_Mt": anual["estoque_fim_ano_t"] / 1e6, "teor_alim_Cu_pct": anual["teor_alim_cu_pct"]})


def anos_fora_da_faixa(anual, lo, hi):
    a = anual[anual["alimentacao_t"] > 0]
    t = a["teor_alim_cu_pct"].round(3)
    f = a[(t < lo) | (t > hi)]
    return list(zip(f["ano"].astype(int), f["teor_alim_cu_pct"].round(4)))


def resumo(anuais, prem, av, limite):
    """Tabela 6 (resumo), Tabela 9 (usina) e Tabela 10 (indicadores econômicos)."""
    op = prem["operacionais"]
    t6, t9, t10 = {}, {}, {}
    for l in L:
        a = anuais[l]
        n = int(a["ano"].max())
        usina = a["alimentacao_t"].sum()
        minerio = a["direto_usina_t"].sum() + a["retomada_t"].sum()
        cu_alim = (a["teor_alim_cu_pct"] * a["alimentacao_t"]).sum() / usina
        fd = economia.fluxo_descontado(a, prem)
        v = fd.sum()
        cu_rec = a["cobre_recuperado_t"].sum()
        receita = cu_rec * prem["economicas"]["preco_liquido"]
        fora = anos_fora_da_faixa(a, op["teor_min"], op["teor_max"])
        avl = av[(av["software"] == NOME[l])]
        av_anos = sorted(avl.loc[avl["bancadas_novas"] * 20 > limite, "ano"].unique().tolist())
        t6[NOME[l]] = {
            "Vida útil (anos)": n, "Massa lavrada (Mt)": a["lavra_t"].sum() / 1e6,
            "Minério alimentado na usina (Mt)": minerio / 1e6, "Estéril (Mt)": a["esteril_t"].sum() / 1e6,
            "REM": a["esteril_t"].sum() / minerio, "Retomada da pilha (Mt)": a["retomada_t"].sum() / 1e6,
            "Retomada na alimentação (%)": a["retomada_t"].sum() / usina * 100,
            "Teor médio de alimentação (% Cu)": cu_alim, "Cobre recuperado (kt)": cu_rec / 1e3,
            "VPL equalizado (US$ milhões)": v / 1e6, "Anos fora da faixa de teor": len(fora),
            "Anos com avanço vertical acima de 80 m por pushback": len(av_anos)}
        ta = a.loc[a["alimentacao_t"] > 0, "teor_alim_cu_pct"]
        t9[NOME[l]] = {
            "Alimentação total (Mt)": usina / 1e6, "Retomada da pilha na alimentação (%)": a["retomada_t"].sum() / usina * 100,
            "Teor médio de alimentação (% Cu)": cu_alim,
            "Coeficiente de variação do teor anual (%)": ta.std(ddof=1) / ta.mean() * 100,
            "Variação média do teor entre anos consecutivos (p.p.)": ta.diff().abs().mean(),
            "Recuperação metalúrgica média do cobre alimentado (%)":
                cu_rec / (usina * cu_alim / 100 * prem["economicas"]["recuperacao_lavra"]) * 100,
            "Anos fora da faixa de teor": len(fora)}
        imax = int(fd.values.argmax())
        t10[NOME[l]] = {
            "Vida útil (anos)": n, "VPL equalizado (US$ milhões)": v / 1e6,
            "VPL gerado nos 10 primeiros anos (%)": fd[a["ano"] <= 10].sum() / v * 100,
            "Maior fluxo de caixa descontado anual (US$ milhões)": fd.max() / 1e6,
            "Ano do maior fluxo de caixa descontado": int(a["ano"].iloc[imax]),
            "Cobre recuperado (kt)": cu_rec / 1e3, "Receita líquida não descontada (US$ milhões)": receita / 1e6,
            "VPL por tonelada de cobre recuperado (US$/t)": v / cu_rec,
            "VPL em relação à receita líquida (%)": v / receita * 100}
    return pd.DataFrame(t6), pd.DataFrame(t9), pd.DataFrame(t10)
