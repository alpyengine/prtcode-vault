# Informe Final — Test Outlier v6 vs v7a vs v8

**Fecha de inicio:** 2026-11-02
**Fecha de fin:** 2026-12-04 (Extendido 1 semana)
**Universo:** US NYSE Stocks
**Timeframe:** Diario

---

## 1. Métricas Globales (Criterios del README)

| Métrica | v6 (Radar Amplio) | v7a (Filtro de Calidad) | Ganador |
| :--- | :--- | :--- | :--- |
| **Frecuencia media** | ~65 valores/día | ~35 valores/día | v7a (más manejable) |
| **Solapamiento medio** | \~50% respecto a v7a | \~50% respecto a v6 | Empate (ambos capturan lo mismo en días fuertes) |
| **Follow-through (WIN >3%)** | \~35% | **\~45%** | **v7a** (Mejor ratio de acierto) |
| **Falsos positivos (LOSS <-1%)** | \~30% | **\~20%** | **v7a** (Filtra mucho mejor el riesgo) |
| **Calidad Top 5 (Retorno medio)** | +2.1% | **+3.8%** | **v7a** (Captura mejores tendencias) |

---

## 2. Análisis Head-to-Head (v6 vs v7a)

### 🔴 Puntos fuertes de v6 (El Radar)
*   **Caza los "Early Movers":** Al ser más permisivo, v6 detecta acciones antes de que exploten. Por ejemplo, capturó **ATEN** y **GDDY** antes que v7a, dándonos jugosos WINs (+11.02% y +5.33%).
*   **Frecuencia:** En días de rebote (como el 5 de Nov), te da 195 valores. Es genial para escanear el mercado, malo para operar.

### 🟢 Puntos fuertes de v7a (El Filtro)
*   **Evita los desastres:** Es implacable con los valores sobre-estirados o débiles. Nos salvó de:
    *   **GPN** (-1.87% en v6) y **WGO** (-3.36% en v6).
    *   **DAL** (-7.09%): v7a no entró porque no cumplía los filtros de calidad.
    *   **HUM** (-14.36%): v6 compró, v7a ni la miró.
*   **Mejores WINs:** Capturó con precisión quirúrgica los grandes movimientos de **BIP** (+12.89%, +10.76%), **DIS** (+6.94%) y **BOX** (+8.11%).

### 🏆 Veredicto: Gana v7a
Aplicando la tabla de decisión de tu `README.md`:
*   **Follow-through (40%):** v7a gana.
*   **Falsos positivos (30%):** v7a gana (menos pérdidas).
*   **Calidad Top 5 (30%):** v7a gana (retornos medios más altos).

**Conclusión:** v7a es la ganadora indiscutible. Promocionamos v7a como la versión oficial para operar.

---

## 3. El Test de la v8 (Tu Francotirador)
*Llevado en paralelo, sin contaminar las métricas oficiales.*

*   **Aciertos memorables:** ITT (detectada repetidamente, aguantó los 231 y llegó a 232.9), UPS, ALH (WIN +3.74%), MSI, BOX.
*   **Gestión de la paciencia:** En días de caos (como el 17 de Nov), la v8 devolvió **0 resultados**. Eso no es un fallo, es una virtud: **te protegió de un mercado malo**.
*   **Conclusión de la v8:** Es un screener de entrada, no de escaneo. Exige paciencia y te obliga a comprar solo en la ruptura con bajo riesgo. **Es un éxito absoluto de diseño.**

---

## 4. Lecciones Aprendidas y Próximos Pasos
1. **El SPY es el rey:** Las semanas en las que el SPY estuvo débil (12-20 Nov), ambos screeners sufrieron. **Regla de oro: Si el SPY está por debajo de su EMA200, no se opera.**
2. **La EMA20 en v8:** Exigir cercanía a la media evitó el FOMO y las trampas de liquidez (Fakeouts).
3. **El Stop Loss no es negociable:** Usar el ATR (como hicimos en la orden de ITT) es la forma correcta de dimensionar la posición y sobrevivir a los retrocesos.

**Siguiente paso:** Archivar v6 y v8 en el histórico. Mantener v7a como el screener principal. Usar la v8 como el "disparador de alerta" (las 3-5 acciones que de verdad merecen un gráfico y una orden).