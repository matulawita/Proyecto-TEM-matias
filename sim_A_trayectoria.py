"""Simulacion A -- Carga puntual en el campo de un monopolo magnetico fijo.

Unidades adimensionales: m = r0 = v0 = 1. La ecuacion  m dv/dt = q v x B  con
B = (mu0 q_m / 4 pi) r_hat / r^2 queda

        dv/dt = kappa * v x r / r^3 ,   kappa = mu0 q q_m / (4 pi m r0 v0).

Semilla N = 15:  kappa = 0.5 + N/100 = 0.65,  theta0 = 30 + N/2 = 37.5 grados
(angulo entre v0 y r_hat0).

Magnitudes verificadas:
  * |v|                     (conservada: la fuerza magnetica no hace trabajo)
  * J = r x v - kappa r_hat (conservado)
  * L = r x v               (NO conservado)
  * r(t)^2 = 1 + 2 cos(theta0) t + t^2  (solucion exacta de la parte radial)
  * Cono: r_hat . J_hat = -kappa/|J|  =>  semiangulo alpha alrededor de -J:
          cos(alpha) = kappa / |J|,  |J|^2 = sin^2(theta0) + kappa^2.
"""
import numpy as np
from scipy.integrate import solve_ivp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N_SEED = 15
KAPPA = 0.5 + N_SEED / 100
THETA0 = np.deg2rad(30 + N_SEED / 2)
T_END = 40.0


def rhs(t, y, kappa=KAPPA):
    r, v = y[:3], y[3:]
    rn = np.linalg.norm(r)
    return np.concatenate([v, kappa * np.cross(v, r) / rn**3])


def initial_state(theta0=THETA0):
    r0 = np.array([1.0, 0.0, 0.0])
    v0 = np.array([np.cos(theta0), np.sin(theta0), 0.0])
    return np.concatenate([r0, v0])


def invariants(sol_y, kappa=KAPPA):
    r, v = sol_y[:3].T, sol_y[3:].T
    rn = np.linalg.norm(r, axis=1)
    L = np.cross(r, v)
    J = L - kappa * r / rn[:, None]
    return r, v, rn, L, J


def integrate(rtol=1e-12, atol=1e-12, method="DOP853", t_eval=None):
    return solve_ivp(rhs, (0, T_END), initial_state(), method=method,
                     rtol=rtol, atol=atol, t_eval=t_eval, dense_output=False)


def analytic():
    L0 = np.sin(THETA0)
    Jmag = np.hypot(L0, KAPPA)
    alpha = np.arccos(KAPPA / Jmag)
    y0 = initial_state()
    r0, v0 = y0[:3], y0[3:]
    J0 = np.cross(r0, v0) - KAPPA * r0
    return Jmag, alpha, J0


def main(figdir="figuras"):
    t_eval = np.linspace(0, T_END, 4001)
    sol = integrate(t_eval=t_eval)
    r, v, rn, L, J = invariants(sol.y)
    Jmag, alpha, J0 = analytic()

    # --- verificaciones -------------------------------------------------------
    err_v = np.max(np.abs(np.linalg.norm(v, axis=1) - 1))
    err_J = np.max(np.linalg.norm(J - J0, axis=1))
    var_L = np.max(np.linalg.norm(L - L[0], axis=1))
    err_r = np.max(np.abs(rn**2 - (1 + 2 * np.cos(THETA0) * sol.t + sol.t**2)))
    rhat = r / rn[:, None]
    cos_cone = rhat @ (-J0 / Jmag)
    err_cone = np.max(np.abs(cos_cone - np.cos(alpha)))
    res = dict(kappa=KAPPA, theta0_deg=np.rad2deg(THETA0), Jmag=Jmag,
               J0=J0, alpha_deg=np.rad2deg(alpha), err_v=err_v, err_J=err_J,
               var_L=var_L, err_r2=err_r, err_cone=err_cone)
    for k, val in res.items():
        print(f"{k:12s} = {val}")

    # --- Figura 1: trayectoria + cono ------------------------------------------
    axis = -J0 / Jmag                          # eje del cono (vertice en el monopolo)
    e1 = np.cross(axis, [0, 0, 1.0]); e1 /= np.linalg.norm(e1)
    e2 = np.cross(axis, e1)
    s = np.linspace(0, 3.0, 30)
    ph = np.linspace(0, 2 * np.pi, 90)
    S, PH = np.meshgrid(s, ph)
    gen = (np.cos(alpha) * axis[:, None, None]
           + np.sin(alpha) * (np.cos(PH)[None] * e1[:, None, None] + np.sin(PH)[None] * e2[:, None, None]))
    X, Y, Z = S * gen[0], S * gen[1], S * gen[2]

    # tramo cercano al monopolo: integramos hacia atras y adelante y cortamos en r <= 3
    sb = solve_ivp(rhs, (0, -6), initial_state(), method="DOP853", rtol=1e-12, atol=1e-12,
                   t_eval=np.linspace(0, -6, 1500))
    sf = solve_ivp(rhs, (0, 6), initial_state(), method="DOP853", rtol=1e-12, atol=1e-12,
                   t_eval=np.linspace(0, 6, 1500))
    rp = np.vstack([sb.y[:3].T[::-1], sf.y[:3].T[1:]])
    rp = rp[np.linalg.norm(rp, axis=1) <= 3.0]
    with plt.rc_context({"font.size": 9}):
        fig = plt.figure(figsize=(5.4, 4.3))
        ax = fig.add_subplot(111, projection="3d")
        ax.plot_surface(X, Y, Z, alpha=0.15, color="tab:blue", linewidth=0)
        for k in range(0, 90, 10):                       # generatrices del cono
            ax.plot(X[k], Y[k], Z[k], color="tab:blue", lw=0.4, alpha=0.5)
        for j in (10, 20, 29):                           # circulos de nivel
            ax.plot(X[:, j], Y[:, j], Z[:, j], color="tab:blue", lw=0.4, alpha=0.5)
        ax.plot(*rp.T, color="tab:red", lw=1.8, label="trayectoria numérica")
        ax.scatter(0, 0, 0, color="k", s=25, label="monopolo $q_m$")
        ax.scatter(*r[0], color="tab:green", s=20, label="$\\mathbf{r}_0$")
        ax.quiver(0, 0, 0, *(1.6 * J0 / Jmag), color="tab:purple", lw=2,
                  label="$\\hat{\\mathbf{J}}$ (eje del cono: $-\\hat{\\mathbf{J}}$)")
        lim = 2.6
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_zlim(-lim, lim)
        ax.set_xlabel("$x/r_0$", labelpad=-4); ax.set_ylabel("$y/r_0$", labelpad=-4)
        ax.set_zlabel("$z/r_0$", labelpad=-4)
        ax.tick_params(pad=-2)
        ax.set_box_aspect((1.3, 1, 0.8), zoom=1.1)
        ax.view_init(elev=10, azim=-105)
        ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), fontsize=7.5, framealpha=0.9)
        fig.subplots_adjust(left=0, right=0.97, bottom=0.02, top=0.95)
        for ext in ("png", "pdf"):
            fig.savefig(f"{figdir}/A1_trayectoria_cono.{ext}", dpi=300, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)
        # los ejes 3D dejan margen blanco aunque se use bbox_inches="tight": se recorta el PNG
        from PIL import Image, ImageChops
        im = Image.open(f"{figdir}/A1_trayectoria_cono.png").convert("RGB")
        box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
        im.crop((max(box[0] - 15, 0), max(box[1] - 15, 0), box[2] + 15, box[3] + 15)).save(
            f"{figdir}/A1_trayectoria_cono.png", dpi=(300, 300))

    # --- Figura 2: conservacion vs tiempo -------------------------------------
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.4))
    axs[0].plot(sol.t, L[:, 0], label="$L_x$"); axs[0].plot(sol.t, L[:, 1], label="$L_y$")
    axs[0].plot(sol.t, L[:, 2], label="$L_z$")
    for i, c in enumerate(["C0", "C1", "C2"]):
        axs[0].plot(sol.t, J[:, i], c + "--", lw=1)
    axs[0].set_xlabel("t ($r_0/v_0$)"); axs[0].set_title("$m\\mathbf{r}\\times\\mathbf{v}$ (sólido) vs $\\mathbf{J}$ (discontinuo)")
    axs[0].plot([], [], "k--", lw=1, label="$\\mathbf{J}$")
    axs[0].legend(fontsize=8, ncol=4, loc="center", bbox_to_anchor=(0.55, 0.24))
    k0 = 1                                        # en t = 0 los errores son 0 exacto: se omite
    axs[1].semilogy(sol.t[k0:], np.abs(np.linalg.norm(v, axis=1) - 1)[k0:], label="$||\\mathbf{v}|-1|$")
    axs[1].semilogy(sol.t[k0:], np.linalg.norm(J - J0, axis=1)[k0:], label="$|\\mathbf{J}-\\mathbf{J}_0|$")
    axs[1].semilogy(sol.t[k0:], np.abs(cos_cone - np.cos(alpha))[k0:], label="desvío del cono")
    axs[1].set_ylim(1e-16, 1e-10)
    axs[1].set_xlabel("t ($r_0/v_0$)"); axs[1].set_title("errores (DOP853, rtol=atol=$10^{-12}$)")
    axs[1].legend(fontsize=8)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(f"{figdir}/A2_conservacion.{ext}", dpi=300)
    plt.close(fig)

    # --- Figura 3: estudio de convergencia ------------------------------------
    tols = np.logspace(-3, -13, 11)
    conv = {}
    for method in ("RK45", "DOP853"):
        ev, eJ, nf = [], [], []
        for tol in tols:
            s_ = integrate(rtol=tol, atol=tol, method=method)
            _, v_, _, _, J_ = invariants(s_.y)
            ev.append(np.max(np.abs(np.linalg.norm(v_, axis=1) - 1)))
            eJ.append(np.max(np.linalg.norm(J_ - J0, axis=1)))
            nf.append(s_.nfev)
        conv[method] = (np.array(ev), np.array(eJ), np.array(nf))
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.4))
    for method, mk in (("RK45", "o-"), ("DOP853", "s-")):
        ev, eJ, nf = conv[method]
        axs[0].loglog(tols, ev, mk, label=f"{method}: $|\\mathbf{{v}}|$")
        axs[0].loglog(tols, eJ, mk, mfc="none", label=f"{method}: $\\mathbf{{J}}$")
        axs[1].loglog(nf, eJ, mk, label=method)
    axs[0].loglog(tols, tols * 10, "k:", lw=1, label="$\\propto$ tol")
    axs[0].set_xlabel("rtol = atol"); axs[0].set_ylabel("error máx. en $t\\in[0,40]$")
    axs[0].invert_xaxis(); axs[0].legend(fontsize=7)
    axs[1].set_xlabel("evaluaciones de la función"); axs[1].set_ylabel("$\\max|\\mathbf{J}-\\mathbf{J}_0|$")
    axs[1].legend(fontsize=8)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(f"{figdir}/A3_convergencia.{ext}", dpi=300)
    plt.close(fig)
    res["conv"] = {m: dict(tol=tols.tolist(), err_v=c[0].tolist(), err_J=c[1].tolist(), nfev=c[2].tolist())
                   for m, c in conv.items()}
    return res


if __name__ == "__main__":
    import json
    out = main()
    with open("resultados_A.json", "w") as f:
        json.dump(out, f, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o))
