# ITEA 4.1 (O*NET 30.2) frente a 4.2 (O*NET 31.0): K, E y OAXI-EU

Construido el 25-11-2026 con `scripts/grading/build_v41.py --tag v42` sobre `data/external/db_31_0_csv` (SHA-256 `55033fc6…`). Mismo método, semilla (20261023), κ = 0,40 y 1.000 extracciones de Monte Carlo que en la 4.1. Solo cambia la fuente.

## Tareas y capas
- Tareas: 18.796 → 18.838 (18.704 comunes con texto idéntico; 92 quitadas; 134 nuevas).
- **K1/E1 (capa estructural):** las 41 GWA y sus puntuaciones son idénticas. K1 cambia en el 6,3 % de las tareas comunes porque cambian sus enlaces a DWA (352 enlaces nuevos y 115 quitados).
- **K2/E2 (semántica):** idénticas en las tareas comunes (diferencia máxima 0,0001).
- **K3/E3 (anclas NLI):** se reutilizaron las puntuaciones de 18.705 textos sin cambios y se calcularon 133 textos nuevos (uno de los 134 repite un texto existente). Una muestra de 64 tareas reutilizadas, recalculada, da una diferencia máxima de 0,004 en los logits. Como en la 4.1, K3 y E3 no entran en el índice: no superan H17 (r = 0,096 < 0,10) ni H14 (r = −0,072).
- **Componentes del índice:** los mismos que en la 4.1 (K = K1 + K2; E = E1 + E2), elegidos por la misma regla.

## Hipótesis registradas
| | 4.1 | 4.2 |
|---|---|---|
| H18: E frente a Eloundou (r) | 0,454 | 0,450 |
| H19: K frente a analítico no rutinario, neto de Job Zone (r) | 0,258 | 0,233 |
| H20: banda mediana del rango (p5–p95) | 65,5 | 64,5 |
| Convergencia con JRC145832 (Spearman, 127 ISCO-3; no independiente) | 0,816 | 0,815 |

Las tres hipótesis se siguen cumpliendo.

## Índice por ocupación (428 grupos ISCO-08)
- Correlación de Spearman 4.1–4.2: OAXI-EU 0,998; K 0,997; E 0,998.
- Por tarea (18.704 comunes): K ρ = 0,988; E ρ = 0,995.
- Cambio de puesto: mediana 2, percentil 90 8; 13 grupos cambian más de 20 puestos (máximo 57, ISCO 7313). El 94,4 % de los valores de la 4.2 cae dentro de la banda de Monte Carlo (p5–p95) de la 4.1.
- De los 20 primeros puestos, coinciden 19.

## Qué no demuestra
Que el índice sea estable al cambiar de versión dice que el cambio de fuente no altera los resultados; no añade validez nueva. Los 13 grupos que se mueven más de 20 puestos se deben revisar uno por uno antes de publicar. Son de dos clases: científico-técnicos (2111, 2113, 2142, 2145, 2149, 2161, que bajan) y manuales o elementales (7234, 7313, 7544, 8157, 9331, 9332, 9623). Casi todos dependen de 1–3 ocupaciones SOC (2149 de 13). La causa probable es el cambio de enlaces DWA o de tareas en esas ocupaciones, pero **no está comprobada** grupo a grupo.

## Diagnóstico de los 13 grupos que cambian más de 20 puestos (25-11-2026)
Detalle por ocupación O\*NET-SOC en `DIAGNOSTICO_13_grupos_ISCO.txt`. Ningún cambio se debe a un error del código: todos salen de cambios oficiales de O\*NET 31.0, de dos tipos.

**A. Cambios de tareas o enlaces en la propia ocupación (encuesta actualizada).** 8 grupos:
| ISCO | Puesto 4.1 → 4.2 | Ocupación O\*NET que cambia |
|---|---|---|
| 2111 | 33 → 56 | 19-2012.00 (físicos): +6 tareas, +18 enlaces DWA |
| 7234 | 375 → 345 | 49-3091.00: +4 tareas, +10 enlaces |
| 7313 | 296 → 353 | 51-9071.06: +8 tareas, +19 enlaces |
| 7544 | 328 → 291 | 37-3012.00: +2 tareas; 37-2021.00: +1 |
| 8157 | 371 → 403 | 51-6011.00: +9 tareas, +21 enlaces |
| 9331 | 327 → 295 | 53-6032.00: −7 tareas; 43-5021.00: −1 +2 |
| 9332 | 363 → 314 | 53-6032.00: −7 tareas (única ocupación del grupo) |
| 9623 | 249 → 271 | 43-5041.00: +3 tareas, +8 enlaces |

**B. Reasignación oficial de actividades a otra GWA.** O\*NET 31.0 mueve 17 actividades intermedias (IWA), es decir 117 DWA, a otra actividad general (GWA); los nombres de IWA, DWA y GWA no cambian. Como K1 se calcula por GWA, K1 cambia en 1.176 tareas comunes. Las que más pesan son las de diseño de ingeniería («Design structures or facilities», «Develop technical specifications…», «Develop models…»), que pasan de *Thinking Creatively* / *Developing Objectives and Strategies* (K_GWA = 1,0) a *Drafting, Laying Out, and Specifying Technical Devices* (K_GWA = 0,56). Afecta a 5 grupos sin cambios en sus tareas: 2113, 2142, 2145, 2149 y 2161 (y en parte a 2111).

**Prueba de sensibilidad** (31.0 completa con la asignación IWA→GWA de la 30.2; 50 extracciones, el valor central no depende de ellas): ρ con la 4.1 = 0,9988; mediana del cambio de puesto 1, percentil 90 5; 9 grupos cambian más de 20 puestos (2111, 2642, 7234, 7313, 7544, 8157, 9331, 9332, 9623). Los cinco de ingeniería desaparecen: el tipo B los explica por completo.

**Lectura.** K1 depende de la GWA a la que O\*NET asigna cada actividad, no solo del contenido de la tarea. Una reorganización de la taxonomía puede mover K sin que cambie el trabajo. Es una limitación del componente estructural que se debe declarar.
