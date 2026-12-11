"""Reproduce todos los resultados numéricos y figuras del proyecto (Fases 1.2 y 2).

Uso:  python run_all.py      (≈ 20 s en un portátil; genera figuras/*.png|pdf y resultados_*.json)
"""
import json, os, time
import dirac_numeros, sim_A_trayectoria, sim_B_momento_campo

def _ser(o):
    return o.tolist() if hasattr(o, "tolist") else float(o)

if __name__ == "__main__":
    os.makedirs("figuras", exist_ok=True)
    t0 = time.time()
    print("== Fase 1.2: números de Dirac =="); dirac_numeros.main()
    print("\n== Simulación A =="); a = sim_A_trayectoria.main("figuras")
    json.dump(a, open("resultados_A.json", "w"), indent=1, default=_ser)
    print("\n== Simulación B =="); b = sim_B_momento_campo.main("figuras")
    json.dump(b, open("resultados_B.json", "w"), indent=1, default=_ser)
    print(f"\nListo en {time.time() - t0:.1f} s")
