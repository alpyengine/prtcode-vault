<!-- ADR-0005 · v1.0 · 2026-12-03 -->

# ADR-0005 — scanner-atr-trailing: solo la pérdida del muro

- **Estado:** Aceptada
- **Fecha:** 2026-12-03
- **Afecta a:** `scanner-atr-trailing` v1.3
- **Sustituye:** ADR-0002 (señal 1)

## Contexto

Las señales 1, 2 y 3 repiten lo que ya hacen las puertas B, A y C. La 2 y la 3 además las contradicen (problema 8 de la guía). Solo la 4, "pérdida del muro", se usa: sobre la cartera.

## Decisión

- El scanner conserva solo la señal 4, sin cambios en su lógica. `Senal` = 1.
- Columnas: `Senal`, `DistMuro`, `Dist52W`.
- Se quita `Stop`: el stop real es fijo (cierre del día de la señal − 2,5 × ATR14), no una línea.
- `isETF` queda comentado: sin línea diaria no se usa, y PRT no admite variables sin usar.
- Se elimina la versión de 6 columnas.

## Consecuencias

- Una sola copia en ProRealTime para ETF y acciones.
- `scanner-atr-trailing-debug.prs` no cambia y sigue con la lógica v1.2.
- El código anterior queda en el tag `scanner-atr-trailing-prt/v1.2.0`.
