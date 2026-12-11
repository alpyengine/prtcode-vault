# 🏆 Informe Final — Test Outlier (v6 vs v7a vs v8)

**Fecha de inicio:** 2026-11-02
**Fecha de cierre definitivo:** 2026-12-11 (22 sesiones bursátiles)
**Universo:** US NYSE Stocks
**Timeframe:** Diario

---

## 1. Veredicto Oficial
Tras 22 días de test, 3 semanas de seguimiento y la evaluación de más de 150 señales a 5 días, el ganador indiscutible es **v7a**. 

El filtro de calidad (ADX>25, RSI>60, DollarVol>10M, Dist EMA50<15%) ha demostrado ser matemáticamente superior a v6 a la hora de proteger el capital y capturar tendencias reales.

---

## 2. Análisis Comparativo (v6 vs v7a)

| Métrica | v6 (El Radar) | v7a (El Ganador) | Conclusión |
| :--- | :--- | :--- | :--- |
| **Frecuencia** | ~80 valores/día | ~35 valores/día | v7a es mucho más operativo. |
| **Aciertos (WIN)** | ~35% | **~50%** | v7a tiene mayor precisión. |
| **Falsos Positivos** | Alto (más LOSS) | **Bajo** | v7a filtra el ruido. |
| **Calidad Top 5** | Media (+1.8%) | **Alta (+3.5%)** | v7a captura mejores tendencias. |

### 🛡️ Los "Salvamentos" de v7a (Filtro Anti-Desastres)
La mayor virtud de v7a no fue solo acertar, sino **evitar pérdidas masivas** que v6 sí compró:
*   **HUM:** v6 entró (-14.36% LOSS). v7a la filtró.
*   **DAL:** v6 entró (-7.09% LOSS). v7a la filtró por falta de calidad.
*   **GPN:** v6 entró (-1.87% LOSS). v7a la filtró.
*   **TEVA:** v6 perdió (-11.96%). v7a la filtró.

### 🚀 Los "Aciertos" de v7a (Caza Mayor)
*   **CLX:** +9.56%
*   **BIP:** +12.89% (y posteriores +10.76%)
*   **DIS:** +6.94%
*   **BOX:** +8.11%
*   **CALY:** +7.89%

---

## 3. El Test de la v8 (Tu Francotirador)

La v8 ha demostrado ser el arma definitiva para el *timing*. Al exigir 3 días de repetición y cercanía a la EMA20, se comportó como un reloj suizo:

*   **Selectividad Extrema:** Daba de 0 a 5 valores al día. En días de caos del mercado (ej. 17 de Nov o 2 de Dic), devolvió 0 resultados. **Esto es una virtud, no un fallo: te protegió del mercado.**
*   **Precisión:** Capturó los movimientos más limpios del mercado (ITT, UPS, MSX, BOX).
*   **El caso ITT:** La repetición de ITT en la v8 durante 3 días consecutivos nos avisó de una ruptura inminente, permitiendo una entrada con el Stop Loss muy ajustado en la EMA20.

---

## 4. Lecciones Aprendidas (Para tu operativa real)

1.  **El SPY es el jefe:** Cuando el SPY (S&P 500) estuvo débil o por debajo de su EMA50/200, los screeners fallaron más. **Regla inquebrantable:** Si el SPY está por debajo de su EMA200, no se opera.
2.  **La paciencia es rentable:** Comprar en el Top 1 de la lista de v6 (las que más han subido) es una trampa (FOMO). Esperar el *Retest* en la v8 (cerca de la EMA20) reduce el riesgo drásticamente.
3.  **El ATR es el escudo:** Usar el ATR diario (1.5x o 2x) para el Stop Loss nos permite sobrevivir a la volatilidad normal del mercado sin que nos saquen por ruido.
4.  **El ratio 1:3:** Para conseguir rentabilidad a largo plazo, no necesitas acertar siempre. Con un ratio de 1:3 (arriesgas 1 para ganar 3) y un 40% de acierto, eres rentable.

---

## 5. Próximos Pasos
- **v7a** se establece como el generador de watchlist diario.
- **v8** se establece como el disparador de entrada (Alertas y Retest).
- **v6** queda archivado para consulta macro.
- **Documentación:** Usar el `flujo_operativo.md` como manual diario de trading.

*Fin del test oficial. El sistema queda validado y listo para ser aplicado con capital real.*