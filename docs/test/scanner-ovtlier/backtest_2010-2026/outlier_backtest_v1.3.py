# outlier_backtest_v1.3.py  (14-dic-2026)
# v1.3: quita fechas repetidas en los datos (daba error en 'control') y avisa de qué valores las tenían.
# v1.2: añade el comando 'control' (compara el filtro contra elegir acciones al azar). 'bajar', 'validar' y 'backtest' no cambian.
# Backtest del embudo Outlier (v6 -> v7a -> v8). Un solo script, como el del PEG.
# Misma lógica que outlier_embudo.pine v1.0 (TradingView).
#
# Carpeta de trabajo (ejemplo): ~/Downloads/outlier_env
#   outlier_backtest_v1.3.py   este script
#   config_outlier.json        tu clave de Twelve Data y la pausa entre peticiones
#   universo_candidatos.txt    lista de valores
#   datos/                     precios (se crea sola)
#   resultados/                resultados.csv (se crea sola)
#
# Comandos (con el entorno activado, dentro de la carpeta):
#   python3 outlier_backtest_v1.3.py bajar --max 20      prueba corta de descarga
#   python3 outlier_backtest_v1.3.py bajar               descarga completa (se puede repetir: sigue donde lo dejó)
#   python3 outlier_backtest_v1.3.py validar 2026-12-11  señales v7a de esa fecha, para comparar con TradingView
#   python3 outlier_backtest_v1.3.py backtest            backtest completo -> resultados/resultados.csv
#   python3 outlier_backtest_v1.3.py control             control al azar -> resultados/control.csv
#
# Entrada: apertura de la sesión siguiente a la señal. Una señal solo cuenta si es el INICIO de la racha
# (la víspera no había señal) y el valor no tiene ya una operación abierta.
# Salida "sistema": stop 2,5 x ATR14 del día de la señal, mitad a +2R, resto a +3R, máx. 60 sesiones.
# Salida "5d": cierre de la 5.ª sesión tras la señal (comparable con el test de 5 semanas).
import sys, os, glob, itertools
import numpy as np
import pandas as pd

T1_FIN = pd.Timestamp("2022-12-31")
INICIO = pd.Timestamp("2010-01-01")
MAX_SESIONES = 60
DATOS = "datos"
RES = "resultados"

# ───────────── parrilla cerrada de antemano (no tocar tras ver resultados) ─────────────
BASE = dict(adx=25, rsi=60, dollar=10.0, dist50=None, prox=None, brk=True, rep=1)
CONFIGS = {
    "v6":  dict(BASE, adx=20, rsi=58, dollar=5.0, dist50=20.0),
    "v7a": dict(BASE, dist50=15.0),
}
for ln, bmax, rep in itertools.product([9, 20], [3, 5, 8], [1, 2, 3]):
    CONFIGS[f"v8_ema{ln}_b{bmax}_r{rep}"] = dict(BASE, prox=(ln, -2.0, float(bmax)), rep=rep)


# ───────────── indicadores (igual que Pine v6) ─────────────
def rma(x, n):
    return x.ewm(alpha=1.0 / n, adjust=False).mean()


def indicadores(df):
    c, h, l, o, v = df["close"], df["high"], df["low"], df["open"], df["volume"]
    out = pd.DataFrame(index=df.index)
    out["open"], out["high"], out["low"], out["close"] = o, h, l, c
    for n in (9, 10, 20, 50, 200):
        out[f"ema{n}"] = c.ewm(span=n, adjust=False).mean()
    d = c.diff()
    rs = rma(d.clip(lower=0), 14) / rma((-d).clip(lower=0), 14).replace(0, np.nan)
    out["rsi"] = (100 - 100 / (1 + rs)).fillna(100)
    pc = c.shift(1)
    tr = pd.concat([h - l, (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    tr.iloc[0] = h.iloc[0] - l.iloc[0]
    atr = rma(tr, 14)
    up, dn = h.diff(), -l.diff()
    pdm = pd.Series(np.where((up > dn) & (up > 0), up, 0.0), index=df.index)
    mdm = pd.Series(np.where((dn > up) & (dn > 0), dn, 0.0), index=df.index)
    pdi, mdi = 100 * rma(pdm, 14) / atr, 100 * rma(mdm, 14) / atr
    s = (pdi + mdi).replace(0, 1)
    out["adx"] = rma(100 * (pdi - mdi).abs() / s, 14)
    out["atr"] = atr
    out["volavg"] = v.rolling(20).mean()
    out["dollar"] = out["volavg"] * c
    out["mom5"] = (c / c.shift(5) - 1) * 100
    out["high20"] = c.rolling(20).max().shift(1)
    out["dist50"] = (c / out["ema50"] - 1) * 100
    for n in (9, 20):
        out[f"dist{n}"] = (c / out[f"ema{n}"] - 1) * 100
    return out


REPETIDAS = {}   # valores con fechas repetidas en el archivo (se quita la repetida)


def leer(sym):
    df = pd.read_csv(os.path.join(DATOS, f"{sym}.csv"), parse_dates=["date"]).sort_values("date").set_index("date")
    rep = int(df.index.duplicated().sum())
    if rep:
        REPETIDAS[sym] = rep
        df = df[~df.index.duplicated(keep="last")]
    df = df[["open", "high", "low", "close", "volume"]].astype(float)
    return df


def tendencia(ix):
    return ((ix.ema10 > ix.ema20) & (ix.close > ix.ema50) & (ix.close > ix.ema200)
            & (ix.ema50 > ix.ema50.shift(5)) & (ix.volavg > 500000) & (ix.close > 10)
            & (ix.close > ix.close.shift(5)))


def senal(ix, cfg, spy_ok):
    fixed = tendencia(ix)
    ok = fixed & (ix.adx > cfg["adx"]) & (ix.rsi > cfg["rsi"]) & (ix.dollar > cfg["dollar"] * 1e6)
    if cfg["dist50"] is not None:
        ok &= ix.dist50 < cfg["dist50"]
    if cfg["prox"] is not None:
        ln, lo, hi = cfg["prox"]
        ok &= (ix[f"dist{ln}"] > lo) & (ix[f"dist{ln}"] < hi)
    if cfg["brk"]:
        ok &= ix.close > ix.high20
    if spy_ok is not None:
        ok &= spy_ok.reindex(ix.index).fillna(False)
    return ok.rolling(cfg["rep"]).sum() == cfg["rep"]


# ───────────── simulación de una operación ─────────────
def simular(a, i, modo):
    n = len(a["close"])
    e = i + 1
    if e >= n:
        return None
    entrada = a["open"][e]
    if modo == "5d":
        x = i + 5
        if x >= n:
            return None
        return (a["close"][x] / entrada - 1) * 100, x, a["spy5"][i]
    R = 2.5 * a["atr"][i]
    if not R > 0:
        return None
    stop, t2, t3 = entrada - R, entrada + 2 * R, entrada + 3 * R
    mitad = False
    r_mitad = 0.0
    for j in range(e, min(n, e + MAX_SESIONES)):
        if j > e and a["open"][j] <= stop:
            px = a["open"][j]
        elif a["low"][j] <= stop:
            px = stop
        else:
            px = None
        if px is not None:
            r = (px - entrada) / R
            return (r_mitad + (0.5 if mitad else 1.0) * r), j, None
        if not mitad and a["high"][j] >= t2:
            mitad, r_mitad = True, 0.5 * 2.0
        if mitad and a["high"][j] >= t3:
            return r_mitad + 0.5 * 3.0, j, None
    j = min(n, e + MAX_SESIONES) - 1
    r = (a["close"][j] - entrada) / R
    return r_mitad + (0.5 if mitad else 1.0) * r, j, None


# ───────────── ejecución ─────────────
def cargar_universo(spy):
    lista = [l.strip() for l in open(os.path.join(DATOS, "universo_final.txt")) if l.strip()]
    datos = {}
    spy5 = spy["close"].shift(-5) / spy["open"].shift(-1) - 1
    for s in lista:
        ix = indicadores(leer(s))
        ix["spy5"] = (spy5.reindex(ix.index) * 100)
        datos[s] = ix
    if REPETIDAS:
        print("AVISO fechas repetidas (se quitó la repetida):", ", ".join(f"{k}={v}" for k, v in REPETIDAS.items()))
    return datos


def candidatos(datos, sig, top3):
    # inicio de racha
    ini = {s: (v & ~v.shift(1, fill_value=False)) & (v.index >= INICIO) for s, v in sig.items()}
    cand = []
    for s, v in ini.items():
        for d in v.index[v.values]:
            cand.append((d, s, datos[s].at[d, "mom5"]))
    cand = pd.DataFrame(cand, columns=["fecha", "ticker", "mom5"])
    if cand.empty:
        return cand
    if top3:
        cand["rk"] = cand.groupby("fecha")["mom5"].rank(ascending=False, method="first")
        cand = cand[cand.rk <= 3]
    return cand


def ejecutar(datos, cand, modo):
    if cand.empty:
        return pd.DataFrame()
    cand = cand.sort_values(["ticker", "fecha"])
    filas = []
    for s, g in cand.groupby("ticker"):
        ix = datos[s]
        a = {k: ix[k].values for k in ("open", "high", "low", "close", "atr", "spy5")}
        pos = {d: k for k, d in enumerate(ix.index)}
        libre = -1
        for d in g.fecha:
            i = pos[d]
            if i + 1 <= libre:
                continue
            r = simular(a, i, modo)
            if r is None:
                continue
            res, x, sp = r
            libre = x
            filas.append((d, s, res, sp))
    return pd.DataFrame(filas, columns=["fecha", "ticker", "res", "spy5"])


def correr(datos, sig, modo, top3):
    return ejecutar(datos, candidatos(datos, sig, top3), modo)


def resumen(t, modo):
    def pf(x):
        p, n = x[x > 0].sum(), -x[x < 0].sum()
        return p / n if n > 0 else np.inf
    out = {}
    for nombre, m in (("total", t.fecha >= INICIO), ("T1", t.fecha <= T1_FIN), ("T2", t.fecha > T1_FIN)):
        x = t[m].res
        out[f"n_{nombre}"] = len(x)
        out[f"pf_{nombre}"] = round(pf(x), 2) if len(x) else np.nan
        out[f"media_{nombre}"] = round(x.mean(), 3) if len(x) else np.nan
    out["acierto_pct"] = round(100 * (t.res > 0).mean(), 1) if len(t) else np.nan
    pos = t.res.clip(lower=0)
    if pos.sum() > 0:
        out["max_ticker_pct"] = round(100 * pos.groupby(t.ticker).sum().max() / pos.sum(), 1)
        out["max_dia_pct"] = round(100 * pos.groupby(t.fecha).sum().max() / pos.sum(), 1)
    if modo == "5d":
        out["exceso_vs_spy"] = round((t.res - t.spy5).mean(), 3)
    return out


def main_backtest():
    if not os.path.exists(os.path.join(DATOS, "universo_final.txt")):
        sys.exit("Falta datos/universo_final.txt. Primero ejecuta el comando 'bajar'.")
    spy = leer("SPY")
    spy_i = indicadores(spy)
    spy_ok = spy_i.close > spy_i.ema200
    datos = cargar_universo(spy)
    print(f"Universo: {len(datos)} valores. Configuraciones: {len(CONFIGS)}. Esto tarda unos minutos...")
    filas = []
    for nombre, cfg in CONFIGS.items():
        for usar_spy in (False, True):
            sig = {s: senal(ix, cfg, spy_ok if usar_spy else None) for s, ix in datos.items()}
            for top3, modo in itertools.product([False, True], ["sistema", "5d"]):
                t = correr(datos, sig, modo, top3)
                r = dict(config=nombre, filtro_spy=usar_spy, top3_dia=top3, salida=modo)
                r.update(resumen(t, modo) if len(t) else dict(n_total=0))
                filas.append(r)
        print(" ", nombre, "hecho")
    res = pd.DataFrame(filas)
    # criterio de la guía (§10): ratio > 1,5 total y > 1 en T1 y T2, >= 30 operaciones por tramo. Salida "sistema".
    s = res.salida == "sistema"
    res["pasa_guia"] = s & (res.pf_total > 1.5) & (res.pf_T1 > 1) & (res.pf_T2 > 1) & (res.n_T1 >= 30) & (res.n_T2 >= 30)
    res.to_csv(os.path.join(RES, "resultados.csv"), index=False)
    print("\nGuardado resultados/resultados.csv. Vista rápida (salida sistema, todas las señales, sin filtro SPY):")
    vista = res[s & (~res.top3_dia) & (~res.filtro_spy)][["config", "n_total", "pf_total", "pf_T1", "pf_T2", "n_T1", "n_T2", "pasa_guia"]]
    print(vista.to_string(index=False))


# ───────────── control al azar ─────────────
# Pregunta: ¿el filtro elige mejor que el azar? Se copian los MISMOS días y el MISMO número de entradas
# de cada filtro, pero las acciones se eligen al azar entre las que cumplen un mínimo.
#   pool "liquidez":  precio > 10, volumen medio > 500k y volumen en dólares del filtro (sin tendencia)
#   pool "tendencia": lo anterior + la tendencia fija (EMA10>EMA20, cierre>EMA50 y EMA200, etc.)
# Misma salida "sistema" y misma regla de una operación abierta por valor. 20 sorteos (semillas 1 a 20).
# Regla fijada de antemano: el filtro APORTA si su PF total supera al MEJOR de los 20 sorteos
# y además su PF en T1 y en T2 supera la media del azar en cada tramo.
CONTROLES = ["v6", "v7a", "v8_ema9_b5_r1"]
SEMILLAS = range(1, 21)


def pool_por_fecha(datos, cfg, tipo):
    masks = {}
    for s, ix in datos.items():
        m = (ix.close > 10) & (ix.volavg > 500000) & (ix.dollar > cfg["dollar"] * 1e6) & (ix.index >= INICIO)
        if tipo == "tendencia":
            m &= tendencia(ix)
        masks[s] = m
    df = pd.DataFrame(masks).fillna(False)
    cols = np.array(df.columns)
    return {d: cols[row] for d, row in zip(df.index, df.values) if row.any()}


def main_control():
    if not os.path.exists(os.path.join(DATOS, "universo_final.txt")):
        sys.exit("Falta datos/universo_final.txt. Primero ejecuta el comando 'bajar'.")
    spy = leer("SPY")
    datos = cargar_universo(spy)
    print(f"Universo: {len(datos)} valores. Controles: {len(CONTROLES)} x 2 x {len(list(SEMILLAS))} sorteos. Tarda unos minutos...")
    filas = []
    for nombre in CONTROLES:
        cfg = CONFIGS[nombre]
        sig = {s: senal(ix, cfg, None) for s, ix in datos.items()}
        cand = candidatos(datos, sig, False)
        real = resumen(ejecutar(datos, cand, "sistema"), "sistema")
        k_por_dia = cand.groupby("fecha").size()
        for tipo in ("liquidez", "tendencia"):
            pool = pool_por_fecha(datos, cfg, tipo)
            sor = []
            for semilla in SEMILLAS:
                rng = np.random.default_rng(semilla)
                pick = []
                for d, k in k_por_dia.items():
                    arr = pool.get(d)
                    if arr is None or len(arr) == 0:
                        continue
                    for s in rng.choice(arr, size=min(k, len(arr)), replace=False):
                        pick.append((d, s, 0.0))
                t = ejecutar(datos, pd.DataFrame(pick, columns=["fecha", "ticker", "mom5"]), "sistema")
                sor.append(resumen(t, "sistema") if len(t) else dict(n_total=0, pf_total=np.nan, pf_T1=np.nan, pf_T2=np.nan, media_total=np.nan))
            z = pd.DataFrame(sor)
            aporta = bool(real["pf_total"] > z.pf_total.max() and real["pf_T1"] > z.pf_T1.mean() and real["pf_T2"] > z.pf_T2.mean())
            filas.append(dict(
                config=nombre, pool=tipo, n_real=real["n_total"], n_azar=round(z.n_total.mean()),
                pf_real=real["pf_total"], pf_azar_media=round(z.pf_total.mean(), 2),
                pf_azar_min=round(z.pf_total.min(), 2), pf_azar_max=round(z.pf_total.max(), 2),
                pf_T1_real=real["pf_T1"], pf_T1_azar=round(z.pf_T1.mean(), 2),
                pf_T2_real=real["pf_T2"], pf_T2_azar=round(z.pf_T2.mean(), 2),
                media_real=real["media_total"], media_azar=round(z.media_total.mean(), 3), aporta=aporta))
            print(" ", nombre, tipo, "hecho")
    res = pd.DataFrame(filas)
    res.to_csv(os.path.join(RES, "control.csv"), index=False)
    print("\nGuardado resultados/control.csv")
    print(res.to_string(index=False))


def main_validar(fecha):
    d = pd.Timestamp(fecha)
    spy_i = indicadores(leer("SPY"))
    print(f"Señales en {fecha} (valores de la carpeta datos con >= 250 barras)")
    for f in sorted(glob.glob(os.path.join(DATOS, "*.csv"))):
        s = os.path.basename(f)[:-4]
        df = leer(s)
        if len(df) < 250 or s == "SPY" or d not in df.index:
            continue
        ix = indicadores(df)
        for nombre in ("v7a", "v6"):
            if senal(ix, CONFIGS[nombre], None).at[d]:
                r = ix.loc[d]
                print(f"  {nombre:4s} {s:6s} cierre={r.close:8.2f} RSI={r.rsi:5.2f} ADX={r.adx:5.2f} "
                      f"Mom5={r.mom5:5.2f}% DistEMA50={r.dist50:5.2f}% ATR%={100 * r.atr / r.close:4.2f}")




# ───────────── descarga de datos (Twelve Data) ─────────────
import json, time, csv, urllib.request, urllib.parse

DESDE = "2009-01-01"
HISTORIA_OK_ANTES = "2009-03-01"   # el primer dato debe ser anterior a esta fecha
MIN_BARRAS = 3500
VALIDACION = ["ALH", "SKY", "TKO"]  # señales v7a del 11-dic-2026 en TradingView


def leer_config():
    try:
        cfg = json.load(open("config_outlier.json"))
    except Exception as e:
        sys.exit(f"No puedo leer config_outlier.json ({e}). Debe estar en esta carpeta.")
    clave = cfg.get("twelvedata_api_key", "")
    if not clave or clave == "PON_AQUI_TU_CLAVE":
        sys.exit("Abre config_outlier.json y cambia PON_AQUI_TU_CLAVE por tu clave de Twelve Data.")
    return clave, float(cfg.get("pausa_segundos", 8))


def leer_lista(ruta):
    return [l.strip() for l in open(ruta) if l.strip() and not l.startswith("#")]


def bajar_uno(sym, clave):
    q = urllib.parse.urlencode(dict(symbol=sym, interval="1day", outputsize=5000,
                                    start_date=DESDE, order="ASC", apikey=clave))
    d = {}
    for _ in range(3):
        try:
            with urllib.request.urlopen("https://api.twelvedata.com/time_series?" + q, timeout=60) as r:
                d = json.load(r)
        except Exception as e:
            d = {"status": "error", "message": str(e).replace(clave, "***"), "code": 0}
        if d.get("code") == 429:
            print("  límite por minuto, espero 65 s"); time.sleep(65); continue
        break
    if "message" in d:
        d["message"] = str(d["message"]).replace(clave, "***")
    return d


def guardar_csv(sym, d):
    filas = d["values"]
    with open(os.path.join(DATOS, f"{sym}.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["date", "open", "high", "low", "close", "volume"])
        for v in filas:
            w.writerow([v["datetime"], v["open"], v["high"], v["low"], v["close"], v.get("volume", 0)])
    return filas[0]["datetime"], len(filas)


def main_bajar(max_ok):
    clave, pausa = leer_config()
    extra = ["SPY"] + VALIDACION
    universo = leer_lista("universo_candidatos.txt")
    buenos, descartados = [], []
    for s in universo:                       # lo que ya estaba bajado
        p = os.path.join(DATOS, f"{s}.csv")
        if os.path.exists(p):
            with open(p) as f:
                f.readline(); primera = f.readline().split(",")[0]; n = 1 + sum(1 for _ in f)
            (buenos if primera < HISTORIA_OK_ANTES and n >= MIN_BARRAS else descartados).append(s)
    cola = [s for s in extra + universo if not os.path.exists(os.path.join(DATOS, f"{s}.csv"))]
    seguidos = 0
    for s in cola:
        es_extra = s in extra
        if not es_extra and len(buenos) >= max_ok:
            break
        print(f"{s} ...", end=" ", flush=True)
        d = bajar_uno(s, clave)
        time.sleep(pausa)
        if d.get("status") == "error" or "values" not in d:
            print("ERROR:", str(d.get("message", ""))[:90]); descartados.append(s)
            seguidos += 1
            if seguidos >= 5:
                print("\n5 errores seguidos. Para aquí. Revisa la clave en config_outlier.json o el límite diario (800).")
                return
            continue
        seguidos = 0
        primera, n = guardar_csv(s, d)
        if es_extra:
            print(f"ok ({n} barras desde {primera}) [extra]"); continue
        ok = primera < HISTORIA_OK_ANTES and n >= MIN_BARRAS
        print(f"ok ({n} barras desde {primera})" + ("" if ok else "  -> historia corta, no cuenta"))
        (buenos if ok else descartados).append(s)
    open(os.path.join(DATOS, "universo_final.txt"), "w").write("\n".join(buenos) + "\n")
    open(os.path.join(DATOS, "descartados.txt"), "w").write("\n".join(descartados) + "\n")
    print(f"\nValores con historia completa: {len(buenos)} (lista en datos/universo_final.txt)")
    print(f"Descartados: {len(descartados)} (datos/descartados.txt)")
    if len(buenos) < max_ok:
        print("Aún no está completo. Repite el mismo comando (si se acabó el límite diario, mañana).")


# ───────────── arranque ─────────────
if __name__ == "__main__":
    a = sys.argv[1:]
    os.makedirs(DATOS, exist_ok=True); os.makedirs(RES, exist_ok=True)
    if not a or a[0] not in ("bajar", "validar", "backtest", "control"):
        sys.exit("Uso: python3 outlier_backtest_v1.3.py  bajar [--max N] | validar AAAA-MM-DD | backtest | control")
    if a[0] == "bajar":
        main_bajar(int(a[a.index("--max") + 1]) if "--max" in a else 150)
    elif a[0] == "validar":
        if len(a) < 2:
            sys.exit("Falta la fecha. Ejemplo: python3 outlier_backtest_v1.3.py validar 2026-12-11")
        main_validar(a[1])
    elif a[0] == "control":
        main_control()
    else:
        main_backtest()
