"""Figuras 5 a 8 (plotly): seções leste-oeste, vista 3D e planta das cavas finais dos três softwares.

Exportação das imagens pelo kaleido (ver requirements.txt).
"""

import struct
import zlib
from pathlib import Path

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .cava import degraus

DPI = 300
LARG_PX = 454                      # 16 cm a 72 px/pol: 1 px lógico = 1 pt
ESCALA = DPI / 72
N_PB = 5
OKABE = ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2"]
COR_ENV = "#CC79A7"
FONTE = "Arial, Liberation Sans, sans-serif"
SPECS_2_1 = [[{"colspan": 2}, None, {"colspan": 2}, None], [None, {"colspan": 2}, None, None]]
POS_2_1 = [(1, 1), (1, 3), (2, 2)]
L = ["A", "B", "C"]
NOME = {l: f"Software {l}" for l in L}
N_ANOS = 24
# escala categórica: uma cor para cada ano de lavra (tab20 + 4 cores escuras da tab20b, do matplotlib)
CORES_ANO = ["#1f77b4", "#aec7e8", "#ff7f0e", "#ffbb78", "#2ca02c", "#98df8a", "#d62728", "#ff9896",
             "#9467bd", "#c5b0d5", "#8c564b", "#c49c94", "#e377c2", "#f7b6d2", "#7f7f7f", "#c7c7c7",
             "#bcbd22", "#dbdb8d", "#17becf", "#9edae5", "#393b79", "#637939", "#8c6d31", "#843c39"]
ESC_ANOS = [p for k in range(N_ANOS) for p in ([k / N_ANOS, CORES_ANO[k]], [(k + 1) / N_ANOS, CORES_ANO[k]])]


def _eixo_anos(F=1):
    """Barra de cores categórica: um bloco de cor por ano, com todos os anos indicados."""
    return dict(colorscale=ESC_ANOS, cmin=0.5, cmax=N_ANOS + 0.5,
                colorbar=dict(tickvals=list(range(1, N_ANOS + 1)), tickfont=dict(size=6.5 * F), ticks="",
                              outlinewidth=0.5 * F))


def _dpi_png(arq, dpi=DPI):
    dados = arq.read_bytes()
    ppm = int(round(dpi / 0.0254))
    corpo = b"pHYs" + struct.pack(">IIB", ppm, ppm, 1)
    pedaco = struct.pack(">I", 9) + corpo + struct.pack(">I", zlib.crc32(corpo) & 0xFFFFFFFF)
    arq.write_bytes(dados[:33] + pedaco + dados[33:])


def _salvar(fig, pasta, nome, altura, largura=LARG_PX, escala=ESCALA):
    Path(pasta).mkdir(parents=True, exist_ok=True)
    arq = Path(pasta) / f"{nome}.png"
    fig.write_image(arq, width=largura, height=altura, scale=escala)
    _dpi_png(arq)
    return arq


def _layout_base(fig, altura, l, r):
    fig.update_layout(template="simple_white", width=LARG_PX, height=altura, separators=",.",
                      font=dict(family=FONTE, size=8, color="#000000"), margin=dict(l=l, r=r, t=16, b=8),
                      legend=dict(orientation="h", x=0.5, xanchor="center", font=dict(size=8),
                                  bgcolor="rgba(0,0,0,0)", itemwidth=30, tracegroupgap=0))


def _rodape_legenda(fig, altura, t, b, cb_titulo=None, legenda_px=30, cb_px=52, cb_len=0.5, x_tit=0.24):
    area = altura - t - b
    fig.update_layout(margin=dict(t=t, b=b), legend=dict(y=-legenda_px / area, yanchor="top"))
    if cb_titulo:
        fig.update_layout(coloraxis_colorbar=dict(orientation="h", x=0.5, xanchor="center", y=-cb_px / area,
                                                  yanchor="top", ypad=0, len=cb_len, thickness=7, title=dict(text="")))
        fig.add_annotation(text=cb_titulo, xref="paper", yref="paper", x=x_tit, y=-(cb_px + 3.5) / area,
                           xanchor="right", yanchor="middle", showarrow=False, font=dict(size=8))


def _titulos(fig):
    for k in range(len(L)):
        sx = "" if k == 0 else str(k + 1)
        fig.add_annotation(text=f"({'abc'[k]}) {NOME[L[k]]}", xref="paper", yref="paper",
                           x=fig.layout[f"xaxis{sx}"].domain[0], y=fig.layout[f"yaxis{sx}"].domain[1],
                           xanchor="left", yanchor="bottom", showarrow=False, font=dict(size=9))


def _segmentos(a, valido, xb, zb):
    """Bordas entre células vizinhas com valores diferentes: linha em degraus."""
    xs, ys = [], []
    dif = (a[:, :-1] != a[:, 1:]) & valido[:, :-1] & valido[:, 1:]
    for k, i in zip(*np.nonzero(dif)):
        xs += [xb[i + 1], xb[i + 1], None]
        ys += [zb[k], zb[k + 1], None]
    dif = (a[:-1, :] != a[1:, :]) & valido[:-1, :] & valido[1:, :]
    for k, i in zip(*np.nonzero(dif)):
        xs += [xb[i], xb[i + 1], None]
        ys += [zb[k + 1], zb[k + 1], None]
    return xs, ys


def secoes(ctx, secao_y, pasta):
    """Figuras 5 (ano de lavra) e 6 (pushback) na seção leste-oeste Y = secao_y."""
    M, G, PER, FASE, LAV = ctx["M"], ctx["G"], ctx["PER"], ctx["FASE"], ctx["LAV"]
    DFM = M["df"]
    IY = int(G.iy([secao_y])[0])
    XB = G.borda_x(np.arange(G.nx + 1))
    ZB = G.z0 - G.d / 2 + G.d * np.arange(G.nz + 1)
    XC = G.x0 + G.d * np.arange(G.nx)
    ZC = G.z0 + G.d * np.arange(G.nz)
    na_sec = M["iy"] == IY
    sx_, sz_ = M["ix"][na_sec], M["iz"][na_sec]
    SOLIDO = np.zeros((G.nz, G.nx), bool); SOLIDO[sz_, sx_] = True
    ENV = np.zeros((G.nz, G.nx), bool); ENV[sz_, sx_] = DFM["min"].to_numpy()[na_sec] > 0
    TOPO = M["topo"][:, IY]

    def val(arr):
        out = np.full((G.nz, G.nx), np.nan); out[sz_, sx_] = arr[na_sec]; return out

    lav_x = [DFM["x"].to_numpy()[LAV[l] & na_sec] for l in L]
    XR = [min(v.min() for v in lav_x) - 70, max(v.max() for v in lav_x) + 70]
    ZR = [2100, 2620]
    ML, MR, GH, GV = 40, 8, 12, 46
    WS = (LARG_PX - ML - MR - GH) / 2
    HS = WS * (ZR[1] - ZR[0]) / (XR[1] - XR[0])
    AREA = 2 * HS + GV
    ESC = [p for f in range(N_PB) for p in ([f / N_PB, OKABE[f]], [(f + 1) / N_PB, OKABE[f]])]
    saidas = []
    for tipo, nome in (("ano", "Figura_05_secao_ano_de_lavra"), ("pushback", "Figura_06_secao_pushbacks")):
        fig = make_subplots(rows=2, cols=4, specs=SPECS_2_1, horizontal_spacing=GH / (LARG_PX - ML - MR),
                            vertical_spacing=GV / AREA)
        xt, zt = degraus(XB, TOPO, np.isfinite(TOPO))
        xe, ze = _segmentos(ENV.astype(int), np.ones_like(ENV), XB, ZB)
        for k, l in enumerate(L):
            r, c = POS_2_1[k]
            mined = val(LAV[l].astype(float)) == 1
            fig.add_trace(go.Heatmap(x=XC, y=ZC, z=np.where(SOLIDO & ~mined, 1.0, np.nan),
                                     colorscale=[[0, "#E3E3E3"], [1, "#E3E3E3"]], showscale=False, hoverinfo="skip"), r, c)
            if tipo == "ano":
                fig.add_trace(go.Heatmap(x=XC, y=ZC, z=np.where(mined, val(PER[l]), np.nan), coloraxis="coloraxis",
                                         hoverinfo="skip"), r, c)
            else:
                fig.add_trace(go.Heatmap(x=XC, y=ZC, z=np.where(mined, val(FASE[l].astype(float)), np.nan),
                                         colorscale=ESC, zmin=0.5, zmax=N_PB + 0.5, showscale=False, hoverinfo="skip"), r, c)
            fig.add_trace(go.Scatter(x=xe, y=ze, mode="lines", line=dict(color=COR_ENV, width=0.9),
                                     name="Envelope mineralizado", legendgroup="env", showlegend=k == 0, hoverinfo="skip"), r, c)
            fig.add_trace(go.Scatter(x=xt, y=zt, mode="lines", line=dict(color="#000000", width=0.5), name="Topografia",
                                     legendgroup="topo", showlegend=k == 0, hoverinfo="skip"), r, c)
            xs, ys = _segmentos(mined.astype(int), SOLIDO, XB, ZB)
            fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color="#000000", width=1.3), name="Cava final",
                                     legendgroup="cava", showlegend=k == 0, hoverinfo="skip"), r, c)
        if tipo == "pushback":
            for f in range(N_PB):
                fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", name=f"Pushback {f + 1}", legend="legend2",
                                         marker=dict(symbol="square", size=7, color=OKABE[f])), 1, 1)
        b = 74 if tipo == "ano" else 62
        altura = int(round(16 + AREA + b))
        _layout_base(fig, altura, ML, MR)
        for k in range(len(L)):
            sx = "" if k == 0 else str(k + 1)
            fig.layout[f"xaxis{sx}"].update(range=XR, constrain="domain", constraintoward="left", dtick=200,
                                            ticks="outside", ticklen=2, mirror=True,
                                            title=dict(text="X (m)", font=dict(size=8), standoff=2))
            fig.layout[f"yaxis{sx}"].update(range=ZR, scaleanchor=f"x{sx}", scaleratio=1, constrain="domain",
                                            constraintoward="top", dtick=100, ticks="outside", ticklen=2, mirror=True,
                                            showticklabels=k != 1,
                                            title=dict(text="" if k == 1 else "Cota (m)", font=dict(size=8), standoff=3))
        if tipo == "ano":
            fig.update_layout(coloraxis=_eixo_anos())
            _rodape_legenda(fig, altura, 16, b, "Ano de lavra", cb_len=0.8, x_tit=0.095)
        else:
            _rodape_legenda(fig, altura, 16, b)
            fig.update_layout(legend2=dict(orientation="h", x=0.5, xanchor="center", y=-46 / (altura - 16 - b),
                                           yanchor="top", font=dict(size=8), bgcolor="rgba(0,0,0,0)", itemwidth=30))
        _titulos(fig)
        saidas.append(_salvar(fig, pasta, nome, altura))
    return saidas


def _malha_anos(ctx, l):
    """Superfície final da cava como malha de triângulos, colorida pelo ano de lavra."""
    M, G = ctx["M"], ctx["G"]
    n = ctx["N"][l]
    S = ctx["SUP"][l][n]
    topo = M["topo"]
    cav = np.nan_to_num(S, nan=np.inf) < topo - 0.5
    H = np.where(cav, S, topo)
    ano3 = np.full((G.nx, G.ny, G.nz), np.nan)
    lav = ctx["LAV"][l]
    ano3[M["ix"][lav], M["iy"][lav], M["iz"][lav]] = np.clip(ctx["PER"][l][lav], 1, n)
    vert, xs, ys, zs = {}, [], [], []
    tri = {"cor": ([], [], [], []), "cinza": ([], [], [], [])}

    def v(ex, ey, z):
        ch = (ex, ey, round(float(z), 2))
        if ch not in vert:
            vert[ch] = len(xs); xs.append(G.borda_x(ex)); ys.append(G.borda_y(ey)); zs.append(float(z))
        return vert[ch]

    def quad(a, b, c, d, valor):
        alvo = tri["cinza"] if np.isnan(valor) else tri["cor"]
        alvo[0].extend((a, a)); alvo[1].extend((b, c)); alvo[2].extend((c, d)); alvo[3].extend((valor, valor))

    def nivel(z_base):
        return int(round((z_base + G.d / 2 - G.z0) / G.d))

    for i, j in zip(*np.nonzero(cav)):
        h = H[i, j]; k = nivel(h)
        quad(v(i, j, h), v(i + 1, j, h), v(i + 1, j + 1, h), v(i, j + 1, h), ano3[i, j, k] if 0 <= k < G.nz else np.nan)

    def col(i, j):
        if 0 <= i < G.nx and 0 <= j < G.ny:
            return bool(cav[i, j]), H[i, j]
        return False, np.nan

    for i in range(-1, G.nx):
        for j in range(-1, G.ny):
            for di, dj in ((1, 0), (0, 1)):
                a_c, ha = col(i, j)
                b_c, hb = col(i + di, j + dj)
                if not (a_c or b_c) or np.isnan(ha) or np.isnan(hb) or abs(ha - hb) < 0.01:
                    continue
                bi, bj = (i, j) if ha < hb else (i + di, j + dj)
                lo, hi = min(ha, hb), max(ha, hb)
                e1 = (i + 1, j) if di else (i, j + 1)
                e2 = (i + 1, j + 1)
                z0, atual = lo, None
                for zb in np.arange(lo, hi - 0.01, G.d):
                    k = nivel(zb)
                    val = ano3[bi, bj, k] if 0 <= bi < G.nx and 0 <= bj < G.ny and 0 <= k < G.nz else np.nan
                    if atual is not None and not (val == atual or (np.isnan(val) and np.isnan(atual))):
                        quad(v(*e1, z0), v(*e2, z0), v(*e2, zb), v(*e1, zb), atual)
                        z0 = zb
                    atual = val
                quad(v(*e1, z0), v(*e2, z0), v(*e2, hi), v(*e1, hi), atual)
    return np.array(xs), np.array(ys), np.array(zs), tri, cav


def vista_3d(ctx, pasta):
    """Figura 7: cavas finais em 3D coloridas pelo ano de lavra."""
    G = ctx["G"]
    fig = make_subplots(rows=2, cols=4, specs=[[dict(s, type="scene") if s else None for s in lin] for lin in SPECS_2_1],
                        horizontal_spacing=0.0, vertical_spacing=0.02)
    xs_all, ys_all = [], []
    for k, l in enumerate(L):
        r, c = POS_2_1[k]
        xs, ys, zs, tri, cav = _malha_anos(ctx, l)
        i, j, kk, val = tri["cor"]
        fig.add_trace(go.Mesh3d(x=xs, y=ys, z=zs, i=i, j=j, k=kk, intensity=val, intensitymode="cell",
                                coloraxis="coloraxis", flatshading=True, hoverinfo="skip",
                                lighting=dict(ambient=0.6, diffuse=0.7, specular=0.05, roughness=0.9, facenormalsepsilon=0),
                                lightposition=dict(x=-100000, y=100000, z=100000)), r, c)
        i, j, kk, _ = tri["cinza"]
        if i:
            fig.add_trace(go.Mesh3d(x=xs, y=ys, z=zs, i=i, j=j, k=kk, color="#BDBDBD", flatshading=True, hoverinfo="skip",
                                    lighting=dict(ambient=0.6, diffuse=0.7, facenormalsepsilon=0)), r, c)
        ci, cj = np.nonzero(cav)
        xs_all += [G.borda_x(ci.min()), G.borda_x(ci.max() + 1)]
        ys_all += [G.borda_y(cj.min()), G.borda_y(cj.max() + 1)]
    X3 = [min(xs_all) - 40, max(xs_all) + 40]; Y3 = [min(ys_all) - 40, max(ys_all) + 40]; Z3 = [2100, 2620]
    mx = max(X3[1] - X3[0], Y3[1] - Y3[0], Z3[1] - Z3[0])
    F = ESCALA
    W3, H3 = int(round(LARG_PX * F)), int(round(318 * F))
    fig.update_layout(template="simple_white", width=W3, height=H3, separators=",.",
                      font=dict(family=FONTE, size=8 * F, color="#000000"), showlegend=False,
                      margin=dict(l=int(2 * F), r=int(2 * F), t=int(14 * F), b=int(34 * F)),
                      coloraxis=_eixo_anos(F))
    fig.update_layout(coloraxis_colorbar=dict(orientation="h", x=0.5, xanchor="center", y=-0.02, yanchor="top",
                                              len=0.72, thickness=7 * F, title=dict(text="")))
    fig.add_annotation(text="Ano de lavra", xref="paper", yref="paper", x=0.13, y=-0.02, xanchor="right", yanchor="top",
                       showarrow=False, font=dict(size=8 * F))
    for k in range(len(L)):
        nome = "scene" if k == 0 else f"scene{k + 1}"
        eixo = dict(visible=False)
        fig.layout[nome].update(xaxis=dict(eixo, range=X3), yaxis=dict(eixo, range=Y3), zaxis=dict(eixo, range=Z3),
                                aspectmode="manual",
                                aspectratio=dict(x=(X3[1] - X3[0]) / mx, y=(Y3[1] - Y3[0]) / mx, z=(Z3[1] - Z3[0]) / mx),
                                camera=dict(eye=dict(x=0.66, y=-0.66, z=0.66), center=dict(x=0, y=0, z=0.04)))
        dom = fig.layout[nome].domain
        fig.add_annotation(text=f"({'abc'[k]}) {NOME[L[k]]}", xref="paper", yref="paper",
                           x=dom.x[0] + 0.01, y=dom.y[1], xanchor="left", yanchor="top", showarrow=False,
                           font=dict(size=9 * F))
    return _salvar(fig, pasta, "Figura_07_cava_3d_ano_de_lavra", H3, largura=W3, escala=1)


def planta(ctx, bordas, pasta):
    """Figura 8: planta das cavas finais pela cota do fundo, com as bordas do modelo original e do expandido."""
    M, G = ctx["M"], ctx["G"]
    (xo0, xo1, yo0, yo1), (xe0, xe1, ye0, ye1) = bordas["original"], bordas["expandido"]
    XP, YP = [xe0 - 30, xe1 + 30], [ye0 - 30, ye1 + 30]
    ML, MR, GP = 40, 8, 10
    WP = (LARG_PX - ML - MR - 2 * GP) / 3
    HP = WP * (YP[1] - YP[0]) / (XP[1] - XP[0])
    fig = make_subplots(rows=1, cols=3, horizontal_spacing=GP / (LARG_PX - ML - MR))
    XC = G.x0 + G.d * np.arange(G.nx); YC = G.y0 + G.d * np.arange(G.ny)
    fundos = []
    for l in L:
        S = ctx["SUP"][l][ctx["N"][l]]
        fundos.append(np.where(S < M["topo"] - 0.5, S, np.nan))
    cmin = np.floor(np.nanmin([np.nanmin(f) for f in fundos]) / 50) * 50
    cmax = np.ceil(np.nanmax([np.nanmax(f) for f in fundos]) / 50) * 50
    for k, l in enumerate(L):
        fig.add_trace(go.Heatmap(x=XC, y=YC, z=fundos[k].T, coloraxis="coloraxis", hoverinfo="skip"), 1, k + 1)
        fig.add_trace(go.Scatter(x=[xo0, xo1, xo1, xo0, xo0], y=[yo0, yo0, yo1, yo1, yo0], mode="lines",
                                 line=dict(color="#000000", width=0.9, dash="dash"), name="Borda do modelo original",
                                 legendgroup="o", showlegend=k == 0, hoverinfo="skip"), 1, k + 1)
        fig.add_trace(go.Scatter(x=[xe0, xe1, xe1, xe0, xe0], y=[ye0, ye0, ye1, ye1, ye0], mode="lines",
                                 line=dict(color="#000000", width=1.2), name="Borda do modelo expandido",
                                 legendgroup="e", showlegend=k == 0, hoverinfo="skip"), 1, k + 1)
    altura = int(round(16 + HP + 74))
    _layout_base(fig, altura, ML, MR)
    for k in range(len(L)):
        sx = "" if k == 0 else str(k + 1)
        fig.layout[f"xaxis{sx}"].update(range=XP, constrain="domain", constraintoward="left", dtick=400, ticks="outside",
                                        ticklen=2, mirror=True, title=dict(text="X (m)", font=dict(size=8), standoff=2))
        fig.layout[f"yaxis{sx}"].update(range=YP, scaleanchor=f"x{sx}", scaleratio=1, constrain="domain",
                                        constraintoward="top", dtick=400, ticks="outside", ticklen=2, mirror=True,
                                        showticklabels=k == 0,
                                        title=dict(text="Y (m)" if k == 0 else "", font=dict(size=8), standoff=3))
    fig.update_layout(coloraxis=dict(colorscale="Cividis", cmin=cmin, cmax=cmax, colorbar=dict(tickfont=dict(size=8))))
    _rodape_legenda(fig, altura, 16, 74, "Cota do fundo da cava (m)")
    _titulos(fig)
    return _salvar(fig, pasta, "Figura_08_planta_cota_do_fundo", altura)
