"""
EL ADELANTO DE JORNADA PERFECTA (05/12/2026, V2, EN SOMBRA)

QUE ES

    Jornada Perfecta (JP) publica el estado medico en su pagina de mercado
    antes que Biwenger: a las 10:39 del sab 05/12, Boye salia en JP como
    «doubt» («molestias musculares») y en Biwenger como «ok»; Roberto
    Fernandez, «available» con «Golpe en la rodilla» y en Biwenger «ok» sin
    nota. Este modulo lo mira en cada vuelta y lo apunta, para MEDIR cuanto
    se adelanta JP antes de dejar que decida nada.

QUE MIRA

    Los jugadores de tres sitios (los «ambitos»):

        nuestro     la plantilla de la foto (`my_team`)
        objetivo    los `fichar` de la orden del gestor
                    (config/la_orden_del_gestor.json) y, si existe,
                    config/los_objetivos.json (hito 7)
        mercado     todo lo que esta a la venta en la foto (`market.sales`:
                    el Computer y los managers)

    y compara el estado de JP (`src/intelligence/jornada_perfecta_mercado.py`)
    con el de Biwenger (el catalogo de la foto).

LAS DIVERGENCIAS (dos sentidos)

    jp_avisa        JP ve algo y Biwenger lo da sano. «Ve algo» = estado
                    doubt, injured o penalized, o un `desc` que no es
                    «Disponible» ni «Apercibido» (el golpe de Roberto). «Sano»
                    en Biwenger = ok o warned (apercibido juega).
    jp_da_el_alta   JP lo da disponible (check, available o warned, sin
                    nota) y Biwenger sigue en doubt, injured o sanctioned.

    «warned» es APERCIBIDO, no lesionado: en los dos lados.

EL LIBRO (data/intelligence/el_adelanto_jp.jsonl, una linea por suceso)

    abre            aparece una divergencia (jugador, estado JP, desc, estado
                    de Biwenger, su nota, la hora de cada lado)
    cambia          sigue abierta, pero JP cambia de estado o de nota
    alcanza         Biwenger alcanza a JP. Lleva lo que se busca medir:
                      horas_por_delante_minimo   = ultima hora en que Biwenger
                          seguia sin cambiar - hora de la primera lectura de
                          JP que lo traia. JP iba por delante AL MENOS esto.
                      horas_por_delante_maximo   = hora del dato de Biwenger
                          que ya lo trae - esa misma lectura de JP.
                    Las dos cuentan desde que NOSOTROS vimos a JP decirlo;
                    JP pudo decirlo antes.
    jp_rectifica    JP lo retira sin que Biwenger se haya movido (falsa
                    alarma de JP, o un parte que se curo antes de llegar a
                    Biwenger)
    caduca          lleva mas de `DIAS_ABIERTA` dias abierta

    Una divergencia abierta se sigue aunque el jugador salga del ambito (se
    vende, sale del mercado): lo que se mide es a JP contra Biwenger.

LA HORA DE BIWENGER

    El catalogo de la foto puede venir de la cache del reset
    (`src/biwenger/cache_del_reset.py`): fuera de las fases cercanas al
    cierre, el estado de Biwenger es el de las 07:00. Si el catalogo de la
    foto es el mismo que el de esa cache, la hora del dato de Biwenger es la
    de la cache (`guardado_en`), no la de la foto. Asi el minimo no se
    infla: Biwenger pudo cambiar a media mañana sin que lo vieramos.

    Si no, es la hora de la foto, y su sello (`timestamp`) lo escribe
    `league_collector` con `datetime.now().isoformat()`, SIN ZONA: es la
    hora LOCAL del proceso, la del `TZ: Europe/Madrid` del job. Se lee con
    `el_once_que_jugo.la_hora_de_la_foto` (revision del 05/12: leida como
    UTC, el dato de Biwenger salia 1 h mas tarde en invierno y 2 h en
    verano, y el minimo y el maximo de «alcanza» salian inflados en eso,
    justo en las fases cercanas al cierre, que es cuando el catalogo no
    viene de la cache). Y nunca es posterior a la vuelta: si lo pareciera
    (un proceso sin el TZ del colector), se toma la hora de la vuelta y se
    dice en `sin_mirar`; asi las horas salen mas cortas, nunca mas largas.

    Cada linea del libro lleva `biwenger_de_la_cache` (de donde salio su
    `biwenger_de`), y «alcanza» tambien
    `biwenger_sin_cambiar_hasta_de_la_cache`: si alguna hora resultara mal
    leida, las lineas se pueden corregir despues.

QUE PUBLICA

    `status["adelanto_jp"]` (lo monta `dashboard_state`): las divergencias
    abiertas de los ambitos, con gravedad (urgente: uno NUESTRO que JP da en
    duda, lesionado o sancionado; aviso: el resto de «jp_avisa»; info: las
    altas), y la medida acumulada del libro. Para las alarmas y los agentes.

QUE NO HACE

    No toca el once, ni puja, ni vende: ningun motor lo lee. Eso, mas
    adelante y con su propia prueba. NUNCA LANZA: lo que no se pueda mirar
    va a `sin_mirar` con el motivo.

EL INTERRUPTOR

    `BORDALAS_EL_ADELANTO_JP` (nace APAGADO). Lo lee `dashboard_state`;
    apagado no lee JP, no escribe nada y el status.json es identico.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path


ENV = "BORDALAS_EL_ADELANTO_JP"

VERSION = 1

LIBRO = Path("data") / "intelligence" / "el_adelanto_jp.jsonl"

# Las divergencias abiertas entre vuelta y vuelta. Si se pierde, se rehace
# del libro (sin la ultima hora en que Biwenger seguia sin cambiar).
ABIERTAS = Path("data") / "intelligence" / "el_adelanto_jp_abiertas.json"

ORDEN = Path("config") / "la_orden_del_gestor.json"

OBJETIVOS = Path("config") / "los_objetivos.json"

# Una lectura de JP mas vieja no abre ni cierra nada por el lado de JP
# (por el de Biwenger, si).
HORAS_JP_VALIDA = 6.0

DIAS_ABIERTA = 30

# Un libro mas grande que esto no se relee entero para la medida.
TOPE_BYTES_DEL_LIBRO = 20_000_000

JP_VE_ALGO = ("doubt", "injured", "penalized")
JP_SANOS = ("check", "available", "warned")
DESC_SANAS = ("disponible", "apercibido", "")

BIW_SANOS = ("ok", "warned", "")
BIW_MALOS = ("doubt", "injured", "sanctioned", "suspended", "out")

AVISA = "jp_avisa"
ALTA = "jp_da_el_alta"

ABRE = "abre"
CAMBIA = "cambia"
ALCANZA = "alcanza"
RECTIFICA = "jp_rectifica"
CADUCA = "caduca"

CIERRAN = (ALCANZA, RECTIFICA, CADUCA)

URGENTE = "urgente"
AVISO = "aviso"
INFO = "info"

NUESTRO = "nuestro"
OBJETIVO = "objetivo"
MERCADO = "mercado"

JP_EN_LLANO = {
    "check": "disponible",
    "available": "disponible con nota",
    "doubt": "en duda",
    "warned": "apercibido",
    "injured": "lesionado",
    "penalized": "sancionado",
}

BIW_EN_LLANO = {
    "ok": "ok",
    "doubt": "en duda",
    "injured": "lesionado",
    "sanctioned": "sancionado",
    "suspended": "sancionado",
    "warned": "apercibido",
    "out": "fuera",
}

try:
    from zoneinfo import ZoneInfo

    MADRID = ZoneInfo("Europe/Madrid")
except Exception:                                   # noqa: BLE001
    MADRID = timezone(timedelta(hours=1))


def activo() -> bool:
    """El interruptor, con el patron de la casa. Se lee al llamarse."""

    return str(os.environ.get(ENV, "")).strip().lower() in {"1", "true", "si", "yes"}


# ============================================================
# PIEZAS PEQUEÑAS
# ============================================================

def _entero(valor):
    if isinstance(valor, bool):
        return None
    try:
        numero = int(str(valor).strip())
    except (TypeError, ValueError):
        return None
    return numero if numero > 0 else None


def _texto(valor, largo: int = 200) -> str:
    try:
        if valor is None:
            return ""
        return " ".join(str(valor).split())[:largo]
    except Exception:                               # noqa: BLE001
        return ""


def _fecha(valor) -> datetime | None:
    if isinstance(valor, datetime):
        cuando = valor
    elif not valor:
        return None
    else:
        try:
            cuando = datetime.fromisoformat(str(valor).replace("Z", "+00:00"))
        except (TypeError, ValueError):
            return None
    if cuando.tzinfo is None:
        cuando = cuando.replace(tzinfo=timezone.utc)
    return cuando


def _iso(cuando) -> str | None:
    cuando = _fecha(cuando)
    return cuando.astimezone(timezone.utc).isoformat(timespec="seconds") if cuando else None


def _madrid(cuando) -> str | None:
    cuando = _fecha(cuando)
    if cuando is None:
        return None
    try:
        return cuando.astimezone(MADRID).strftime("%d/%m %H:%M")
    except Exception:                               # noqa: BLE001
        return None


def _horas(desde, hasta) -> float | None:
    desde, hasta = _fecha(desde), _fecha(hasta)
    if desde is None or hasta is None:
        return None
    return round((hasta - desde).total_seconds() / 3600, 2)


def estado_biwenger(jugador) -> str | None:
    """El `status` de Biwenger normalizado; None sin jugador. Sin estado
    es «ok», como en `player_availability.normalize_status`."""

    if not isinstance(jugador, dict):
        return None
    valor = jugador.get("status")
    return "ok" if valor is None else _texto(valor, 20).lower()


def jp_ve_algo(fila) -> bool:
    """JP le pone algo: duda, lesion, sancion, o una nota que no es
    «Disponible» ni «Apercibido»."""

    if not isinstance(fila, dict):
        return False
    estado = _texto(fila.get("estado"), 20).lower()
    desc = _texto(fila.get("desc")).lower()
    return estado in JP_VE_ALGO or desc not in DESC_SANAS


def jp_sano(fila) -> bool:
    """JP lo da para jugar, sin nota."""

    if not isinstance(fila, dict):
        return False
    return (
        _texto(fila.get("estado"), 20).lower() in JP_SANOS
        and not jp_ve_algo(fila)
    )


def sentido(fila_jp, biw: str | None) -> str | None:
    """`jp_avisa`, `jp_da_el_alta` o None (no hay divergencia)."""

    if not isinstance(fila_jp, dict) or biw is None:
        return None
    if jp_ve_algo(fila_jp) and biw in BIW_SANOS:
        return AVISA
    if jp_sano(fila_jp) and biw in BIW_MALOS:
        return ALTA
    return None


def _clave(jugador_id, sentido_) -> str:
    return f"{jugador_id}|{sentido_}"


def _catalogo(snapshot) -> dict:
    try:
        jugadores = (((snapshot or {}).get("catalog") or {}).get("data") or {}).get("players")
        return jugadores if isinstance(jugadores, dict) else {}
    except Exception:                               # noqa: BLE001
        return {}


def _del_catalogo(catalogo: dict, jugador_id):
    if not isinstance(catalogo, dict):
        return None
    jugador = catalogo.get(str(jugador_id))
    if jugador is None:
        jugador = catalogo.get(jugador_id)
    return jugador if isinstance(jugador, dict) else None


# ============================================================
# LOS AMBITOS: NUESTROS, OBJETIVOS Y MERCADO
# ============================================================

def _ids_de(entradas) -> list:
    """Ids de una lista de jugadores: enteros, o diccionarios con
    `player` (una venta del mercado: manda su `player.id`, nunca el id de
    la venta), `player_id`, `jugador_id` o `id`. Nunca lanza."""

    salida = []
    if not isinstance(entradas, list):
        return salida
    for entrada in entradas:
        if isinstance(entrada, dict):
            jugador = entrada.get("player")
            if isinstance(jugador, dict):
                valor = jugador.get("id")
            elif jugador is not None:
                valor = jugador
            else:
                valor = entrada.get("player_id", entrada.get("jugador_id", entrada.get("id")))
        else:
            valor = entrada
        jugador_id = _entero(valor)
        if jugador_id is not None and jugador_id not in salida:
            salida.append(jugador_id)
    return salida


def _leer_json(ruta) -> object:
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except Exception:                               # noqa: BLE001
        return None


def los_objetivos(orden=None, objetivos=None) -> list:
    """Los `fichar` de la orden y los de config/los_objetivos.json, si
    existe. Rutas por defecto, relativas a la raiz del repo."""

    ids = []
    datos = _leer_json(orden or ORDEN)
    if isinstance(datos, dict):
        ids += _ids_de(datos.get("fichar"))
    datos = _leer_json(objetivos or OBJETIVOS)
    if isinstance(datos, dict):
        ids += _ids_de(datos.get("objetivos")) + _ids_de(datos.get("fichar"))
    elif isinstance(datos, list):
        ids += _ids_de(datos)
    salida = []
    for jugador_id in ids:
        if jugador_id not in salida:
            salida.append(jugador_id)
    return salida


def los_ambitos(snapshot, objetivos_ids=None) -> dict:
    """`{id: ["nuestro", "objetivo", "mercado"]}` (los que toquen). Nunca
    lanza."""

    salida: dict = {}

    def poner(jugador_id, ambito):
        if jugador_id is None:
            return
        lista = salida.setdefault(jugador_id, [])
        if ambito not in lista:
            lista.append(ambito)

    try:
        for jugador_id in _ids_de((snapshot or {}).get("my_team")):
            poner(jugador_id, NUESTRO)
    except Exception:                               # noqa: BLE001
        pass
    try:
        for jugador_id in objetivos_ids or []:
            poner(_entero(jugador_id), OBJETIVO)
    except Exception:                               # noqa: BLE001
        pass
    try:
        ventas = ((snapshot or {}).get("market") or {}).get("sales")
        for jugador_id in _ids_de(ventas):
            poner(jugador_id, MERCADO)
    except Exception:                               # noqa: BLE001
        pass
    return salida


def biwenger_de_la_foto(snapshot, cache_biwenger=None, zona=None) -> tuple:
    """
    `(hora del dato de Biwenger, viene_de_la_cache)`.

    Si el catalogo de la foto es el de la cache del reset, su hora es la
    de la cache; si no, la de la foto (que es cuando se pidio). Sin nada,
    `(None, False)`. Nunca lanza.

    La hora de la foto la da `el_once_que_jugo.la_hora_de_la_foto`: un
    sello sin zona es la hora LOCAL del proceso (el `TZ` del job, Madrid),
    no UTC. `zona` la fija a mano (las pruebas, que no pueden depender del
    TZ de la maquina).
    """

    foto = None
    try:
        from src.analysis.el_once_que_jugo import la_hora_de_la_foto

        foto = la_hora_de_la_foto(snapshot if isinstance(snapshot, dict) else None, zona=zona)
    except Exception:                               # noqa: BLE001
        foto = None

    try:
        if cache_biwenger is None:
            from src.biwenger.cache_del_reset import FICHERO as cache_biwenger
        datos = _leer_json(cache_biwenger)
        entrada = datos.get("catalogo") if isinstance(datos, dict) else None
        catalogo = (snapshot or {}).get("catalog")
        if (
            isinstance(entrada, dict)
            and catalogo is not None
            and entrada.get("valor") == catalogo
            and _entero(entrada.get("guardado_en"))
        ):
            return (
                datetime.fromtimestamp(int(entrada["guardado_en"]), tz=timezone.utc),
                True,
            )
    except Exception:                               # noqa: BLE001
        pass

    return foto, False


# ============================================================
# LA COMPARACION (pura: no lee ni escribe nada)
# ============================================================

def _linea(evento, registro, *, ahora, jp_leido_en, biwenger_de, biwenger_de_la_cache=None,
           **mas) -> dict:
    return {
        "v": VERSION,
        "evento": evento,
        "cuando": _iso(ahora),
        "hora_madrid": _madrid(ahora),
        "jugador_id": registro.get("jugador_id"),
        "nombre": registro.get("nombre"),
        "equipo": registro.get("equipo"),
        "ambitos": list(registro.get("ambitos") or []),
        "sentido": registro.get("sentido"),
        "estado_jp": registro.get("estado_jp"),
        "desc_jp": registro.get("desc_jp"),
        "estado_biwenger": registro.get("estado_biwenger"),
        "info_biwenger": registro.get("info_biwenger"),
        "jp_leido_en": _iso(jp_leido_en),
        "biwenger_de": _iso(biwenger_de),
        "biwenger_de_la_cache": biwenger_de_la_cache,
        **mas,
    }


def comparar(
    jp: dict,
    catalogo: dict,
    ambitos: dict,
    abiertas: dict,
    *,
    ahora,
    jp_leido_en,
    jp_valido: bool,
    biwenger_de,
    biwenger_de_la_cache=None,
) -> dict:
    """
    Un paso de la medida. Pura: no lee ni escribe nada y nunca lanza.

        jp          {id: fila de `jornada_perfecta_mercado`}
        catalogo    el de Biwenger ({"id": jugador})
        ambitos     {id: [ambitos]}
        abiertas    {"id|sentido": registro} de la vuelta anterior
        jp_valido   la lectura de JP es de hace menos de HORAS_JP_VALIDA
        biwenger_de_la_cache  si `biwenger_de` es la hora de la cache del
                    reset (True) o la de la foto (False); va a cada linea

    Devuelve `{"eventos": [...], "abiertas": {...}}`.
    """

    try:
        return _comparar(jp, catalogo, ambitos, abiertas, ahora=ahora,
                         jp_leido_en=jp_leido_en, jp_valido=jp_valido,
                         biwenger_de=biwenger_de, biwenger_de_la_cache=biwenger_de_la_cache)
    except Exception:                               # noqa: BLE001
        return {"eventos": [], "abiertas": abiertas if isinstance(abiertas, dict) else {}}


def _comparar(jp, catalogo, ambitos, abiertas, *, ahora, jp_leido_en, jp_valido,
              biwenger_de, biwenger_de_la_cache=None) -> dict:
    try:
        ahora = _fecha(ahora) or datetime.now(timezone.utc)
    except Exception:                               # noqa: BLE001
        ahora = datetime.now(timezone.utc)
    try:
        biwenger_de = _fecha(biwenger_de) or ahora
    except Exception:                               # noqa: BLE001
        biwenger_de = ahora
    jp = jp if isinstance(jp, dict) else {}
    catalogo = catalogo if isinstance(catalogo, dict) else {}
    ambitos = ambitos if isinstance(ambitos, dict) else {}
    abiertas = abiertas if isinstance(abiertas, dict) else {}
    eventos = []
    siguen = {}
    cerradas = set()

    if biwenger_de_la_cache is not None:
        biwenger_de_la_cache = bool(biwenger_de_la_cache)

    comun = {"ahora": ahora, "jp_leido_en": jp_leido_en, "biwenger_de": biwenger_de,
             "biwenger_de_la_cache": biwenger_de_la_cache}

    # 1. LAS QUE YA ESTABAN ABIERTAS
    for clave, viejo in sorted(abiertas.items(), key=lambda par: str(par[0])):
        try:
            if not isinstance(viejo, dict):
                continue
            registro = dict(viejo)
            jugador_id = _entero(registro.get("jugador_id"))
            if jugador_id is None:
                continue
            sentido_ = registro.get("sentido")
            if ambitos.get(jugador_id):
                registro["ambitos"] = list(ambitos[jugador_id])

            biwenger = _del_catalogo(catalogo, jugador_id)
            biw = estado_biwenger(biwenger)
            fila = jp.get(jugador_id) if jp_valido else None

            alcanza = biw is not None and (
                (sentido_ == AVISA and biw not in BIW_SANOS)
                or (sentido_ == ALTA and biw in BIW_SANOS)
            )

            if alcanza:
                igual_hasta = registro.get("biwenger_sin_cambiar_hasta") or registro.get("biwenger_de")
                jp_desde = registro.get("jp_desde") or registro.get("desde")
                minimo = _horas(jp_desde, igual_hasta)
                registro.update({
                    "estado_biwenger": biw,
                    "info_biwenger": _texto((biwenger or {}).get("statusInfo")),
                })
                if fila is not None:
                    registro.update({"estado_jp": fila.get("estado"), "desc_jp": fila.get("desc")})
                eventos.append(_linea(
                    ALCANZA, registro, **comun,
                    desde=registro.get("desde"),
                    jp_desde=_iso(jp_desde),
                    biwenger_sin_cambiar_hasta=_iso(igual_hasta),
                    biwenger_sin_cambiar_hasta_de_la_cache=registro.get(
                        "biwenger_sin_cambiar_hasta_de_la_cache"),
                    horas_por_delante_minimo=(max(0.0, minimo) if minimo is not None else None),
                    horas_por_delante_maximo=_horas(jp_desde, biwenger_de),
                    horas_abierta=_horas(registro.get("desde"), ahora),
                ))
                cerradas.add(clave)
                continue

            if fila is not None and (
                (sentido_ == AVISA and not jp_ve_algo(fila))
                or (sentido_ == ALTA and not jp_sano(fila))
            ):
                registro.update({"estado_jp": fila.get("estado"), "desc_jp": fila.get("desc")})
                if biw is not None:
                    registro.update({
                        "estado_biwenger": biw,
                        "info_biwenger": _texto((biwenger or {}).get("statusInfo")),
                    })
                eventos.append(_linea(
                    RECTIFICA, registro, **comun,
                    desde=registro.get("desde"),
                    horas_abierta=_horas(registro.get("desde"), ahora),
                ))
                cerradas.add(clave)
                continue

            abierta_hace = _horas(registro.get("desde"), ahora)
            if abierta_hace is not None and abierta_hace > DIAS_ABIERTA * 24:
                eventos.append(_linea(
                    CADUCA, registro, **comun,
                    desde=registro.get("desde"), horas_abierta=abierta_hace,
                ))
                cerradas.add(clave)
                continue

            if fila is not None and (
                fila.get("estado") != registro.get("estado_jp")
                or fila.get("desc") != registro.get("desc_jp")
            ):
                registro.update({"estado_jp": fila.get("estado"), "desc_jp": fila.get("desc")})
                if biw is not None:
                    registro["estado_biwenger"] = biw
                eventos.append(_linea(CAMBIA, registro, **comun, desde=registro.get("desde")))

            if biw is not None:
                # La hora mas tardia en que Biwenger seguia sin cambiar. Un
                # catalogo de la cache del reset puede ser MAS VIEJO que el
                # de la vuelta anterior: no se va hacia atras.
                antes = _fecha(registro.get("biwenger_sin_cambiar_hasta"))
                if antes is None or biwenger_de > antes:
                    registro["biwenger_sin_cambiar_hasta"] = _iso(biwenger_de)
                    registro["biwenger_sin_cambiar_hasta_de_la_cache"] = biwenger_de_la_cache
                registro["estado_biwenger"] = biw
                registro["info_biwenger"] = _texto((biwenger or {}).get("statusInfo"))

            siguen[clave] = registro

        except Exception:                           # noqa: BLE001
            # Una fila rota no tumba las demas: se queda como estaba.
            if isinstance(viejo, dict):
                siguen[clave] = viejo

    # 2. LAS NUEVAS (solo de los ambitos, y solo con JP valido)
    if jp_valido:
        for jugador_id in sorted(k for k in ambitos if isinstance(k, int)):
            try:
                fila = jp.get(jugador_id)
                biwenger = _del_catalogo(catalogo, jugador_id)
                biw = estado_biwenger(biwenger)
                sentido_ = sentido(fila, biw)
                if sentido_ is None:
                    continue
                clave = _clave(jugador_id, sentido_)
                if clave in siguen or clave in cerradas:
                    continue
                registro = {
                    "jugador_id": jugador_id,
                    "sentido": sentido_,
                    "nombre": _texto((biwenger or {}).get("name") or fila.get("nombre"), 80),
                    "equipo": _texto(fila.get("equipo"), 40),
                    "ambitos": list(ambitos.get(jugador_id) or []),
                    "estado_jp": fila.get("estado"),
                    "desc_jp": fila.get("desc"),
                    "estado_biwenger": biw,
                    "info_biwenger": _texto((biwenger or {}).get("statusInfo")),
                    "desde": _iso(ahora),
                    "jp_desde": _iso(jp_leido_en) or _iso(ahora),
                    "biwenger_de": _iso(biwenger_de),
                    "biwenger_de_la_cache": biwenger_de_la_cache,
                    "biwenger_sin_cambiar_hasta": _iso(biwenger_de),
                    "biwenger_sin_cambiar_hasta_de_la_cache": biwenger_de_la_cache,
                }
                eventos.append(_linea(ABRE, registro, **comun))
                siguen[clave] = registro
            except Exception:                       # noqa: BLE001
                continue

    return {"eventos": eventos, "abiertas": siguen}


# ============================================================
# LO QUE SE PUBLICA
# ============================================================

def gravedad(registro) -> str:
    if registro.get("sentido") == ALTA:
        return INFO
    if (
        NUESTRO in (registro.get("ambitos") or [])
        and registro.get("estado_jp") in JP_VE_ALGO
    ):
        return URGENTE
    return AVISO


def texto(registro) -> str:
    nombre = registro.get("nombre") or f"id {registro.get('jugador_id')}"
    ambitos = ", ".join(registro.get("ambitos") or []) or "fuera de vista"
    jp = JP_EN_LLANO.get(registro.get("estado_jp"), registro.get("estado_jp") or "?")
    biw = BIW_EN_LLANO.get(registro.get("estado_biwenger"), registro.get("estado_biwenger") or "?")
    desc = registro.get("desc_jp") or ""
    nota = f" («{desc}»)" if desc and desc.lower() not in DESC_SANAS else ""
    desde = _madrid(registro.get("desde")) or "?"
    if registro.get("sentido") == ALTA:
        return (f"{nombre} ({ambitos}): JP lo da {jp} y Biwenger sigue {biw}, "
                f"desde el {desde}.")
    return (f"{nombre} ({ambitos}): JP lo da {jp}{nota} y Biwenger sigue en {biw}, "
            f"desde el {desde}.")


def _divergencia(registro, ahora) -> dict:
    return {
        "jugador_id": registro.get("jugador_id"),
        "nombre": registro.get("nombre"),
        "equipo": registro.get("equipo"),
        "ambitos": list(registro.get("ambitos") or []),
        "sentido": registro.get("sentido"),
        "gravedad": gravedad(registro),
        "estado_jp": registro.get("estado_jp"),
        "desc_jp": registro.get("desc_jp"),
        "estado_biwenger": registro.get("estado_biwenger"),
        "info_biwenger": registro.get("info_biwenger"),
        "desde": registro.get("desde"),
        "horas": _horas(registro.get("desde"), ahora),
        "texto": texto(registro),
    }


def la_medida(lineas) -> dict:
    """Lo que el libro lleva medido: cuantas alcanzo Biwenger, cuantas
    retiro JP y cuanto iba JP por delante. Nunca lanza."""

    alcanzadas = []
    rectificadas = 0
    caducadas = 0
    abiertas_en_el_libro = 0
    for linea in (lineas if isinstance(lineas, list) else []):
        if not isinstance(linea, dict):
            continue
        evento = linea.get("evento")
        if evento == ABRE:
            abiertas_en_el_libro += 1
        elif evento == ALCANZA:
            alcanzadas.append(linea)
        elif evento == RECTIFICA:
            rectificadas += 1
        elif evento == CADUCA:
            caducadas += 1

    def mediana(valores):
        valores = sorted(v for v in valores if isinstance(v, (int, float)))
        if not valores:
            return None
        mitad = len(valores) // 2
        if len(valores) % 2:
            return round(float(valores[mitad]), 2)
        return round((valores[mitad - 1] + valores[mitad]) / 2, 2)

    avisos = [l for l in alcanzadas if l.get("sentido") == AVISA]
    return {
        "abiertas_en_el_libro": abiertas_en_el_libro,
        "alcanzadas": len(alcanzadas),
        "rectificadas_por_jp": rectificadas,
        "caducadas": caducadas,
        "mediana_horas_minimo": mediana(l.get("horas_por_delante_minimo") for l in avisos),
        "mediana_horas_maximo": mediana(l.get("horas_por_delante_maximo") for l in avisos),
        "ultimas_alcanzadas": [
            {
                "jugador_id": l.get("jugador_id"),
                "nombre": l.get("nombre"),
                "sentido": l.get("sentido"),
                "estado_jp": l.get("estado_jp"),
                "estado_biwenger": l.get("estado_biwenger"),
                "desde": l.get("desde"),
                "cuando": l.get("cuando"),
                "horas_por_delante_minimo": l.get("horas_por_delante_minimo"),
                "horas_por_delante_maximo": l.get("horas_por_delante_maximo"),
            }
            for l in alcanzadas[-10:]
        ],
    }


# ============================================================
# EL DISCO: EL LIBRO Y LAS ABIERTAS
# ============================================================

def leer_el_libro(libro=None) -> tuple:
    """`(lineas, error)`. Nunca lanza."""

    try:
        libro = Path(libro or LIBRO)
        if not libro.exists():
            return [], None
        if libro.stat().st_size > TOPE_BYTES_DEL_LIBRO:
            return [], f"el libro pasa de {TOPE_BYTES_DEL_LIBRO} bytes: no se relee"
        lineas = []
        for cruda in libro.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                linea = json.loads(cruda)
            except ValueError:
                continue
            if isinstance(linea, dict):
                lineas.append(linea)
        return lineas, None
    except Exception as error:                      # noqa: BLE001
        return [], f"{type(error).__name__}: {error}"[:200]


def rehacer_las_abiertas(lineas) -> dict:
    """Las abiertas, rehechas del libro (si se perdio su fichero)."""

    abiertas = {}
    for linea in (lineas if isinstance(lineas, list) else []):
        if not isinstance(linea, dict):
            continue
        jugador_id = _entero(linea.get("jugador_id"))
        sentido_ = linea.get("sentido")
        if jugador_id is None or sentido_ not in (AVISA, ALTA):
            continue
        clave = _clave(jugador_id, sentido_)
        evento = linea.get("evento")
        if evento == ABRE:
            abiertas[clave] = {
                "jugador_id": jugador_id,
                "sentido": sentido_,
                "nombre": linea.get("nombre"),
                "equipo": linea.get("equipo"),
                "ambitos": list(linea.get("ambitos") or []),
                "estado_jp": linea.get("estado_jp"),
                "desc_jp": linea.get("desc_jp"),
                "estado_biwenger": linea.get("estado_biwenger"),
                "info_biwenger": linea.get("info_biwenger"),
                "desde": linea.get("cuando"),
                "jp_desde": linea.get("jp_leido_en") or linea.get("cuando"),
                "biwenger_de": linea.get("biwenger_de"),
                "biwenger_de_la_cache": linea.get("biwenger_de_la_cache"),
                "biwenger_sin_cambiar_hasta": linea.get("biwenger_de"),
                "biwenger_sin_cambiar_hasta_de_la_cache": linea.get("biwenger_de_la_cache"),
            }
        elif evento == CAMBIA and clave in abiertas:
            abiertas[clave].update({
                "estado_jp": linea.get("estado_jp"),
                "desc_jp": linea.get("desc_jp"),
            })
            # Como en la vuelta: la ultima hora en que Biwenger seguia sin
            # cambiar no se va hacia atras (un catalogo de la cache del
            # reset puede ser mas viejo que el de la linea anterior).
            nueva = _fecha(linea.get("biwenger_de"))
            antes = _fecha(abiertas[clave].get("biwenger_sin_cambiar_hasta"))
            if nueva is not None and (antes is None or nueva > antes):
                abiertas[clave].update({
                    "biwenger_sin_cambiar_hasta": _iso(nueva),
                    "biwenger_sin_cambiar_hasta_de_la_cache": linea.get("biwenger_de_la_cache"),
                })
        elif evento in CIERRAN:
            abiertas.pop(clave, None)
    return abiertas


def leer_las_abiertas(estado=None) -> dict | None:
    """Las abiertas de la vuelta anterior; None si no hay fichero o no se
    puede leer (entonces se rehacen del libro)."""

    datos = _leer_json(estado or ABIERTAS)
    if not isinstance(datos, dict) or not isinstance(datos.get("abiertas"), dict):
        return None
    return datos["abiertas"]


def _apuntar_el_adelanto(eventos, libro=None) -> str | None:
    """Añade las lineas al libro. Devuelve el error, si lo hay."""

    if not eventos:
        return None
    try:
        libro = Path(libro or LIBRO)
        libro.parent.mkdir(parents=True, exist_ok=True)
        with open(libro, "a", encoding="utf-8") as fichero:
            for evento in eventos:
                fichero.write(json.dumps(evento, ensure_ascii=False) + "\n")
        return None
    except Exception as error:                      # noqa: BLE001
        return f"{type(error).__name__}: {error}"[:200]


def _guardar_las_abiertas(abiertas, ahora, estado=None) -> str | None:
    try:
        estado = Path(estado or ABIERTAS)
        estado.parent.mkdir(parents=True, exist_ok=True)
        temporal = estado.with_suffix(".json.tmp")
        temporal.write_text(
            json.dumps(
                {"v": VERSION, "cuando": _iso(ahora), "abiertas": abiertas},
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        temporal.replace(estado)
        return None
    except Exception as error:                      # noqa: BLE001
        return f"{type(error).__name__}: {error}"[:200]


# ============================================================
# LA VUELTA
# ============================================================

def la_vuelta(
    snapshot,
    *,
    ahora=None,
    libro=None,
    estado=None,
    cache_jp=None,
    cache_biwenger=None,
    orden=None,
    objetivos=None,
    pedir=None,
    refrescar: bool = True,
    zona=None,
) -> dict:
    """
    Lee JP (como mucho una peticion), compara con la foto, apunta en el
    libro y devuelve el bloque `status["adelanto_jp"]`. No mira el
    interruptor (eso lo hace quien la llama). Nunca lanza.

    `zona`: la del sello sin zona de la foto; sin ella, la local del
    proceso (en el job, Madrid). Ver `biwenger_de_la_foto`.
    """

    try:
        return _la_vuelta_del_adelanto(
            snapshot, ahora=ahora, libro=libro, estado=estado, cache_jp=cache_jp,
            cache_biwenger=cache_biwenger, orden=orden, objetivos=objetivos,
            pedir=pedir, refrescar=refrescar, zona=zona,
        )
    except Exception as error:                      # noqa: BLE001
        return {
            "version": VERSION, "ok": False, "n": 0, "urgentes": 0, "avisos": 0,
            "altas": 0, "divergencias": [],
            "sin_mirar": [f"{type(error).__name__}: {error}"[:300]],
        }


def _la_vuelta_del_adelanto(snapshot, *, ahora, libro, estado, cache_jp, cache_biwenger,
                            orden, objetivos, pedir, refrescar, zona=None) -> dict:
    sin_mirar = []
    ahora = _fecha(ahora) or datetime.now(timezone.utc)

    try:
        from src.intelligence import jornada_perfecta_mercado as lector

        jp = lector.leer_el_mercado(ahora=ahora, ruta=cache_jp, pedir=pedir, refrescar=refrescar)
    except Exception as error:                      # noqa: BLE001
        jp = {"ok": False, "fuente": "ninguna", "jugadores": {}, "n": 0,
              "error": f"{type(error).__name__}: {error}"[:200]}

    edad = jp.get("edad_horas")
    jp_valido = bool(jp.get("ok")) and edad is not None and 0 <= edad <= HORAS_JP_VALIDA
    if not jp.get("ok"):
        sin_mirar.append(f"JP sin datos: {jp.get('error') or 'sin lectura'}")
    elif not jp_valido:
        sin_mirar.append(
            f"La lectura de JP es de hace {edad} h (tope {HORAS_JP_VALIDA} h): "
            f"no abre ni cierra nada por el lado de JP."
        )
    if jp.get("ok") and jp.get("error"):
        sin_mirar.append(f"JP, ultimo intento: {jp.get('error')}")

    catalogo = _catalogo(snapshot)
    if not catalogo:
        sin_mirar.append("La foto no trae el catalogo de Biwenger.")

    try:
        objetivos_ids = los_objetivos(orden, objetivos)
    except Exception:                               # noqa: BLE001
        objetivos_ids = []
    ambitos = los_ambitos(snapshot, objetivos_ids)

    biwenger_de, de_la_cache = biwenger_de_la_foto(snapshot, cache_biwenger, zona=zona)
    if biwenger_de is None:
        biwenger_de = ahora
        sin_mirar.append("La foto no dice su hora: el dato de Biwenger se toma como de ahora.")
    elif biwenger_de > ahora:
        # Un dato de Biwenger no puede ser posterior a la vuelta que lo
        # mira: la hora de la foto esta mal leida (un proceso sin el TZ del
        # colector). Se toma la de la vuelta, que acorta las horas por
        # delante y nunca las alarga.
        sin_mirar.append(
            f"La hora del dato de Biwenger ({_iso(biwenger_de)}) es posterior a la "
            f"vuelta ({_iso(ahora)}): se toma la de la vuelta."
        )
        biwenger_de = ahora

    lineas, error_libro = leer_el_libro(libro)
    if error_libro:
        sin_mirar.append(f"El libro: {error_libro}")

    abiertas = leer_las_abiertas(estado)
    rehechas = abiertas is None
    if rehechas:
        abiertas = rehacer_las_abiertas(lineas)

    resultado = comparar(
        jp.get("jugadores") or {},
        catalogo,
        ambitos,
        abiertas,
        ahora=ahora,
        jp_leido_en=jp.get("leido_en"),
        jp_valido=jp_valido,
        biwenger_de=biwenger_de,
        biwenger_de_la_cache=bool(de_la_cache),
    )

    error = _apuntar_el_adelanto(resultado["eventos"], libro)
    if error:
        sin_mirar.append(f"No se pudo apuntar en el libro: {error}")
    error = _guardar_las_abiertas(resultado["abiertas"], ahora, estado)
    if error:
        sin_mirar.append(f"No se pudieron guardar las abiertas: {error}")

    en_vista = []
    fuera_de_vista = 0
    for registro in resultado["abiertas"].values():
        jugador_id = _entero(registro.get("jugador_id"))
        if jugador_id is not None and ambitos.get(jugador_id):
            en_vista.append(_divergencia(registro, ahora))
        else:
            fuera_de_vista += 1

    orden_gravedad = {URGENTE: 0, AVISO: 1, INFO: 2}
    en_vista.sort(key=lambda d: (orden_gravedad.get(d["gravedad"], 3), str(d.get("desde")),
                                 str(d.get("nombre"))))

    vigilados = {
        NUESTRO: sum(1 for v in ambitos.values() if NUESTRO in v),
        OBJETIVO: sum(1 for v in ambitos.values() if OBJETIVO in v),
        MERCADO: sum(1 for v in ambitos.values() if MERCADO in v),
    }

    return {
        "version": VERSION,
        "ok": bool(jp.get("ok")) and bool(catalogo),
        "cuando": _iso(ahora),
        "que_es": (
            "Jugadores nuestros, objetivos o del mercado a los que Jornada "
            "Perfecta les pone un estado distinto del de Biwenger. Solo "
            "observa: no toca el once, ni puja, ni vende."
        ),
        "jp": {
            "ok": bool(jp.get("ok")),
            "valido": jp_valido,
            "fuente": jp.get("fuente"),
            "pidio": bool(jp.get("pidio")),
            "leido_en": jp.get("leido_en"),
            "edad_horas": edad,
            "error": jp.get("error"),
            "proxima_sincronizacion": jp.get("proxima_sincronizacion"),
            "n": jp.get("n") or 0,
        },
        "biwenger": {"de": _iso(biwenger_de), "de_la_cache": bool(de_la_cache)},
        "vigilados": vigilados,
        "n": len(en_vista),
        "urgentes": sum(1 for d in en_vista if d["gravedad"] == URGENTE),
        "avisos": sum(1 for d in en_vista if d["gravedad"] == AVISO),
        "altas": sum(1 for d in en_vista if d["gravedad"] == INFO),
        "divergencias": en_vista,
        "abiertas_fuera_de_vista": fuera_de_vista,
        "abiertas_rehechas_del_libro": rehechas and bool(abiertas),
        "eventos": [
            {k: e.get(k) for k in ("evento", "jugador_id", "nombre", "sentido",
                                   "estado_jp", "estado_biwenger",
                                   "horas_por_delante_minimo", "horas_por_delante_maximo")
             if k in e}
            for e in resultado["eventos"]
        ],
        "medida": la_medida(lineas + resultado["eventos"]),
        "libro": LIBRO.as_posix(),
        "sin_mirar": sin_mirar,
    }
