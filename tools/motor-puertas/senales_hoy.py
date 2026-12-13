"""Senales de hoy - v1.1 (13-dic-2026)

Dice que tickers dan senal de las puertas A, B, C o D en una fecha, usando solo
los datos hasta esa fecha (sin mirar el futuro). Usa las mismas funciones de
senal que motor_puertas.py; no las modifica.

Salida: ticker;puerta;fecha;cierre;ATR14;stop   (stop = cierre - 2,5 x ATR14)

Puerta B: solo se evalua si la fecha es la ultima sesion de su semana. La senal
se da al cierre de esa semana. (En el backtest, la misma senal aparece el primer
dia de la semana siguiente y la compra es al dia siguiente de ese dia.)

B AL BORDE (v1.1, opcional, --borde): avisa de la B que esta a menos de
--margen-borde (por defecto 0,0075 = 0,75 %) de pasar o de fallar. Solo mira la
4.a condicion (cuerpo minimo de la semana frente a la linea de hace 2 semanas);
las otras tres deben cumplirse y la semana anterior no puede haber dado B.
Sirve para los casos como TFPM (11-dic-2026): TV da B y el motor no, por 0,2 $.
Sin --borde la salida es la misma que en la v1.0. No cambia las senales ni el
registro: es solo un aviso para confirmar en TV.

Ejemplo:
  python3 senales_hoy.py --datos datos/ --etf VGT VHT --acciones JPM
  python3 senales_hoy.py --datos datos/ --etf VGT --fecha 2026-10-27 --csv hoy.csv
"""
import argparse
import datetime as dt
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motor_puertas import Valor, cargar, semanal, linea_atr, ruta_ticker, SENAL

VERSION = '1.1'
CABECERA = 'ticker;puerta;fecha;cierre;ATR14;stop'
CABECERA_BORDE = 'ticker;puerta;fecha;cierre;cuerpo_min;linea_ref;distancia_pct;estado'


def _semana(fecha):
    return dt.date.fromisoformat(fecha).isocalendar()[:2]


def ultima_de_semana(fechas, i):
    """True si la sesion i es la ultima de su semana. Si es la ultima fila del
    CSV, solo se acepta si es viernes (la semana no se da por cerrada antes)."""
    if i + 1 < len(fechas):
        return _semana(fechas[i + 1]) != _semana(fechas[i])
    return dt.date.fromisoformat(fechas[i]).weekday() == 4


def senal_B_cierre_semana(V):
    """Condicion de la puerta B con la semana que termina en la ultima fila de V.
    Misma regla que Valor.senal_B (ADR-0002), pero con la semana actual ya cerrada:
    B = cond(semana actual) y no cond(semana anterior)."""
    ks, (wo, wh, wl, wc) = semanal(V.d, V.o, V.h, V.l, V.c)
    ln = linea_atr(wh, wl, wc, 1.5)

    def cond(w):
        if w - 2 < 0 or ln[w - 2] == 0:
            return False
        return (wc[w - 2] <= ln[w - 2] and wc[w - 1] > ln[w - 1] and wc[w] > ln[w]
                and min(wo[w], wc[w]) > ln[w - 2])
    k = len(ks) - 1
    return cond(k) and not cond(k - 1)


def borde_B(V, margen):
    """B al borde (v1.1). Devuelve None o (cuerpo_min, linea_ref, distancia, estado).
    Exige las condiciones 1-3 de la semana actual y que la semana anterior no diera B.
    distancia = (cuerpo_min - linea de hace 2 semanas) / esa linea. estado: PASA si
    distancia > 0 (el motor da B, por poco) o FALLA si <= 0 (el motor no da B, por poco)."""
    ks, (wo, wh, wl, wc) = semanal(V.d, V.o, V.h, V.l, V.c)
    ln = linea_atr(wh, wl, wc, 1.5)
    k = len(ks) - 1
    if k - 2 < 0 or ln[k - 2] == 0:
        return None
    if not (wc[k - 2] <= ln[k - 2] and wc[k - 1] > ln[k - 1] and wc[k] > ln[k]):
        return None
    if k - 3 >= 0 and ln[k - 3] != 0 and (wc[k - 3] <= ln[k - 3] and wc[k - 2] > ln[k - 2]
            and wc[k - 1] > ln[k - 1] and min(wo[k - 1], wc[k - 1]) > ln[k - 3]):
        return None   # la semana anterior ya cumplia: no es una B nueva
    cuerpo = min(wo[k], wc[k])
    dist = (cuerpo - ln[k - 2]) / ln[k - 2]
    if abs(dist) > margen:
        return None
    return cuerpo, ln[k - 2], dist, ('PASA' if cuerpo > ln[k - 2] else 'FALLA')


def valor_hasta(ruta, es_etf, fecha):
    """Carga el ticker solo con las sesiones <= fecha (copia temporal del CSV)."""
    d, o, h, l, c, v = cargar(ruta)
    n = sum(1 for x in d if x <= fecha)
    if n == 0:
        return None
    with tempfile.NamedTemporaryFile('w', suffix='.csv', delete=False) as fh:
        for i in range(n):
            fh.write(f'{d[i]};{o[i]};{h[i]};{l[i]};{c[i]};{v[i]}\n')
        tmp = fh.name
    try:
        return Valor(tmp, es_etf)
    finally:
        os.remove(tmp)


def senales(ruta, es_etf, fecha=None, puertas='ABCD'):
    """Devuelve (fecha usada, lista de filas [puerta, cierre, atr, stop]) o (None, aviso)."""
    d = cargar(ruta)[0]
    if not d:
        return None, 'CSV vacio'
    fecha = fecha or d[-1]
    if fecha not in d:
        return None, f'sin sesion el {fecha}'
    V = valor_hasta(ruta, es_etf, fecha)
    i = V.n - 1
    out = []
    for p in puertas:
        if p == 'B':
            if not ultima_de_semana(d, d.index(fecha)):
                continue
            ok = senal_B_cierre_semana(V)
        else:
            ok = getattr(V, SENAL[p])()[i]
        if ok:
            c, a = V.c[i], V.atrD[i]
            out.append([p, c, a, c - 2.5 * a])
    return fecha, out


def main():
    ap = argparse.ArgumentParser(description=f'Senales de hoy v{VERSION}')
    ap.add_argument('--datos', required=True, help='carpeta con un CSV por ticker (TICKER.csv)')
    ap.add_argument('--etf', nargs='*', default=[], help='tickers ETF (esETF = 1)')
    ap.add_argument('--acciones', nargs='*', default=[], help='tickers de acciones (esETF = 0)')
    ap.add_argument('--fecha', help='YYYY-MM-DD; por defecto la ultima sesion de cada CSV')
    ap.add_argument('--puertas', default='ABCD')
    ap.add_argument('--csv', help='guardar las senales en este CSV')
    ap.add_argument('--borde', action='store_true', help='avisar de la B al borde (v1.1)')
    ap.add_argument('--margen-borde', type=float, default=0.0075,
                    help='distancia maxima a la linea para la B al borde (0,0075 = 0,75 %%)')
    ap.add_argument('--csv-borde', help='guardar la B al borde en este CSV')
    a = ap.parse_args()

    filas = []
    bordes = []
    for tks, es_etf in ((a.etf, 1), (a.acciones, 0)):
        for t in tks:
            ruta = ruta_ticker(a.datos, t)
            if not os.path.exists(ruta):
                print(f'AVISO: falta {ruta}; se omite {t}')
                continue
            fecha, res = senales(ruta, es_etf, a.fecha, a.puertas)
            if fecha is None:
                print(f'AVISO: {t}: {res}')
                continue
            for p, c, atr14, stop in res:
                filas.append(f'{t};{p};{fecha};{c:.2f};{atr14:.2f};{stop:.2f}')
            if a.borde and 'B' in a.puertas:
                d = cargar(ruta)[0]
                if ultima_de_semana(d, d.index(fecha)):
                    V = valor_hasta(ruta, es_etf, fecha)
                    b = borde_B(V, a.margen_borde)
                    if b:
                        bordes.append(f'{t};B;{fecha};{V.c[-1]:.2f};{b[0]:.2f};{b[1]:.2f};{b[2]*100:.2f};{b[3]}')

    if filas:
        print(CABECERA)
        print('\n'.join(filas))
    else:
        print('Sin senales en la fecha indicada.')
    if a.borde:
        if bordes:
            print('B AL BORDE (confirmala en TV):')
            print(CABECERA_BORDE)
            print('\n'.join(bordes))
        else:
            print('Sin B al borde.')
        if a.csv_borde:
            with open(a.csv_borde, 'w') as fh:
                fh.write(CABECERA_BORDE + '\n' + ''.join(b + '\n' for b in bordes))
            print(f'Guardado: {a.csv_borde}')
    if a.csv:
        with open(a.csv, 'w') as fh:
            fh.write(CABECERA + '\n' + ''.join(f + '\n' for f in filas))
        print(f'Guardado: {a.csv}')


if __name__ == '__main__':
    main()
