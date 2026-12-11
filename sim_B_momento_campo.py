"""Simulacion B -- Momento angular (y lineal) del campo estatico carga + monopolo.

Unidades: medimos L en unidades de g = mu0 q q_m / (4 pi) y longitudes en d.
Con E = q/(4 pi eps0) e(r), B = mu0 q_m/(4 pi) b(r), donde
    e = (r - r_c)/|r - r_c|^3 ,  b = (r - r_m)/|r - r_m|^3,
se tiene  eps0 E x B = (g / 4 pi) e x b, de modo que
    L/g = (1/4pi) Int r x (e x b) d^3r ,     P d/g = (d/4pi) Int e x b d^3r.

Parte 1 (2D, eje z): monopolo en el origen, carga en (0,0,d).
    e x b = -d rho phi_hat / (R1^3 r^3),  r x phi_hat = rho z_hat - z rho_hat
    => la componente rho_hat se anula al integrar en phi, y
       L_z/g = -(d/2) Int_0^inf drho Int_-inf^inf dz  rho^3 / (R1^3 r^3)   (prediccion: -1)
    Singularidades: el integrando es ACOTADO (rho^3/R1^3 <= 1, rho^3/r^3 <= 1) pero no
    suave en (0,0) y (0,d): se usa cuadratura de Gauss-Legendre por paneles con
    graduacion geometrica hacia esos puntos.  Truncamiento: la cola fuera de la caja
    [0,R]x[-R,R] es exactamente  -(d/2) c_box / R + O(d^2/R^2)  con c_box calculado una vez.

Parte 2 (3D, configuracion generica, sin simetria explotada):
    particion de Becke multicentro  w_k = r_k^-2 / sum_l r_l^-2 (para dos cuerpos:
    w_c = |r-r_m|^2/(|r-r_c|^2+|r-r_m|^2)),
    cada pieza integrada en esfericas centradas en su singularidad (el jacobiano r^2 cancela
    la divergencia 1/r^2), radio compactificado  r = d s/(1-s), s in [0,1).
    Se verifican: L = -g n_hat (n_hat: del monopolo a la carga), P = 0, e invarianza de L
    al desplazar el origen.
"""
import warnings
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy import integrate
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# ----------------------------------------------------------------------------- 2D
def f2d_bounded(rho, z, d):
    """Integrando de L_z/g en (rho,z), ya multiplicado por 2 pi rho/(4 pi). Acotado por d/(2 max(r,R1)^3)... y por d/2 /d^3 cerca de las cargas."""
    R1 = np.hypot(rho, z - d)
    r = np.hypot(rho, z)
    return -(d / 2) * rho**3 / (R1**3 * r**3)


def panel_edges(lo, hi, centers, d, kmin=-8):
    """Bordes de paneles con graduacion geometrica hacia cada punto de 'centers'."""
    e = {lo, hi}
    for c in centers:
        for k in range(kmin, 40):
            h = d * 2.0**k
            for x in (c - h, c + h):
                if lo < x < hi:
                    e.add(x)
            if h > (hi - lo):
                break
        if lo <= c <= hi:
            e.add(c)
    return np.array(sorted(e))


def gl_nodes(edges, n):
    x, w = leggauss(n)
    a, b = edges[:-1, None], edges[1:, None]
    X = 0.5 * (b - a) * x[None] + 0.5 * (b + a)
    W = 0.5 * (b - a) * w[None]
    return X.ravel(), W.ravel()


def Lz_box(d, R, n, kmin=-8):
    rho_e = panel_edges(0.0, R, [0.0], d, kmin)
    z_e = panel_edges(-R, R, [0.0, d], d, kmin)
    rx, rw = gl_nodes(rho_e, n)
    zx, zw = gl_nodes(z_e, n)
    RH, Z = np.meshgrid(rx, zx, indexing="ij")
    return np.einsum("i,ij,j->", rw, f2d_bounded(RH, Z, d), zw)


def c_box():
    """c = Int_{fuera de [0,1]x[-1,1]} rho^3/(rho^2+z^2)^3 drho dz  (cola de la caja)."""
    g = lambda z, rho: rho**3 / (rho**2 + z**2)**3
    # region rho>1 (todo z) + region rho<1, |z|>1
    a1, _ = integrate.dblquad(g, 1, np.inf, -np.inf, np.inf, epsabs=1e-13, epsrel=1e-12)
    a2, _ = integrate.dblquad(g, 0, 1, 1, np.inf, epsabs=1e-13, epsrel=1e-12)
    return a1 + 2 * a2


def Lz_quad_infinite(d):
    """Comprobacion independiente: quad adaptativo anidado en dominio infinito."""
    inner = lambda rho: integrate.quad(lambda z: f2d_bounded(rho, z, d), -np.inf, np.inf,
                                       points=None, epsabs=1e-12, epsrel=1e-11, limit=400)[0]
    # partimos z en tramos para ayudar a quad cerca de z=0 y z=d
    def inner_split(rho):
        tot = 0.0
        for a, b in ((-np.inf, 0), (0, d), (d, np.inf)):
            tot += integrate.quad(lambda z: f2d_bounded(rho, z, d), a, b,
                                  epsabs=1e-13, epsrel=1e-11, limit=400)[0]
        return tot
    # Para d muy pequeno (d = 0.01) quad avisa de redondeo; el aviso es esperado (ver reporte
    # §2.2) y se resume en una linea en vez de imprimir el traceback completo.
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always", integrate.IntegrationWarning)
        v1 = integrate.quad(inner_split, 0, d, epsabs=1e-12, epsrel=1e-10, limit=400)[0]
        v2 = integrate.quad(inner_split, d, np.inf, epsabs=1e-12, epsrel=1e-10, limit=400)[0]
    if w:
        print(f"   (d={d}: quad reporta {len(w)} avisos de redondeo; resultado aceptado)")
    return v1 + v2


# ----------------------------------------------------------------------------- 3D
def sph_grid(n_r, n_t, n_p, d):
    """Nodos y pesos (incluye jacobiano r^2 sin t) en esfericas con r = d s/(1-s)."""
    s_split = 0.5                                   # r = d  <->  s = 1/2
    s1, w1 = gl_nodes(np.array([0.0, s_split]), n_r)
    s2, w2 = gl_nodes(np.array([s_split, 1.0]), n_r)
    s = np.concatenate([s1, s2]); ws = np.concatenate([w1, w2])
    r = d * s / (1 - s); wr = ws * d / (1 - s)**2 * r**2
    ct, wt = leggauss(n_t)
    ph = 2 * np.pi * np.arange(n_p) / n_p; wp = np.full(n_p, 2 * np.pi / n_p)
    return r, wr, ct, wt, ph, wp


def frame(axis):
    a = axis / np.linalg.norm(axis)
    t = np.array([1.0, 0, 0]) if abs(a[0]) < 0.9 else np.array([0, 1.0, 0])
    e1 = np.cross(a, t); e1 /= np.linalg.norm(e1)
    return e1, np.cross(a, e1), a


def field_integrals_3d(charges, monopoles, origins, n=40, tilt=0.0, d_scale=None):
    """Integra en 3D, SIN usar simetria, para un conjunto de cargas y monopolos.

    charges   : lista de (q_i, r_i)   (q en unidades de q)
    monopoles : lista de (g_j, r_j)   (q_m en unidades de q_m)
    Devuelve (L/g para cada origen, P*d/g).  Solo los terminos cruzados carga-monopolo
    contribuyen (E_i x E_k y B_j x B_l no aparecen en E x B).
    Particion de Becke multicentro: w_k = (1/r_k^2) / sum_l (1/r_l^2), cada pieza en
    esfericas centradas en su singularidad; el eje polar se inclina 'tilt' rad respecto
    a la direccion al vecino mas cercano para que la rejilla no reproduzca ninguna simetria.
    """
    centers = [np.asarray(r, float) for _, r in charges] + [np.asarray(r, float) for _, r in monopoles]
    if d_scale is None:
        d_scale = min(np.linalg.norm(a - b) for i, a in enumerate(centers) for b in centers[i + 1:])
    r, wr, ct, wt, ph, wp = sph_grid(n, n, 2 * n, d_scale)
    st = np.sqrt(1 - ct**2)
    W = wt[:, None] * wp[None, :]
    Ls = np.zeros((len(origins), 3)); P = np.zeros(3)
    rng = np.random.default_rng(1)
    for k, ck in enumerate(centers):
        others = [c for j, c in enumerate(centers) if j != k]
        near = min(others, key=lambda c: np.linalg.norm(c - ck)) - ck
        near /= np.linalg.norm(near)
        perp = np.cross(near, rng.normal(size=3)); perp /= np.linalg.norm(perp)
        axis = np.cos(tilt) * near + np.sin(tilt) * perp
        e1, e2, e3 = frame(axis)
        dirs = (st[:, None, None] * (np.cos(ph)[None, :, None] * e1 + np.sin(ph)[None, :, None] * e2)
                + ct[:, None, None] * e3)
        for ir in range(len(r)):
            X = ck + r[ir] * dirs
            inv2 = [1.0 / np.einsum("...i,...i", X - c, X - c) for c in centers]
            wk = inv2[k] / sum(inv2)
            E = sum(q * (X - rq) * np.einsum("...i,...i", X - rq, X - rq)[..., None]**-1.5 for q, rq in charges)
            B = sum(g * (X - rg) * np.einsum("...i,...i", X - rg, X - rg)[..., None]**-1.5 for g, rg in monopoles)
            exb = np.cross(E, B) * (wk * W)[..., None] * wr[ir]
            P += exb.sum(axis=(0, 1))
            for m, o in enumerate(origins):
                Ls[m] += np.cross(X - o, exb).sum(axis=(0, 1))
    return Ls / (4 * np.pi), P * d_scale / (4 * np.pi)


def L_predicted(charges, monopoles):
    """L/g = - sum_ij q_i g_j n_ij,  n_ij: unitario del monopolo j a la carga i."""
    L = np.zeros(3)
    for q, rq in charges:
        for g, rg in monopoles:
            n = np.asarray(rq, float) - np.asarray(rg, float)
            L -= q * g * n / np.linalg.norm(n)
    return L


# ----------------------------------------------------------------------------- main
def main(figdir="figuras"):
    res = {}
    # (1) convergencia en resolucion n (R grande + correccion de cola)
    cb = c_box(); res["c_box"] = cb
    print("c_box =", cb)
    d = 1.0
    ns = [2, 3, 4, 6, 8, 12, 16, 24]
    R_big = 1e4
    err_n = []
    for n in ns:
        val = Lz_box(d, R_big, n) - (d / 2) * cb / R_big
        err_n.append(abs(val + 1)); print(f"n={n:3d}  Lz/g={val:.15f}")
    res["conv_n"] = dict(n=ns, err=err_n)

    # (2) convergencia en radio de corte R (n fijo)
    Rs = np.logspace(0.5, 4, 15)
    raw, cor = [], []
    for R in Rs:
        v = Lz_box(d, R, 16)
        raw.append(abs(v + 1)); cor.append(abs(v - (d / 2) * cb / R + 1))
    res["conv_R"] = dict(R=Rs.tolist(), err_raw=raw, err_corr=cor)

    # (3) invarianza en d
    ds = [0.01, 0.1, 0.5, 1, 2, 5, 10, 100]
    Ld_gl = [Lz_box(dd, 1e4 * dd, 16) - (dd / 2) * cb / (1e4 * dd) for dd in ds]
    Ld_q = [Lz_quad_infinite(dd) for dd in ds]
    res["inv_d"] = dict(d=ds, Lz_GL=Ld_gl, Lz_quad=Ld_q)
    for dd, a, b in zip(ds, Ld_gl, Ld_q):
        print(f"d={dd:7.2f}  GL: {a:.12f}   quad(inf): {b:.12f}")

    # (4) 3D generico sin simetria: (a) par carga-monopolo con rejilla inclinada;
    #     (b) dos cargas + dos monopolos (sin eje de simetria). L, P y cambio de origen.
    rm = np.array([0.3, -0.2, 0.1]); nhat = np.array([1.0, 2.0, 2.0]) / 3.0; d3 = 1.7
    cfgs = {
        "par": ([(1.0, rm + d3 * nhat)], [(1.0, rm)]),
        "4 cuerpos": ([(1.0, [0.0, 0.0, 0.0]), (-0.6, [1.1, 0.4, -0.3])],
                      [(1.0, [0.2, 1.3, 0.5]), (0.7, [-0.8, -0.5, 0.9])]),
    }
    origins = [np.zeros(3), np.array([5.0, -3.0, 2.0]), np.array([-40.0, 10.0, 25.0]), np.array([0.7, 0.7, -0.7])]
    n3 = [8, 12, 16, 24, 32, 48]
    res["conv3d"] = {}
    for name, (ch, mo) in cfgs.items():
        Lp = L_predicted(ch, mo)
        rows = []
        for n in n3:
            Ls, P = field_integrals_3d(ch, mo, origins, n=n, tilt=0.37)
            errL = max(np.linalg.norm(L - Lp) for L in Ls)
            spread = max(np.linalg.norm(L - Ls[0]) for L in Ls)
            rows.append(dict(n=n, errL=errL, P=float(np.linalg.norm(P)), spread=spread,
                             Ls=Ls.tolist(), Pvec=P.tolist()))
            print(f"3D[{name}] n={n:2d}: max|L-L_pred|={errL:.3e}  |P|d/g={np.linalg.norm(P):.3e}  "
                  f"dispersion entre origenes={spread:.3e}")
        res["conv3d"][name] = dict(L_pred=Lp.tolist(), rows=rows,
                                   charges=[(q, list(map(float, r))) for q, r in ch],
                                   monopoles=[(g, list(map(float, r))) for g, r in mo])
    res["origins"] = [o.tolist() for o in origins]

    # (5) perfil del integrando radial acumulado: donde "vive" L
    # (ilustracion) densidad de L_z en el plano (rho,z)
    rho = np.linspace(1e-3, 2.5, 400); z = np.linspace(-1.5, 2.5, 400)
    RH, Z = np.meshgrid(rho, z)
    dens = -f2d_bounded(RH, Z, 1.0) * 2 / 1.0  # rho^3/(R1^3 r^3)

    # ---------- figuras
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.6))
    axs[0].semilogy(ns, np.maximum(err_n, 1e-17), "o-")
    axs[0].set_xlabel("nodos Gauss por panel $n$"); axs[0].set_ylabel("$|L_z/g+1|$")
    axs[0].set_title("Resolución ($R=10^4d$, cola corregida)")
    axs[1].loglog(Rs, raw, "o-", label="caja truncada")
    axs[1].loglog(Rs, np.maximum(cor, 1e-17), "s-", label="+ cola analítica $-\\frac{d}{2}c/R$")
    axs[1].loglog(Rs, (d / 2) * cb / Rs, "k:", label=f"$\\frac{{d}}{{2}}c/R$, $c={cb:.4f}$")
    axs[1].set_xlabel("radio de corte $R/d$"); axs[1].set_ylabel("$|L_z/g+1|$")
    axs[1].set_title("Truncamiento del dominio"); axs[1].legend(fontsize=7)
    for name, mk in (("par", "o"), ("4 cuerpos", "s")):
        rows = res["conv3d"][name]["rows"]
        nn = [rw["n"] for rw in rows]
        axs[2].semilogy(nn, [rw["errL"] for rw in rows], mk + "-", label=f"{name}: $\\max_\\mathbf{{a}}|\\mathbf{{L}}_\\mathbf{{a}}-\\mathbf{{L}}_{{pred}}|/g$")
        axs[2].semilogy(nn, [rw["P"] for rw in rows], mk + "--", mfc="none", label=f"{name}: $|\\mathbf{{P}}|d/g$")
    axs[2].set_xlabel("$n$ (malla 3D: $2n\\times n\\times 2n$ por centro)")
    axs[2].set_title("3D sin simetría, 4 orígenes")
    axs[2].set_ylim(1e-7, 1e-1)
    axs[2].legend(fontsize=6.5, loc="lower left", ncol=1, framealpha=0.9)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(f"{figdir}/B1_convergencia.{ext}", dpi=300)
    plt.close(fig)

    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.8), gridspec_kw=dict(width_ratios=[1.1, 1]))
    im = axs[0].pcolormesh(RH, Z, np.log10(dens + 1e-6), shading="auto", cmap="viridis", vmin=-3, vmax=0)
    axs[0].plot([0], [0], "wo", ms=6); axs[0].plot([0], [1], "r*", ms=10)
    axs[0].text(0.06, -0.12, "$q_m$", color="w"); axs[0].text(0.06, 1.05, "$q$", color="r")
    axs[0].set_xlabel("$\\rho/d$"); axs[0].set_ylabel("$z/d$")
    axs[0].set_title("$\\log_{10}$ densidad de $|L_z|$: $\\rho^3/(R_1^3r^3)$")
    fig.colorbar(im, ax=axs[0])
    axs[1].semilogx(ds, Ld_gl, "o", ms=8, label="Gauss–Legendre por paneles")
    axs[1].semilogx(ds, Ld_q, "x", ms=8, color="k", label="quad adaptativo (dominio infinito)")
    axs[1].axhline(-1, color="r", ls="--", lw=1, label="analítico: $-1$")
    axs[1].set_ylim(-1.05, -0.95)
    axs[1].set_xlabel("separación $d$ (unidades arbitrarias)"); axs[1].set_ylabel("$L_z/g$")
    axs[1].set_title("Invariancia respecto a $d$"); axs[1].legend(fontsize=7)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(f"{figdir}/B2_densidad_invarianza.{ext}", dpi=300)
    plt.close(fig)
    return res


if __name__ == "__main__":
    import json, time
    t0 = time.time()
    out = main()
    print("tiempo", time.time() - t0)
    with open("resultados_B.json", "w") as f:
        json.dump(out, f, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o))
