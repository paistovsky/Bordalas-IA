"""
LAS ALARMAS (05/12/2026, V2): Pepe marca lo que pide criterio.

POR QUE

    La pizarra (docs/EL-PLAN-DEL-GESTOR.md, V2): «Pepe marca en status.json
    lo que pide criterio (un titular nuestro lesionado o en duda, puja viva
    por un lesionado, caja justa a menos de 64 h, candidato del criterio en
    el mercado) y los agentes trabajan sobre esas alarmas en vez de mirarlo
    todo a ciegas». El vigia de noticias nacio por Boye y Roberto, tocados
    el vie 04/12 a las 23:00: hoy eso hay que ir a buscarlo en un JSON de
    1,5 MB.

QUE MARCA (cada una: tipo, gravedad, jugador_id, nombre, texto, desde)

    hueco_en_el_once        URGENTE. Uno del once guardado que no va a
                            jugar: lesionado o sancionado, FutbolFantasy
                            le da un 10 % o menos de ser titular, o ya no
                            es nuestro (vendido: en el once resta). Y un
                            once guardado de menos de 11.
    jugador_tocado          Uno de nuestra plantilla en duda, lesionado o
                            sancionado (estado de Biwenger), o uno del
                            once guardado con menos de un 50 % de ser
                            titular en la proxima ronda. URGENTE si esta en
                            el once; AVISO si no. La probabilidad solo se
                            mira en los del once: un suplente al 40 % es
                            lo normal, no una alarma.
    puja_por_un_tocado      URGENTE. Puja viva nuestra por uno que no esta
                            ok (en duda, lesionado, sancionado o un estado
                            que no se conoce; «warned», apercibido, juega).
    caja_justa              URGENTE. La caja peor (saldo menos todas las
                            pujas vivas, contando que se ganan) por debajo
                            de 1 M con el proximo plazo a menos de 64 h.
                            Plazos: el primer partido de cada ronda y,
                            como la liga juega con `rollingLockout` desde
                            el 01/12, cada fase de una ronda partida (el
                            Rayo-Athletic de la J8, mie 09/12 20:00; la J23
                            parte 2). Sin calendario, el primer partido de
                            `solvency_clock`.
    candidato_del_criterio  URGENTE (el mercado cambia a las 07:00). Uno del
                            mercado del Computer de hoy que cumple el
                            criterio del hito 2, sin parte medico:
                              PORTERO   >= 5,3 pts/partido en sus ultimos 4
                                        jugados, o >= 5,2 de media en la
                                        temporada con >= 4 en los ultimos
                                        4; FF >= 80 %; <= 4,5 M.
                              MEDIO     >= 4 en los ultimos 4; FF >= 80 %.
                              DEFENSA o DELANTERO, lo del medio, solo si
                                        esa linea se queda sin recambio
                                        sano (ver abajo).
                            «Ultimos 4 jugados» sale del array `fitness`
                            de Biwenger (sus ultimos partidos, el mas
                            reciente primero; `null` = no jugo): sin 4
                            jugados en ese array, no cumple. AVISO si ya
                            hay puja viva nuestra por el.
    plantilla_corta         AVISO. Menos de 14 sanos (sano = ni en duda, ni
                            lesionado, ni sancionado). URGENTE si con los
                            sanos no sale un once de 11 en ningun dibujo.
    linea_sin_recambio      AVISO. Una linea en la que, si cae uno de sus
                            sanos, no sale un once de 11 en ningun dibujo
                            permitido (los siete de `lineup_engine`). Hoy,
                            con un solo portero, la porteria.

    `desde`: el dia del parte (`absence.since`, o `statusChange` del
    catalogo) si lo hay; si no, el de la misma alarma en la foto anterior
    (`previas`); si no, la hora de esta foto.

QUE NO HACE

    No decide, no puja, no escribe, no lee el disco ni la red. Todo entra
    por la puerta: status (o sus piezas), el catalogo publico (para
    `fitness`), el calendario de LaLiga, la hora y las alarmas anteriores.
    Nunca lanza: si una comprobacion no se puede hacer, va a `sin_mirar`
    con el motivo, y las demas siguen.

EL INTERRUPTOR

    `BORDALAS_LAS_ALARMAS` (nace APAGADO). Lo lee `dashboard_state`: con el
    puesto publica `status["alarmas"]` y el panel (AlarmasPanel, arriba del
    todo en INICIO) las enseña. Apagado, el status.json es identico.
    `scripts/las_alarmas.py` no lo mira: es una herramienta de solo lectura
    para los agentes.
"""

from __future__ import annotations

import os

from datetime import date, datetime, timedelta, timezone


ENV = "BORDALAS_LAS_ALARMAS"

VERSION = 1

try:
    from zoneinfo import ZoneInfo

    MADRID = ZoneInfo("Europe/Madrid")
except Exception:                                   # noqa: BLE001
    MADRID = timezone(timedelta(hours=1))


URGENTE = "urgente"
AVISO = "aviso"

HUECO = "hueco_en_el_once"
TOCADO = "jugador_tocado"
PUJA = "puja_por_un_tocado"
CAJA = "caja_justa"
CANDIDATO = "candidato_del_criterio"
CORTA = "plantilla_corta"
LINEA = "linea_sin_recambio"

# El orden en que se enseñan, dentro de cada gravedad.
ORDEN = (HUECO, CAJA, PUJA, CANDIDATO, TOCADO, CORTA, LINEA)

# Los estados de Biwenger que no son «sano». `warned` (apercibido) juega.
MALOS = ("doubt", "injured", "sanctioned")
SANOS = ("ok", "warned")
NO_JUEGA = ("injured", "sanctioned")

ESTADO_EN_LLANO = {
    "doubt": "en duda",
    "injured": "lesionado",
    "sanctioned": "sancionado",
    "warned": "apercibido",
    "ok": "ok",
}

# (a) Menos de esto de ser titular, para uno del once guardado.
PROB_DUDOSA = 50.0

# (f) Esto o menos: no va a jugar (FF da 0, 5 o 10 a los suplentes
# confirmados; al 0 % exacto juega el 5 %, hito 5).
PROB_NO_JUEGA = 10.0

# (c) El colchon de la pizarra y la ventana.
COLCHON = 1_000_000
HORAS_DE_CAJA = 64.0

# (e) La plantilla minima sana.
MINIMO_DE_SANOS = 14

# (d) El criterio del hito 2.
PARTIDOS_RECIENTES = 4
FF_MINIMO = 80.0
PORTERO_RECIENTE = 5.3
PORTERO_TEMPORADA = 5.2
PORTERO_RECIENTE_CON_TEMPORADA = 4.0
PORTERO_PRECIO_MAXIMO = 4_500_000
MEDIO_RECIENTE = 4.0

LINEAS = {1: "portero", 2: "defensa", 3: "medio", 4: "delantero"}
LA_LINEA = {1: "la portería", 2: "la defensa", 3: "el medio", 4: "la delantera"}

# Los dibujos que Pepe puede alinear: los de `lineup_engine.FORMATIONS`
# (la prueba comprueba que no se separan).
FORMACIONES = {
    "3-4-3": {1: 1, 2: 3, 3: 4, 4: 3},
    "3-5-2": {1: 1, 2: 3, 3: 5, 4: 2},
    "4-3-3": {1: 1, 2: 4, 3: 3, 4: 3},
    "4-4-2": {1: 1, 2: 4, 3: 4, 4: 2},
    "4-5-1": {1: 1, 2: 4, 3: 5, 4: 1},
    "5-3-2": {1: 1, 2: 5, 3: 3, 4: 2},
    "5-4-1": {1: 1, 2: 5, 3: 4, 4: 1},
}

DIAS = ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")


def activa() -> bool:
    """Si `dashboard_state` publica las alarmas. Nunca lanza."""
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in {"1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


# ============================================================
# AYUDAS (puras, nunca lanzan)
# ============================================================

def _dict(x) -> dict:
    return x if isinstance(x, dict) else {}


def _lista(x) -> list:
    return x if isinstance(x, list) else []


def _int(x, defecto=None):
    try:
        if x is None or isinstance(x, bool):
            return defecto
        return int(x)
    except (TypeError, ValueError):
        return defecto


def _num(x, defecto=None):
    try:
        if x is None or isinstance(x, bool):
            return defecto
        return float(x)
    except (TypeError, ValueError):
        return defecto


def _hora(valor) -> datetime | None:
    """Una hora con zona. Sin zona, de Madrid (el job corre con
    `TZ: Europe/Madrid` y `generated_at` sale de `datetime.now()`)."""
    try:
        if isinstance(valor, datetime):
            t = valor
        elif isinstance(valor, (int, float)) and not isinstance(valor, bool):
            return datetime.fromtimestamp(float(valor), tz=timezone.utc)
        elif isinstance(valor, str) and valor.strip():
            t = datetime.fromisoformat(valor.strip().replace("Z", "+00:00"))
        else:
            return None
        if t.tzinfo is None:
            t = t.replace(tzinfo=MADRID)
        return t
    except Exception:                               # noqa: BLE001
        return None


def la_hora_de_la_foto(status, ahora=None) -> datetime | None:
    """`ahora` si se pasa; si no, `meta.generated_at` de la foto. Nunca el
    reloj del sistema."""
    t = _hora(ahora)
    if t is not None:
        return t
    return _hora(_dict(_dict(status).get("meta")).get("generated_at"))


def _iso(t) -> str | None:
    try:
        return t.isoformat(timespec="minutes") if isinstance(t, datetime) else None
    except Exception:                               # noqa: BLE001
        return None


def euros(x) -> str:
    """1234567 -> «1.234.567 €». Nunca lanza."""
    n = _int(x)
    if n is None:
        return "?"
    signo = "-" if n < 0 else ""
    return f"{signo}{abs(n):,} €".replace(",", ".")


def millones(x) -> str:
    """4180000 -> «4,18 M»."""
    n = _num(x)
    if n is None:
        return "?"
    return f"{n / 1_000_000:.2f} M".replace(".", ",")


def _coma(x, decimales=2) -> str:
    n = _num(x)
    if n is None:
        return "?"
    return f"{n:.{decimales}f}".replace(".", ",")


def _pct(x) -> str:
    n = _num(x)
    if n is None:
        return "?"
    return f"{n:.0f} %"


def cuando(t) -> str:
    """Una hora en Madrid, en corto: «mie 09/12 20:00»."""
    try:
        t = _hora(t)
        if t is None:
            return "?"
        m = t.astimezone(MADRID)
        return f"{DIAS[m.weekday()]} {m:%d/%m %H:%M}"
    except Exception:                               # noqa: BLE001
        return "?"


def _el_dia_del_parte(texto, ahora) -> str | None:
    """«02/12» -> «2026-12-02», con el año de la foto (el de antes si
    caeria en el futuro). Nunca lanza."""
    try:
        if not isinstance(texto, str) or "/" not in texto or ahora is None:
            return None
        dia, mes = (int(x) for x in texto.strip().split("/")[:2])
        hoy_ = ahora.astimezone(MADRID).date()
        d = date(hoy_.year, mes, dia)
        if d > hoy_ + timedelta(days=1):
            d = date(hoy_.year - 1, mes, dia)
        return d.isoformat()
    except Exception:                               # noqa: BLE001
        return None


# ============================================================
# LAS PIEZAS DEL STATUS (puras, nunca lanzan)
# ============================================================

def los_nuestros(status) -> dict:
    """{id: ficha} de nuestra plantilla: `roster.players` (o, sin ella,
    `lineup.players` y el banquillo)."""
    try:
        s = _dict(status)
        fichas = _lista(_dict(s.get("roster")).get("players"))
        if not fichas:
            lineup = _dict(s.get("lineup"))
            fichas = _lista(lineup.get("players")) + _lista(lineup.get("bench"))
        salida = {}
        for f in fichas:
            pid = _int(_dict(f).get("id"))
            if pid is not None and pid not in salida:
                salida[pid] = f
        return salida
    except Exception:                               # noqa: BLE001
        return {}


def el_once(status) -> dict:
    """El once de referencia: `{"ids", "formacion", "fuente"}`.

    El GUARDADO en Biwenger (`lineup.live`, si se conoce); si no, el
    recomendado (`lineup.players`, o los titulares de `roster`). `fuente`
    None si no hay ninguno."""
    try:
        s = _dict(status)
        lineup = _dict(s.get("lineup"))
        vivo = _dict(lineup.get("live"))
        ids = [_int(x) for x in _lista(vivo.get("live_player_ids"))]
        ids = [x for x in ids if x is not None]
        if vivo.get("known") and ids:
            return {"ids": ids, "formacion": vivo.get("live_formation"), "fuente": "guardado"}
        ids = [_int(_dict(f).get("id")) for f in _lista(lineup.get("players"))]
        ids = [x for x in ids if x is not None]
        if not ids:
            ids = [_int(_dict(f).get("id")) for f in _lista(_dict(s.get("roster")).get("starters"))]
            ids = [x for x in ids if x is not None]
        if ids:
            return {"ids": ids, "formacion": lineup.get("formation"), "fuente": "recomendado"}
        return {"ids": [], "formacion": None, "fuente": None}
    except Exception:                               # noqa: BLE001
        return {"ids": [], "formacion": None, "fuente": None}


def la_jornada(status) -> int | None:
    """La jornada para la que se da la probabilidad de titular."""
    s = _dict(status)
    return (_int(_dict(s.get("lineup")).get("starter_board_matchday"))
            or _int(_dict(s.get("summary")).get("target_matchday")))


def las_pujas_vivas(status) -> dict:
    """{id: importe} de nuestras pujas vivas: `exposure.operations` y las
    fichas del mercado con `live_bid`."""
    try:
        s = _dict(status)
        pujas = {}
        for op in _lista(_dict(s.get("exposure")).get("operations")):
            ids = [_int(x) for x in _lista(_dict(op).get("player_ids"))]
            ids = [x for x in ids if x is not None]
            # Una oferta por varios lleva el importe de la oferta entera.
            importe = _int(_dict(op).get("amount"), 0) or 0
            for pid in ids:
                pujas[pid] = max(pujas.get(pid, 0), importe)
        for f in _lista(_dict(s.get("acquisition")).get("targets")):
            f = _dict(f)
            pid = _int(f.get("id"))
            importe = _int(f.get("live_bid"), 0) or 0
            if pid is not None and (importe > 0 or f.get("has_live_bid")):
                pujas[pid] = max(pujas.get(pid, 0), importe)
        return pujas
    except Exception:                               # noqa: BLE001
        return {}


def el_mercado_del_computer(status) -> list:
    """Las fichas del mercado del Computer de la foto
    (`acquisition.targets` con vendedor COMPUTER; sin ellas, las del
    escaparate del reset)."""
    try:
        s = _dict(status)
        fichas = [
            _dict(f) for f in _lista(_dict(s.get("acquisition")).get("targets"))
            if _dict(f).get("id") is not None
            and str(_dict(f).get("seller_kind") or "COMPUTER").upper() == "COMPUTER"
            and not _dict(f).get("outside_computer_market")
        ]
        if not fichas:
            fichas = [_dict(f) for f in _lista(_dict(s.get("libro_del_escaparate")).get("players"))
                      if _dict(f).get("id") is not None]
        return fichas
    except Exception:                               # noqa: BLE001
        return []


def la_caja(status) -> dict | None:
    """`{"caja_peor", "saldo", "pujas"}` de `solvency_clock` (o, sin el,
    del saldo y lo comprometido). None si no se sabe."""
    try:
        s = _dict(status)
        reloj = _dict(s.get("solvency_clock"))
        saldo = _int(reloj.get("balance"))
        if saldo is None:
            saldo = _int(_dict(s.get("summary")).get("balance"))
        pujas = _int(reloj.get("committed_bids"))
        if pujas is None:
            pujas = _int(_dict(s.get("pujas_del_dueno")).get("committed"))
        if pujas is None:
            pujas = _int(_dict(s.get("exposure")).get("committed_total"))
        peor = _int(reloj.get("effective_balance"))
        if peor is None and saldo is not None and pujas is not None:
            peor = saldo - pujas
        if peor is None:
            return None
        return {"caja_peor": peor, "saldo": saldo, "pujas": pujas}
    except Exception:                               # noqa: BLE001
        return None


def los_plazos(status, calendario=None, fases_con_control=True) -> list:
    """[{"inicio": datetime, "jornada", "que"}] ordenados.

    Con calendario: el primer partido de cada ronda (`las_rondas` de la
    caja de la vuelta) y, con `fases_con_control` (rollingLockout), cada
    fase suelta de una ronda partida. Sin calendario: el primer partido de
    `solvency_clock`."""
    salida = []
    try:
        if calendario:
            from src.analysis.la_caja_de_la_vuelta import las_rondas

            for r in las_rondas(calendario):
                r = _dict(r)
                inicio = _hora(r.get("inicio"))
                if inicio is None:
                    continue
                if r.get("es_plazo"):
                    que = f"primer partido de la J{r.get('jornada')}"
                    if r.get("clase") in ("ADELANTADA", "APLAZADA"):
                        que = f"primer partido de la fase {str(r.get('clase')).lower()} de la J{r.get('jornada')}"
                elif r.get("suelto_sin_plazo") and fases_con_control:
                    que = f"fase de la J{r.get('jornada')}, con control propio por el rollingLockout"
                else:
                    continue
                salida.append({"inicio": inicio, "jornada": _int(r.get("jornada")), "que": que})
    except Exception:                               # noqa: BLE001
        salida = []
    if not salida:
        try:
            reloj = _dict(_dict(status).get("solvency_clock"))
            inicio = _hora(reloj.get("first_kickoff"))
            if inicio is not None:
                salida.append({"inicio": inicio, "jornada": la_jornada(status),
                               "que": "primer partido de la próxima ronda"})
        except Exception:                               # noqa: BLE001
            pass
    salida.sort(key=lambda p: p["inicio"])
    return salida


def _ficha_del_catalogo(catalogo, pid) -> dict:
    try:
        c = _dict(catalogo)
        if "data" in c and isinstance(_dict(c.get("data")).get("players"), dict):
            c = _dict(c["data"]).get("players")
        return _dict(c.get(str(pid)) or c.get(pid))
    except Exception:                               # noqa: BLE001
        return {}


def los_ultimos_jugados(fitness, n=PARTIDOS_RECIENTES) -> list:
    """Los puntos de los ultimos `n` partidos JUGADOS, el mas reciente
    primero: los numeros del array `fitness` (`null` = no jugo; un texto =
    lesionado, en duda...)."""
    try:
        jugados = [int(x) for x in _lista(fitness)
                   if isinstance(x, (int, float)) and not isinstance(x, bool)]
        return jugados[:n]
    except Exception:                               # noqa: BLE001
        return []


def la_media(puntos) -> float | None:
    p = _lista(puntos)
    return (sum(p) / len(p)) if p else None


def el_estado(ficha, catalogo=None) -> str | None:
    """El estado de Biwenger: el del catalogo si se pasa (es el mas
    reciente) y si no, el de la ficha de la foto."""
    try:
        cat = _ficha_del_catalogo(catalogo, _dict(ficha).get("id")) if catalogo else {}
        estado = cat.get("status") or _dict(ficha).get("status")
        return str(estado).strip().lower() if estado else None
    except Exception:                               # noqa: BLE001
        return None


def es_sano(estado) -> bool:
    return estado not in MALOS


def _prob(ficha) -> float | None:
    return _num(_dict(ficha).get("starter_probability"))


def hay_once(cuantos) -> bool:
    """¿Sale un once de 11 en algun dibujo con estos sanos por linea?"""
    c = _dict(cuantos)
    return any(all((c.get(pos) or 0) >= n for pos, n in dibujo.items())
               for dibujo in FORMACIONES.values())


def las_lineas_sin_recambio(cuantos) -> list:
    """Las lineas en las que, si cae uno de sus sanos, ya no sale un once
    en ningun dibujo. Si hoy no sale ninguno, todas las que estan cortas."""
    c = {pos: (_dict(cuantos).get(pos) or 0) for pos in LINEAS}
    salida = []
    for pos in LINEAS:
        menos_uno = dict(c)
        menos_uno[pos] = max(0, c[pos] - 1)
        if not hay_once(menos_uno):
            salida.append(pos)
    return salida


# ============================================================
# LAS COMPROBACIONES (puras; cada una nunca lanza por su cuenta)
# ============================================================

def _alarma(tipo, gravedad, texto, *, jugador_id=None, nombre=None, desde=None,
            clave=None, datos=None) -> dict:
    return {
        "tipo": tipo,
        "gravedad": gravedad,
        "jugador_id": jugador_id,
        "nombre": nombre,
        "texto": texto,
        "desde": desde,
        "clave": clave or f"{tipo}:{jugador_id if jugador_id is not None else ''}",
        "datos": datos or {},
    }


def _quien(ficha) -> str:
    f = _dict(ficha)
    linea = LINEAS.get(_int(f.get("position")))
    equipo = f.get("team_name") or f.get("team")
    partes = [x for x in (linea, equipo) if x]
    return f"{f.get('name') or '#' + str(f.get('id'))}" + (f" ({', '.join(partes)})" if partes else "")


def _desde_del_parte(ficha, catalogo, ahora) -> str | None:
    cat = _ficha_del_catalogo(catalogo, _dict(ficha).get("id")) if catalogo else {}
    cambio = _hora(cat.get("statusChange")) if cat.get("statusChange") else None
    if cambio is not None:
        return _iso(cambio.astimezone(MADRID))
    ausencia = _dict(_dict(ficha).get("absence"))
    return _el_dia_del_parte(ausencia.get("since"), ahora)


def _el_parte_en_llano(ficha, catalogo=None) -> str:
    """«: Lesion en el biceps femoral». El texto de Biwenger (`statusInfo`
    del catalogo) si lo hay; si no, el del parte de la foto."""
    try:
        cat = _ficha_del_catalogo(catalogo, _dict(ficha).get("id")) if catalogo else {}
        ausencia = _dict(_dict(ficha).get("absence"))
        detalle = str(cat.get("statusInfo") or ausencia.get("detail") or "").strip()
        return f": {detalle.rstrip('.')}" if detalle else ""
    except Exception:                               # noqa: BLE001
        return ""


def los_jugadores(status, *, catalogo=None, ahora=None) -> list:
    """(a) y (f): los de la plantilla y los del once guardado."""
    salida = []
    nuestros = los_nuestros(status)
    once = el_once(status)
    jornada = la_jornada(status)
    para = f" para la J{jornada}" if jornada else " para la próxima ronda"
    en_el_once = set(once["ids"])
    nombre_del_once = "el once guardado" if once["fuente"] == "guardado" else "el once recomendado"

    # (f) Los del once que no van a jugar, y los que ya no son nuestros.
    if once["fuente"] == "guardado" and 0 < len(once["ids"]) < 11:
        salida.append(_alarma(
            HUECO, URGENTE,
            f"Hueco en el once: el once guardado tiene {len(once['ids'])} jugadores y no 11. "
            f"Cada hueco son 0 puntos.",
            clave=f"{HUECO}:faltan", datos={"en_el_once": len(once["ids"])}))

    for pid in once["ids"]:
        ficha = nuestros.get(pid)
        if ficha is None:
            if once["fuente"] == "guardado" and nuestros:
                salida.append(_alarma(
                    HUECO, URGENTE,
                    f"Hueco en el once: el jugador #{pid} está en el once guardado y ya no es "
                    f"nuestro (vendido). En el once resta: hay que quitarlo.",
                    jugador_id=pid, datos={"motivo": "NO_ES_NUESTRO"}))
            continue
        estado = el_estado(ficha, catalogo)
        prob = _prob(ficha)
        motivo = None
        if estado in NO_JUEGA:
            motivo = f"está {ESTADO_EN_LLANO[estado]}{_el_parte_en_llano(ficha, catalogo)}"
        elif prob is not None and prob <= PROB_NO_JUEGA:
            motivo = f"FutbolFantasy le da un {_pct(prob)} de ser titular{para}"
        if motivo:
            salida.append(_alarma(
                HUECO, URGENTE,
                f"Hueco en el once: {_quien(ficha)} está en {nombre_del_once} y no va a jugar: "
                f"{motivo}. Hay que cambiarlo antes de su partido.",
                jugador_id=pid, nombre=ficha.get("name"),
                desde=_desde_del_parte(ficha, catalogo, ahora) if estado in NO_JUEGA else None,
                datos={"estado": estado, "probabilidad": prob, "once": once["fuente"]}))

    huecos = {a["jugador_id"] for a in salida if a["jugador_id"] is not None}

    # (a) Los tocados: en duda, lesionados o sancionados; y los del once
    # con menos de un 50 %.
    for pid, ficha in nuestros.items():
        if pid in huecos:
            continue
        estado = el_estado(ficha, catalogo)
        prob = _prob(ficha)
        esta = pid in en_el_once
        problemas = []
        if estado in MALOS:
            problemas.append(f"está {ESTADO_EN_LLANO[estado]}{_el_parte_en_llano(ficha, catalogo)}")
        if esta and prob is not None and prob < PROB_DUDOSA:
            problemas.append(f"FutbolFantasy le da un {_pct(prob)} de ser titular{para}")
        if not problemas:
            continue
        if esta:
            texto = (f"{_quien(ficha)} está en {nombre_del_once} y {' y '.join(problemas)}. "
                     f"¿Se mantiene o entra otro?")
        else:
            texto = f"{_quien(ficha)} {' y '.join(problemas)}. No está en el once."
        salida.append(_alarma(
            TOCADO, URGENTE if esta else AVISO, texto,
            jugador_id=pid, nombre=ficha.get("name"),
            desde=_desde_del_parte(ficha, catalogo, ahora) if estado in MALOS else None,
            datos={"estado": estado, "probabilidad": prob, "en_el_once": esta,
                   "once": once["fuente"]}))
    return salida


def las_pujas(status, *, catalogo=None) -> list:
    """(b) Puja viva nuestra por uno que no esta ok."""
    salida = []
    pujas = las_pujas_vivas(status)
    if not pujas:
        return salida
    fichas = {_int(f.get("id")): f for f in el_mercado_del_computer(status)}
    for f in _lista(_dict(_dict(status).get("acquisition")).get("targets")):
        pid = _int(_dict(f).get("id"))
        if pid is not None:
            fichas.setdefault(pid, _dict(f))
    for pid, importe in pujas.items():
        ficha = fichas.get(pid) or _ficha_del_catalogo(catalogo, pid) or {"id": pid}
        estado = el_estado(ficha, catalogo)
        if estado is None or estado in SANOS:
            continue
        en_llano = ESTADO_EN_LLANO.get(estado, f"«{estado}»")
        salida.append(_alarma(
            PUJA, URGENTE,
            f"Puja viva nuestra de {euros(importe)} por {_quien(ficha)}, que está {en_llano}. "
            f"Si se gana, pagamos por uno que puede no jugar: ¿se retira?",
            jugador_id=pid, nombre=ficha.get("name"),
            datos={"estado": estado, "puja": importe}))
    return salida


def la_caja_justa(status, *, calendario=None, ahora=None) -> tuple:
    """(c) Caja peor del proximo plazo < 1 M a menos de 64 h.
    Devuelve (alarmas, nota o None)."""
    if ahora is None:
        return [], "sin la hora de la foto no se mide la caja"
    caja = la_caja(status)
    if caja is None:
        return [], "sin saldo ni pujas vivas en la foto"
    plazos = [p for p in los_plazos(status, calendario) if p["inicio"] > ahora]
    if not plazos:
        return [], "sin plazo conocido (ni calendario ni primer partido)"
    plazo = plazos[0]
    horas = (plazo["inicio"] - ahora).total_seconds() / 3600.0
    if horas >= HORAS_DE_CAJA or caja["caja_peor"] >= COLCHON:
        return [], None
    falta = COLCHON - caja["caja_peor"]
    texto = (
        f"Caja justa: para el {cuando(plazo['inicio'])} ({plazo['que']}) la caja peor es de "
        f"{euros(caja['caja_peor'])} (saldo {euros(caja['saldo'])} menos {euros(caja['pujas'])} "
        f"en pujas vivas, contando que se ganan todas). Quedan {_coma(horas, 1)} h; para el "
        f"colchón de 1 M faltan {euros(falta)}."
    )
    return [_alarma(CAJA, URGENTE, texto, clave=f"{CAJA}:{_iso(plazo['inicio'])}",
                    datos={"caja_peor": caja["caja_peor"], "saldo": caja["saldo"],
                           "pujas": caja["pujas"], "plazo": _iso(plazo["inicio"]),
                           "que": plazo["que"], "horas": round(horas, 1), "falta": falta})], None


def la_plantilla(status, *, catalogo=None) -> tuple:
    """(e) Menos de 14 sanos, o lineas sin recambio sano.
    Devuelve (alarmas, lineas sin recambio)."""
    salida = []
    nuestros = los_nuestros(status)
    if not nuestros:
        return salida, []
    sanos = {pid: f for pid, f in nuestros.items() if es_sano(el_estado(f, catalogo))}
    fuera = [f for pid, f in nuestros.items() if pid not in sanos]
    cuantos = {pos: 0 for pos in LINEAS}
    for f in sanos.values():
        pos = _int(f.get("position"))
        if pos in cuantos:
            cuantos[pos] += 1
    nombres_fuera = ", ".join(
        f"{f.get('name')} ({ESTADO_EN_LLANO.get(el_estado(f, catalogo), el_estado(f, catalogo))})"
        for f in fuera)
    por_linea = {LINEAS[pos]: n for pos, n in cuantos.items()}

    if not hay_once(cuantos):
        salida.append(_alarma(
            CORTA, URGENTE,
            f"No sale un once sano: con {len(sanos)} sanos (porteros {cuantos[1]}, defensas "
            f"{cuantos[2]}, medios {cuantos[3]}, delanteros {cuantos[4]}) no se llega a 11 en "
            f"ningún dibujo." + (f" Fuera: {nombres_fuera}." if nombres_fuera else ""),
            clave=f"{CORTA}:sin_once", datos={"sanos": len(sanos), "por_linea": por_linea}))
        return salida, list(LINEAS)

    # ONCE JUSTO: con 11 sanos, cualquier baja de cualquier linea deja un
    # hueco. Se dice una vez, no linea por linea.
    sin_recambio = las_lineas_sin_recambio(cuantos)
    justo = len(sanos) <= 11
    if len(sanos) < MINIMO_DE_SANOS:
        salida.append(_alarma(
            CORTA, AVISO,
            f"Plantilla corta: {len(sanos)} sanos de {len(nuestros)} fichas (el mínimo es "
            f"{MINIMO_DE_SANOS})." + (f" Fuera: {nombres_fuera}." if nombres_fuera else "")
            + (" Es un once justo: cualquier baja deja un hueco." if justo else ""),
            datos={"sanos": len(sanos), "fichas": len(nuestros), "por_linea": por_linea,
                   "once_justo": justo}))
    if justo:
        return salida, sin_recambio

    for pos in sin_recambio:
        suyos = [f.get("name") for f in sanos.values() if _int(f.get("position")) == pos]
        quienes = ", ".join(str(x) for x in suyos) if suyos else "nadie"
        salida.append(_alarma(
            LINEA, AVISO,
            f"Sin recambio sano en {LA_LINEA[pos]}: solo {quienes}. Si cae uno, el once de la "
            f"próxima ronda se queda con un hueco.",
            clave=f"{LINEA}:{LINEAS[pos]}",
            datos={"linea": LINEAS[pos], "sanos": len(suyos)}))
    return salida, sin_recambio


def _cumple(ficha, catalogo, lineas_abiertas) -> tuple:
    """¿Cumple el criterio del hito 2? (cumple, por que, datos). Pura."""
    f = _dict(ficha)
    pos = _int(f.get("position"))
    if pos not in (1, 2, 3, 4):
        return False, "sin puesto", {}
    if pos in (2, 4) and pos not in lineas_abiertas:
        return False, "su linea tiene recambio", {}
    estado = el_estado(f, catalogo)
    if estado in MALOS:
        return False, f"esta {ESTADO_EN_LLANO[estado]}", {}
    ff = _prob(f)
    if ff is None or ff < FF_MINIMO:
        return False, "FF por debajo del 80 % o sin dato", {}
    cat = _ficha_del_catalogo(catalogo, f.get("id")) if catalogo else {}
    fitness = cat.get("fitness") if cat.get("fitness") is not None else f.get("fitness")
    if fitness is None:
        return False, "sin fitness", {}
    ultimos = los_ultimos_jugados(fitness)
    if len(ultimos) < PARTIDOS_RECIENTES:
        return False, f"solo {len(ultimos)} jugados en sus ultimos partidos", {}
    reciente = la_media(ultimos)
    precio = _int(f.get("asking_price")) or _int(f.get("market_price")) or _int(f.get("price"))
    jugados = _int(f.get("played"))
    if jugados is None and cat:
        jugados = (_int(cat.get("playedHome"), 0) or 0) + (_int(cat.get("playedAway"), 0) or 0)
    puntos = _int(f.get("points"))
    if puntos is None and cat:
        puntos = _int(cat.get("points"))
    temporada = (puntos / jugados) if (puntos is not None and jugados) else None
    datos = {"posicion": LINEAS[pos], "ff": ff, "ultimos": ultimos, "media_ultimos": round(reciente, 2),
             "media_temporada": round(temporada, 2) if temporada is not None else None,
             "precio": precio}
    if pos == 1:
        if precio is None or precio > PORTERO_PRECIO_MAXIMO:
            return False, "portero de mas de 4,5 M", datos
        if reciente >= PORTERO_RECIENTE:
            return True, f"≥ {_coma(PORTERO_RECIENTE, 1)} en sus últimos 4", datos
        if temporada is not None and temporada >= PORTERO_TEMPORADA and reciente >= PORTERO_RECIENTE_CON_TEMPORADA:
            return True, (f"{_coma(temporada)} de media en la temporada y ≥ 4 en sus últimos 4"), datos
        return False, "portero sin la media", datos
    if reciente >= MEDIO_RECIENTE:
        por_que = "≥ 4 en sus últimos 4"
        if pos in (2, 4):
            por_que += f" y {LA_LINEA[pos]} se queda sin recambio sano"
        return True, por_que, datos
    return False, "sin la media", datos


def los_candidatos(status, *, catalogo=None, lineas_abiertas=()) -> tuple:
    """(d) Candidatos del criterio del hito 2 en el mercado del Computer.
    Devuelve (alarmas, nota o None)."""
    mercado = el_mercado_del_computer(status)
    if not mercado:
        return [], "sin el mercado del Computer en la foto"
    pujas = las_pujas_vivas(status)
    nuestros = los_nuestros(status)
    salida = []
    por_mirar = []
    for ficha in mercado:
        pid = _int(ficha.get("id"))
        if pid is None or pid in nuestros:
            continue
        cumple, por_que, datos = _cumple(ficha, catalogo, set(lineas_abiertas))
        if por_que == "sin fitness":
            # Pasa el puesto, el parte y el FF: solo falta saber sus
            # ultimos partidos.
            por_mirar.append(_quien(ficha))
        if not cumple:
            continue
        puja = pujas.get(pid)
        texto = (
            f"Candidato del criterio en el mercado del Computer: {_quien(ficha)}, "
            f"{millones(datos.get('precio'))}, {_coma(datos.get('media_ultimos'))} pts/partido en sus "
            f"últimos 4 jugados ({', '.join(str(x) for x in datos.get('ultimos') or [])}), FF "
            f"{_pct(datos.get('ff'))}. Cumple: {por_que}."
        )
        if puja:
            texto += f" Ya hay puja viva nuestra de {euros(puja)}."
        else:
            texto += " El mercado cambia a las 07:00."
        salida.append(_alarma(CANDIDATO, AVISO if puja else URGENTE, texto,
                              jugador_id=pid, nombre=ficha.get("name"),
                              datos={**datos, "puja_viva": puja}))
    nota = None
    if por_mirar:
        nota = ("sin los últimos partidos (`fitness`, del catálogo público) no se sabe si cumplen "
                "el criterio del hito 2: " + "; ".join(por_mirar))
    elif not catalogo and not any(f.get("fitness") is not None for f in mercado):
        nota = ("sin `fitness` (del catálogo público) en la foto; de todos modos, ninguno del "
                "mercado pasa el puesto, el parte y el FF del criterio")
    return salida, nota


# ============================================================
# TODO JUNTO
# ============================================================

def _con_desde(alarmas, previas, ahora) -> list:
    """Lo que no trae `desde` lo hereda de la misma alarma en la foto
    anterior; si no estaba, la hora de esta foto."""
    antes = {}
    for a in _lista(previas):
        a = _dict(a)
        if a.get("clave") and a.get("desde"):
            antes[a["clave"]] = a["desde"]
    for a in alarmas:
        if not a.get("desde"):
            a["desde"] = antes.get(a["clave"]) or _iso(ahora)
    return alarmas


def el_parte(status, *, catalogo=None, calendario=None, ahora=None, previas=None) -> dict:
    """
    Las alarmas de una foto:

        {"ok", "version", "at", "n", "urgentes", "avisos", "alarmas": [...],
         "sin_mirar": [motivo, ...]}

    `status`: el status.json (o un dict con sus piezas: meta, roster,
    lineup, solvency_clock, exposure, acquisition, pujas_del_dueno,
    summary). `catalogo`: el catalogo publico de Biwenger (la respuesta
    entera o `data.players`), para `fitness` y el estado mas reciente.
    `calendario`: el de LaLiga (`data/calendar/laliga_calendar.json`).
    `ahora`: la hora de referencia (si no, `meta.generated_at`).
    `previas`: las alarmas de la foto anterior, para `desde`.

    Pura y nunca lanza.
    """
    sin_mirar = []
    alarmas = []
    try:
        if not isinstance(status, dict):
            return {"ok": False, "version": VERSION, "at": None, "n": 0, "urgentes": 0,
                    "avisos": 0, "alarmas": [], "sin_mirar": ["sin status"]}
        momento = la_hora_de_la_foto(status, ahora)
        if momento is None:
            sin_mirar.append("sin la hora de la foto: `desde` y la caja no se miden")

        try:
            alarmas += los_jugadores(status, catalogo=catalogo, ahora=momento)
        except Exception as error:                  # noqa: BLE001
            sin_mirar.append(f"jugadores: {type(error).__name__}")
        try:
            alarmas += las_pujas(status, catalogo=catalogo)
        except Exception as error:                  # noqa: BLE001
            sin_mirar.append(f"pujas: {type(error).__name__}")
        try:
            de_caja, nota = la_caja_justa(status, calendario=calendario, ahora=momento)
            alarmas += de_caja
            if nota:
                sin_mirar.append(f"caja: {nota}")
        except Exception as error:                  # noqa: BLE001
            sin_mirar.append(f"caja: {type(error).__name__}")
        abiertas = []
        try:
            de_plantilla, abiertas = la_plantilla(status, catalogo=catalogo)
            alarmas += de_plantilla
        except Exception as error:                  # noqa: BLE001
            sin_mirar.append(f"plantilla: {type(error).__name__}")
        try:
            de_mercado, nota = los_candidatos(status, catalogo=catalogo, lineas_abiertas=abiertas)
            alarmas += de_mercado
            if nota:
                sin_mirar.append(f"mercado: {nota}")
        except Exception as error:                  # noqa: BLE001
            sin_mirar.append(f"mercado: {type(error).__name__}")

        alarmas = _con_desde(alarmas, previas, momento)
        alarmas.sort(key=lambda a: (0 if a["gravedad"] == URGENTE else 1,
                                    ORDEN.index(a["tipo"]) if a["tipo"] in ORDEN else 99,
                                    str(a.get("nombre") or "")))
        urgentes = sum(1 for a in alarmas if a["gravedad"] == URGENTE)
        return {"ok": True, "version": VERSION, "at": _iso(momento), "n": len(alarmas),
                "urgentes": urgentes, "avisos": len(alarmas) - urgentes,
                "alarmas": alarmas, "sin_mirar": sin_mirar}
    except Exception as error:                      # noqa: BLE001
        return {"ok": False, "version": VERSION, "at": None, "n": 0, "urgentes": 0, "avisos": 0,
                "alarmas": [], "sin_mirar": sin_mirar + [f"{type(error).__name__}: {error}"]}


def las_alarmas(status, **kwargs) -> list:
    """Solo la lista de `el_parte`. Nunca lanza."""
    try:
        return list(el_parte(status, **kwargs).get("alarmas") or [])
    except Exception:                               # noqa: BLE001
        return []


def en_texto(parte) -> str:
    """El parte en lineas para la consola. Nunca lanza."""
    try:
        p = _dict(parte)
        lineas = [f"LAS ALARMAS ({cuando(p.get('at'))}): {p.get('urgentes', 0)} urgente(s), "
                  f"{p.get('avisos', 0)} aviso(s)."]
        for a in _lista(p.get("alarmas")):
            lineas.append(f"  [{str(a.get('gravedad') or '').upper()}] {a.get('texto')}"
                          + (f"  (desde {a.get('desde')})" if a.get("desde") else ""))
        if not _lista(p.get("alarmas")):
            lineas.append("  Ninguna.")
        for nota in _lista(p.get("sin_mirar")):
            lineas.append(f"  Sin mirar: {nota}")
        return "\n".join(lineas)
    except Exception as error:                      # noqa: BLE001
        return f"LAS ALARMAS: no se pudieron escribir ({type(error).__name__})"
