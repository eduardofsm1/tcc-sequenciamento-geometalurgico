"""Grade do modelo, período de lavra por bloco e superfícies anuais da cava."""

import numpy as np
import pandas as pd


class Grade:
    """Grade regular do modelo de blocos (coordenadas dos centros)."""

    def __init__(self, g):
        self.d = float(g["tamanho"])
        self.x0, self.y0, self.z0 = float(g["x0"]), float(g["y0"]), float(g["z0"])
        self.nx, self.ny, self.nz = int(g["nx"]), int(g["ny"]), int(g["nz"])

    def indice(self, v, origem, n):
        v = np.asarray(v, dtype=float)
        i = np.rint((v - origem) / self.d)
        ok = np.isfinite(v) & (np.abs(v - (origem + i * self.d)) <= self.d / 2) & (i >= 0) & (i < n)
        return np.where(ok, i, -1).astype(int)

    def ix(self, x):
        return self.indice(x, self.x0, self.nx)

    def iy(self, y):
        return self.indice(y, self.y0, self.ny)

    def iz(self, z):
        return self.indice(z, self.z0, self.nz)

    def borda_x(self, i):
        return self.x0 - self.d / 2 + i * self.d

    def borda_y(self, j):
        return self.y0 - self.d / 2 + j * self.d


def estrutura(mod, grade):
    """Índices de grade de cada bloco e topografia (cota do topo do bloco mais alto de cada coluna)."""
    g = Grade(grade)
    ix, iy, iz = g.ix(mod["x"]), g.iy(mod["y"]), g.iz(mod["z"])
    if (ix < 0).any() or (iy < 0).any() or (iz < 0).any():
        raise ValueError("Há blocos fora da grade definida em premissas.yaml.")
    indice = np.full((g.nx, g.ny, g.nz), -1, dtype=np.int64)
    indice[ix, iy, iz] = np.arange(len(mod))
    topo = np.full((g.nx, g.ny), np.nan)
    np.fmax.at(topo, (ix, iy), mod["z"].to_numpy(float) + g.d / 2)
    return {"df": mod, "g": g, "ix": ix, "iy": iy, "iz": iz, "indice": indice, "topo": topo}


def no_modelo(M, blocos):
    """Linha do modelo correspondente a cada bloco de um arquivo de sequenciamento."""
    g = M["g"]
    linha = M["indice"][g.ix(blocos["x"]), g.iy(blocos["y"]), g.iz(blocos["z"])]
    if (linha < 0).any():
        raise ValueError("Bloco do sequenciamento fora do modelo.")
    return linha


def periodo_e_pushback(M, blocos):
    """Arrays do tamanho do modelo: ano de lavra (NaN = não lavrado) e pushback (0 = fora dos pushbacks)."""
    n = len(M["df"])
    linha = no_modelo(M, blocos)
    per = np.full(n, np.nan)
    per[linha] = blocos["ano_lavra"].astype("Float64").to_numpy(dtype=float, na_value=np.nan)
    pb = np.zeros(n, dtype=int)
    pb[linha] = blocos["pushback"].to_numpy(int)
    return per, pb


def superficies(M, periodo, n):
    """S[t] = superfície da cava no fim do ano t (S[0] = topografia): base do bloco mais profundo lavrado até t."""
    g, topo, df = M["g"], M["topo"], M["df"]
    lav = ~np.isnan(periodo)
    p = np.clip(periodo[lav].astype(int), 1, n)
    P = np.full((n + 1, g.nx, g.ny), np.inf)
    np.minimum.at(P, (p, M["ix"][lav], M["iy"][lav]), df["z"].to_numpy(float)[lav] - g.d / 2)
    P = np.minimum.accumulate(P, axis=0)
    return np.where(np.isfinite(P), P, topo[None, :, :])


def degraus(xb, h, mostrar):
    """Linha em degraus pelas bordas dos blocos (usada para a topografia nas seções)."""
    xs, zs = [], []
    for i in range(len(h)):
        if not mostrar[i]:
            continue
        xs += [xb[i], xb[i + 1]]
        zs += [h[i], h[i]]
        if i == len(h) - 1 or not mostrar[i + 1]:
            xs.append(None)
            zs.append(None)
    return xs, zs


def contexto(mod, prem, seqs):
    """Tudo o que as tabelas e figuras das cavas precisam, para os três softwares."""
    M = estrutura(mod, prem["grade"])
    ctx = {"M": M, "G": M["g"], "PER": {}, "FASE": {}, "LAV": {}, "SUP": {}, "N": {}}
    for l, s in seqs.items():
        per, pb = periodo_e_pushback(M, s["blocos"])
        n = int(s["anual"]["ano"].max())
        ctx["PER"][l], ctx["FASE"][l], ctx["LAV"][l], ctx["N"][l] = per, pb, ~np.isnan(per), n
        ctx["SUP"][l] = superficies(M, per, n)
    return ctx
