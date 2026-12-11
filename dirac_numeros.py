"""Fase 1.2 -- Numeros de la condicion de cuantizacion de Dirac (unidades SI).

Condicion:  mu0 q q_m / (4 pi) = n hbar / 2   =>   q_m = n * 2 pi hbar / (mu0 q) = n h / (mu0 q)
Con q = e (n = 1): q_m,min = h / (mu0 e)   [A m]
Cociente de fuerzas a igual distancia:
    F_mm / F_ee = (mu0 q_m^2 / 4pi) / (e^2 / 4pi eps0) = (q_m / (e c))^2 = 1 / (4 alpha^2)
"""
from scipy import constants as C

def main():
    e, h, hbar, mu0, eps0, c, alpha = (C.e, C.h, C.hbar, C.mu_0, C.epsilon_0, C.c, C.alpha)
    qm = 2 * 3.141592653589793 * hbar / (mu0 * e)      # = h/(mu0 e)
    ratio = mu0 * eps0 * qm**2 / e**2
    out = {
        "q_m_min [A m]": qm,
        "q_m_min (= h/(mu0 e)) check": h / (mu0 * e),
        "q_m_min / (e c)  (= 1/(2 alpha))": qm / (e * c),
        "1/(2 alpha)": 1 / (2 * alpha),
        "F_mm/F_ee": ratio,
        "1/(4 alpha^2)": 1 / (4 * alpha**2),
        "flux h/e [Wb] (mu0 q_m_min)": mu0 * qm,
    }
    for k, v in out.items():
        print(f"{k:38s} = {v:.6e}")
    return out

if __name__ == "__main__":
    main()
