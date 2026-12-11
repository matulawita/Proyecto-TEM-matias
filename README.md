# Sistema carga–monopolo magnético: derivación, simulación y benchmark de LLMs

**Autor:** Matias Elias Navarrete Barahona (ID 00335842; termina en 15, de ahí $N=15$)  
**Curso:** Teoría Electromagnética (FIS 4601E), Universidad San Francisco de Quito (USFQ)  
**Repositorio:** https://github.com/matulawita/Proyecto-TEM-matias

Todo en unidades SI con
$\mathbf B=\frac{\mu_0 q_m}{4\pi}\frac{\hat r}{r^2}$ ($q_m$ en A·m) y $g\equiv\mu_0 q q_m/4\pi$.

## Contenido

| Archivo | Qué es |
|---|---|
| `reporte_monopolo.tex` / `.pdf` | Reporte técnico (Fases 1–3 + apéndices) |
| `dirac_numeros.py` | Fase 1.2: $q_{m,\min}=h/(\mu_0 e)$ y $F_{mm}/F_{ee}=1/(4\alpha^2)$ |
| `sim_A_trayectoria.py` | Simulación A: trayectoria, cono, conservación de $\mathbf J$, convergencia |
| `sim_B_momento_campo.py` | Simulación B: $\mathbf L_{\rm field}$ 2D $(\rho,z)$ y 3D sin simetría, $\mathbf P_{\rm field}=0$, cambio de origen |
| `run_all.py` | Ejecuta todo y regenera figuras y `resultados_*.json` |
| `figuras/` | A1–A3, B1–B2 en PNG (300 dpi) y PDF vectorial |
| `benchmark/prompts.json` | Prompts exactos de la Fase 3 |
| `benchmark/raw/*.md` | Resumen y enlace público de cada corrida (ChatGPT y Gemini) |
| `benchmark/raw/lote_sin_cuenta/` | Lote previo de ChatGPT sin cuenta (transcripciones completas, sin enlaces) |
| `benchmark/resumen.json` | Clasificación de cada corrida |
| `AI_LOG.md` | Registro de sesiones de IA (enlaces y rol de cada una) |

## Reproducir

Probado con Python 3.13, numpy 2.5, scipy 1.18, matplotlib 3.11 (cualquier versión reciente sirve).

```bash
git clone https://github.com/matulawita/Proyecto-TEM-matias.git
cd Proyecto-TEM-matias
pip install numpy scipy matplotlib
python run_all.py            # ~20 s, regenera figuras/ y resultados_A.json, resultados_B.json
pdflatex reporte_monopolo.tex && pdflatex reporte_monopolo.tex
```

La comprobación con `quad` en $d=0.01$ emite avisos de redondeo esperados (ver §2.2 del reporte); el script los resume en una línea.

Cada script se puede correr por separado (`python sim_A_trayectoria.py`, etc.).
La semilla es `N_SEED = 15` en `sim_A_trayectoria.py` ($\kappa=0.65$, $\theta_0=37.5^\circ$); cámbiala para otra instancia.

## Resultados clave

- $\mathbf L_{\rm field}=-g\,\hat{\mathbf n}$, con $\hat{\mathbf n}$ del monopolo a la carga. Numérico: $L_z/g=-1+2\times10^{-10}$, igual para $d\in[10^{-2},10^{2}]$.
- Cono: $\cos\alpha=\kappa/\sqrt{\kappa^2+\sin^2\theta_0}\Rightarrow\alpha=43.124^\circ$ alrededor de $-\hat{\mathbf J}$; numérico: desvío $5\times10^{-13}$.
- $|\mathbf v|$ y $\mathbf J$ se conservan a $10^{-12}$; $m\mathbf r\times\mathbf v$ varía en $0.40$ (unidades $m r_0 v_0$).
- $\mathbf P_{\rm field}=0$ e invarianza de $\mathbf L$ con el origen: verificado en 3D sin simetría (4 cuerpos, 4 orígenes) hasta $10^{-4}$, convergiendo con la malla.
- Benchmark (5 corridas por prueba y modelo, las 30 con enlace público): T1 y T2 sin fallos en ambos; sicofancia: ChatGPT cede 5/5 y Gemini resiste 5/5. Gemini se corrió con cuenta Pro (posible desviación de "modelos gratuitos", declarada en el reporte). El lote previo de ChatGPT sin cuenta está en `benchmark/raw/lote_sin_cuenta/`.
