"""
LA MEJORA NUEVA EN SOMBRA (05/12/2026, hito 7). Interruptor
`BORDALAS_LA_MEJORA_NUEVA_EN_SOMBRA`, nace APAGADO.

POR QUE EXISTE

    La mejora del once de siempre (`src/actions/la_mejora_del_once.py`)
    contesto NADA_QUE_HACER en 72 de 72 vueltas, y cuando pujo, puso +1 %
    en subastas que se ganan con +9 % (perdimos 22 de 29 disputadas con
    prima <= 2 %). El hito 7 la rehace en el paquete del cerebro unico
    (`src/gestor/`) y, antes de que toque dinero, la deja correr EN SOMBRA:
    en cada vuelta dice que haria y lo apunta. Se juzga con PUNTOS REALES
    hacia atras (`scripts/la_prueba_de_la_mejora.py`), nunca con su xP.

QUE HACE (solo con el interruptor; apagado, ni se lee nada)

    1. Los candidatos: los del Computer de hoy (el escaparate del panel),
       que no son nuestros, ni estan vetados por la orden (`no_pujar`), ni
       tienen ya una puja nuestra viva.
    2. Cada uno contra los titulares de su puesto del once guardado que no
       estan protegidos (`proteger` de `config/los_objetivos.json` y, si
       vive, de la orden): el sustituido es el que mas gana.
    3. EL CRITERIO UNICO (el del hito 2, en `los_objetivos.criterio_unico`):
       FF >= 80, sin parte medico, y mejorar al sustituido en >= 1,5 pts por
       partido en los ultimos 4 jugados; el portero, ademas, >= 5,3 en los
       ultimos 4 (o >= 5,2 de temporada con >= 4 en los ultimos 4) y <= 4,5
       M; el medio, >= 4 en los ultimos 4. Y el xP a 3 rondas
       (`src/gestor/xp.py`) por ronda tiene que ganar al menos la
       `ganancia_minima` de su puesto (0,3 con necesidad; 0,5 sin ella).
    4. La puja, la de `src/gestor/puja.py` (tesis PUNTOS), dentro de
       `maximumBid`.
    5. LA CAJA DEL PLAN. La base: la caja_peor de `la_caja_de_la_vuelta`
       (hito 6) si es de esta vuelta; si no, la foto (saldo - pujas
       vivas); si no, el panel. La puja se resuelve en el proximo reset
       (07:00 de Madrid). Se comprueba, con todas las pujas propuestas:
         - si se resuelve con una ronda en juego: base - pujas >= 1 M;
         - en cada plazo (primer partido de una ronda) hasta el primero
           de despues del reset: base - pujas + ventas >= 1 M;
         - en cada partido suelto (sin plazo, E56) de ese tramo: >= 0.
       La venta del sustituido (la oferta del Computer si la hay, si no
       el 95 % de su precio) cuenta solo en los puntos de despues de
       cobrarla: tras el reset y, si la ronda esta en juego, tras acabar.
       Lo que no cabe, no se propone (`NO_CABE_EN_LA_CAJA`).
    6. Se eligen, por ganancia por ronda, hasta `MAXIMO_POR_VUELTA`
       cambios sin repetir jugador, y se apunta UNA linea por vuelta en
       `data/gestor/plan_sombra.jsonl`: la caja, los cambios, los mejores
       descartados con su motivo, el modelo de puja y las violaciones de
       caja (comprobadas otra vez aparte: tienen que ser 0).

LO QUE NO HACE

    NUNCA ESCRIBE EN BIWENGER: no importa el escritor ni llama a la red
    (hay una prueba que lo comprueba). No toca la orden, ni la mejora de
    siempre, ni ningun libro de otro. Lo que corre en la vuelta nunca
    lanza: `en_la_vuelta` se llama al final de la mejora de siempre
    (`la_mejora_del_once.main`) y, apagado, vuelve sin hacer nada.
"""

from __future__ import annotations

import json
import os

from datetime import datetime, timedelta, timezone
from pathlib import Path


ENV = "BORDALAS_LA_MEJORA_NUEVA_EN_SOMBRA"          # nace APAGADO

ENCENDIDO = frozenset({"1", "true", "si", "yes"})

RAIZ = Path(__file__).resolve().parents[2]
# El libro, relativo a la raiz (la vuelta corre desde ella), como los de
# `la_caja_de_la_vuelta`: asi lo ve el censo de los libros.
PLAN = Path("data") / "gestor" / "plan_sombra.jsonl"
OBJETIVOS = RAIZ / "config" / "los_objetivos.json"
ORDEN = RAIZ / "config" / "la_orden_del_gestor.json"
STATUS = RAIZ / "dashboard" / "data" / "status.json"
CALENDARIO = RAIZ / "data" / "calendar" / "laliga_calendar.json"
CIERRES = RAIZ / "data" / "intelligence" / "puntos_por_jornada.jsonl"
ESCAPARATE = RAIZ / "data" / "trading" / "libro_del_escaparate.jsonl"
TABLON = RAIZ / "data" / "rival_intelligence" / "board_events.json"
PRECIOS = RAIZ / "data" / "autopilot" / "price_history.json"
PUJAS = RAIZ / "data" / "trading" / "bid_outcome_ledger.json"
CAJA = RAIZ / "data" / "trading" / "la_caja_de_la_vuelta.json"
FOTOS = RAIZ / "data"

KAPPA = 1_000_000               # el colchon del plan al primer partido
MAXIMO_POR_VUELTA = 2           # portero y medio compiten por la caja
VENTA = 0.95                    # lo que se espera cobrar del sustituido
HORAS_DE_PARTIDO = 3            # una ronda sigue en juego 3 h tras su ultimo saque
SANOS = frozenset({"ok", "warned"})
DESCARTADOS_QUE_SE_APUNTAN = 8

# Lo de siempre si `los_objetivos.json` no se puede leer (el mismo fichero).
CRITERIO_DE_SERIE = {
    "partidos_de_la_forma": 4, "ff_minimo": 80, "sin_parte_medico": True,
    "mejora_minima_pts_ronda": 1.5,
    "portero": {"ultimos_4_minimo": 5.3, "o_temporada_minimo": 5.2,
                "con_ultimos_4_minimo": 4.0, "precio_maximo": 4_500_000},
    "medio": {"ultimos_4_minimo": 4.0},
}
GANANCIA_DE_SERIE = {1: 0.3, 2: 0.5, 3: 0.3, 4: 0.5}


def activa() -> bool:
    """`BORDALAS_LA_MEJORA_NUEVA_EN_SOMBRA`, leido al llamarse. El UNICO
    sitio donde se lee. Nunca lanza."""
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in ENCENDIDO
    except Exception:                               # noqa: BLE001
        return False


# ============================================================
# AYUDAS QUE NUNCA LANZAN
# ============================================================

def _int(x, defecto=None):
    try:
        if x is None or isinstance(x, bool):
            return defecto
        return int(x)
    except (TypeError, ValueError, OverflowError):
        return defecto


def _num(x, defecto=None):
    try:
        if x is None or isinstance(x, bool):
            return defecto
        v = float(x)
        if v != v or v in (float("inf"), float("-inf")):
            return defecto
        return v
    except (TypeError, ValueError, OverflowError):
        return defecto


def _dict(x) -> dict:
    return x if isinstance(x, dict) else {}


def _lista(x) -> list:
    return x if isinstance(x, list) else []


def _hora(valor):
    if valor is None:
        return None
    try:
        t = valor if isinstance(valor, datetime) else datetime.fromisoformat(
            str(valor).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    return t


def _iso(t):
    t = _hora(t)
    return t.isoformat() if t else None


def _r(x, n=2):
    v = _num(x)
    return None if v is None else round(v, n)


# ============================================================
# 1. LOS OBJETIVOS Y LA ORDEN (puro)
# ============================================================

def los_objetivos(datos) -> dict:
    """
    `config/los_objetivos.json` ya leido, limpio:

        {"criterio", "ganancia": {pos: minima}, "necesidad": {pos: texto},
         "proteger": [{player_id, hasta}], "conservar": {ids}}

    Con basura o sin fichero, lo de serie (`CRITERIO_DE_SERIE`) y sin
    protegidos. Nunca lanza.
    """
    salida = {"criterio": dict(CRITERIO_DE_SERIE), "ganancia": dict(GANANCIA_DE_SERIE),
              "necesidad": {}, "proteger": [], "conservar": set()}
    try:
        d = _dict(datos)
        criterio = _dict(d.get("criterio_unico"))
        if criterio:
            salida["criterio"] = {**CRITERIO_DE_SERIE, **criterio,
                                  "portero": {**CRITERIO_DE_SERIE["portero"],
                                              **_dict(criterio.get("portero"))},
                                  "medio": {**CRITERIO_DE_SERIE["medio"],
                                            **_dict(criterio.get("medio"))}}
        for clave, fila in _dict(d.get("necesidad")).items():
            pos = _int(clave)
            if pos in GANANCIA_DE_SERIE and isinstance(fila, dict):
                g = _num(fila.get("ganancia_minima"))
                if g is not None:
                    salida["ganancia"][pos] = g
                salida["necesidad"][pos] = fila.get("necesidad")
        for fila in _lista(d.get("proteger")):
            pid = _int(_dict(fila).get("player_id"))
            if pid is not None:
                salida["proteger"].append({"player_id": pid, "hasta": _dict(fila).get("hasta")})
        salida["conservar"] = {_int(_dict(f).get("player_id")) for f in _lista(d.get("conservar"))
                               if _int(_dict(f).get("player_id")) is not None}
    except Exception:                               # noqa: BLE001
        pass
    return salida


def la_orden_vive(orden, ahora) -> bool:
    """Si la orden del gestor sigue viva (`caduca` despues de `ahora`)."""
    try:
        caduca = _hora(_dict(orden).get("caduca"))
        return caduca is not None and _hora(ahora) is not None and caduca > _hora(ahora)
    except Exception:                               # noqa: BLE001
        return False


def los_protegidos(objetivos, orden, ahora) -> set:
    """Los `proteger` de los objetivos (los que no han pasado su `hasta`)
    y, si la orden vive, los suyos. Nunca lanza."""
    salida = set()
    try:
        t = _hora(ahora)
        for fila in _dict(objetivos).get("proteger") or []:
            hasta = _hora(_dict(fila).get("hasta"))
            if hasta is None or t is None or hasta > t:
                salida.add(_int(fila.get("player_id")))
        if la_orden_vive(orden, ahora):
            for fila in _lista(_dict(orden).get("proteger")):
                salida.add(_int(_dict(fila).get("player_id")))
    except Exception:                               # noqa: BLE001
        pass
    salida.discard(None)
    return salida


def los_vetados(orden, ahora) -> set:
    """Los `no_pujar` de la orden, si vive. Nunca lanza."""
    try:
        if not la_orden_vive(orden, ahora):
            return set()
        return {_int(_dict(f).get("player_id")) for f in _lista(_dict(orden).get("no_pujar"))
                if _int(_dict(f).get("player_id")) is not None}
    except Exception:                               # noqa: BLE001
        return set()


# ============================================================
# 2. EL CRITERIO UNICO (puro)
# ============================================================

def cumple_el_criterio(entra, sale, criterio) -> tuple:
    """
    `(True, None)` o `(False, motivo)`. `entra` y `sale`: {posicion, ff,
    estado, forma, temporada, precio}. Nunca lanza.
    """
    try:
        c = {**CRITERIO_DE_SERIE, **_dict(criterio)}
        pos = _int(entra.get("posicion"))
        ff = _num(entra.get("ff"))
        if ff is None or ff < _num(c.get("ff_minimo"), 80):
            return False, "FF_BAJO"
        if c.get("sin_parte_medico") and str(entra.get("estado") or "ok") not in SANOS:
            return False, "PARTE_MEDICO"
        f_entra, f_sale = _num(entra.get("forma")), _num(sale.get("forma"))
        if f_entra is None:
            return False, "SIN_FORMA"
        if f_sale is not None and f_entra - f_sale < _num(c.get("mejora_minima_pts_ronda"), 1.5):
            return False, "NO_MEJORA_1_5"
        if pos == 1:
            por = {**CRITERIO_DE_SERIE["portero"], **_dict(c.get("portero"))}
            temporada = _num(entra.get("temporada"))
            vale = f_entra >= _num(por.get("ultimos_4_minimo"), 5.3) or (
                temporada is not None and temporada >= _num(por.get("o_temporada_minimo"), 5.2)
                and f_entra >= _num(por.get("con_ultimos_4_minimo"), 4.0))
            if not vale:
                return False, "PORTERO_FLOJO"
            tope = _num(por.get("precio_maximo"))
            if tope is not None and (_num(entra.get("precio")) or 0) > tope:
                return False, "PORTERO_CARO"
        elif pos == 3:
            med = {**CRITERIO_DE_SERIE["medio"], **_dict(c.get("medio"))}
            if f_entra < _num(med.get("ultimos_4_minimo"), 4.0):
                return False, "MEDIO_FLOJO"
        return True, None
    except Exception:                               # noqa: BLE001
        return False, "ERROR"


# ============================================================
# 3. LA CAJA DEL PLAN (puro)
# ============================================================

def el_proximo_reset(ahora):
    """Las proximas 07:00 de Madrid despues de `ahora` (en UTC)."""
    try:
        from src.gestor.puja import el_reset

        t = _hora(ahora)
        hoy = el_reset(t.astimezone(_madrid()).date().isoformat())
        if hoy is not None and hoy > t:
            return hoy
        manana = (t.astimezone(_madrid()).date() + timedelta(days=1)).isoformat()
        return el_reset(manana)
    except Exception:                               # noqa: BLE001
        return None


def _madrid():
    try:
        from zoneinfo import ZoneInfo

        return ZoneInfo("Europe/Madrid")
    except Exception:                               # noqa: BLE001
        return timezone(timedelta(hours=1))


def la_caja_del_plan(base, rondas, ahora, *, fuente=None, maximo_de_puja=None,
                     resuelve=None) -> dict:
    """
    Lo que hace falta para comprobar una puja:

        base                 la caja_peor de ahora (saldo - pujas vivas)
        resuelve             cuando se resuelve (el proximo reset)
        en_juego             la ronda en juego en ese momento (o None)
        cobra_desde          desde cuando se puede cobrar al sustituido
        puntos               [{cuando, umbral, que, jornada}]: los plazos
                             (umbral `KAPPA`) y los sueltos (umbral 0)
                             desde ahora hasta el primer plazo despues
                             del reset, incluido
        maximo_de_puja       `maximumBid`

    `rondas`: las de `la_caja_de_la_vuelta.las_rondas` (con `inicio`,
    `fin`, `es_plazo` y `suelto_sin_plazo`). Sin rondas, ningun punto: la
    comprobacion pide entonces base - pujas >= `KAPPA`. Nunca lanza.
    """
    t = _hora(ahora)
    salida = {"fuente": fuente, "base": _int(base), "kappa": KAPPA,
              "ahora": _iso(t), "resuelve": None, "en_juego": None, "cobra_desde": None,
              "puntos": [], "maximo_de_puja": _int(maximo_de_puja), "con_calendario": False}
    try:
        res = _hora(resuelve) or el_proximo_reset(t)
        salida["resuelve"] = _iso(res)
        validas = []
        for r in _lista(rondas):
            ini, fin = _hora(_dict(r).get("inicio")), _hora(_dict(r).get("fin"))
            if ini is not None:
                validas.append((ini, fin or ini, r))
        validas.sort(key=lambda x: x[0])
        salida["con_calendario"] = bool(validas)
        cobra = res
        for ini, fin, r in validas:
            if res is not None and ini <= res <= fin + timedelta(hours=HORAS_DE_PARTIDO):
                salida["en_juego"] = {"jornada": r.get("jornada"), "inicio": _iso(ini),
                                      "fin": _iso(fin)}
                cobra = fin + timedelta(hours=HORAS_DE_PARTIDO)
        salida["cobra_desde"] = _iso(cobra)
        for ini, fin, r in validas:
            if t is not None and ini <= t:
                continue
            if r.get("es_plazo"):
                salida["puntos"].append({"cuando": _iso(ini), "umbral": KAPPA, "que": "PLAZO",
                                         "jornada": r.get("jornada")})
                if res is not None and ini > res:
                    break
            elif r.get("suelto_sin_plazo"):
                salida["puntos"].append({"cuando": _iso(ini), "umbral": 0, "que": "SUELTO",
                                         "jornada": r.get("jornada")})
    except Exception:                               # noqa: BLE001
        pass
    return salida


def comprobar_la_caja(caja, pujas, ventas=0) -> list:
    """
    Las violaciones (lista vacia si ninguna) de unas pujas propuestas
    (`pujas`, el total) con las ventas de sus sustituidos (`ventas`, el
    total) contra `caja` (`la_caja_del_plan`). Nunca lanza: con basura, una
    violacion (no se propone a ciegas).
    """
    try:
        caja = _dict(caja)
        base = _int(caja.get("base"))
        if base is None:
            return ["SIN_CAJA"]
        pujado = _int(pujas, 0) or 0
        vendido = _int(ventas, 0) or 0
        maximo = _int(caja.get("maximo_de_puja"))
        malas = []
        if maximo is not None and pujado > maximo:
            malas.append(f"MAXIMO_DE_PUJA: {pujado} > {maximo}")
        if caja.get("en_juego") or not caja.get("con_calendario"):
            if base - pujado < KAPPA:
                que = "EN_JUEGO_AL_RESOLVER" if caja.get("en_juego") else "SIN_CALENDARIO"
                malas.append(f"{que}: {base - pujado} < {KAPPA}")
        cobra = _hora(caja.get("cobra_desde"))
        for p in _lista(caja.get("puntos")):
            cuando = _hora(p.get("cuando"))
            entra = vendido if (cobra is not None and cuando is not None and cobra < cuando) else 0
            queda = base - pujado + entra
            umbral = _int(p.get("umbral"), KAPPA)
            if queda < umbral:
                malas.append(f"{p.get('que')} {p.get('cuando')}: {queda} < {umbral}")
        return malas
    except Exception as error:                      # noqa: BLE001
        return [f"ERROR: {type(error).__name__}"]


# ============================================================
# 4. LA PROPUESTA (pura)
# ============================================================

def _ficha(p, liga, ff=None):
    """Lo que la mejora mira de un jugador: la ficha del escaparate o del
    once, completada con la de toda la liga."""
    p, lc = _dict(p), _dict(liga.get(_int(_dict(p).get("id"))))
    puntos = p.get("points") if p.get("points") is not None else lc.get("points")
    jugados = p.get("played") if p.get("played") is not None else lc.get("played")
    if jugados is None and p.get("played_home") is not None:
        jugados = (_int(p.get("played_home"), 0) or 0) + (_int(p.get("played_away"), 0) or 0)
    return {
        "id": _int(p.get("id")), "nombre": p.get("name") or lc.get("name"),
        "posicion": _int(p.get("position") if p.get("position") is not None else lc.get("position")),
        "team_id": _int(lc.get("team_id") if lc.get("team_id") is not None else p.get("team_id")),
        "points": puntos, "played": jugados,
        "precio": _int(p.get("price") if p.get("price") is not None else lc.get("price")),
        "ff": _num(ff if ff is not None else p.get("starter_probability")),
        "estado": lc.get("status") or p.get("status"),
        "sube": (None if _num(lc.get("price_increment", p.get("price_increment"))) is None
                 else _num(lc.get("price_increment", p.get("price_increment"))) > 0),
    }


def proponer(*, once, mercado, liga, ctx, modelo, caja, objetivos, cierres=(),
             protegidos=frozenset(), vetados=frozenset(), ya_pujados=frozenset(),
             plantilla=frozenset(), ofertas=None, probabilidades=None) -> dict:
    """
    El plan de UNA vuelta. Puro: todo lo que necesita llega por argumento.

        once            los 11 del once guardado (fichas con id, position…)
        mercado         los del Computer de hoy (fichas del escaparate)
        liga            {id: ficha de todaLaLiga}
        ctx             `xp.contexto`
        modelo          `puja.el_modelo`
        caja            `la_caja_del_plan`
        objetivos       `los_objetivos`
        cierres         las fotos de cierre de ANTES de ahora ({id: [pts,
                        jugados, ...]}), en orden
        ofertas         {id: lo que ofrece hoy el Computer por un nuestro}
        probabilidades  {id: % de FF} de los nuestros

    Devuelve {"cambios", "descartados", "candidatos", "violaciones",
    "motivo"}. Nunca lanza.
    """
    from src.gestor import puja as P, xp as X

    salida = {"cambios": [], "descartados": [], "candidatos": 0, "violaciones": [],
              "motivo": None}
    try:
        liga = liga if isinstance(liga, dict) else {}
        objetivos = objetivos if isinstance(objetivos, dict) else los_objetivos(None)
        criterio = objetivos.get("criterio") or CRITERIO_DE_SERIE
        ganancia = objetivos.get("ganancia") or GANANCIA_DE_SERIE
        ofertas = ofertas if isinstance(ofertas, dict) else {}
        probabilidades = probabilidades if isinstance(probabilidades, dict) else {}
        n_forma = _int(criterio.get("partidos_de_la_forma"), X.FORMA) or X.FORMA
        nuestros = {_int(x) for x in plantilla or ()} | {
            _int(_dict(p).get("id")) for p in once or []}

        def con_forma(f):
            serie = X.la_serie(f["id"], cierres, f["points"], f["played"])
            f["forma"] = X.forma(serie, n_forma)
            f["temporada"] = X.de_temporada(f["points"], f["played"])
            f["xp"] = X.xp_rondas(ctx, {"points": f["points"], "played": f["played"],
                                       "position": f["posicion"], "team_id": f["team_id"]},
                                  f["ff"])
            return f

        titulares = []
        for p in once or []:
            pid = _int(_dict(p).get("id"))
            if pid is None or pid in protegidos:
                continue
            ff = probabilidades.get(pid)
            if ff is None:
                ff = _dict(p).get("starter_probability")
            titulares.append(con_forma(_ficha(p, liga, ff)))

        posibles = []
        for p in mercado or []:
            f = _ficha(p, liga)
            if f["id"] is None or f["id"] in nuestros:
                continue
            salida["candidatos"] += 1
            if f["id"] in vetados:
                salida["descartados"].append({"id": f["id"], "nombre": f["nombre"],
                                              "motivo": "VETADO_POR_LA_ORDEN"})
                continue
            if f["id"] in ya_pujados:
                salida["descartados"].append({"id": f["id"], "nombre": f["nombre"],
                                              "motivo": "YA_HAY_PUJA_NUESTRA"})
                continue
            if not f["precio"] or f["posicion"] is None:
                continue
            f = con_forma(f)
            mejor, motivo = None, "SIN_TITULAR_DE_SU_PUESTO"
            for s in titulares:
                if s["posicion"] != f["posicion"]:
                    continue
                ok, por_que = cumple_el_criterio(f, s, criterio)
                if not ok:
                    motivo = por_que
                    continue
                xe, xs = f["xp"].get("por_ronda"), s["xp"].get("por_ronda")
                if xe is None:
                    motivo = "SIN_XP"
                    continue
                gana = xe - (xs or 0.0)
                if gana < (ganancia.get(f["posicion"]) if ganancia.get(f["posicion"]) is not None
                           else 0.5):
                    motivo = "GANA_POCO"
                    continue
                if mejor is None or gana > mejor[0]:
                    mejor = (gana, s)
            if mejor is None:
                salida["descartados"].append({"id": f["id"], "nombre": f["nombre"],
                                              "posicion": f["posicion"], "forma": _r(f["forma"]),
                                              "motivo": motivo})
                continue
            gana, s = mejor
            puja = P.la_puja(modelo, f["precio"], sube=f["sube"],
                             puntos=P.da_puntos(f["forma"], f["ff"], f["posicion"]),
                             tesis="PUNTOS", maximo=_dict(caja).get("maximo_de_puja"))
            if puja is None:
                salida["descartados"].append({"id": f["id"], "nombre": f["nombre"],
                                              "motivo": "SIN_PUJA_POSIBLE"})
                continue
            oferta = _int(ofertas.get(s["id"]))
            venta = oferta if oferta else int((s["precio"] or 0) * VENTA)
            posibles.append({
                "entra": f["id"], "entra_nombre": f["nombre"], "sale": s["id"],
                "sale_nombre": s["nombre"], "posicion": f["posicion"],
                "ganancia_por_ronda": _r(gana, 3),
                "xp_entra": _r(f["xp"].get("por_ronda"), 3), "xp_sale": _r(s["xp"].get("por_ronda"), 3),
                "xp_rondas_entra": f["xp"].get("rondas"), "xp_motivo": f["xp"].get("motivo"),
                "forma_entra": _r(f["forma"]), "forma_sale": _r(s["forma"]),
                "ff_entra": f["ff"], "ff_sale": s["ff"], "sube": f["sube"],
                "precio": f["precio"], "puja": puja["importe"], "prima": puja["prima"],
                "p_ganar": _r(puja["p_ganar"], 3), "p_rival": _r(puja["p_rival"], 3),
                "regla_de_la_puja": puja["regla"], "venta": venta,
                "venta_de": "OFERTA_DEL_COMPUTER" if oferta else "95_POR_CIENTO",
                "pts_ronda_por_millon": _r(gana / (puja["importe"] / 1e6), 3)
                if puja["importe"] else None,
            })

        posibles.sort(key=lambda c: (-(c["ganancia_por_ronda"] or 0), c["puja"]))
        usados, pujado, vendido = set(), 0, 0
        for c in posibles:
            if len(salida["cambios"]) >= MAXIMO_POR_VUELTA:
                break
            if c["entra"] in usados or c["sale"] in usados:
                continue
            malas = comprobar_la_caja(caja, pujado + c["puja"], vendido + c["venta"])
            if malas:
                salida["descartados"].append({"id": c["entra"], "nombre": c["entra_nombre"],
                                              "motivo": "NO_CABE_EN_LA_CAJA", "puja": c["puja"],
                                              "sale": c["sale_nombre"], "por_que": malas[:3]})
                continue
            usados |= {c["entra"], c["sale"]}
            pujado += c["puja"]
            vendido += c["venta"]
            c["caja_al_resolver"] = (_int(_dict(caja).get("base"), 0) or 0) - pujado
            salida["cambios"].append(c)

        salida["violaciones"] = violaciones(salida["cambios"], caja)
        salida["descartados"] = salida["descartados"][:DESCARTADOS_QUE_SE_APUNTAN]
        salida["motivo"] = "PROPONE" if salida["cambios"] else "NADA_QUE_PROPONER"
    except Exception as error:                      # noqa: BLE001
        salida["motivo"] = f"ERROR: {type(error).__name__}: {error}"
    return salida


def violaciones(cambios, caja) -> list:
    """La comprobacion APARTE de la caja de los cambios elegidos (el
    criterio de encendido pide 0 en el 100 % de las vueltas). Nunca
    lanza."""
    try:
        pujado = sum(_int(_dict(c).get("puja"), 0) or 0 for c in cambios or [])
        vendido = sum(_int(_dict(c).get("venta"), 0) or 0 for c in cambios or [])
        if not cambios:
            return []
        return comprobar_la_caja(caja, pujado, vendido)
    except Exception as error:                      # noqa: BLE001
        return [f"ERROR: {type(error).__name__}"]


# ============================================================
# 5. EL DISCO Y LA VUELTA
# ============================================================

def _leer(ruta, defecto):
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except Exception:                               # noqa: BLE001
        return defecto


def _leer_jsonl(ruta) -> list:
    filas = []
    try:
        for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
            linea = linea.strip()
            if not linea:
                continue
            try:
                filas.append(json.loads(linea))
            except ValueError:
                continue
    except Exception:                               # noqa: BLE001
        pass
    return filas


def _la_ultima_foto(carpeta=None) -> dict:
    try:
        fotos = sorted(Path(carpeta or FOTOS).glob("snapshot_*.json"))
        return _leer(fotos[-1], {}) if fotos else {}
    except Exception:                               # noqa: BLE001
        return {}


def los_cierres_de_antes(filas, ahora) -> list:
    """Las fotos de cierre (`puntos_por_jornada.jsonl`) cerradas antes de
    `ahora`, en orden: solo su `players`. Nunca lanza."""
    try:
        t = _hora(ahora)
        buenas = []
        for f in filas or []:
            cuando = _hora(_dict(f).get("cerrada_en")) or _hora(_dict(f).get("at"))
            if cuando is not None and (t is None or cuando < t) and isinstance(f.get("players"), dict):
                buenas.append((cuando, f["players"]))
        buenas.sort(key=lambda x: x[0])
        return [p for _, p in buenas]
    except Exception:                               # noqa: BLE001
        return []


def el_modelo_de_puja(escaparates, eventos, precios, cierres_filas, libro_de_pujas):
    """El modelo de `puja`, con la forma de cada subasta medida con los
    cierres de antes de su dia. Nunca lanza (modelo vacio)."""
    from src.gestor import puja as P, xp as X

    try:
        ordenados = sorted(
            ((_hora(_dict(f).get("cerrada_en")), _dict(f).get("players"))
             for f in cierres_filas or [] if _hora(_dict(f).get("cerrada_en"))
             and isinstance(_dict(f).get("players"), dict)),
            key=lambda x: x[0])

        def forma_de(pid, dia, ficha):
            reset = P.el_reset(dia)
            antes = [pl for t, pl in ordenados if reset is not None and t < reset]
            return X.forma(X.la_serie(pid, antes, ficha.get("points"), ficha.get("played")))

        subastas = P.las_subastas(escaparates, eventos, precios=precios, forma_de=forma_de)
        return P.el_modelo(subastas, libro_de_pujas)
    except Exception:                               # noqa: BLE001
        return P.entrenar([])


def la_base(status, ahora, *, caja_ruta=None, carpeta_fotos=None, calendario=None) -> dict:
    """
    {fuente, base, maximo_de_puja, rondas, ya_pujados}: la caja_peor de
    `la_caja_de_la_vuelta` si es de esta vuelta; si no, la foto; si no, el
    panel. Las rondas, las de la caja o las del calendario. Nunca lanza.
    """
    salida = {"fuente": None, "base": None, "maximo_de_puja": None, "rondas": [],
              "ya_pujados": set()}
    try:
        from src.analysis import la_caja_de_la_vuelta as C

        rondas_del_calendario = C.las_que_vienen(C.las_rondas(calendario or {}), ahora)
        caja = C.leer(caja_ruta or CAJA)
        if caja and C.es_de_esta_vuelta(caja, ahora=ahora):
            plazo = C.el_proximo_plazo(caja.get("plazos"), ahora)
            desglose = C.el_desglose(caja, plazo.get("inicio") if plazo else None)
            if desglose:
                salida.update({"fuente": "LA_CAJA_DE_LA_VUELTA", "base": desglose["caja_peor"],
                               "maximo_de_puja": _int(_dict(caja.get("foto")).get("maximo_de_puja")),
                               "rondas": caja.get("plazos") or rondas_del_calendario,
                               "ya_pujados": {_int(k) for k in desglose["por_jugador"]}})
                return salida
        foto = C.la_foto(_la_ultima_foto(carpeta_fotos))
        if foto and foto.get("saldo") is not None:
            pujas = {_int(k): _int(_dict(v).get("amount"), 0) or 0
                     for k, v in _dict(foto.get("pujas_vivas")).items()}
            salida.update({"fuente": "LA_FOTO", "base": foto["saldo"] - sum(pujas.values()),
                           "maximo_de_puja": foto.get("maximo_de_puja"),
                           "rondas": rondas_del_calendario, "ya_pujados": set(pujas)})
            return salida
        resumen = _dict(_dict(status).get("summary"))
        saldo = _int(resumen.get("balance"))
        if saldo is not None:
            comprometido = _int(_dict(_dict(status).get("pujas_del_dueno")).get("committed"))
            if comprometido is None:
                comprometido = _int(_dict(_dict(status).get("solvency_clock")).get("committed_bids"), 0)
            pujados = set()
            for op in _lista(_dict(_dict(status).get("exposure")).get("operations")):
                pujados |= {_int(x) for x in _lista(_dict(op).get("player_ids"))
                            if _int(x) is not None}
            salida.update({"fuente": "EL_PANEL", "base": saldo - (comprometido or 0),
                           "maximo_de_puja": _int(resumen.get("maximum_bid")),
                           "rondas": rondas_del_calendario, "ya_pujados": pujados})
    except Exception:                               # noqa: BLE001
        pass
    return salida


def las_ofertas(status) -> dict:
    """{id: importe} de las ofertas vivas del Computer por los nuestros
    (`offers` del panel). Nunca lanza."""
    salida = {}
    try:
        for o in _lista(_dict(status).get("offers")):
            o = _dict(o)
            ids = _lista(o.get("player_ids"))
            if str(o.get("counterparty") or "").upper() != "COMPUTER" or len(ids) != 1:
                continue
            if o.get("expired"):
                continue
            pid, importe = _int(ids[0]), _int(o.get("amount"))
            if pid is not None and importe:
                salida[pid] = max(salida.get(pid, 0), importe)
    except Exception:                               # noqa: BLE001
        pass
    return salida


def apuntar(fila, ruta=None) -> bool:
    """Una linea mas en el plan en sombra. True si se escribio. Nunca
    lanza."""
    try:
        Path(ruta or PLAN).parent.mkdir(parents=True, exist_ok=True)
        # `Path(ruta or PLAN)` tal cual: es lo que lee el censo de los
        # libros (`los_libros.escritos_por_el_codigo`).
        with Path(ruta or PLAN).open("a", encoding="utf-8") as f:
            f.write(json.dumps(fila, ensure_ascii=False, default=str) + "\n")
        return True
    except Exception:                               # noqa: BLE001
        return False


def correr(*, ahora=None, rutas=None, apuntar_en=None) -> dict:
    """
    UNA vuelta de la mejora nueva en sombra: lee, propone y apunta una
    linea. `rutas` cambia de donde se lee (claves: status, calendario,
    cierres, escaparate, tablon, precios, pujas, caja, fotos, objetivos,
    orden); `apuntar_en`, donde se escribe. Apagada, no lee nada y
    devuelve {"activa": False, "motivo": "APAGADA"}. Nunca lanza.
    """
    salida = {"activa": activa(), "motivo": None, "apuntada": False, "fila": None}
    if not salida["activa"]:
        salida["motivo"] = "APAGADA"
        return salida
    try:
        from src.gestor import puja as P, xp as X

        r = {"status": STATUS, "calendario": CALENDARIO, "cierres": CIERRES,
             "escaparate": ESCAPARATE, "tablon": TABLON, "precios": PRECIOS, "pujas": PUJAS,
             "caja": CAJA, "fotos": FOTOS, "objetivos": OBJETIVOS, "orden": ORDEN,
             **_dict(rutas)}
        t = _hora(ahora) or datetime.now(timezone.utc)
        status = _dict(_leer(r["status"], {}))
        calendario = _dict(_leer(r["calendario"], {}))
        filas_cierres = _leer_jsonl(r["cierres"])
        objetivos = los_objetivos(_leer(r["objetivos"], {}))
        orden = _dict(_leer(r["orden"], {}))

        liga = {}
        for p in _lista(_dict(status.get("todaLaLiga")).get("players")):
            if _int(_dict(p).get("id")) is not None:
                liga[_int(p["id"])] = p
        once = _lista(_dict(status.get("lineup")).get("players"))
        mercado = _lista(_dict(status.get("libro_del_escaparate")).get("players"))
        plantilla = {_int(_dict(p).get("id")) for p in
                     _lista(_dict(status.get("roster")).get("players"))}
        probabilidades = {}
        for bloque in ("roster", "lineup"):
            for p in _lista(_dict(status.get(bloque)).get("players")):
                pid = _int(_dict(p).get("id"))
                if pid is not None and p.get("starter_probability") is not None \
                        and pid not in probabilidades:
                    probabilidades[pid] = p.get("starter_probability")

        base = la_base(status, t, caja_ruta=r["caja"], carpeta_fotos=r["fotos"],
                       calendario=calendario)
        caja = la_caja_del_plan(base["base"], base["rondas"], t, fuente=base["fuente"],
                                maximo_de_puja=base["maximo_de_puja"])
        clasificacion = _dict(_dict(status.get("league_center")).get("laliga")).get("standings")
        ctx = X.contexto(list(liga.values()), calendario, clasificacion, t)
        modelo = el_modelo_de_puja(_leer_jsonl(r["escaparate"]), _leer(r["tablon"], []),
                                   _dict(_leer(r["precios"], {})).get("players"),
                                   filas_cierres, _leer(r["pujas"], None))

        if not once or not mercado or base["base"] is None:
            plan = {"cambios": [], "descartados": [], "candidatos": len(mercado),
                    "violaciones": [],
                    "motivo": "SIN_DATOS: " + ", ".join(
                        x for x, falta in (("once", not once), ("mercado", not mercado),
                                           ("caja", base["base"] is None)) if falta)}
        else:
            plan = proponer(
                once=once, mercado=mercado, liga=liga, ctx=ctx, modelo=modelo, caja=caja,
                objetivos=objetivos, cierres=los_cierres_de_antes(filas_cierres, t),
                protegidos=los_protegidos(objetivos, orden, t),
                vetados=los_vetados(orden, t), ya_pujados=base["ya_pujados"],
                plantilla=plantilla, ofertas=las_ofertas(status),
                probabilidades=probabilidades)

        fila = {
            "version": 1, "at": t.isoformat(), "vuelta": os.environ.get("GITHUB_RUN_ID"),
            "motivo": plan["motivo"], "caja": caja,
            "cambios": plan["cambios"], "descartados": plan["descartados"],
            "candidatos": plan["candidatos"], "violaciones": plan["violaciones"],
            "xp": {"con_calendario": ctx.get("con_calendario"), "motivo": ctx.get("motivo"),
                   "rondas": [x.get("label") for x in ctx.get("rondas") or []]},
            "modelo_de_puja": {**P.resumen(modelo), "ajuste": modelo.get("ajuste")},
        }
        salida["fila"] = fila
        salida["motivo"] = plan["motivo"]
        salida["apuntada"] = apuntar(fila, apuntar_en)
    except Exception as error:                      # noqa: BLE001
        salida["motivo"] = f"ERROR: {type(error).__name__}: {error}"
    return salida


def en_la_vuelta() -> dict | None:
    """Lo que llama la mejora de siempre al acabar. Apagada, None sin leer
    nada. Encendida, corre, imprime un resumen y nunca lanza."""
    try:
        if not activa():
            return None
        r = correr()
        fila = r.get("fila") or {}
        caja = fila.get("caja") or {}
        print("=" * 100)
        print("LA MEJORA NUEVA EN SOMBRA (no escribe en Biwenger)")
        print("=" * 100)
        print(f"  {r.get('motivo')}  caja {caja.get('fuente')} {caja.get('base')}  "
              f"resuelve {caja.get('resuelve')}  en juego {bool(caja.get('en_juego'))}  "
              f"apuntada {r.get('apuntada')}")
        for c in fila.get("cambios") or []:
            print(f"  entra {c['entra_nombre']} por {c['sale_nombre']}: "
                  f"{c['ganancia_por_ronda']:+} pts/ronda, puja {c['puja']:,} "
                  f"({c['prima']:+.1%}, P(ganar) {c['p_ganar']}, {c['regla_de_la_puja']})")
        if fila.get("violaciones"):
            print(f"  VIOLACIONES DE CAJA: {fila['violaciones']}")
        return r
    except Exception as error:                      # noqa: BLE001
        print(f"  la mejora nueva en sombra: {type(error).__name__}")
        return None


def main() -> int:
    if not activa():
        print(f"LA MEJORA NUEVA EN SOMBRA: apagada ({ENV}).")
        return 0
    en_la_vuelta()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
