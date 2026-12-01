"""Figuras em matplotlib: fluxograma (Fig. 3), modelo de blocos (Fig. 4) e gráficos das Figuras 9 a 14."""

from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import cm
from matplotlib.colors import Normalize, to_hex
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Patch
from matplotlib.ticker import FuncFormatter

for _f in ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf"):
    _p = Path("/usr/share/fonts/truetype/liberation") / _f
    if _p.exists():
        matplotlib.font_manager.fontManager.addfont(str(_p))
_disp = {f.name for f in matplotlib.font_manager.fontManager.ttflist}
_FAM = next((f for f in ("Arial", "Liberation Sans") if f in _disp), "DejaVu Sans")
plt.rcParams.update({"font.family": _FAM, "font.size": 8,
                     "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6})

W = 6.3                                    # largura das figuras (pol), cerca de 16 cm
CORES_SW = {"A": "#0072B2", "B": "#E69F00", "C": "#009E73"}


def dec(n):
    return FuncFormatter(lambda v, p: f"{v:.{n}f}".replace(".", ",").replace("-", "−"))


def milhar():
    return FuncFormatter(lambda v, p: f"{v:,.0f}".replace(",", "."))


def _salvar(fig, pasta, nome, dpi=400, **kw):
    Path(pasta).mkdir(parents=True, exist_ok=True)
    arq = Path(pasta) / nome
    fig.savefig(arq, dpi=dpi, **kw)
    plt.close(fig)
    return arq


# ---------------------------------------------------------------- Figura 3
def fluxograma(pasta):
    CRE, GRY, ORA = ("#FBF8EC", "#8C8C8C"), ("#EEEEEE", "#8C8C8C"), ("#FFCC99", "#B87333")
    fig, ax = plt.subplots(figsize=(5.8, 5.04))
    ax.set_xlim(0, 580); ax.set_ylim(504, 0); ax.axis("off")

    def box(cx, cy, w, h, txt, c):
        ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0,rounding_size=7",
                                    fc=c[0], ec=c[1], lw=0.9))
        ax.text(cx, cy, txt, ha="center", va="center", fontsize=8.6, fontweight="bold", linespacing=1.25)

    def arr(x0, y0, x1, y1):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", color="black", lw=1.0, mutation_scale=9, shrinkA=0, shrinkB=0))

    def line(xs, ys):
        ax.plot(xs, ys, color="black", lw=1.0)

    def tree(px, pb, ybar, cx, ct):
        line([px, px], [pb, ybar]); line([min(cx), max(cx)], [ybar, ybar])
        for x in cx:
            arr(x, ybar, x, ct)

    X4 = [77, 207, 370, 507]
    larg = {77: 118, 207: 118, 370: 118, 507: 122}
    box(290, 27, 120, 34, "Preparação do\nmodelo de blocos", CRE)
    tree(290, 44, 62, X4, 80)
    for x, t in zip(X4, ["Criação da\ndensidade", "Criação da zona\nmineralizada",
                         "Remoção de furos\nde sondagem longe\nda zona\nmineralizada",
                         "Remoção dos\nblocos acima da\ntopografia"]):
        box(x, 111, larg[x], 62, t, CRE)
    arr(290, 62, 290, 145)
    box(290, 180, 120, 62, "Expansão da caixa\ndo modelo de\nblocos", CRE)
    arr(290, 211, 290, 236)
    box(290, 254, 120, 34, "Padronização de\nrestrições", GRY)
    tree(290, 271, 290, X4, 305)
    for x, t in zip(X4, ["Preços e custos", "Limitação de teores", "Capacidade de mina", "Capacidade de\nusina"]):
        box(x, 326, larg[x], 42, t, GRY)
    arr(290, 290, 290, 361)
    box(290, 382, 120, 42, "Sequenciamento", ORA)
    X3 = [100, 290, 480]
    tree(290, 403, 426, X3, 449)
    for x, k in zip(X3, "ABC"):
        box(x, 470, 120, 42, f"Software {k}", ORA)
    fig.subplots_adjust(0, 0, 1, 1)
    return _salvar(fig, pasta, "Figura_03_fluxograma.png")


# ---------------------------------------------------------------- Figura 4
def _painel_3d(mod, quadro, arq, furos=None):
    """Um quadro da Figura 4 em vista 3D (voxels)."""
    X0, Y0, Z0 = mod.x.min(), mod.y.min(), mod.z.min()
    NX = int((mod.x.max() - X0) / 20) + 1; NY = int((mod.y.max() - Y0) / 20) + 1; NZ = int((mod.z.max() - Z0) / 20) + 1
    ix = ((mod.x - X0) // 20).astype(int); iy = ((mod.y - Y0) // 20).astype(int); iz = ((mod.z - Z0) // 20).astype(int)
    fig = plt.figure(figsize=(3.4, 3.0)); ax = fig.add_subplot(111, projection="3d"); ax.view_init(24, -52)
    ax.set_xlabel("X (m)", labelpad=-4, fontsize=6.5); ax.set_ylabel("Y (m)", labelpad=-4, fontsize=6.5)
    ax.set_zlabel("Cota (m)", labelpad=-3, fontsize=6.5); ax.tick_params(labelsize=5.5, pad=-2)
    if quadro == "a":
        s = 2                                                     # blocos agregados de 40 m só para desenhar
        F = np.zeros((NX, NY, NZ), bool); F[ix, iy, iz] = True; Fs = F[::s, ::s, ::s]
        col = np.empty(Fs.shape, object); col[Fs] = "#8fb0cf"
        e = lambda n, o: o - 10 + np.arange(n + 1) * 40
        xe, ye, ze = np.meshgrid(e(Fs.shape[0], X0), e(Fs.shape[1], Y0), e(Fs.shape[2], Z0), indexing="ij")
        ax.voxels(xe, ye, ze, Fs, facecolors=col, edgecolor="#ffffff", linewidth=0.03)
        ax.set_box_aspect((1560, 2000, 860 * 1.3))
        fig.subplots_adjust(0, 0.06, 0.97, 1)
        return _salvar(fig, Path(arq).parent, Path(arq).name)
    mz = mod[mod["min"] == 1]
    jx, jy, jz = ix[mz.index], iy[mz.index], iz[mz.index]
    x0, x1, y0, y1, z0, z1 = jx.min(), jx.max() + 1, jy.min(), jy.max() + 1, jz.min(), jz.max() + 1
    F = np.zeros((x1 - x0, y1 - y0, z1 - z0), bool); F[jx - x0, jy - y0, jz - z0] = True
    col = np.empty(F.shape, object)
    xe, ye, ze = np.meshgrid(X0 - 10 + np.arange(x0, x1 + 1) * 20, Y0 - 10 + np.arange(y0, y1 + 1) * 20,
                             Z0 - 10 + np.arange(z0, z1 + 1) * 20, indexing="ij")
    if quadro in ("b", "c"):
        var, cmap, vmin, vmax, lab, ext = (("cu", "viridis", 0, 1.5, "Teor de Cu (%)", "max") if quadro == "b" else
                                           ("rec", "plasma", 55, 95, "Recuperação metalúrgica (%)", "min"))
        norm = Normalize(vmin, vmax, clip=True); cmap = plt.get_cmap(cmap)
        col[jx - x0, jy - y0, jz - z0] = [to_hex(c) for c in cmap(norm(mz[var].values))]
        ax.voxels(xe, ye, ze, F, facecolors=col, edgecolor="#00000022", linewidth=0.08)
        cax = fig.add_axes([0.2, 0.15, 0.6, 0.03])
        cb = fig.colorbar(cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax, orientation="horizontal", extend=ext)
        cb.set_label(lab, fontsize=6.5); cb.ax.tick_params(labelsize=6)
        fig.subplots_adjust(0, 0.25, 0.97, 1)
    else:
        col[F] = "#f6c79a66"
        ax.voxels(xe, ye, ze, F, facecolors=col, edgecolor=None, linewidth=0)
        for _, g in furos.groupby("DHID"):
            ax.plot(g.midx, g.midy, g.midz, color="#0072B2", lw=0.5, zorder=10)
        fig.legend(handles=[Line2D([0], [0], color="#0072B2", lw=0.8, label="Furos de sondagem"),
                            Patch(color="#f6c79a", label="Zona mineralizada")],
                   loc="lower center", ncol=2, frameon=False, fontsize=6.5)
        fig.subplots_adjust(0, 0.1, 0.97, 1)
    ax.set_box_aspect(((x1 - x0) * 20, (y1 - y0) * 20, (z1 - z0) * 20 * 1.2))
    return _salvar(fig, Path(arq).parent, Path(arq).name)


def modelo_4_quadros(mod, furos, pasta):
    """Figura 4: (a) modelo depletado, (b) teor de Cu, (c) recuperação, (d) furos e zona mineralizada."""
    from PIL import Image, ImageChops, ImageDraw, ImageFont
    pasta = Path(pasta); tmp = pasta / "_quadros"; tmp.mkdir(parents=True, exist_ok=True)
    ims = []
    for q in "abcd":
        arq = _painel_3d(mod, q, tmp / f"p{q}.png", furos)
        im = Image.open(arq).convert("RGB")
        bb = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
        ims.append(im.crop((max(bb[0] - 20, 0), max(bb[1] - 20, 0), min(bb[2] + 20, im.width), min(bb[3] + 20, im.height))))
    Wp, Hp = max(i.width for i in ims), max(i.height for i in ims)
    tela = Image.new("RGB", (2 * Wp, 2 * Hp + 80), "white"); dr = ImageDraw.Draw(tela)
    try:
        fonte = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 60)
    except OSError:
        fonte = ImageFont.load_default()
    for k, (im, q) in enumerate(zip(ims, "abcd")):
        r, c = divmod(k, 2)
        tela.paste(im, (c * Wp + (Wp - im.width) // 2, r * (Hp + 40) + 40 + (Hp - im.height) // 2))
        dr.text((c * Wp + 20, r * (Hp + 40) + 5), f"({q})", fill="black", font=fonte)
    arq = pasta / "Figura_04_modelo_de_blocos.png"
    tela.save(arq, dpi=(400, 400))
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    return arq


# ---------------------------------------------------------------- Figuras 9 a 14
def _base(ax, lab, k, ultimo, nmax):
    ax.set_xlim(0.4, nmax + 0.6); ax.set_xticks(range(1, nmax + 1))
    ax.tick_params(axis="x", labelsize=7, length=2); ax.tick_params(axis="y", labelsize=7.5, length=2)
    ax.set_title(f"({lab}) Software {k}", loc="left", fontweight="bold", fontsize=9, pad=3)
    if ultimo:
        ax.set_xlabel("Ano", fontsize=8)


def _tres(h):
    return plt.subplots(3, 1, figsize=(W, h), sharex=True)


def movimentacao(ser, cap_mina, pasta, nmax=24):
    """Figura 9: movimentação anual da mina por destino (sem a retomada da pilha)."""
    COL = {"usina": "#E69F00", "pilha": "#56B4E9", "esteril": "#999999", "cap": "#D55E00"}
    fig, axs = _tres(6.6)
    for i, (ax, lab, k) in enumerate(zip(axs, "abc", "ABC")):
        g = ser[k]; x = g.ano
        ax.bar(x, g.direto_usina_Mt, 0.72, color=COL["usina"], edgecolor="white", lw=0.3)
        ax.bar(x, g.entrada_pilha_Mt, 0.72, bottom=g.direto_usina_Mt, color=COL["pilha"], edgecolor="white", lw=0.3)
        ax.bar(x, g.esteril_Mt, 0.72, bottom=g.direto_usina_Mt + g.entrada_pilha_Mt, color=COL["esteril"],
               edgecolor="white", lw=0.3)
        ax.axhline(cap_mina, color=COL["cap"], ls=(0, (4, 3)), lw=1.0); ax.set_ylim(0, 30)
        ax.spines[["top", "right"]].set_visible(False); ax.set_ylabel("Massa (Mt)", fontsize=8)
        _base(ax, lab, k, i == 2, nmax)
    h = [Patch(color=COL["usina"], label="Minério para a usina"), Patch(color=COL["pilha"], label="Minério para a pilha"),
         Patch(color=COL["esteril"], label="Estéril"),
         Line2D([0], [0], color=COL["cap"], ls=(0, (4, 3)), lw=1.0, label=f"Capacidade da mina ({cap_mina:.0f} Mt/ano)")]
    fig.legend(handles=h, loc="upper center", ncol=4, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.96), h_pad=0.8)
    return _salvar(fig, pasta, "Figura_09_movimentacao.png")


def avanco_vertical(av, ser, limite, pasta, nmax=24):
    """Figura 10: avanço vertical máximo anual por pushback (bancadas novas x 20 m)."""
    fig, axs = _tres(6.0)
    for i, (ax, lab, k) in enumerate(zip(axs, "abc", "ABC")):
        a = av[av.software == f"Software {k}"]; n = int(ser[k].ano.max())
        m = a.groupby("ano").bancadas_novas.max() * 20
        anos = list(range(1, n + 1)); v = [m.get(y, 0) for y in anos]
        ax.bar(anos, v, 0.72, color=["#D55E00" if x > limite else "#0072B2" for x in v], edgecolor="white", lw=0.3, zorder=2)
        ax.axhline(limite, color="black", ls=(0, (4, 3)), lw=0.9, zorder=3)
        ax.set_ylim(0, 120); ax.set_yticks(range(0, 121, 20)); ax.spines[["top", "right"]].set_visible(False)
        ax.set_ylabel("Avanço máximo\npor pushback (m)", fontsize=8); _base(ax, lab, k, i == 2, nmax)
    h = [Patch(color="#0072B2", label="Dentro do limite"), Patch(color="#D55E00", label="Acima do limite"),
         Line2D([0], [0], color="black", ls=(0, (4, 3)), lw=0.9, label="Limite de 80 m/ano (4 bancadas por pushback)")]
    fig.legend(handles=h, loc="upper center", ncol=3, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.96), h_pad=0.8)
    return _salvar(fig, pasta, "Figura_10_avanco_vertical.png")


def usina(ser, cap_usina, pasta, nmax=24):
    """Figura 11: alimentação da usina por origem e estoque na pilha no fim do ano."""
    C2 = {"dir": "#E69F00", "ret": "#56B4E9", "cap": "#D55E00", "est": "#000000"}
    fig, axs = _tres(6.6)
    for i, (ax, lab, k) in enumerate(zip(axs, "abc", "ABC")):
        g = ser[k]; x = g.ano
        ax.bar(x, g.direto_usina_Mt, 0.72, color=C2["dir"], edgecolor="white", lw=0.3, zorder=2)
        ax.bar(x, g.retomada_Mt, 0.72, bottom=g.direto_usina_Mt, color=C2["ret"], edgecolor="white", lw=0.3, zorder=2)
        ax.axhline(cap_usina, color=C2["cap"], ls=(0, (4, 3)), lw=1.0, zorder=3); ax.set_ylim(0, 10)
        ax.spines[["top"]].set_visible(False); ax.set_ylabel("Alimentação (Mt)", fontsize=8); _base(ax, lab, k, i == 2, nmax)
        a2 = ax.twinx(); a2.plot(x, g.estoque_fim_ano_Mt, color=C2["est"], lw=1.0, ls=(0, (3, 1.5)), zorder=4)
        a2.set_ylim(0, 80); a2.spines[["top"]].set_visible(False); a2.tick_params(axis="y", labelsize=7.5, length=2)
        a2.set_ylabel("Estoque (Mt)", fontsize=8)
    h = [Patch(color=C2["dir"], label="Direto da mina"), Patch(color=C2["ret"], label="Retomada da pilha"),
         Line2D([0], [0], color=C2["cap"], ls=(0, (4, 3)), lw=1.0, label="Capacidade da usina (8,77 Mt/ano)"),
         Line2D([0], [0], color=C2["est"], ls=(0, (3, 1.5)), lw=1.0, label="Estoque na pilha (fim do ano)")]
    fig.legend(handles=h, loc="upper center", ncol=4, frameon=False, fontsize=7.5, bbox_to_anchor=(0.5, 1.0), columnspacing=1.0)
    fig.tight_layout(rect=(0, 0, 1, 0.96), h_pad=0.8)
    return _salvar(fig, pasta, "Figura_11_usina.png")


def teores(ser, lo, hi, pasta, nmax=24):
    """Figura 12: teor de Cu na alimentação da usina, com a faixa de teor."""
    fig, axs = _tres(6.0)
    for i, (ax, lab, k) in enumerate(zip(axs, "abc", "ABC")):
        g = ser[k][ser[k].alimentacao_Mt > 0.01]; x = g.ano.values; t = g.teor_alim_Cu_pct.values
        ax.axhspan(lo, hi, color="#009E73", alpha=0.12, lw=0, zorder=0)
        for y in (lo, hi):
            ax.axhline(y, color="#009E73", ls=(0, (4, 3)), lw=0.9, zorder=1)
        ax.plot(x, t, color="#0072B2", lw=1.1, marker="o", ms=2.6, zorder=3)
        for xi, v in zip(x, t):
            if round(v, 3) < lo or round(v, 3) > hi:
                ax.plot(xi, v, marker="X", ms=6, color="#D55E00", mec="white", mew=0.4, zorder=4)
                ax.annotate(f"{v:.3f}".replace(".", ","), (xi, v), xytext=(4, 5 if v > 0.5 else -9),
                            textcoords="offset points", fontsize=6.5, color="#D55E00")
        ax.set_ylim(0.30, 0.70); ax.set_yticks([0.30, 0.40, 0.50, 0.60, 0.70]); ax.yaxis.set_major_formatter(dec(2))
        ax.spines[["top", "right"]].set_visible(False); ax.set_ylabel("Teor de Cu (%)", fontsize=8); _base(ax, lab, k, i == 2, nmax)
    h = [Patch(facecolor="#009E73", alpha=0.25, edgecolor="#009E73"), Line2D([0], [0], color="#0072B2", lw=1.1, marker="o", ms=3),
         Line2D([0], [0], ls="none", marker="X", ms=6, color="#D55E00", mec="white", mew=0.4)]
    fig.legend(h, ["Faixa de teor (0,40% a 0,60%)", "Teor de Cu na alimentação", "Fora da faixa"], loc="upper center",
               ncol=3, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.96), h_pad=0.8)
    return _salvar(fig, pasta, "Figura_12_teores.png")


def teor_por_banco(tb, pasta):
    """Figura 13: teor médio de Cu (a) e massa (b) do material acima do ponto de equilíbrio por banco."""
    t = tb[tb.massa_acima_equilibrio_Mt > 0]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.69, 3.4), sharey=True, gridspec_kw={"width_ratios": [1.3, 1]})
    a1.axvspan(0.40, 0.60, color="#009E73", alpha=0.12, lw=0)
    for x in (0.40, 0.60):
        a1.axvline(x, color="#009E73", ls=(0, (4, 3)), lw=0.9)
    a1.plot(t.teor_medio_Cu_pct, t.z_m, color="#0072B2", marker="o", ms=2.6, lw=1.1)
    a1.set_xlim(0.30, 0.85); a1.set_xlabel("Teor médio de Cu do material acima do equilíbrio (%)", fontsize=8)
    a1.set_ylabel("Cota do banco (m)", fontsize=8); a1.xaxis.set_major_formatter(dec(2)); a1.yaxis.set_major_formatter(milhar())
    a1.set_title("(a) Teor médio por banco", loc="left", fontweight="bold", fontsize=9, pad=4)
    a2.barh(t.z_m, t.massa_acima_equilibrio_Mt, height=14, color="#E69F00", edgecolor="white", linewidth=0.3)
    a2.set_xlabel("Massa acima do equilíbrio (Mt)", fontsize=8); a2.xaxis.set_major_formatter(dec(1))
    a2.set_title("(b) Massa por banco", loc="left", fontweight="bold", fontsize=9, pad=4)
    for ax in (a1, a2):
        ax.spines[["top", "right"]].set_visible(False); ax.tick_params(labelsize=7.5, length=2); ax.set_ylim(2100, 2580)
    fig.legend(handles=[Patch(facecolor="#009E73", alpha=0.25, edgecolor="#009E73",
                              label="Faixa de teor de alimentação (0,40% a 0,60%)")],
               loc="upper center", frameon=False, fontsize=8, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.93), w_pad=1.0)
    return _salvar(fig, pasta, "Figura_13_teor_por_banco.png", dpi=600)


def vpl(econ, vpl_total, pasta, nmax=24):
    """Figura 14: fluxo de caixa descontado anual (a) e VPL equalizado acumulado (b)."""
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(W, 5.6), sharex=True)
    for j, k in enumerate("ABC"):
        g = econ[k]; x = g.ano.values + (j - 1) * 0.27
        a1.bar(x, g.fluxo_descontado_USmi, 0.27, color=CORES_SW[k], edgecolor="white", lw=0.2, zorder=2)
        c = g.vpl_acumulado_USmi.values
        a2.plot(g.ano, c, color=CORES_SW[k], lw=1.3, marker="o", ms=2.6, zorder=3)
        txt = f"{vpl_total[k] / 1e6:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")
        a2.annotate(f"US$ {txt} mi", (g.ano.values[-1], c[-1]), xytext=(4, -3 if k != "A" else 3),
                    textcoords="offset points", fontsize=7, color=CORES_SW[k], va="center")
    a1.axhline(0, color="#555555", lw=0.6); a1.set_ylim(-100, 175); a1.yaxis.set_major_formatter(dec(0))
    a1.set_ylabel("Fluxo de caixa descontado\n(US$ milhões)", fontsize=8)
    a1.set_title("(a) Fluxo de caixa descontado anual", loc="left", fontweight="bold", fontsize=9, pad=3)
    a2.set_ylim(-200, 1600); a2.axhline(0, color="#555555", lw=0.6); a2.yaxis.set_major_formatter(milhar())
    a2.set_ylabel("VPL acumulado (US$ milhões)", fontsize=8)
    a2.set_title("(b) VPL equalizado acumulado", loc="left", fontweight="bold", fontsize=9, pad=3)
    a2.set_xlabel("Ano", fontsize=8)
    for ax in (a1, a2):
        ax.set_xlim(0.4, nmax + 2.8); ax.set_xticks(range(1, nmax + 1)); ax.tick_params(labelsize=7.5, length=2)
        ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", color="#dddddd", lw=0.5, zorder=0)
    fig.legend(handles=[Patch(color=CORES_SW[k], label=f"Software {k}") for k in "ABC"], loc="upper center", ncol=3,
               frameon=False, fontsize=8, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.96), h_pad=1.0)
    return _salvar(fig, pasta, "Figura_14_vpl.png")
