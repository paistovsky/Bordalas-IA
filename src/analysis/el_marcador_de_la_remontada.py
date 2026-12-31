"""
EL MARCADOR DE LA REMONTADA (31/12/2026, V8). Nace APAGADO.

POR QUE EXISTE

    La estrategia del 31/12 (`docs/LA-ESTRATEGIA.md`) cambia de modo de
    juego en tres hitos (J22, J28 y J33) segun a cuantos puntos estemos de
    Pollo, y apunta P(1.º) y P(top 2) de un Monte Carlo que se corrio a
    mano fuera del repo (mc_r.py). El dueño quiere ver en el panel donde
    estamos sin hacer cuentas: «A X de Pollo · P(1.º) Y % · P(top 2) Z % ·
    Modo: ...». Esto hace esas cuentas, siempre igual, con lo que ya esta
    en el disco.

QUE CALCULA (con lo que haya; lo que falte lo dice en `falta`)

    1. LA CLASIFICACION. Los puntos de cada manager de la ultima entrada
       del marcador (`data/intelligence/marcador.json`), y la distancia al
       1.º y al 2.º. «A X de Pollo» es la distancia al mejor de los demas
       (hoy Pollo); si vamos primeros, cuanto le sacamos. LA-ESTRATEGIA
       dice «de Pollo» porque el 31/12 Pollo es el lider: es la misma
       lectura mientras vaya primero. Si otro le adelanta, la tarjeta
       nombra al que va delante («A X de Luismi»), el detalle lo avisa y
       `a_pollo` sigue diciendo a cuanto esta Pollo.
    2. LA MEDIA DE LAS ULTIMAS 8 JORNADAS de cada uno, y su desviacion.
       Lo de cada jornada sale de restar la clasificacion acumulada de dos
       entradas seguidas del marcador (la misma resta que ya usa
       `marcador.py`). Solo cuentan las jornadas enteras y en su orden: ni
       las partes aplazadas («Jornada 8 (aplazada)»), ni las adelantadas
       (la J23 del 02/12, dos partidos, cerrada entre la J14 y la J15), ni
       las entradas sin puntos (la ronda en juego, que Biwenger no suma
       hasta que cierra). Con el marcador del 31/12 son la J10 a la J17:
       Pepe 57,5, Pollo 61,8 y Luismi 61,1, las de LA-ESTRATEGIA.
    3. LAS JORNADAS QUE QUEDAN: con el calendario de LaLiga (el
       `laliga_calendar.json` que usa el bot o, si no esta, el que se
       rehace con `calendar_changes.jsonl`), las jornadas despues de la
       ultima cerrada, sin la J23, que va aparte; y si alguna ya cerrada
       tiene partidos sin sumar (un aplazado), la parte que falta. Sin
       calendario, la 1 a la 38; las que el calendario no trae cuentan
       enteras y se dice en `falta`.
    4. LA PARTE 2 DE LA J23 (dom 07/02/2027). Con `rollingLockout` (desde
       el 01/12) Biwenger la puntua con el once guardado al empezar la J23
       (el del 02/12), y los vendidos SI puntuan (medido con la J8, ver
       `la_fase_de_la_jornada.py`). El nuestro esta en el marcador
       (`jornadas['4921']['mi_once']`): cada jugador cuyo club juega esos
       partidos suma su media por jornada de la temporada
       (`puntos_por_jornada.jsonl`; sin ella, 5 puntos, estimacion). Sin
       saber su club (sin foto), cada uno cuenta 16 de cada 20 (los clubes
       que juegan los 8 partidos), estimacion. Los rivales, sin su once,
       con un parametro marcado «estimacion»: Pollo 15 y Luismi 10 (de
       LA-ESTRATEGIA: Pollo tiene unos 3 por jugar; con nuestros ~45 a
       Luismi le sacariamos ~15) y los demas un once medio (11 x 16/20 x 5
       = 44).
    5. P(1.º) Y P(TOP 2): Monte Carlo SEMBRADO (`SEMILLA`, siempre lo
       mismo con los mismos datos). En cada vuelta, cada manager suma sus
       puntos, su J23-2 y lo que quede, una normal con la media y la
       desviacion de sus ultimas 8 escaladas a las jornadas que quedan
       (la suma de K jornadas normales: media K x m, desviacion raiz(K) x
       d). La J23-2 entra como su estimacion, sin azar. Ademas, lo mismo
       con +4 y +7 por jornada para nosotros (la tabla del objetivo de
       LA-ESTRATEGIA), con los mismos numeros al azar.
    6. EL MODO, con la tabla de hitos de LA-ESTRATEGIA (la distancia es
       al lider, hoy Pollo; ver el punto 1):

           J22  a <= 84 de Pollo: seguimos; 85-119: ultimo empujon;
                >= 120: modo plata (primas <= 6 %)
           J28  a < 45: normal; 45-90 y con >= 20 sobre el 3.º: asalto;
                si no: plata
           J33  a < 25: normal; 25-60: asalto; > 60: plata

       Antes de la J22, el plan de la remontada, y lo que diria la J22 si
       fuera hoy (con la distancia real y con la J23-2 estimada). Pasado
       un hito, manda la distancia a la que se cerro esa jornada (la
       entrada del marcador de esa jornada; si no esta, la de hoy, y se
       dice). Si la J23-2 aun no ha sumado, tambien la lectura con la
       J23-2 estimada (`con_la_fase`), y la tarjeta enseña las dos si no
       dicen lo mismo: no se elige por el dueño cual manda.

LA REVISION (31/12/2026, V8): lo que se arreglo tras el revisor

    - Con la J23-2 estimada se rehace la clasificacion entera (cada uno
      con su estimacion), no solo la distancia al lider: el margen sobre
      el 3.º de la J28 resta lo del 3.º, no lo de Pollo.
    - La J23-2 y las partes de un aplazado cuentan hasta que Biwenger
      cierra su ronda aparte, no hasta que empiezan sus partidos: sus
      puntos no estan en la clasificacion hasta entonces.
    - Pasada la J22, el modo en vigor lleva tambien la lectura con la
      J23-2 si aun no se ha jugado (la revision es el 02/02 y la J23-2 el
      07/02).
    - La hora de cada entrada del marcador se lee con el lector de la
      casa (`marcador._hora_del_sello`: el `+00:00` es hora de Madrid).
    - Si el lider no es Pollo, se dice.
    - Las jornadas que el calendario no trae cuentan enteras y se dice.

NUNCA LANZA

    Con datos rotos o que faltan devuelve lo que pueda, con `ok` False si
    no hay ni clasificacion, y en `falta` lo que no pudo mirar.

QUE NO HACE

    No llama a Biwenger, no escribe ningun fichero, no puja, no vende y no
    toca el once. No lo lee ningun motor: es para el panel y el gestor.
    Las cuentas (`el_marcador_de_la_remontada`) son puras: ni disco, ni
    red, ni reloj. `las_fuentes` es lo unico que lee disco (solo lectura,
    ficheros locales); `calcular` junta las dos y, sin `ahora`, mira el
    reloj.

EL INTERRUPTOR

    `BORDALAS_EL_MARCADOR_DE_LA_REMONTADA`, leido en `activo()` al
    llamarse, con el patron de la casa. Solo decide si el panel publica el
    bloque (`dashboard_state._publicar_el_marcador_de_la_remontada`).
    Apagado, el panel no lee nada de esto y el status.json es identico. El
    script `scripts/el_marcador_de_la_remontada.py` no lo mira.
"""

from __future__ import annotations

import json
import math
import os
import random

from datetime import datetime, timezone
from pathlib import Path


ENV = "BORDALAS_EL_MARCADOR_DE_LA_REMONTADA"

RAIZ = Path(__file__).resolve().parents[2]

MARCADOR = RAIZ / "data" / "intelligence" / "marcador.json"
TABLON = RAIZ / "data" / "rival_intelligence" / "board_events.json"
CALENDARIO = RAIZ / "data" / "calendar" / "laliga_calendar.json"
CAMBIOS_DEL_CALENDARIO = RAIZ / "data" / "calendar" / "calendar_changes.jsonl"
PUNTOS_POR_JORNADA = RAIZ / "data" / "intelligence" / "puntos_por_jornada.jsonl"

YO = 14175949
POLLO = 14145555
LUISMI = 14156489

# Como los llama LA-ESTRATEGIA. Los demas, con su nombre de Biwenger.
NOMBRES_CORTOS = {YO: "Pepe", POLLO: "Pollo", LUISMI: "Luismi"}

# Las rondas de la temporada 2026/27 en esta liga: la J1 es la 4899 y la
# Jornada N es la 4898 + N hasta la J38 (4936), las mismas de
# `marcador.PRIMERA_JORNADA`. Las partes aplazadas llevan otros numeros
# (4937, 5125, 5176, 5202, 5203). Solo se usa si el tablon no dice el
# nombre de la ronda.
PRIMERA_RONDA = 4899
JORNADAS = 38
ULTIMA_RONDA = PRIMERA_RONDA + JORNADAS - 1

# Una jornada que salta mas de 2 numeros sobre la ultima en orden es un
# adelantado (la J23 tras la J14). Con 2 cabe un aplazado entero en medio
# (la J9 tras la J7, con la J8 sin sumar).
SALTO_MAXIMO = 2

VENTANA = 8
SIMULACIONES = 20_000
# El dia de la J23-2. Fija: con los mismos datos, las mismas cifras.
SEMILLA = 20_270_207
MEJORAS = (4, 7)
# Si un manager no tiene desviacion (menos de 2 jornadas), esta. Es la de
# Pepe en sus ultimas 8 del 31/12 (15,6), redondeada.
DESVIACION_POR_DEFECTO = 15.0

# LA PARTE 2 DE LA J23.
FASE = 23
RONDA_DEL_ONCE_DE_LA_FASE = 4921
PUNTOS_POR_JUGADOR = 5.0                # estimacion (LA-ESTRATEGIA: 9 -> ~45)
CLUBES = 20
JUGADORES_DEL_ONCE = 11
PARTIDOS_DE_LA_FASE = 8                 # sin calendario: los 8 de febrero
ESTIMACION_DE_LA_FASE = {POLLO: 15.0, LUISMI: 10.0}

HITOS = (22, 28, 33)

REMONTADA = "REMONTADA"
SEGUIMOS = "SEGUIMOS"
ULTIMO_EMPUJON = "ULTIMO_EMPUJON"
PLATA = "PLATA"
NORMAL = "NORMAL"
ASALTO = "ASALTO"

# LA-ESTRATEGIA dice «de Pollo» porque el 31/12 es el lider; aqui se mide
# al lider (el mejor de los demas), la misma lectura mientras Pollo vaya
# primero. Si no, la tarjeta lo avisa (ver `la_frase`).
REGLAS = {
    22: "J22: a 84 o menos del líder, seguimos; a 85-119, último empujón; "
        "a 120 o más, modo plata",
    28: "J28: a menos de 45, normal; a 45-90 y con 20 o más sobre el 3.º, "
        "asalto; si no, plata",
    33: "J33: a menos de 25, normal; a 25-60, asalto; a más de 60, plata",
}

TEXTOS = {
    REMONTADA: "remontada",
    SEGUIMOS: "seguimos",
    ULTIMO_EMPUJON: "último empujón",
    PLATA: "plata",
    NORMAL: "normal",
    ASALTO: "asalto",
}


def activo() -> bool:
    """`BORDALAS_EL_MARCADOR_DE_LA_REMONTADA`, leido al llamarse, con el
    patron de la casa (el de `el_paso_0.ENCENDIDO`). El UNICO sitio donde
    se lee. Nunca lanza."""

    try:
        return str(os.environ.get(ENV, "")).strip().lower() in {
            "1", "true", "yes", "si", "sí", "on"}
    except Exception:                               # noqa: BLE001
        return False


# ============================================================
# LO PEQUEÑO
# ============================================================


def _int(valor):
    """Entero o None. Los booleanos no son enteros aqui. Nunca lanza."""
    try:
        if isinstance(valor, bool) or valor is None:
            return None
        if isinstance(valor, float) and not math.isfinite(valor):
            return None
        return int(valor)
    except (TypeError, ValueError, OverflowError):
        return None


def _num(valor):
    """Numero finito o None. Nunca lanza."""
    try:
        if isinstance(valor, bool) or valor is None:
            return None
        x = float(valor)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError, OverflowError):
        return None


def _momento(valor):
    """ISO o epoch a datetime con zona (sin zona, UTC). None si no se puede.
    Para las horas de las entradas del marcador, `_sello`."""
    try:
        if isinstance(valor, bool) or valor is None:
            return None
        if isinstance(valor, (int, float)):
            return datetime.fromtimestamp(float(valor), tz=timezone.utc)
        t = datetime.fromisoformat(str(valor).strip().replace("Z", "+00:00"))
        return t if t.tzinfo is not None else t.replace(tzinfo=timezone.utc)
    except Exception:                               # noqa: BLE001
        return None


def _sello(valor):
    """
    LA HORA DEL MARCADOR (31/12/2026, V8, revision). La hora de una
    entrada del marcador (`datos_de`, `visto`, `escrito_en`) con su zona
    de verdad, con el lector de la casa (`marcador._hora_del_sello`): el
    sello de la foto es hora de Madrid guardada con la etiqueta `+00:00`,
    y `visto` / `escrito_en` son hora de Madrid sin zona. Leidas como UTC
    salian 1-2 h adelantadas (el 31/12, «08:15+00:00» eran las 07:15 UTC)
    y ese desfase pasaba a la mediana del calendario de las adelantadas, al
    `ahora` por defecto y a `datos_de`. Si el lector de la casa no se puede
    importar, `_momento`. None si no se puede. Nunca lanza.
    """
    if isinstance(valor, bool) or valor is None:
        return None
    try:
        from src.analysis.marcador import _hora_del_sello

        t = _hora_del_sello(valor)
    except Exception:                               # noqa: BLE001
        t = _momento(valor)
    try:
        if t is not None and t.tzinfo is None:
            t = t.replace(tzinfo=timezone.utc)
        return t
    except Exception:                               # noqa: BLE001
        return None


def _hora_de_partido(valor):
    """La hora de un partido del calendario. Sin zona, la de Madrid (las de
    LaLiga, como `la_proxima_jornada._hora`); sin tabla de zonas, UTC."""
    try:
        if not valor or isinstance(valor, bool):
            return None
        t = datetime.fromisoformat(str(valor).strip().replace("Z", "+00:00"))
        if t.tzinfo is None:
            try:
                from zoneinfo import ZoneInfo

                t = t.replace(tzinfo=ZoneInfo("Europe/Madrid"))
            except Exception:                       # noqa: BLE001
                t = t.replace(tzinfo=timezone.utc)
        return t
    except Exception:                               # noqa: BLE001
        return None


def _coma(x, decimales=1) -> str:
    """57.5 -> "57,5"; 1002 -> "1.002". Nunca lanza."""
    try:
        if decimales == 0:
            return f"{int(round(float(x))):,}".replace(",", ".")
        return f"{float(x):.{decimales}f}".replace(".", ",")
    except (TypeError, ValueError, OverflowError):
        return "?"


def _por_ciento(p) -> str:
    """0.06 -> "6 %". Lo que no es 0 ni 1 no se redondea a 0 ni a 100."""
    try:
        p = float(p)
        if p <= 0:
            return "0 %"
        if p >= 1:
            return "100 %"
        if p < 0.005:
            return "<1 %"
        if p > 0.995:
            return ">99 %"
        return f"{int(round(p * 100))} %"
    except (TypeError, ValueError):
        return "?"


def _nombre(uid, nombres) -> str:
    return NOMBRES_CORTOS.get(uid) or str((nombres or {}).get(uid) or uid)


def _es_aplazada(nombre, part) -> bool:
    try:
        from src.analysis.marcador import es_aplazada

        return bool(es_aplazada(nombre, part))
    except Exception:                               # noqa: BLE001
        return (_int(part) or 0) >= 2 or "aplazad" in str(nombre or "").lower()


def _clave_de_equipo(nombre):
    """La clave del club que usa el bot para cruzar el catalogo de Biwenger
    con el calendario de LaLiga (`el_calendario_de_puntos.clave_de_equipo`).
    None si no se puede."""
    try:
        from src.analysis.el_calendario_de_puntos import clave_de_equipo

        return clave_de_equipo(nombre)
    except Exception:                               # noqa: BLE001
        return None


# ============================================================
# 1-2. LAS RONDAS DEL MARCADOR: LO QUE PUNTUO CADA UNO
# ============================================================


def las_rondas(marcador, eventos=None, partidos=None) -> list:
    """
    Las entradas del marcador en orden de tiempo, con lo que sumo cada
    manager en cada una:

        [{"round_id", "momento", "acumulado": {uid: puntos},
          "nombres": {uid: nombre}, "puntos": {uid: lo de esta} o None,
          "medible", "vacia", "numero", "part", "aparte", "adelantada",
          "numero_de"}]

    `puntos` es la resta con la entrada anterior (la primera, solo si es la
    J1). `vacia`: nadie sumo (la ronda en juego, o una que no se pago).
    `numero` y `aparte` salen del tablon (`marcador.cierres_del_tablon`,
    por el nombre de la ronda: «Jornada 8 (aplazada)» va aparte) y, si no
    lo nombra, del numero de ronda (`numero_de` lo dice). `adelantada`: una
    jornada entera por el nombre que se cerro antes de otras con numero
    menor, o que salta mas de `SALTO_MAXIMO` sobre la ultima en orden (la
    J23 del 02/12); con `partidos` (`los_partidos`), tambien la que tiene
    la mediana de su jornada despues de la entrada. [] si no hay marcador
    legible. Nunca lanza.
    """

    try:
        jornadas = marcador.get("jornadas") if isinstance(marcador, dict) else None
        if not isinstance(jornadas, dict):
            return []

        cierres = {}
        if eventos:
            try:
                from src.analysis.marcador import cierres_del_tablon

                cierres = cierres_del_tablon(eventos) or {}
            except Exception:                       # noqa: BLE001
                cierres = {}

        filas = []
        for orden, (clave, entrada) in enumerate(jornadas.items()):
            if not isinstance(entrada, dict):
                continue
            rid = _int(entrada.get("round_id"))
            if rid is None:
                rid = _int(clave)
            if rid is None:
                continue
            acumulado, nombres = {}, {}
            for fila in entrada.get("clasificacion") or []:
                if not isinstance(fila, dict):
                    continue
                uid, puntos = _int(fila.get("user_id")), _num(fila.get("points"))
                if uid is None or puntos is None:
                    continue
                acumulado[uid] = int(puntos) if puntos.is_integer() else puntos
                nombres[uid] = str(fila.get("name") or uid)
            if not acumulado:
                continue
            filas.append({
                "round_id": rid,
                "clave": str(clave),
                "orden": orden,
                "momento": (_sello(entrada.get("datos_de"))
                            or _sello(entrada.get("visto"))
                            or _sello(entrada.get("escrito_en"))),
                "acumulado": acumulado,
                "nombres": nombres,
            })

        # EN ORDEN DE TIEMPO. Si a alguna le falta la hora, el orden del
        # fichero (el marcador las escribe una detras de otra).
        if filas and all(f["momento"] is not None for f in filas):
            filas.sort(key=lambda f: (f["momento"], f["orden"]))

        anterior = None
        for f in filas:
            if anterior is None:
                f["puntos"] = dict(f["acumulado"]) if f["round_id"] == PRIMERA_RONDA else None
            else:
                f["puntos"] = {
                    uid: puntos - anterior["acumulado"][uid]
                    for uid, puntos in f["acumulado"].items()
                    if uid in anterior["acumulado"]
                }
            f["medible"] = f["puntos"] is not None and bool(f["puntos"])
            f["vacia"] = f["medible"] and all(abs(v) < 1e-9 for v in f["puntos"].values())
            anterior = f

            cierre = cierres.get(f["round_id"]) or {}
            numero = _int(cierre.get("numero"))
            if numero is not None:
                f["numero"], f["part"] = numero, cierre.get("part")
                f["aparte"] = _es_aplazada(cierre.get("nombre"), cierre.get("part"))
                f["numero_de"] = "TABLON"
            elif PRIMERA_RONDA <= f["round_id"] <= ULTIMA_RONDA:
                f["numero"], f["part"], f["aparte"] = f["round_id"] - PRIMERA_RONDA + 1, None, False
                f["numero_de"] = "NUMERO_DE_RONDA"
            else:
                f["numero"], f["part"], f["aparte"], f["numero_de"] = None, None, True, None
            f["adelantada"] = False

        # LAS ADELANTADAS. Solo entre las enteras que sumaron, por tres
        # vias:
        #   - VUELVE: despues se cerro otra con numero menor (la J23 del
        #     02/12, y luego la J15, la J16...);
        #   - CALENDARIO: la mediana de los partidos de su jornada cae
        #     despues de la entrada (la J23: 07/02/2027);
        #   - SALTA, solo la ultima y sin calendario: mas de
        #     `SALTO_MAXIMO` por encima de la mayor jornada entera vista
        #     antes, haya sumado o no (la J23 el 03/12, antes de la J15).
        #     Las vistas sin puntos cuentan: con las entradas viejas
        #     desplazadas (la J6 y la J5 vacias antes de la J7) la J7 no es
        #     un adelantado. En medio no hace falta: ahi manda VUELVE.
        medianas = {}
        for p in partidos or []:
            medianas.setdefault(p["jornada"], []).append(p["hora"])
        medianas = {n: sorted(h)[(len(h) - 1) // 2] for n, h in medianas.items() if h}
        enteras = [f for f in filas
                   if f["medible"] and not f["vacia"] and not f["aparte"]
                   and f["numero"] is not None]
        for i, f in enumerate(enteras):
            vuelve = any(g["numero"] < f["numero"] for g in enteras[i + 1:])
            mediana = medianas.get(f["numero"])
            por_calendario = (mediana is not None and f["momento"] is not None
                              and mediana > f["momento"])
            salta = False
            if not medianas and i == len(enteras) - 1:
                vistas = [g["numero"] for g in filas[:filas.index(f)]
                          if g.get("numero") is not None and not g.get("aparte")
                          and not g.get("adelantada")]
                salta = bool(vistas) and f["numero"] > max(vistas) + SALTO_MAXIMO
            f["adelantada"] = bool(vuelve or por_calendario or salta)

        return filas

    except Exception:                               # noqa: BLE001
        return []


def _jugadas(rondas) -> list:
    """Las jornadas enteras, en orden y con puntos: las que valen para la
    media."""
    return [f for f in rondas or []
            if f.get("medible") and not f.get("vacia") and not f.get("aparte")
            and not f.get("adelantada") and f.get("numero") is not None]


def la_ultima_jugada(rondas):
    """El numero de la ultima jornada entera cerrada, o None."""
    numeros = [f["numero"] for f in _jugadas(rondas)]
    return max(numeros) if numeros else None


def las_medias(rondas, ventana=VENTANA) -> dict:
    """
    `{"jornadas": [numeros], "por_manager": {uid: {"media", "desviacion",
    "n", "valores"}}}` de las ultimas `ventana` jornadas enteras en orden.
    La desviacion es la muestral (n-1); con menos de 2, None. Nunca lanza.
    """
    try:
        ventana = max(1, int(ventana))
        ultimas = _jugadas(rondas)[-ventana:]
        uids = set()
        for f in ultimas:
            uids |= set(f["puntos"])
        por_manager = {}
        for uid in sorted(uids):
            valores = [f["puntos"][uid] for f in ultimas if uid in f["puntos"]]
            n = len(valores)
            media = sum(valores) / n if n else None
            desviacion = (
                math.sqrt(sum((v - media) ** 2 for v in valores) / (n - 1))
                if n >= 2 else None
            )
            por_manager[uid] = {"media": media, "desviacion": desviacion,
                                "n": n, "valores": valores}
        return {"jornadas": [f["numero"] for f in ultimas], "por_manager": por_manager}
    except Exception:                               # noqa: BLE001
        return {"jornadas": [], "por_manager": {}}


def las_distancias(acumulado, yo=YO) -> dict | None:
    """
    De una clasificacion `{uid: puntos}`: nuestro puesto, la distancia al
    1.º y al 2.º de la tabla (la suya menos la nuestra), al mejor de los
    demas (`distancia`, negativa si vamos primeros) y lo que le sacamos al
    segundo mejor de los demas (`sobre_el_tercero`: si vamos 2.º, al 3.º;
    si vamos 3.º, sale negativo). None sin nosotros o sin rivales.
    """
    try:
        if not isinstance(acumulado, dict) or _num(acumulado.get(yo)) is None:
            return None
        validos = {uid: p for uid, p in acumulado.items() if _num(p) is not None}
        mios = validos[yo]
        tabla = sorted(validos.items(), key=lambda kv: (-_num(kv[1]), kv[0]))
        otros = [(uid, p) for uid, p in tabla if uid != yo]
        if not otros:
            return None
        puesto = 1 + sum(1 for uid, p in otros if p > mios)
        return {
            "puntos": mios,
            "puesto": puesto,
            "al_primero": {"user_id": tabla[0][0], "puntos": tabla[0][1],
                           "distancia": tabla[0][1] - mios},
            "al_segundo": ({"user_id": tabla[1][0], "puntos": tabla[1][1],
                            "distancia": tabla[1][1] - mios} if len(tabla) > 1 else None),
            "lider": otros[0][0],
            "distancia": otros[0][1] - mios,
            "segundo_rival": otros[1][0] if len(otros) > 1 else None,
            "sobre_el_tercero": (mios - otros[1][1]) if len(otros) > 1 else None,
        }
    except Exception:                               # noqa: BLE001
        return None


# ============================================================
# 3. EL CALENDARIO Y LAS JORNADAS QUE QUEDAN
# ============================================================


def los_partidos(calendario) -> list | None:
    """
    `[{"jornada", "casa", "fuera", "hora"}]` del calendario de LaLiga, que
    puede venir como:

        el de `matchday_calendar_engine` (`laliga_calendar.json`):
            {"matchdays": [{"matchday", "matches": [{home, away, kickoff}]}]}
            o {"matches": [...]} con `matchday` en cada partido;
        las filas de `calendar_changes.jsonl` (lista de dicts): se
            rehace cada partido con su ultima hora (MATCH_ADDED y
            KICKOFF_CHANGED, en el orden del fichero).

    None si no hay ni un partido con hora. Nunca lanza.
    """
    try:
        partidos = []
        if isinstance(calendario, dict):
            for j in calendario.get("matchdays") or []:
                if not isinstance(j, dict):
                    continue
                for m in j.get("matches") or []:
                    if isinstance(m, dict):
                        partidos.append((j.get("matchday", m.get("matchday")), m.get("home"),
                                         m.get("away"), m.get("kickoff")))
            if not partidos:
                for m in calendario.get("matches") or []:
                    if isinstance(m, dict):
                        partidos.append((m.get("matchday"), m.get("home"),
                                         m.get("away"), m.get("kickoff")))
        elif isinstance(calendario, (list, tuple)):
            ultimos = {}
            for fila in calendario:
                if not isinstance(fila, dict):
                    continue
                if fila.get("type") not in ("MATCH_ADDED", "KICKOFF_CHANGED"):
                    continue
                clave = (_int(fila.get("matchday")), str(fila.get("home") or "").strip(),
                         str(fila.get("away") or "").strip())
                if clave[0] is None or not clave[1] or not clave[2]:
                    continue
                ultimos[clave] = fila.get("new_kickoff") or fila.get("kickoff")
            partidos = [(j, casa, fuera, hora) for (j, casa, fuera), hora in ultimos.items()]
        salida = []
        for jornada, casa, fuera, hora in partidos:
            jornada, hora = _int(jornada), _hora_de_partido(hora)
            if jornada is None or hora is None:
                continue
            salida.append({"jornada": jornada, "casa": str(casa or "").strip(),
                           "fuera": str(fuera or "").strip(), "hora": hora})
        return salida or None
    except Exception:                               # noqa: BLE001
        return None


def las_que_quedan(rondas, partidos=None, ahora=None) -> dict:
    """
    Lo que queda por sumar despues de la ultima entrada del marcador:

        {"ultima": la ultima jornada entera cerrada,
         "enteras": [numeros], "partes": {numero: fraccion sin sumar},
         "equivalentes": jornadas enteras + partes,
         "fase": {"jornada", "ronda", "partidos": [...] o None,
                  "clubes": [claves] o None, "fecha", "jugados"} o None,
         "sin_calendario": [numeros que el calendario no trae],
         "de_donde": "CALENDARIO" o "SIN_CALENDARIO"}

    LA REGLA, por jornada (del calendario o, sin el, la 1 a la 38):

        - Con una parte adelantada ya cerrada (la J23 del 02/12): la FASE,
          mientras no se cierre su ronda aparte. Se cuenta aparte.
        - Despues de la ultima cerrada: entera. Biwenger no suma una
          ronda hasta que cierra, asi que la que se esta jugando cuenta
          entera.
        - Cerrada y con partidos sin sumar (un aplazado): la parte que
          falta.

    HASTA QUE CIERRA, NO HASTA QUE EMPIEZA (31/12/2026, V8, revision).
    La fase y las partes de un aplazado se cuentan mientras Biwenger no
    cierre su ronda aparte, como las jornadas enteras: sus puntos no
    entran en la clasificacion hasta entonces. Antes se daban por jugadas
    en cuanto empezaban sus partidos y, el 07/02 por la tarde, la ventaja
    de la J23-2 desaparecia unas horas (P(top 2) de 37 % a 26 %) hasta que
    se cerraba la ronda. Ahora:

        - LA FASE son los partidos de su jornada despues de la entrada de
          la parte adelantada (sin su hora, los que quedan por jugar). Se
          da por cerrada cuando se cierra despues su ronda aparte (la
          `fase_cerrada` de siempre: el tablon le pone su numero) o, sin
          tablon, cuando una ronda aparte sin numero suma despues del
          ultimo partido de la fase. Si el calendario no le deja ningun
          partido, no queda fase; si el calendario no trae su jornada, la
          regla de sin calendario.
        - LA PARTE de un aplazado son los partidos de una jornada cerrada
          despues de su entrada (los que no entraron en ella) que no ha
          sumado todavia una ronda aparte de ese numero (o sin numero)
          escrita despues del partido. Sin la hora de la entrada, los que
          quedan por jugar, como antes.

    LAS QUE NO TRAE EL CALENDARIO (31/12/2026, V8, revision). Si el
    calendario existe pero le faltan jornadas (o todos sus partidos sin
    hora, que `los_partidos` descarta), las de despues de la ultima cuentan
    enteras y van en `sin_calendario`, para decirlo. Antes no contaban y
    el Monte Carlo salia demasiado cerrado.

    `ahora` sin zona es UTC; sin `ahora`, la hora de la ultima entrada del
    marcador (no el reloj). Nunca lanza.
    """
    salida = {"ultima": None, "enteras": [], "partes": {}, "equivalentes": 0.0,
              "fase": None, "sin_calendario": [], "de_donde": "SIN_CALENDARIO"}
    try:
        rondas = rondas or []
        ultima = la_ultima_jugada(rondas)
        salida["ultima"] = ultima
        if ahora is None:
            horas = [f["momento"] for f in rondas if f.get("momento") is not None]
            ahora = max(horas) if horas else None
        elif ahora.tzinfo is None:
            ahora = ahora.replace(tzinfo=timezone.utc)

        adelantadas = {}
        for f in rondas:
            if f.get("adelantada"):
                adelantadas.setdefault(f["numero"], f)
        # Las rondas aparte que ya sumaron (las partes aplazadas cerradas).
        cerradas_aparte = [g for g in rondas
                           if g.get("aparte") and g.get("medible") and not g.get("vacia")]
        # La parte aplazada de una adelantada ya cerrada (la J23 de
        # febrero, cuando se juegue): la fase ya sumo.
        fase_cerrada = {
            n for n, f in adelantadas.items()
            if any(g.get("numero") == n and rondas.index(g) > rondas.index(f)
                   for g in cerradas_aparte)
        }
        # La entrada de cada jornada entera cerrada (la ultima, si hay dos).
        entera_de = {f["numero"]: f for f in _jugadas(rondas)}

        def _ya_sumo(n, hora):
            """Un partido de la jornada `n` jugado a `hora` ya esta en la
            clasificacion: una ronda aparte de ese numero (o, sin tablon,
            sin numero) se escribio despues."""
            return any((g.get("numero") == n or g.get("numero") is None)
                       and g.get("momento") is not None and g["momento"] >= hora
                       for g in cerradas_aparte)

        por_jornada = {}
        for p in partidos or []:
            por_jornada.setdefault(p["jornada"], []).append(p)
        con_calendario = bool(por_jornada) and ahora is not None
        if con_calendario:
            salida["de_donde"] = "CALENDARIO"
            desde = (ultima or 0) + 1
            salida["sin_calendario"] = [
                n for n in range(1, JORNADAS + 1)
                if n not in por_jornada and (n >= desde or n in adelantadas)]
            numeros = sorted(set(por_jornada) | set(salida["sin_calendario"]))
        else:
            numeros = list(range(1, JORNADAS + 1))

        for n in numeros:
            suyos = por_jornada.get(n) or []
            if n in adelantadas:
                f = adelantadas[n]
                cerrada = n in fase_cerrada
                de_la_fase = None
                if con_calendario and suyos:
                    if f.get("momento") is not None:
                        de_la_fase = [p for p in suyos if p["hora"] > f["momento"]]
                    else:
                        de_la_fase = [p for p in suyos if p["hora"] > ahora]
                    if not de_la_fase:
                        cerrada = True
                    elif not cerrada:
                        ultimo = max(p["hora"] for p in de_la_fase)
                        cerrada = ultimo <= ahora and any(
                            g.get("numero") is None and g.get("momento") is not None
                            and g["momento"] >= ultimo for g in cerradas_aparte)
                if not cerrada:
                    clubes = None
                    if de_la_fase:
                        clubes = sorted({c for p in de_la_fase
                                         for c in (_clave_de_equipo(p["casa"]),
                                                   _clave_de_equipo(p["fuera"])) if c})
                    salida["fase"] = {
                        "jornada": n,
                        "ronda": f["round_id"],
                        "partidos": ([{"casa": p["casa"], "fuera": p["fuera"],
                                       "hora": p["hora"].isoformat()} for p in de_la_fase]
                                     if de_la_fase else None),
                        "clubes": clubes,
                        "fecha": (min(p["hora"] for p in de_la_fase).isoformat()
                                  if de_la_fase else None),
                        "jugados": (sum(1 for p in de_la_fase if p["hora"] <= ahora)
                                    if de_la_fase else None),
                    }
                continue
            if ultima is None or n > ultima:
                salida["enteras"].append(n)
            elif con_calendario and suyos:
                entrada = entera_de.get(n)
                if entrada is None or entrada.get("momento") is None:
                    sin_sumar = [p for p in suyos if p["hora"] > ahora]
                else:
                    sin_sumar = [p for p in suyos if p["hora"] > entrada["momento"]
                                 and not _ya_sumo(n, p["hora"])]
                if sin_sumar:
                    salida["partes"][n] = len(sin_sumar) / len(suyos)

        salida["equivalentes"] = len(salida["enteras"]) + sum(salida["partes"].values())
        return salida
    except Exception:                               # noqa: BLE001
        return salida


# ============================================================
# 4. LA PARTE 2 DE LA J23
# ============================================================


def la_fase(marcador, fase, *, clubes=None, puntos_por_jugador=None,
            estimaciones=None, managers=(), yo=YO,
            puntos_por_defecto=PUNTOS_POR_JUGADOR) -> dict | None:
    """
    Lo que estimamos que suma cada manager en la fase (la parte 2 de la
    J23), o None si no queda fase.

        {"jornada", "ronda", "fecha", "jugados", "partidos_de_la_fase",
         "clubes_que_juegan",
         "nuestros": [{"id", "nombre", "club", "juega", "puntos", "de_donde"}],
         "por_jugar", "sin_saber", "puntos": {uid: puntos},
         "estimacion": {uid: bool}, "notas": [...]}

    El nuestro: el once de la ronda de la parte 1 en el marcador
    (`jornadas[str(ronda)]['mi_once']`). `clubes` es `{player_id: club}`
    (del catalogo de la foto; None = sin club en LaLiga, no juega; sin la
    clave = no se sabe). `puntos_por_jugador` es `{player_id: media}`.
    Los rivales, de `estimaciones` (`{uid: puntos}`, por defecto
    `ESTIMACION_DE_LA_FASE`) y si no, un once medio. Nunca lanza.
    """
    if not fase:
        return None
    notas = []
    try:
        estimaciones = ESTIMACION_DE_LA_FASE if estimaciones is None else (estimaciones or {})
        clubes_que_juegan = fase.get("clubes")
        n_clubes = len(clubes_que_juegan) if clubes_que_juegan else 2 * PARTIDOS_DE_LA_FASE
        if not clubes_que_juegan:
            notas.append(f"sin calendario de la fase: se cuentan {2 * PARTIDOS_DE_LA_FASE} "
                         f"clubes de {CLUBES} (estimación)")
        claves = set(clubes_que_juegan or [])
        parte = min(1.0, max(0.0, n_clubes / CLUBES))

        ronda = fase.get("ronda")
        entrada = (((marcador or {}).get("jornadas") or {}).get(str(ronda))
                   if isinstance(marcador, dict) else None) or {}
        once = (entrada.get("mi_once") or {}).get("players") if isinstance(entrada, dict) else None
        once = [i for i in (_int(x) for x in (once or [])) if i is not None]
        nombres = entrada.get("nombres") if isinstance(entrada.get("nombres"), dict) else {}

        clubes = clubes if isinstance(clubes, dict) else None
        puntos_por_jugador = puntos_por_jugador if isinstance(puntos_por_jugador, dict) else {}

        nuestros, total, estimado = [], 0.0, False
        por_jugar = sin_saber = 0
        for pid in once:
            pts = _num(puntos_por_jugador.get(pid))
            de_donde = "MEDIA_DE_LA_TEMPORADA"
            if pts is None:
                pts, de_donde, estimado = puntos_por_defecto, "ESTIMACION", True
            if clubes is not None and pid in clubes:
                club = clubes.get(pid)
                clave = _clave_de_equipo(club) if club else None
                if not club:
                    juega = 0.0                     # fuera de LaLiga: no juega
                elif claves and clave:
                    juega = 1.0 if clave in claves else 0.0
                else:
                    juega, estimado = parte, True
                    sin_saber += 1
            else:
                club, juega, estimado = None, parte, True
                sin_saber += 1
            if juega >= 1.0:
                por_jugar += 1
            esperado = juega * pts
            total += esperado
            nuestros.append({"id": pid, "nombre": str(nombres.get(str(pid)) or pid),
                             "club": club, "juega": juega, "puntos": round(esperado, 2),
                             "de_donde": de_donde})
        if not once:
            notas.append(f"sin el once de la ronda {ronda} en el marcador: el nuestro "
                         f"cuenta como un once medio (estimación)")
            total, estimado = JUGADORES_DEL_ONCE * parte * puntos_por_defecto, True
        if sin_saber:
            notas.append(f"{sin_saber} de los nuestros sin club conocido: cada uno cuenta "
                         f"{n_clubes} de {CLUBES} (estimación)")

        puntos, estimacion = {yo: round(total, 2)}, {yo: estimado}
        once_medio = JUGADORES_DEL_ONCE * parte * puntos_por_defecto
        for uid in managers:
            if uid == yo:
                continue
            valor = _num(estimaciones.get(uid))
            puntos[uid] = round(valor if valor is not None else once_medio, 2)
            estimacion[uid] = True

        return {
            "jornada": fase.get("jornada"),
            "ronda": ronda,
            "fecha": fase.get("fecha"),
            "jugados": fase.get("jugados"),
            "partidos_de_la_fase": len(fase.get("partidos") or []) or None,
            "clubes_que_juegan": clubes_que_juegan,
            "nuestros": nuestros,
            "por_jugar": por_jugar,
            "sin_saber": sin_saber,
            "puntos": puntos,
            "estimacion": estimacion,
            "once_medio": round(once_medio, 2),
            "notas": notas,
        }
    except Exception as error:                      # noqa: BLE001
        return {"jornada": (fase or {}).get("jornada"), "ronda": (fase or {}).get("ronda"),
                "puntos": {}, "estimacion": {}, "nuestros": [],
                "notas": notas + [f"no se pudo estimar la fase: {type(error).__name__}"]}


# ============================================================
# 5. EL MONTE CARLO SEMBRADO
# ============================================================


def las_probabilidades(puntos, medias, equivalentes, fase=None, *, yo=YO,
                       semilla=SEMILLA, simulaciones=SIMULACIONES, mejora=0.0) -> dict:
    """
    P(1.º) y P(top 2) para `yo`.

    `puntos` {uid: puntos de hoy}; `medias` {uid: {"media", "desviacion"}};
    `equivalentes` las jornadas que quedan (las partes cuentan su
    fraccion); `fase` {uid: puntos estimados de la J23-2}. Cada vuelta,
    cada manager (en orden de user_id) saca UNA normal: media K x m y
    desviacion raiz(K) x d. Un empate con nosotros cuenta a favor (con
    numeros continuos no pasa). `mejora` se suma a nuestra media.

    Determinista: `random.Random(semilla)` y el mismo orden siempre.
    `{"primero", "top2", "simulaciones", "semilla", "mejora", "rellenos"}`
    (`rellenos`: los que no tenian media o desviacion y llevan la de los
    demas). Nunca lanza: sin poder, `primero` y `top2` None.
    """
    try:
        uids = sorted(u for u in (puntos or {}) if _num(puntos[u]) is not None)
        if yo not in uids or len(uids) < 2:
            return {"primero": None, "top2": None, "simulaciones": 0, "semilla": semilla,
                    "mejora": mejora, "rellenos": []}
        medias = medias if isinstance(medias, dict) else {}
        fase = fase if isinstance(fase, dict) else {}

        def _de(u):
            dato = medias.get(u)
            return dato if isinstance(dato, dict) else {}

        conocidas = [_num(_de(u).get("media")) for u in uids]
        conocidas = sorted(m for m in conocidas if m is not None)
        media_comun = conocidas[len(conocidas) // 2] if conocidas else 0.0
        desviaciones = [_num(_de(u).get("desviacion")) for u in uids]
        desviaciones = [d for d in desviaciones if d is not None]
        desviacion_comun = (sum(desviaciones) / len(desviaciones)) if desviaciones else DESVIACION_POR_DEFECTO

        k = max(0.0, _num(equivalentes) or 0.0)
        raiz = math.sqrt(k)
        rellenos, parametros = [], []
        for u in uids:
            m = _num(_de(u).get("media"))
            d = _num(_de(u).get("desviacion"))
            if m is None or d is None:
                rellenos.append(u)
            m = media_comun if m is None else m
            d = desviacion_comun if d is None else d
            if u == yo:
                m += _num(mejora) or 0.0
            base = _num(puntos[u]) + (_num(fase.get(u)) or 0.0)
            parametros.append((u, base, k * m, raiz * max(0.0, d)))

        n = max(1, int(simulaciones))
        azar = random.Random(semilla)
        primero = top2 = 0
        for _ in range(n):
            finales = {u: base + azar.gauss(centro, ancho)
                       for u, base, centro, ancho in parametros}
            mio = finales[yo]
            delante = sum(1 for u, v in finales.items() if u != yo and v > mio)
            primero += delante == 0
            top2 += delante <= 1
        return {"primero": primero / n, "top2": top2 / n, "simulaciones": n,
                "semilla": semilla, "mejora": mejora, "rellenos": rellenos}
    except Exception:                               # noqa: BLE001
        return {"primero": None, "top2": None, "simulaciones": 0, "semilla": semilla,
                "mejora": mejora, "rellenos": []}


# ============================================================
# 6. EL MODO
# ============================================================


def el_modo(hito, distancia, sobre_el_tercero=None) -> dict:
    """
    El modo de la tabla de hitos de LA-ESTRATEGIA para una distancia al
    lider (la suya menos la nuestra; negativa si vamos primeros):

        J22  <= 84 SEGUIMOS · 85-119 ULTIMO_EMPUJON · >= 120 PLATA
        J28  < 45 NORMAL · 45-90 con >= 20 sobre el 3.º ASALTO · si no PLATA
        J33  < 25 NORMAL · 25-60 ASALTO · > 60 PLATA

    Los bordes, de la tabla: 84 sigue y 85 empuja; 119 empuja y 120 es
    plata; 45 y 90 son asalto (con el margen); 25 y 60, asalto. Con
    decimales (una distancia estimada), los mismos cortes: 84,5 ya es
    ultimo empujon. En la J28, sin saber el margen sobre el 3.º, plata (no
    se cumple la condicion del asalto) y se dice. `{"hito", "modo",
    "texto", "regla", "distancia", "sobre_el_tercero"}`. Nunca lanza.
    """
    salida = {"hito": hito, "modo": None, "texto": None, "regla": REGLAS.get(hito),
              "distancia": distancia, "sobre_el_tercero": sobre_el_tercero}
    try:
        d = _num(distancia)
        if d is None or hito not in HITOS:
            return salida
        margen = _num(sobre_el_tercero)
        if hito == 22:
            modo = SEGUIMOS if d <= 84 else (ULTIMO_EMPUJON if d < 120 else PLATA)
        elif hito == 28:
            if d < 45:
                modo = NORMAL
            elif d <= 90 and margen is not None and margen >= 20:
                modo = ASALTO
            else:
                modo = PLATA
                if d <= 90 and margen is None:
                    salida["falta"] = "sin el margen sobre el 3.º"
        else:
            modo = NORMAL if d < 25 else (ASALTO if d <= 60 else PLATA)
        salida["modo"] = modo
        salida["texto"] = TEXTOS[modo] + (" (primas ≤ 6 %)" if modo == PLATA and hito == 22 else "")
        return salida
    except Exception:                               # noqa: BLE001
        return salida


def con_la_fase(acumulado, fase, yo=YO) -> dict | None:
    """
    LA CLASIFICACION CON LA J23-2 (31/12/2026, V8, revision). Las
    distancias (`las_distancias`) de la clasificacion `acumulado` despues
    de sumarle a cada manager su J23-2 estimada (`fase` {uid: puntos}; el
    que no tenga, 0). Se rehace la tabla entera: el lider y el 3.º pueden
    cambiar, y el margen sobre el 3.º resta lo del 3.º, no lo del lider.
    Antes se le sumaba al margen la ventaja sobre el lider: con un 3.º de
    «los demas» (44 de estimacion) y un margen real de 0, la J28 salia
    asalto (30) en vez de plata (1). None sin fase, sin nosotros en ella o
    sin poder. Nunca lanza.
    """
    try:
        if not isinstance(fase, dict) or _num(fase.get(yo)) is None:
            return None
        if not isinstance(acumulado, dict):
            return None
        suma = {uid: _num(p) + (_num(fase.get(uid)) or 0.0)
                for uid, p in acumulado.items() if _num(p) is not None}
        return las_distancias(suma, yo)
    except Exception:                               # noqa: BLE001
        return None


def _el_modo_de(hito, distancias):
    """`el_modo` con unas distancias, redondeadas a 1 decimal (las de la
    J23-2 son estimaciones con decimales: 64,96 sale 65,0, y el modo se
    decide con el mismo numero que se enseña). None sin distancia."""
    if not distancias or _num(distancias.get("distancia")) is None:
        return None
    d = round(_num(distancias["distancia"]), 1)
    s = _num(distancias.get("sobre_el_tercero"))
    return el_modo(hito, d, round(s, 1) if s is not None else None)


def el_modo_que_toca(rondas, distancias, ultima, *, yo=YO, fase=None, acumulado=None) -> dict:
    """
    El modo de hoy. Antes de la J22, REMONTADA (el plan) y `vista`, lo que
    diria la J22 si fuera hoy (y `vista_con_la_fase` con la clasificacion
    de hoy mas la J23-2 estimada de cada uno, `fase` {uid: puntos}, si aun
    no ha sumado). Pasado un hito, el de ese hito con la distancia a la
    que se cerro esa jornada (la entrada del marcador de esa jornada
    entera; si no esta, la de hoy, y lo dice `falta`), la vista del
    siguiente con la de hoy y, si queda fase, `con_la_fase`: el mismo hito
    con la J23-2 estimada sumada a la clasificacion de ese cierre.

    EL MODO EN VIGOR TAMBIEN CON LA J23-2 (31/12/2026, V8, revision). La
    J22 se cierra el 31/01, se revisa el 02/02 y la J23-2 es el 07/02.
    LA-ESTRATEGIA llama «hueco real» al que queda con la J23-2 (~65) y
    avisa de que, si falla, vuelve a ~95. Antes, cerrada la J22, solo
    salia la lectura sin la J23-2; ahora salen las dos y el dueño decide.

    `acumulado` es la clasificacion de hoy (por defecto, la de la ultima
    entrada de `rondas`, la misma de la que salen `distancias`). Nunca
    lanza.
    """
    salida = {"hito": None, "modo": None, "texto": None, "regla": None,
              "distancia": None, "vista": None, "vista_con_la_fase": None,
              "con_la_fase": None, "falta": None}
    try:
        en_vigor = max((h for h in HITOS if ultima is not None and ultima >= h), default=None)
        siguiente = min((h for h in HITOS if ultima is None or ultima < h), default=None)
        hoy = distancias or {}
        if acumulado is None and rondas:
            acumulado = (rondas[-1] or {}).get("acumulado")
        if siguiente is not None and hoy.get("distancia") is not None:
            salida["vista"] = el_modo(siguiente, hoy.get("distancia"), hoy.get("sobre_el_tercero"))
            salida["vista_con_la_fase"] = _el_modo_de(siguiente, con_la_fase(acumulado, fase, yo))
        if en_vigor is None:
            salida.update({"hito": None, "modo": REMONTADA, "texto": TEXTOS[REMONTADA],
                           "regla": "hasta la J22, el plan de la remontada",
                           "distancia": hoy.get("distancia")})
            return salida
        en_el_hito, acumulado_del_hito = None, None
        for f in _jugadas(rondas):
            if f["numero"] == en_vigor:
                en_el_hito = las_distancias(f["acumulado"], yo)
                acumulado_del_hito = f["acumulado"]
        if en_el_hito is None:
            en_el_hito, acumulado_del_hito = hoy, acumulado
            salida["falta"] = f"sin la clasificacion tras la J{en_vigor}: se usa la de hoy"
        modo = el_modo(en_vigor, en_el_hito.get("distancia"), en_el_hito.get("sobre_el_tercero"))
        salida.update({"hito": en_vigor, "modo": modo.get("modo"), "texto": modo.get("texto"),
                       "regla": modo.get("regla"), "distancia": en_el_hito.get("distancia"),
                       "sobre_el_tercero": en_el_hito.get("sobre_el_tercero")})
        salida["con_la_fase"] = _el_modo_de(en_vigor, con_la_fase(acumulado_del_hito, fase, yo))
        if modo.get("falta"):
            salida["falta"] = modo["falta"]
        return salida
    except Exception:                               # noqa: BLE001
        return salida


# ============================================================
# TODO JUNTO
# ============================================================


def el_marcador_de_la_remontada(marcador, *, eventos=None, partidos=None, clubes=None,
                                puntos_por_jugador=None, ahora=None, yo=YO,
                                semilla=SEMILLA, simulaciones=SIMULACIONES,
                                ventana=VENTANA, mejoras=MEJORAS,
                                estimaciones=None, falta=None) -> dict:
    """
    El bloque del panel. Puro: ni disco, ni red, ni reloj (sin `ahora`, la
    hora de la ultima entrada del marcador).

        marcador            el de `data/intelligence/marcador.json`, ya leido
        eventos             el tablon de la liga (nombres de las rondas)
        partidos            `los_partidos(calendario)`
        clubes              {player_id: club} (del catalogo de la foto)
        puntos_por_jugador  {player_id: media por jornada}
        estimaciones        {uid: puntos de la J23-2} de los rivales
        falta               lo que ya falto al leer (se suma)

    `{"ok", "texto", "detalle", "nosotros", "clasificacion", "al_primero",
    "al_segundo", "lider", "distancia", "a_pollo", "distancia_con_la_fase",
    "sobre_el_tercero_con_la_fase", "lider_con_la_fase",
    "medias", "jornadas", "fase", "probabilidades", "modo", "falta",
    "estimaciones", "version"}`. Nunca lanza.
    """
    falta = list(falta or [])
    bloque = {"version": 1, "ok": False, "texto": None, "detalle": None, "falta": falta,
              "estimaciones": []}
    try:
        rondas = las_rondas(marcador, eventos, partidos)
        if not rondas:
            falta.append("el marcador (sin clasificacion legible)")
            bloque["texto"] = "Sin marcador: no se puede decir dónde estamos."
            return bloque
        if not eventos:
            falta.append("el tablon (los numeros de jornada salen del numero de ronda)")

        hoy = rondas[-1]
        nombres = hoy["nombres"]
        distancias = las_distancias(hoy["acumulado"], yo)
        if distancias is None:
            falta.append("nosotros o los rivales en la clasificacion")
            bloque["texto"] = "Sin nosotros en la clasificación del marcador."
            return bloque

        medias = las_medias(rondas, ventana)
        if len(medias["jornadas"]) < ventana:
            falta.append(f"solo {len(medias['jornadas'])} jornadas enteras para la media "
                         f"(se piden {ventana})")

        quedan = las_que_quedan(rondas, partidos, ahora)
        if quedan["de_donde"] != "CALENDARIO":
            falta.append("el calendario (se cuentan las jornadas 1 a 38)")
        elif quedan.get("sin_calendario"):
            falta.append("el calendario no trae las jornadas "
                         + ", ".join(str(n) for n in quedan["sin_calendario"])
                         + " (cuentan enteras)")

        managers = sorted(hoy["acumulado"])
        fase = la_fase(marcador, quedan.get("fase"), clubes=clubes,
                       puntos_por_jugador=puntos_por_jugador, estimaciones=estimaciones,
                       managers=managers, yo=yo)
        puntos_de_la_fase = (fase or {}).get("puntos") or {}
        for nota in (fase or {}).get("notas") or []:
            bloque["estimaciones"].append(f"J23-2: {nota}")
        tabla = sorted(hoy["acumulado"].items(), key=lambda kv: (-kv[1], kv[0]))
        for uid, _ in tabla:
            if uid != yo and uid in puntos_de_la_fase:
                bloque["estimaciones"].append(
                    f"J23-2 de {_nombre(uid, nombres)}: {_coma(puntos_de_la_fase[uid])} "
                    f"(estimación, sin su once)")

        lider = distancias["lider"]
        ventaja = None
        if fase and yo in puntos_de_la_fase and lider in puntos_de_la_fase:
            ventaja = round(puntos_de_la_fase[yo] - puntos_de_la_fase[lider], 2)
        # Con la J23-2 estimada de cada uno, la clasificacion entera.
        hoy_con_la_fase = con_la_fase(hoy["acumulado"], puntos_de_la_fase, yo) if fase else None

        probabilidades = las_probabilidades(
            hoy["acumulado"], medias["por_manager"], quedan["equivalentes"],
            puntos_de_la_fase, yo=yo, semilla=semilla, simulaciones=simulaciones)
        con_mejora = []
        for m in mejoras or ():
            p = las_probabilidades(
                hoy["acumulado"], medias["por_manager"], quedan["equivalentes"],
                puntos_de_la_fase, yo=yo, semilla=semilla, simulaciones=simulaciones,
                mejora=m)
            con_mejora.append({"mas_por_jornada": m, "primero": p["primero"], "top2": p["top2"]})
        probabilidades["con_mejora"] = con_mejora
        if probabilidades.get("rellenos"):
            falta.append("media o desviacion de " + ", ".join(
                _nombre(u, nombres) for u in probabilidades["rellenos"])
                + " (llevan la de los demas)")

        modo = el_modo_que_toca(rondas, distancias, quedan["ultima"], yo=yo,
                                fase=puntos_de_la_fase if fase else None,
                                acumulado=hoy["acumulado"])
        if modo.get("falta"):
            falta.append(modo["falta"])

        clasificacion = []
        for puesto, (uid, pts) in enumerate(tabla, start=1):
            m = medias["por_manager"].get(uid) or {}
            clasificacion.append({
                "user_id": uid, "nombre": nombres.get(uid), "corto": _nombre(uid, nombres),
                "puesto": puesto, "puntos": pts, "distancia": pts - distancias["puntos"],
                "media": round(m["media"], 2) if m.get("media") is not None else None,
                "desviacion": round(m["desviacion"], 2) if m.get("desviacion") is not None else None,
                "jornadas_en_la_media": m.get("n", 0),
                "fase": puntos_de_la_fase.get(uid),
                "yo": uid == yo,
            })

        def quien(dato):
            if not dato:
                return None
            return {**dato, "nombre": _nombre(dato["user_id"], nombres)}

        bloque.update({
            "ok": True,
            "nosotros": {"user_id": yo, "puntos": distancias["puntos"],
                         "puesto": distancias["puesto"]},
            "clasificacion": clasificacion,
            "al_primero": quien(distancias["al_primero"]),
            "al_segundo": quien(distancias["al_segundo"]),
            "lider": {"user_id": lider, "nombre": _nombre(lider, nombres)},
            "distancia": distancias["distancia"],
            "sobre_el_tercero": distancias["sobre_el_tercero"],
            # A cuanto esta Pollo, el de LA-ESTRATEGIA, aunque no sea el
            # lider (negativo si le sacamos).
            "a_pollo": (hoy["acumulado"][POLLO] - distancias["puntos"]
                        if _num(hoy["acumulado"].get(POLLO)) is not None else None),
            "distancia_con_la_fase": (round(hoy_con_la_fase["distancia"], 1)
                                      if hoy_con_la_fase else None),
            "sobre_el_tercero_con_la_fase": (round(hoy_con_la_fase["sobre_el_tercero"], 1)
                                             if hoy_con_la_fase
                                             and hoy_con_la_fase.get("sobre_el_tercero") is not None
                                             else None),
            "lider_con_la_fase": ({"user_id": hoy_con_la_fase["lider"],
                                   "nombre": _nombre(hoy_con_la_fase["lider"], nombres)}
                                  if hoy_con_la_fase else None),
            "medias": {"jornadas": medias["jornadas"], "ventana": ventana},
            "jornadas": {
                "ultima": quedan["ultima"],
                "enteras": quedan["enteras"],
                "quedan": len(quedan["enteras"]),
                "partes": {str(k): round(v, 3) for k, v in quedan["partes"].items()},
                "equivalentes": round(quedan["equivalentes"], 3),
                "de_donde": quedan["de_donde"],
            },
            "fase": ({k: v for k, v in fase.items() if k != "notas"} | {"ventaja": ventaja}
                     if fase else None),
            "probabilidades": probabilidades,
            "modo": modo,
            "datos_de": hoy["momento"].isoformat() if hoy.get("momento") else None,
        })
        bloque["texto"], bloque["detalle"] = la_frase(bloque)
        return bloque

    except Exception as error:                      # noqa: BLE001
        falta.append(f"no se pudo terminar la cuenta ({type(error).__name__})")
        bloque["ok"] = False
        if not bloque.get("texto"):
            bloque["texto"] = "No se pudo calcular el marcador de la remontada."
        return bloque


def la_frase(bloque) -> tuple:
    """
    La tarjeta del panel, en castellano llano:

        «A 95 de Pollo · P(1.º) 6 % · P(top 2) 45 % · Modo: remontada»

    y una linea de detalle (la J23-2, lo que queda, las medias y lo que
    diria el proximo hito). `(texto, detalle)`. Nunca lanza.
    """
    try:
        lider = (bloque.get("lider") or {}).get("nombre") or "?"
        d = _num(bloque.get("distancia"))
        if d is None:
            donde = "Sin distancia"
        elif d > 0:
            donde = f"A {_coma(d, 0)} de {lider}"
        elif d == 0:
            donde = f"Empatados con {lider}"
        else:
            donde = f"Primeros, {_coma(-d, 0)} por delante de {lider}"
        p = bloque.get("probabilidades") or {}
        modo = bloque.get("modo") or {}
        # Pasado un hito, si la J23-2 aun no ha sumado y con ella el modo
        # seria otro, las dos lecturas (ver `el_modo_que_toca`).
        con = modo.get("con_la_fase") or {}
        el_modo_dice = modo.get("texto") or "?"
        if con.get("texto") and modo.get("texto") and con["texto"] != modo["texto"]:
            el_modo_dice += f" (con la J23-2 estimada: {con['texto']})"
        partes = [donde, f"P(1.º) {_por_ciento(p.get('primero'))}",
                  f"P(top 2) {_por_ciento(p.get('top2'))}",
                  f"Modo: {el_modo_dice}"]
        texto = " · ".join(partes)

        detalle = []
        # LA-ESTRATEGIA mide a Pollo; si el que va delante es otro, se dice.
        a_pollo = _num(bloque.get("a_pollo"))
        lider_id = (bloque.get("lider") or {}).get("user_id")
        if a_pollo is not None and lider_id is not None and lider_id != POLLO:
            detalle.append(f"ojo: LA-ESTRATEGIA mide a Pollo y el mejor de los demás es "
                           f"{lider} (Pollo, a {_coma(a_pollo, 0)})")
        dcf = _num(bloque.get("distancia_con_la_fase"))
        if dcf is not None:
            # Si con la J23-2 el que va delante es otro, se le nombra.
            otro = bloque.get("lider_con_la_fase") or {}
            quien = (otro.get("nombre") if otro.get("nombre") and otro.get("user_id") != lider_id
                     else None)
            cuanto = int(round(dcf))
            if cuanto > 0:
                frase = f"a {_coma(dcf, 0)}" + (f" de {quien}" if quien else "")
            elif cuanto == 0:
                frase = "empatados" + (f" con {quien}" if quien else "")
            else:
                frase = f"{_coma(-dcf, 0)} por delante" + (f" de {quien}" if quien else "")
            detalle.append(f"con la J23-2 (estimación): {frase}")
        j = bloque.get("jornadas") or {}
        if j.get("quedan") is not None:
            resto = f"quedan {j['quedan']} jornadas"
            if bloque.get("fase"):
                resto += " y la J23-2"
            detalle.append(resto)
        nombres_medias = []
        for fila in bloque.get("clasificacion") or []:
            if fila.get("media") is not None and (fila.get("yo") or fila.get("puesto", 9) <= 2):
                nombres_medias.append(f"{fila['corto']} {_coma(fila['media'])}")
        if nombres_medias:
            n = len((bloque.get("medias") or {}).get("jornadas") or [])
            detalle.append(f"media de las últimas {n}: " + ", ".join(nombres_medias))
        vista = modo.get("vista") or {}
        if vista.get("texto"):
            frase = f"si hoy fuera la J{vista['hito']}: {vista['texto']}"
            con = modo.get("vista_con_la_fase") or {}
            if con.get("texto") and con.get("texto") != vista.get("texto"):
                frase += f" (con la J23-2 estimada: {con['texto']})"
            detalle.append(frase)
        return texto, (" · ".join(detalle) or None)
    except Exception:                               # noqa: BLE001
        return None, None


def en_texto(bloque) -> str:
    """El bloque entero, para el gestor (`scripts/el_marcador_de_la_remontada.py`)."""
    try:
        lineas = ["EL MARCADOR DE LA REMONTADA", "=" * 60]
        lineas.append(bloque.get("texto") or "?")
        if bloque.get("detalle"):
            lineas.append(bloque["detalle"])
        if bloque.get("datos_de"):
            lineas.append(f"Datos del marcador de {bloque['datos_de']}")
        lineas.append("")
        if bloque.get("clasificacion"):
            n = len((bloque.get("medias") or {}).get("jornadas") or [])
            lineas.append(f"{'':3}{'manager':<26}{'puntos':>7}{'dist.':>7}"
                          f"{'media ' + str(n):>9}{'desv.':>7}{'J23-2':>8}")
            for f in bloque["clasificacion"]:
                lineas.append(
                    f"{f['puesto']:>2} {str(f.get('nombre') or f['corto'])[:25]:<26}"
                    f"{_coma(f['puntos'], 0):>7}{_coma(f['distancia'], 0):>7}"
                    f"{_coma(f['media']) if f.get('media') is not None else '-':>9}"
                    f"{_coma(f['desviacion']) if f.get('desviacion') is not None else '-':>7}"
                    f"{_coma(f['fase']) if f.get('fase') is not None else '-':>8}"
                    + ("  <- nosotros" if f.get("yo") else ""))
            lineas.append(f"   Media de las jornadas {(bloque.get('medias') or {}).get('jornadas')}")
            lineas.append("")
        j = bloque.get("jornadas") or {}
        if j:
            lineas.append(f"Última jornada entera cerrada: J{j.get('ultima')}. Quedan "
                          f"{j.get('quedan')} enteras {j.get('enteras')}"
                          + (f", partes {j.get('partes')}" if j.get("partes") else "")
                          + f" ({j.get('de_donde')}).")
        fase = bloque.get("fase")
        if fase:
            if fase.get("jugados"):
                lineas.append(f"J23-2: {fase['jugados']} de {fase.get('partidos_de_la_fase') or '?'} "
                              f"partidos ya empezados; la ronda aun no ha cerrado y no ha "
                              f"sumado: sigue contando.")
            lineas.append(f"J23-2 ({fase.get('fecha') or 'sin fecha'}): el once de la ronda "
                          f"{fase.get('ronda')}, {fase.get('por_jugar')} por jugar seguro y "
                          f"{fase.get('sin_saber')} sin saber su club; nosotros "
                          f"{_coma((fase.get('puntos') or {}).get(YO))}; ventaja sobre el lider "
                          f"{_coma(fase.get('ventaja')) if fase.get('ventaja') is not None else '?'}.")
            for jug in fase.get("nuestros") or []:
                lineas.append(f"    {jug['nombre']:<22} {str(jug.get('club') or '?'):<24} "
                              f"juega {_coma(jug['juega'], 2)}  {_coma(jug['puntos'])} "
                              f"({jug['de_donde']})")
        p = bloque.get("probabilidades") or {}
        if p:
            lineas.append("")
            lineas.append(f"Monte Carlo: {p.get('simulaciones')} vueltas, semilla {p.get('semilla')}.")
            lineas.append(f"  sin mejorar   P(1.º) {_por_ciento(p.get('primero'))}  "
                          f"P(top 2) {_por_ciento(p.get('top2'))}")
            for c in p.get("con_mejora") or []:
                lineas.append(f"  +{c['mas_por_jornada']} por jornada  P(1.º) "
                              f"{_por_ciento(c.get('primero'))}  P(top 2) {_por_ciento(c.get('top2'))}")
        modo = bloque.get("modo") or {}
        if modo:
            lineas.append("")
            lineas.append(f"Modo: {modo.get('texto')} ({modo.get('regla')}).")
            con = modo.get("con_la_fase") or {}
            if con.get("texto"):
                lineas.append(f"  Con la J23-2 estimada, la J{con['hito']}: {con['texto']} "
                              f"(a {_coma(con['distancia'], 0)}).")
            for clave in ("vista", "vista_con_la_fase"):
                v = modo.get(clave) or {}
                if v.get("texto"):
                    lineas.append(f"  {'Si hoy fuera' if clave == 'vista' else 'Con la J23-2 estimada, si hoy fuera'}"
                                  f" la J{v['hito']}: {v['texto']} (a {_coma(v['distancia'], 0)}). "
                                  f"{v.get('regla')}.")
        if bloque.get("estimaciones"):
            lineas.append("")
            lineas.append("Estimaciones:")
            lineas += [f"  - {e}" for e in bloque["estimaciones"]]
        if bloque.get("falta"):
            lineas.append("")
            lineas.append("Falta:")
            lineas += [f"  - {e}" for e in bloque["falta"]]
        return "\n".join(lineas)
    except Exception as error:                      # noqa: BLE001
        return f"No se pudo escribir el marcador ({type(error).__name__})."


# ============================================================
# LO UNICO QUE LEE DISCO
# ============================================================


def _leer_json(ruta):
    return json.loads(Path(ruta).read_text(encoding="utf-8"))


def los_clubes_de_la_foto(snapshot) -> dict | None:
    """`{player_id: club}` del catalogo de la foto de Biwenger
    (`catalog.data.players[*].teamID` y `catalog.data.teams`): club None
    si no tiene equipo (fuera de LaLiga: no juega). Si tiene equipo pero
    el catalogo no dice cual, no sale (no se sabe: cuenta como estimacion).
    None sin catalogo. Nunca lanza."""
    try:
        datos = (((snapshot or {}).get("catalog") or {}).get("data") or {})
        jugadores = datos.get("players") or {}
        equipos = datos.get("teams") or {}
        if isinstance(jugadores, list):
            jugadores = {str(j.get("id")): j for j in jugadores if isinstance(j, dict)}
        if isinstance(equipos, list):
            equipos = {str(e.get("id")): e for e in equipos if isinstance(e, dict)}
        if not isinstance(jugadores, dict) or not jugadores:
            return None
        nombres_de_equipo = {
            _int(k if not isinstance(v, dict) else (v.get("id") or k)):
                (v.get("name") if isinstance(v, dict) else None)
            for k, v in (equipos.items() if isinstance(equipos, dict) else [])
        }
        salida = {}
        for clave, ficha in jugadores.items():
            if not isinstance(ficha, dict):
                continue
            pid = _int(ficha.get("id")) or _int(clave)
            if pid is None:
                continue
            equipo = _int(ficha.get("teamID"))
            if not equipo:
                salida[pid] = None
            elif nombres_de_equipo.get(equipo):
                salida[pid] = nombres_de_equipo[equipo]
        return salida or None
    except Exception:                               # noqa: BLE001
        return None


def los_puntos_por_jugador(filas) -> dict | None:
    """`{player_id: puntos por jornada}` de la ULTIMA fila de
    `puntos_por_jornada.jsonl` (`{"jornada": N, "players": {id: [puntos,
    partidos, precio]}}`): puntos de la temporada / N. None si no se
    puede. Nunca lanza."""
    try:
        ultima = None
        for fila in filas or []:
            if isinstance(fila, dict) and isinstance(fila.get("players"), dict) and _int(fila.get("jornada")):
                ultima = fila
        if ultima is None:
            return None
        n = max(1, _int(ultima.get("jornada")))
        salida = {}
        for clave, valor in ultima["players"].items():
            pid = _int(clave)
            pts = _num(valor[0]) if isinstance(valor, (list, tuple)) and valor else None
            if pid is not None and pts is not None:
                salida[pid] = pts / n
        return salida or None
    except Exception:                               # noqa: BLE001
        return None


def las_fuentes(*, marcador=MARCADOR, tablon=TABLON, calendario=CALENDARIO,
                cambios=CAMBIOS_DEL_CALENDARIO, puntos=PUNTOS_POR_JORNADA,
                snapshot=None, eventos=None) -> dict:
    """
    Lee lo que necesita la cuenta. SOLO LEE, y solo ficheros locales:

        el marcador, el tablon (si no viene en `eventos`), el calendario
        (`laliga_calendar.json`; si no esta, `calendar_changes.jsonl`), los
        puntos por jornada de cada jugador y, de la foto ya cargada
        (`snapshot`), el club de cada jugador.

    `{"marcador", "eventos", "partidos", "clubes", "puntos_por_jugador",
    "falta"}`. Nunca lanza.
    """
    falta = []
    salida = {"marcador": None, "eventos": eventos, "partidos": None, "clubes": None,
              "puntos_por_jugador": None, "falta": falta}
    try:
        salida["marcador"] = _leer_json(marcador)
    except Exception as error:                      # noqa: BLE001
        falta.append(f"el marcador ({type(error).__name__})")
    if not eventos:
        try:
            datos = _leer_json(tablon)
            salida["eventos"] = datos if isinstance(datos, list) else (
                (datos or {}).get("events") if isinstance(datos, dict) else None)
        except Exception:                           # noqa: BLE001
            salida["eventos"] = None
    try:
        if calendario and Path(calendario).exists():
            salida["partidos"] = los_partidos(_leer_json(calendario))
        if not salida["partidos"] and cambios and Path(cambios).exists():
            filas = []
            for linea in Path(cambios).read_text(encoding="utf-8").splitlines():
                try:
                    filas.append(json.loads(linea))
                except ValueError:
                    continue
            salida["partidos"] = los_partidos(filas)
    except Exception:                               # noqa: BLE001
        salida["partidos"] = None
    try:
        if puntos and Path(puntos).exists():
            filas = []
            for linea in Path(puntos).read_text(encoding="utf-8").splitlines():
                try:
                    filas.append(json.loads(linea))
                except ValueError:
                    continue
            salida["puntos_por_jugador"] = los_puntos_por_jugador(filas)
    except Exception:                               # noqa: BLE001
        salida["puntos_por_jugador"] = None
    if not salida["puntos_por_jugador"]:
        falta.append("los puntos por jornada de cada jugador (la J23-2 va a 5 por jugador)")
    salida["clubes"] = los_clubes_de_la_foto(snapshot)
    if not salida["clubes"]:
        falta.append("el club de cada jugador (sin foto de Biwenger)")
    return salida


def calcular(*, snapshot=None, eventos=None, ahora=None, semilla=SEMILLA,
             simulaciones=SIMULACIONES, **rutas) -> dict:
    """`las_fuentes` + `el_marcador_de_la_remontada`. Sin `ahora`, el reloj
    (UTC). Lo que usan el panel y el script. Nunca lanza."""
    try:
        fuentes = las_fuentes(snapshot=snapshot, eventos=eventos, **rutas)
        if ahora is None:
            ahora = datetime.now(timezone.utc)
        return el_marcador_de_la_remontada(
            fuentes["marcador"], eventos=fuentes["eventos"], partidos=fuentes["partidos"],
            clubes=fuentes["clubes"], puntos_por_jugador=fuentes["puntos_por_jugador"],
            ahora=ahora, semilla=semilla, simulaciones=simulaciones, falta=fuentes["falta"])
    except Exception as error:                      # noqa: BLE001
        return {"version": 1, "ok": False,
                "texto": "No se pudo calcular el marcador de la remontada.",
                "detalle": None, "estimaciones": [],
                "falta": [f"no se pudo leer ({type(error).__name__})"]}
