"""
LA PUJA DEL GESTOR (05/12/2026, hito 7 en sombra).

QUE MIDE

    P(ganar | prima, si sube, si da puntos, tramo de precio, quien puja)
    en las subastas del Computer, con lo que de verdad paso:

        el escaparate   `data/trading/libro_del_escaparate.jsonl`: los 20
                        del Computer de cada dia de mercado, con su precio
                        (desde el 17/09);
        el tablon       `data/rival_intelligence/board_events.json`: cada
                        compra al Computer (evento `market`, a las 07:00
                        del dia siguiente) con el importe ganador y, como
                        mucho, DOS pujas perdedoras;
        los precios     `data/autopilot/price_history.json`, para saber si
                        el jugador SUBIO en el reset de ese dia;
        los cierres     `data/intelligence/puntos_por_jornada.jsonl`, para
                        saber si daba PUNTOS (forma >= 4 en los ultimos 4,
                        portero >= 5, y FF >= 80 %).

    Cada jugador del escaparate es una subasta. Lo que decide si se gana
    con una prima x es R, la prima de la MEJOR puja rival (si nosotros
    pujamos, la mejor de los demas; si nadie mas pujo, no hay R y se gana
    con lo que pide). El tablon ensena las tres pujas mas altas, asi que R
    siempre se ve: lo que no se ve es si hubo un cuarto pujador.

        P(ganar | x, clase) = P(no hay rival | clase)
                              + P(hay rival y R < x | clase)

    (un empate cuenta medio). La clase se encoge por niveles hacia la de
    arriba con `K_ENCOGIMIENTO` subastas de peso: todas -> si sube -> si
    sube y si da puntos -> y su tramo. Con `quien` (un rival), solo las
    subastas en las que ese rival pujo (si sube), encogidas hacia las suyas
    y hacia todas las disputadas.

    Medido el 05/12 (80 escaparates, 1.600 subastas): el que NO sube en
    el reset casi nadie lo puja (1-6 %); el que sube, el 73-91 %. Pollo
    puja en el 43 % de los que suben y Luismi en el 62 %.

    EL AJUSTE CON NUESTRAS PUJAS (`bid_outcome_ledger.json`). Hacia
    delante (cada puja con el modelo de las subastas de ANTES de su dia),
    desde el 20/10: 30 pujas, ganadas 14, el modelo esperaba 17,9 (Brier
    0,222; sin modelo 0,249). Pujamos por los que mas quieren los demas.
    Se corrige con un parametro, P ** gamma: gamma 1,55 (Brier 0,206,
    medido con esas mismas 30: dentro de muestra). Con el, la prima que da
    P(ganar) >= 0,6 en un medio de 2-4 M que sube y da puntos sale de +5
    a +8,5 % (los ganadores de las disputadas de puntos: mediana +9,4 %).

LA POLITICA (el encargo del hito 7)

    1. Ninguna prima por reventa: lo que pide, en 9.900.
    2. Sin rival a la vista (P(alguien puja) < `UMBRAL_DE_RIVAL`): +2-3 %
       en 9.900.
    3. Disputado y de PUNTOS: la prima mas baja con P(ganar) >= 0,6, con
       tope +25 %; si ni con el tope llega, el tope (y se dice).
    4. De 8 M para arriba no se pelea con Pollo: como sin rival.
    5. Siempre terminado en 9.900 (ninguna de las 186 pujas rivales mas
       altas del laboratorio del 17/10 acaba entre 9.901 y 9.999).

LO QUE NO HACE

    No lee ficheros (los lee quien llama), ni red, ni reloj. No puja: dice
    cuanto pujaria. Nunca lanza: con basura, None o lo neutro.
"""

from __future__ import annotations

import math

from datetime import date, datetime, timedelta, timezone


NOSOTROS = 14175949
LUISMI = 14156489
POLLO = 14145555

TOPE = 0.25                     # la prima mas alta (+25 %)
P_OBJETIVO = 0.60               # disputado y de PUNTOS: hasta P(ganar) >= 0,6
SIN_RIVAL = (0.02, 0.03)        # sin rival a la vista: +2-3 %
UMBRAL_DE_RIVAL = 0.5           # P(alguien puja) desde la que es «disputado»
NO_SE_PELEA_DESDE = 8_000_000   # de 8 M para arriba no se pelea con Pollo
K_ENCOGIMIENTO = 10             # subastas de peso hacia la clase de arriba
PASO = 0.0025                   # la rejilla de primas que se prueba

TRAMOS = ((0, 1_000_000, "<1M"), (1_000_000, 3_000_000, "1-3M"),
          (3_000_000, 8_000_000, "3-8M"), (8_000_000, None, ">=8M"))

# Si da PUNTOS (la vara del laboratorio de primas del H1): forma en los
# ultimos 4 >= 4 (portero >= 5) y FF >= 80 %.
FORMA_DE_PUNTOS = 4.0
FORMA_DE_PUNTOS_PORTERO = 5.0
FF_DE_PUNTOS = 80

REGLA_REVENTA = "SIN_PRIMA_POR_REVENTA"
REGLA_SIN_RIVAL = "SIN_RIVAL_A_LA_VISTA"
REGLA_POLLO = "NO_SE_PELEA_CON_POLLO"
REGLA_PRIMA = "PRIMA_QUE_GANA"
REGLA_TOPE = "TOPE"


def _num(valor, defecto=None):
    try:
        if valor is None or isinstance(valor, bool):
            return defecto
        salida = float(valor)
    except (TypeError, ValueError, OverflowError):
        return defecto
    if math.isnan(salida) or math.isinf(salida):
        return defecto
    return salida


def _int(valor, defecto=None):
    try:
        if valor is None or isinstance(valor, bool):
            return defecto
        return int(valor)
    except (TypeError, ValueError, OverflowError):
        return defecto


# ============================================================
# 1. LOS IMPORTES
# ============================================================

def en_9900(importe):
    """El primer importe que termina en 9.900 y no baja de `importe`
    (la regla de `la_ronda_de_la_manana.en_9900`). None con basura."""
    base = _num(importe)
    if base is None or base < 0:
        return None
    base = int(math.ceil(base))
    r = base // 10_000 * 10_000 + 9_900
    return r if r >= base else r + 10_000


def en_9900_hasta(techo):
    """El importe MAS ALTO que termina en 9.900 y no pasa de `techo`; None
    si no hay ninguno (o basura)."""
    t = _num(techo)
    if t is None or t < 9_900:
        return None
    t = int(math.floor(t))
    r = t // 10_000 * 10_000 + 9_900
    return r if r <= t else r - 10_000


def la_prima(importe, precio):
    """importe / precio - 1, o None."""
    i, p = _num(importe), _num(precio)
    if i is None or p is None or p <= 0:
        return None
    return i / p - 1


def tramo(precio):
    """El tramo de precio (`TRAMOS`) o None."""
    p = _num(precio)
    if p is None or p < 0:
        return None
    for bajo, alto, nombre in TRAMOS:
        if p >= bajo and (alto is None or p < alto):
            return nombre
    return None


def da_puntos(forma4, ff, posicion):
    """Si un jugador «da puntos» (la vara del laboratorio de primas): True,
    False o None si no se sabe."""
    f, q, pos = _num(forma4), _num(ff), _int(posicion)
    if f is None or q is None or pos is None:
        return None
    minimo = FORMA_DE_PUNTOS_PORTERO if pos == 1 else FORMA_DE_PUNTOS
    return f >= minimo and q >= FF_DE_PUNTOS


# ============================================================
# 2. LAS SUBASTAS (puro: los ficheros los lee quien llama)
# ============================================================

def _madrid():
    try:
        from zoneinfo import ZoneInfo

        return ZoneInfo("Europe/Madrid")
    except Exception:                               # noqa: BLE001
        return timezone(timedelta(hours=1))


def el_reset(dia) -> datetime | None:
    """Las 07:00 de Madrid de un dia de mercado (`AAAA-MM-DD`), en UTC."""
    try:
        d = date.fromisoformat(str(dia)[:10])
        return datetime(d.year, d.month, d.day, 7, 0, tzinfo=_madrid()).astimezone(timezone.utc)
    except Exception:                               # noqa: BLE001
        return None


def dia_de_mercado(cuando) -> str | None:
    """El dia de mercado de un instante: antes de las 07:00 de Madrid, el
    de ayer (lo que se resuelve a las 07:00 salio en el escaparate de la
    vispera)."""
    try:
        t = cuando if isinstance(cuando, datetime) else datetime.fromisoformat(
            str(cuando).replace("Z", "+00:00"))
        if t.tzinfo is None:
            t = t.replace(tzinfo=timezone.utc)
        local = t.astimezone(_madrid())
        d = local.date()
        if local.hour < 7:
            d -= timedelta(days=1)
        return d.isoformat()
    except Exception:                               # noqa: BLE001
        return None


def las_compras(eventos) -> dict:
    """
    `{(dia de mercado, jugador): [(usuario, importe), ...]}` de las compras
    al Computer del tablon (eventos `market`, entradas con `to` y sin
    `from`), de mayor a menor: la ganadora y hasta dos perdedoras. El dia
    de mercado es el de la vispera del evento (se resuelve a las 07:00).
    Nunca lanza.
    """
    salida = {}
    try:
        for e in eventos or []:
            if not isinstance(e, dict) or e.get("type") != "market":
                continue
            epoch = _num(e.get("date"))
            if epoch is None:
                continue
            local = datetime.fromtimestamp(epoch, timezone.utc).astimezone(_madrid())
            dia = (local.date() - timedelta(days=1)).isoformat()
            for c in e.get("content") or []:
                if not isinstance(c, dict) or c.get("from") or not c.get("to"):
                    continue
                pid = _int(c.get("player"))
                importe = _int(c.get("amount"))
                if pid is None or importe is None:
                    continue
                pujas = [(_int((c.get("to") or {}).get("id")), importe)]
                for b in c.get("bids") or []:
                    if isinstance(b, dict) and _int(b.get("amount")) is not None:
                        pujas.append((_int((b.get("user") or {}).get("id")), _int(b["amount"])))
                pujas.sort(key=lambda x: -x[1])
                salida[(dia, pid)] = pujas
    except Exception:                               # noqa: BLE001
        pass
    return salida


def subio(precios, pid, dia, precio):
    """
    Si el jugador SUBIO en el reset de `dia`: su precio en el escaparate
    (`precio`) contra el ultimo de `precios` (`price_history.players`:
    `{id: {"t": [...], "p": [...]}}`) de las 36 h antes del reset. None si
    no se sabe.
    """
    try:
        serie = (precios or {}).get(str(_int(pid))) or (precios or {}).get(_int(pid))
        reset = el_reset(dia)
        p = _num(precio)
        if not isinstance(serie, dict) or reset is None or p is None:
            return None
        corte = reset.timestamp()
        antes = None
        for t, valor in zip(serie.get("t") or [], serie.get("p") or []):
            t = _num(t)
            if t is not None and corte - 36 * 3600 < t < corte and _num(valor) is not None:
                antes = _num(valor)
        if antes is None:
            return None
        return p > antes
    except Exception:                               # noqa: BLE001
        return None


def las_subastas(escaparates, eventos, *, precios=None, forma_de=None) -> list:
    """
    Una subasta por jugador y dia del escaparate:

        {dia, pid, posicion, precio, ff, sube, puntos, tramo, pujas}

    `pujas` = `[(usuario, importe)]` de mayor a menor (vacia si nadie lo
    compro). `forma_de(pid, dia, ficha)` (opcional) da la forma en los
    ultimos 4 con lo que se sabia ese dia; sin ella, `puntos` es None.
    Nunca lanza.
    """
    salida = []
    try:
        compras = las_compras(eventos)
        for fila in escaparates or []:
            if not isinstance(fila, dict):
                continue
            dia = str(fila.get("dia_de_mercado") or "")[:10]
            if not dia:
                continue
            for p in fila.get("players") or []:
                if not isinstance(p, dict):
                    continue
                pid, precio = _int(p.get("id")), _int(p.get("price"))
                if pid is None or not precio or precio <= 0:
                    continue
                f4 = None
                if forma_de is not None:
                    try:
                        f4 = forma_de(pid, dia, p)
                    except Exception:               # noqa: BLE001
                        f4 = None
                salida.append({
                    "dia": dia, "pid": pid, "posicion": _int(p.get("position")),
                    "precio": precio, "ff": _num(p.get("starter_probability")),
                    "sube": subio(precios, pid, dia, precio),
                    "puntos": da_puntos(f4, p.get("starter_probability"), p.get("position")),
                    "tramo": tramo(precio), "pujas": compras.get((dia, pid), []),
                })
    except Exception:                               # noqa: BLE001
        pass
    return salida


def la_rival(subasta, yo=NOSOTROS):
    """La prima de la mejor puja que NO es nuestra, o None si no hubo."""
    try:
        precio = _num(subasta.get("precio"))
        otras = [i for u, i in subasta.get("pujas") or [] if u != yo and _num(i) is not None]
        if not otras or not precio:
            return None
        return max(otras) / precio - 1
    except Exception:                               # noqa: BLE001
        return None


# ============================================================
# 3. EL MODELO
# ============================================================

def _clave(sube, puntos, tramo_, nivel):
    """La clave de una clase en su nivel (0 todas ... 3 con tramo)."""
    partes = []
    if nivel >= 1:
        partes.append(f"sube={'?' if sube is None else int(bool(sube))}")
    if nivel >= 2:
        partes.append(f"puntos={'?' if puntos is None else int(bool(puntos))}")
    if nivel >= 3:
        partes.append(f"tramo={tramo_ or '?'}")
    return "|".join(partes) or "*"


def entrenar(subastas, *, yo=NOSOTROS, hasta=None) -> dict:
    """
    El modelo: por clase (los cuatro niveles), cuantas subastas hubo, en
    cuantas no hubo rival y las primas rivales (ordenadas). Y por rival
    (`quien`), lo mismo con solo las subastas en las que pujo, por si sube.

    `hasta` (un dia `AAAA-MM-DD`): solo las subastas de ANTES de ese dia
    (para medir hacia delante sin fuga de futuro). Nunca lanza.
    """
    modelo = {"n": 0, "clases": {}, "quien": {}, "desde": None, "hasta": None}
    try:
        for s in subastas or []:
            if not isinstance(s, dict):
                continue
            dia = str(s.get("dia") or "")
            if hasta is not None and not dia < str(hasta):
                continue
            r = la_rival(s, yo)
            modelo["n"] += 1
            modelo["desde"] = min(filter(None, [modelo["desde"], dia])) if dia else modelo["desde"]
            modelo["hasta"] = max(filter(None, [modelo["hasta"], dia])) if dia else modelo["hasta"]
            for nivel in range(4):
                k = _clave(s.get("sube"), s.get("puntos"), s.get("tramo"), nivel)
                c = modelo["clases"].setdefault(k, {"n": 0, "sin_rival": 0, "rivales": []})
                c["n"] += 1
                if r is None:
                    c["sin_rival"] += 1
                else:
                    c["rivales"].append(r)
            quienes = {u for u, _ in s.get("pujas") or [] if u is not None and u != yo}
            for u in quienes:
                q = modelo["quien"].setdefault(str(u), {})
                for nivel in range(2):
                    k = _clave(s.get("sube"), None, None, nivel)
                    c = q.setdefault(k, {"n": 0, "sin_rival": 0, "rivales": []})
                    c["n"] += 1
                    c["rivales"].append(r)
        for c in list(modelo["clases"].values()) + [
                c for q in modelo["quien"].values() for c in q.values()]:
            c["rivales"].sort()
    except Exception:                               # noqa: BLE001
        pass
    return modelo


def _fraccion_que_gana(c, x):
    """P(ganar con prima x) en una clase SIN encoger (None si vacia)."""
    n = c.get("n") or 0
    if n <= 0:
        return None
    menos = iguales = 0
    for r in c.get("rivales") or []:
        if r < x - 1e-12:
            menos += 1
        elif abs(r - x) <= 1e-12:
            iguales += 1
    return ((c.get("sin_rival") or 0) + menos + 0.5 * iguales) / n


def _encoge(niveles, valor_de, previo):
    """Encoge de arriba abajo: cada nivel hacia el anterior con
    `K_ENCOGIMIENTO` subastas de peso."""
    p = previo
    for c in niveles:
        if not isinstance(c, dict) or not c.get("n"):
            continue
        v = valor_de(c)
        if v is None:
            continue
        n = c["n"]
        p = v if p is None else (n * v + K_ENCOGIMIENTO * p) / (n + K_ENCOGIMIENTO)
    return p


def p_ganar(modelo, prima, *, sube=None, puntos=None, precio=None, quien=None):
    """
    P(ganar) con una puja de prima `prima` (0,10 = +10 %) sobre lo que pide,
    para un jugador de esa clase. Con `quien` (id de un rival): si ese
    rival puja. None si el modelo esta vacio o la prima es basura.
    Nunca lanza.
    """
    try:
        x = _num(prima)
        if x is None or not isinstance(modelo, dict) or not modelo.get("n"):
            return None
        clases = modelo.get("clases") or {}
        t = tramo(precio)
        niveles = [clases.get(_clave(sube, puntos, t, nivel)) for nivel in range(4)]
        general = _encoge(niveles, lambda c: _fraccion_que_gana(c, x), None)
        if quien is None:
            return _ajustada(modelo, general)
        suyas = (modelo.get("quien") or {}).get(str(_int(quien)))
        if not suyas:
            return None
        # Con el rival dentro siempre hay rival: el previo es el de las
        # disputadas (todas las clases con rival, sin los «sin rival»).
        todas = clases.get("*") or {}
        disputadas = {"n": len(todas.get("rivales") or []), "sin_rival": 0,
                      "rivales": todas.get("rivales") or []}
        previo = _fraccion_que_gana(disputadas, x)
        return _ajustada(modelo, _encoge(
            [suyas.get(_clave(sube, None, None, nivel)) for nivel in range(2)],
            lambda c: _fraccion_que_gana(c, x), previo))
    except Exception:                               # noqa: BLE001
        return None


def _ajustada(modelo, p):
    """P con el ajuste de nuestras pujas (`con_el_ajuste`): P ** gamma.
    Sin ajuste, P tal cual."""
    try:
        if p is None:
            return None
        g = _num(((modelo or {}).get("ajuste") or {}).get("gamma"))
        if g is None or g <= 0:
            return p
        return min(max(p, 0.0), 1.0) ** g
    except Exception:                               # noqa: BLE001
        return p


def p_rival(modelo, *, sube=None, puntos=None, precio=None):
    """P(alguien mas puja) en la clase, encogida. None si no hay modelo."""
    try:
        if not isinstance(modelo, dict) or not modelo.get("n"):
            return None
        clases = modelo.get("clases") or {}
        t = tramo(precio)
        niveles = [clases.get(_clave(sube, puntos, t, nivel)) for nivel in range(4)]
        return _encoge(niveles, lambda c: 1 - (c.get("sin_rival") or 0) / c["n"], None)
    except Exception:                               # noqa: BLE001
        return None


def p_de_quien(modelo, quien, *, sube=None):
    """P(ese rival puja) en las subastas de si sube (sin encoger por
    puntos ni tramo). None si no se sabe."""
    try:
        clases = (modelo or {}).get("clases") or {}
        suyas = ((modelo or {}).get("quien") or {}).get(str(_int(quien))) or {}
        k = _clave(sube, None, None, 1)
        base = clases.get(k) or clases.get("*") or {}
        if not base.get("n"):
            return None
        return (suyas.get(k) or {}).get("n", 0) / base["n"]
    except Exception:                               # noqa: BLE001
        return None


def resumen(modelo) -> dict:
    """Lo que se apunta del modelo (sin las listas). Nunca lanza."""
    try:
        clases = (modelo or {}).get("clases") or {}
        filas = {}
        for k, c in sorted(clases.items()):
            if k.count("|") <= 1:
                filas[k] = {"n": c.get("n"), "con_rival": (c.get("n") or 0) - (c.get("sin_rival") or 0)}
        return {"n": (modelo or {}).get("n"), "desde": (modelo or {}).get("desde"),
                "hasta": (modelo or {}).get("hasta"), "clases": filas}
    except Exception:                               # noqa: BLE001
        return {}


# ============================================================
# 4. LA POLITICA
# ============================================================

def _sin_rival(precio):
    """+2-3 % en 9.900: el importe en 9.900 mas bajo desde +2 %; si pasa
    de +3 % (precios pequeños), el mas alto hasta +3 % si no baja de lo
    que pide; si no hay, el de +2 %."""
    bajo = en_9900(precio * (1 + SIN_RIVAL[0]))
    if bajo is not None and bajo <= precio * (1 + SIN_RIVAL[1]):
        return bajo
    alto = en_9900_hasta(precio * (1 + SIN_RIVAL[1]))
    if alto is not None and alto >= precio:
        return alto
    return bajo


def la_puja(modelo, precio, *, sube=None, puntos=None, tesis="PUNTOS",
            maximo=None) -> dict | None:
    """
    Cuanto pujaria el gestor por un jugador del Computer que pide `precio`:

        {"importe", "prima", "p_ganar", "p_rival", "disputado", "regla"}

    `tesis`: "PUNTOS" (para el once) o cualquier otra (reventa: sin
    prima). `maximo`: lo mas que se puede pujar (`maximumBid`); si la
    puja no cabe, None. None tambien con un precio que no vale.
    Nunca lanza.
    """
    try:
        p = _num(precio)
        if p is None or p <= 0:
            return None
        pr = p_rival(modelo, sube=sube, puntos=puntos, precio=p)
        disputado = pr is not None and pr >= UMBRAL_DE_RIVAL

        if str(tesis or "").upper() != "PUNTOS":
            importe, regla = en_9900(p), REGLA_REVENTA
        elif not disputado:
            importe, regla = _sin_rival(p), REGLA_SIN_RIVAL
        elif p >= NO_SE_PELEA_DESDE:
            importe, regla = _sin_rival(p), REGLA_POLLO
        else:
            importe, regla = None, REGLA_TOPE
            x = SIN_RIVAL[0]
            while x <= TOPE + 1e-9:
                candidato = en_9900(p * (1 + x))
                if candidato is not None and candidato <= p * (1 + TOPE):
                    q = p_ganar(modelo, la_prima(candidato, p), sube=sube, puntos=puntos, precio=p)
                    if q is not None and q >= P_OBJETIVO:
                        importe, regla = candidato, REGLA_PRIMA
                        break
                x += PASO
            if importe is None:
                importe = en_9900_hasta(p * (1 + TOPE)) or en_9900(p)

        if importe is None:
            return None
        tope = _int(maximo)
        if tope is not None and importe > tope:
            return None
        prima = la_prima(importe, p)
        return {"importe": int(importe), "prima": round(prima, 4) if prima is not None else None,
                "p_ganar": p_ganar(modelo, prima, sube=sube, puntos=puntos, precio=p),
                "p_rival": pr, "disputado": disputado, "regla": regla}
    except Exception:                               # noqa: BLE001
        return None


# ============================================================
# 5. LA CALIBRACION CON NUESTRAS PUJAS (hacia delante)
# ============================================================

def calibracion(subastas, libro_de_pujas, *, yo=NOSOTROS, desde=None) -> dict:
    """
    Con nuestras pujas resueltas (`bid_outcome_ledger.json`, `bids`: con
    `amount`, `market_price`, `placed_at` y `outcome` WON/LOST), para cada
    una el modelo entrenado SOLO con las subastas de antes de su dia
    (sin fuga de futuro) dice P(ganar) con nuestra prima; se compara con
    lo que paso:

        {"n", "ganadas", "esperadas", "brier", "brier_de_la_base"}

    `desde` (un dia): solo nuestras pujas desde ese dia (al principio
    apenas hay subastas de las que suben y la clase se encoge hacia las
    que no suben). La base es la tasa de las ganadas (sin modelo). Solo
    cuentan las pujas
    cuyo jugador estaba en el escaparate de ese dia, y de cada subasta la
    ULTIMA puja (el libro apunta cada vez que se repuja: Maffeo, 9).
    Nunca lanza.
    """
    salida = {"n": 0, "ganadas": 0, "esperadas": 0.0, "brier": None,
              "brier_de_la_base": None, "filas": []}
    try:
        por_dia = {(s["dia"], s["pid"]): s for s in subastas or [] if isinstance(s, dict)}
        modelos = {}
        filas = []
        pujas = (libro_de_pujas or {}).get("bids") if isinstance(libro_de_pujas, dict) else None
        ultimas = {}
        for fila in (pujas or {}).values() if isinstance(pujas, dict) else []:
            if not isinstance(fila, dict) or fila.get("outcome") not in ("WON", "LOST"):
                continue
            dia = dia_de_mercado(fila.get("placed_at"))
            clave = (dia, _int(fila.get("player_id")))
            if clave not in ultimas or str(fila.get("placed_at")) >= str(
                    ultimas[clave].get("placed_at")):
                ultimas[clave] = fila
        for (dia, pid), fila in sorted(ultimas.items(), key=lambda x: str(x[0])):
            if desde is not None and str(dia) < str(desde):
                continue
            s = por_dia.get((dia, pid))
            importe = _num(fila.get("amount"))
            if s is None or importe is None:
                continue
            if dia not in modelos:
                modelos[dia] = entrenar(subastas, yo=yo, hasta=dia)
            q = p_ganar(modelos[dia], la_prima(importe, s["precio"]), sube=s.get("sube"),
                        puntos=s.get("puntos"), precio=s["precio"])
            if q is None:
                continue
            filas.append((q, 1.0 if fila["outcome"] == "WON" else 0.0))
        if not filas:
            return salida
        n = len(filas)
        base = sum(y for _, y in filas) / n
        cajones = {}
        for q, y in filas:
            k = "<0,5" if q < 0.5 else ("0,5-0,7" if q < 0.7 else ">=0,7")
            c = cajones.setdefault(k, {"n": 0, "ganadas": 0, "esperadas": 0.0})
            c["n"] += 1
            c["ganadas"] += int(y)
            c["esperadas"] = round(c["esperadas"] + q, 2)
        salida.update({
            "n": n, "ganadas": int(sum(y for _, y in filas)),
            "esperadas": round(sum(q for q, _ in filas), 2),
            "brier": round(sum((q - y) ** 2 for q, y in filas) / n, 4),
            "brier_de_la_base": round(sum((base - y) ** 2 for _, y in filas) / n, 4),
            "por_p": cajones,
            "filas": [(round(q, 3), int(y)) for q, y in filas],
        })
    except Exception:                               # noqa: BLE001
        pass
    return salida


# Desde cuando se mide el ajuste: hasta el 20/10 casi no hay subastas de
# las que suben con el precio sabido (el almacen de precios empieza el
# 07/10) y la clase se encoge hacia las que no suben.
DESDE_EL_AJUSTE = "2026-10-20"
MINIMO_DEL_AJUSTE = 15


def con_el_ajuste(modelo, cal) -> dict:
    """
    EL AJUSTE CON NUESTRAS PUJAS. El tablon dice que paso en cada subasta,
    pero nosotros pujamos por los que mas quieren los demas (los que suben
    y dan puntos): medido hacia delante desde el 20/10, el modelo solo
    esperaba ganar mas de lo que ganamos (sobre todo entre 0,5 y 0,7). Un
    parametro, gamma, con P ajustada = P ** gamma (gamma > 1 la baja, y
    mas donde es mas incierta; 0 y 1 se quedan), el que mejor ajusta
    (Brier) las filas de `calibracion` (con al menos `MINIMO_DEL_AJUSTE`).
    Ojo: gamma se mide con las mismas pujas que juzga (dentro de muestra).
    Devuelve el modelo con `ajuste` = {gamma, n, brier_antes,
    brier_despues}; sin filas suficientes, gamma 1. Nunca lanza.
    """
    try:
        modelo = dict(modelo or {})
        filas = [(float(q), float(y)) for q, y in (cal or {}).get("filas") or []]
        if len(filas) < MINIMO_DEL_AJUSTE:
            modelo["ajuste"] = {"gamma": 1.0, "n": len(filas), "brier_antes": None,
                                "brier_despues": None, "motivo": "pocas pujas"}
            return modelo

        def brier(g):
            return sum((min(max(q, 0.0), 1.0) ** g - y) ** 2 for q, y in filas) / len(filas)

        mejor = min((round(0.5 + 0.05 * i, 2) for i in range(91)), key=brier)
        modelo["ajuste"] = {"gamma": mejor, "n": len(filas),
                            "brier_antes": round(brier(1.0), 4),
                            "brier_despues": round(brier(mejor), 4)}
        return modelo
    except Exception:                               # noqa: BLE001
        return dict(modelo or {})


def el_modelo(subastas, libro_de_pujas=None, *, yo=NOSOTROS) -> dict:
    """El modelo con TODAS las subastas y, si hay libro de pujas, con el
    ajuste medido desde `DESDE_EL_AJUSTE`. Nunca lanza."""
    modelo = entrenar(subastas, yo=yo)
    if libro_de_pujas is None:
        return modelo
    return con_el_ajuste(modelo, calibracion(subastas, libro_de_pujas, yo=yo,
                                             desde=DESDE_EL_AJUSTE))
