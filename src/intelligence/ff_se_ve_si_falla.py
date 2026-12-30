"""
QUE SE VEA SI FF FALLA (30/12/2026, V7, puntos 6 y 7 del plan del gestor).

LO QUE PASO (22/12 - 27/12/2026)

    FutbolFantasy cambio el HTML de sus paginas de equipo el 22/12 entre las
    13:12 y las 19:14 UTC. El lector sacaba 0 jugadores de las 20 paginas SIN
    lanzar nada, `refresh_board` caia a `stale_fallback` (misma jornada:
    devuelve el tablero viejo en memoria y NO escribe) y el fichero seguia
    diciendo REFRESHED, con la hora del 22/12 13:12 y `errors` vacio. Durante
    cinco dias el once, la orden y la ronda decidieron con el pronostico del
    22/12 y nadie lo vio: `starter_refresh` (el estado del refresco de cada
    vuelta) solo viajaba colgado del tablero de adquisicion, que no se
    imprime ni se guarda, y los errores de la vuelta se perdian (el tablero
    viejo trae su `metadata` vieja). Borrar la cache lo empeoraba: escribia
    un tablero de 0 jugadores como REFRESHED.

DOS PARTES

    (a) SOLO INFORMA, SIN INTERRUPTOR. No cambia ninguna decision, ni el
        once, ni una puja, ni una escritura a Biwenger, ni los jugadores del
        tablero, ni ningun fichero de data/ (el aviso en el fichero del
        tablero va con el interruptor: ver abajo):

          - `el_parte` / `las_lineas`: el estado del refresco de la vuelta
            (estado, error, errores de las paginas, jornada, emparejados,
            hora y edad del tablero y el aviso si lo hay) impreso en el log
            de la vuelta (`autopilot.run_cycle`), en el registro de la
            vuelta (`autopilot_log.jsonl`, clave `starter_refresh`), en el
            estado de V10 y de ahi en status.json (`el_bloque_del_panel`,
            clave `pronostico_de_ff`).
          - `el_aviso`: cuando `refresh_board` cae al tablero de antes
            (STALE_FALLBACK o STALE_WRONG_MATCHDAY), lo devuelto lleva una
            clave mas, `aviso_del_refresco`, con el estado, el motivo, la
            hora y los errores de ESTA vuelta, y de ahi va al parte.
            `apuntar_el_aviso`, SOLO CON EL INTERRUPTOR (arreglo de la
            revision del 30/12: apagado, el fichero de main byte a byte),
            apunta la misma clave en el fichero del tablero.
            Los jugadores, `updated_at`, `cache` y todo lo demas, tal cual
            (la edad del tablero no se toca: si se tocara, el viejo pasaria
            por fresco; y el fichero conserva sus permisos). El siguiente
            refresco bueno reescribe el fichero entero y el aviso
            desaparece. El aviso dice tambien que paginas llegaron sin ni
            una fila (`paginas_sin_filas`), aunque sin el interruptor eso no
            cuente como error.
          - COMPLETAR SIN NUEVOS no es un aviso: si la vuelta solo completaba
            un tablero fresco (dentro de su TTL y de esta jornada) con
            objetivos nuevos que FF no lista, sin errores ni paginas sin
            filas, `refresh_board` cae a STALE_FALLBACK como siempre, pero
            el fichero no se toca y lo devuelto lleva el aviso con su estado
            propio (`ESTADO_COMPLETAR_SIN_NUEVOS`), que el parte y el panel
            no cuentan como AVISO. Pasaba casi a diario (un canterano en el
            mercado en la vuelta de las 04:50).
          - Con HIT el tablero es el de la cache: los errores que trae son
            los del refresco que lo escribio, no de esta vuelta. El parte lo
            dice asi (`errores_del_tablero`) y no los cuenta contra la
            vuelta; el panel los sigue contando por el fichero.

    (b) CON `BORDALAS_FF_SE_VE_SI_FALLA` (nace APAGADO; apagado, main):

          1. Una pagina de equipo bajada con 0 filas cuenta como error
             (`la_pagina_vacia`): va a `metadata.errors` y no cuenta en
             `team_pages`. El 22/12 eran 20 y no lo decia nadie.
          2. Nunca se escribe como REFRESHED un tablero de 0 jugadores: sale
             con `cache.status` VACIO y el motivo (`ESTADO_VACIO`).
          3. Aviso si el tablero tiene mas de 24 h (`el_aviso_de_edad`): en
             el parte de la vuelta (log y registro) y en el panel
             (`pronostico_de_ff`). Solo avisa: el lookup sirve el tablero
             igual y sus sellos (`board_stamps`) son los de siempre (nadie
             los llevaba a la pantalla). Con STALE_WRONG_MATCHDAY no: ese
             tablero no se usa y ya se dice que no hay pronostico.
          4. Los estados de FF 1, 31, 41 y 51 (hoy SIN_CLASIFICAR, y por eso
             `can_play` False) se leen (`la_disponibilidad`). Ver LOS
             ESTADOS CON APERCIBIDO.
          5. FF se refresca como mucho una vez cada 55 min (`el_ttl_de_ff`,
             desde `calculate_refresh_seconds(..., para_ff=True)`), SALVO en
             las 2 h antes del primer partido de una ronda, donde manda el
             TTL de siempre (10 min hasta el cierre real, 20 min entre el
             cierre y el saque): alineaciones confirmadas.

LOS ESTADOS CON APERCIBIDO (medido el 30/12/2026)

    `data-estado` es compuesto: el 100 suma la sancion (130 = 30 + 100,
    150 = 50 + 100). En `data/intelligence/la_titularidad_del_dia.jsonl`
    (61 dias, 30/10 - 29/12, el codigo de FF y el estado de Biwenger de cada
    jugador el mismo dia) las unidades son el apercibido de Biwenger:

        codigo  dias-jugador  Biwenger                                  % FF medio
        1       1.218         warned 1.184, ok 32, injured 1, sanct. 1   69,8
        31      43            warned 36, doubt 6, ok 1                   65,3
        41      73            doubt 54, injured 14, warned 4, ok 1       37,0
        51      55            injured 53, doubt 2                         0,7

    (frente a 0: ok 22.574 de 22.694, 47,5 %; 30: ok 488, doubt 146; 40:
    doubt 966, injured 219, 16,9 %; 50: injured 2.103, 0,4 %). Biwenger pone
    «warned» solo si no hay nada peor, por eso 41 y 51 salen como su base.
    Asi que 1 = DISPONIBLE + apercibido (puede jugar), 31 = TOCADO +
    apercibido (puede, como el 30), 41 = DUDA + apercibido (no, como el 40)
    y 51 = LESIONADO + apercibido (no, como el 50). Las cuatro van con
    `booked` True. Lo que NO se sabe con certeza (otros codigos que aun no
    se han visto, p. ej. 101 o 131) sigue SIN_CLASIFICAR: no se traduce a la
    fuerza.

NUNCA LANZA

    Todo esta envuelto: un fallo aqui no puede parar la vuelta de
    produccion. Lo peor que pasa es que no se vea el aviso.
"""

from __future__ import annotations

import json
import os
import stat
import tempfile

from datetime import datetime, timezone
from pathlib import Path


ENV = "BORDALAS_FF_SE_VE_SI_FALLA"


def activa() -> bool:
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in {
            "1", "true", "yes", "si", "sí", "on"}
    except Exception:                               # noqa: BLE001
        return False


# ============================================================
# (a) SOLO INFORMA
# ============================================================

CLAVE_DEL_AVISO = "aviso_del_refresco"

# Los estados de `refresh_board` con los que el tablero es el de esta vuelta
# o uno fresco de verdad. Cualquier otro (STALE_FALLBACK,
# STALE_WRONG_MATCHDAY, NO_TARGETS, FAILED, VACIO...) es un aviso.
ESTADOS_BUENOS = ("HIT", "REFRESHED", "TOPPED_UP")

# El estado del aviso cuando la vuelta solo completaba un tablero fresco con
# objetivos nuevos que FF no lista, sin errores ni paginas sin filas. No va al
# fichero y no es un AVISO: el tablero es el de la cache, dentro de su TTL.
ESTADO_COMPLETAR_SIN_NUEVOS = "COMPLETAR_SIN_NUEVOS"

# El de `stale_fallback` cuando el tablero de antes es de otra jornada: no se
# sirve ningun pronostico.
ESTADO_OTRA_JORNADA = "STALE_WRONG_MATCHDAY"

# Cuantos errores viajan con su texto: el resto, contados.
MAXIMO_DE_ERRORES = 25

try:
    from zoneinfo import ZoneInfo

    MADRID = ZoneInfo("Europe/Madrid")
except Exception:                                   # noqa: BLE001
    MADRID = timezone.utc


def _hora(valor) -> datetime | None:
    """ISO a datetime con zona (sin zona, UTC). None si no se puede."""
    try:
        if isinstance(valor, datetime):
            hora = valor
        elif valor:
            hora = datetime.fromisoformat(str(valor).replace("Z", "+00:00"))
        else:
            return None
        return hora if hora.tzinfo else hora.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def _ahora(ahora=None) -> datetime:
    hora = _hora(ahora) if ahora is not None else None
    return hora or datetime.now(timezone.utc)


def la_edad_en_horas(updated_at, ahora=None) -> float | None:
    """Horas desde `updated_at` hasta `ahora`. None si no se sabe."""
    try:
        hecho = _hora(updated_at)
        if hecho is None:
            return None
        return round((_ahora(ahora) - hecho).total_seconds() / 3600, 1)
    except Exception:                               # noqa: BLE001
        return None


def _en_madrid(valor) -> str | None:
    hora = _hora(valor)
    if hora is None:
        return None
    try:
        return hora.astimezone(MADRID).strftime("%d/%m %H:%M")
    except Exception:                               # noqa: BLE001
        return str(valor)


def _sin_punto(texto) -> str:
    return str(texto or "").strip().rstrip(".")


def _errores(lista) -> list:
    if not isinstance(lista, (list, tuple)):
        return []
    return [str(e)[:300] for e in lista]


def el_aviso(
    estado,
    motivo,
    *,
    ahora=None,
    jornada=None,
    tablero=None,
    errores=None,
    paginas=None,
    objetivos=None,
    paginas_sin_filas=None,
    pendientes=None,
) -> dict:
    """
    El aviso que `refresh_board` apunta cuando cae al tablero de antes.

        estado            STALE_FALLBACK, STALE_WRONG_MATCHDAY o
                          COMPLETAR_SIN_NUEVOS (este no va al fichero)
        at                cuando se intento refrescar
        motivo            el de `stale_fallback`
        jornada_pedida    la de esta vuelta
        tablero_de        `updated_at` del tablero que se sigue usando (con
                          STALE_WRONG_MATCHDAY, el que hay y no se usa)
        jornada_del_tablero
        errores           los de ESTA vuelta (el tablero viejo trae los suyos)
        n_errores, paginas_leidas, objetivos
        paginas_sin_filas los equipos cuya pagina llego sin ni una fila
        pendientes        al completar, cuantos objetivos nuevos se buscaban
                          (solo si se pasa)
        jugadores_sin_tocar  cuantos jugadores tiene el tablero que se usa
    """
    tablero = tablero if isinstance(tablero, dict) else {}
    errores = _errores(errores)
    jugadores = tablero.get("players")
    aviso = {
        "estado": estado,
        "at": _ahora(ahora).isoformat(),
        "motivo": motivo,
        "jornada_pedida": jornada,
        "tablero_de": tablero.get("updated_at"),
        "jornada_del_tablero": tablero.get("matchday"),
        "errores": errores[:MAXIMO_DE_ERRORES],
        "n_errores": len(errores),
        "paginas_leidas": paginas,
        "objetivos": objetivos,
        "paginas_sin_filas": _errores(paginas_sin_filas),
        "jugadores_sin_tocar": len(jugadores) if isinstance(jugadores, list) else 0,
    }
    if pendientes is not None:
        aviso["pendientes"] = pendientes
    return aviso


def apuntar_el_aviso(ruta, aviso) -> bool:
    """
    Pone `aviso` en la clave `aviso_del_refresco` del fichero del tablero y
    NADA MAS: lee el fichero, cambia esa clave y lo vuelve a escribir entero
    (a un temporal en la misma carpeta y `os.replace`, para que un corte a
    medias no deje un tablero roto: un tablero ilegible si cambiaria lo que
    se decide). El temporal nace 0600: antes de cambiarlo por el fichero
    se le dan los permisos del original, que queda como estaba. Sin fichero
    o con basura, no hace nada. Nunca lanza.
    """
    try:
        ruta = Path(ruta)
        if not ruta.exists():
            return False
        tablero = json.loads(ruta.read_text(encoding="utf-8-sig"))
        if not isinstance(tablero, dict):
            return False
        tablero[CLAVE_DEL_AVISO] = aviso
        texto = json.dumps(tablero, ensure_ascii=False, indent=2)
        fd, temporal = tempfile.mkstemp(
            prefix=".aviso-", suffix=".json", dir=str(ruta.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fichero:
                fichero.write(texto)
            os.chmod(temporal, stat.S_IMODE(ruta.stat().st_mode))
            os.replace(temporal, ruta)
        finally:
            if os.path.exists(temporal):
                os.unlink(temporal)
        return True
    except Exception:                               # noqa: BLE001
        return False


def el_parte(starter, ahora=None) -> dict | None:
    """
    El estado del refresco de la vuelta (`autopilot.
    refresh_starter_intelligence`), compacto y que se puede guardar en JSON:
    para el log, el registro de la vuelta, el estado de V10 y status.json.
    Sin nada, None. Nunca lanza.

    `ok` es True si ESTA vuelta dejo el pronostico bien: estado bueno (HIT,
    REFRESHED, TOPPED_UP), sin error y sin errores de pagina. Dos casos que
    no son un fallo de esta vuelta:

        - HIT: el tablero es el de la cache y los errores que trae son los
          del refresco que lo escribio (`errores_del_tablero` True). Van en
          `errors` pero no quitan el `ok`; el panel los cuenta por el
          fichero.
        - COMPLETAR SIN NUEVOS (`completar_sin_nuevos` True): se completaba
          un tablero fresco con objetivos nuevos que FF no lista y no fallo
          nada. `refresh_board` dice STALE_FALLBACK, pero el tablero es el
          de la cache, dentro de su TTL. Tampoco quita el `ok`.

    Con el interruptor, ademas, `aviso_de_edad` si el tablero tiene mas de
    24 h (y entonces `ok` False).
    """
    try:
        if not isinstance(starter, dict):
            return None
        errores = _errores(starter.get("errors"))
        estado = starter.get("status")
        aviso = starter.get("aviso")
        aviso = aviso if isinstance(aviso, dict) else None
        completar = bool(
            aviso is not None
            and aviso.get("estado") == ESTADO_COMPLETAR_SIN_NUEVOS
        )
        # Con HIT, y al completar sin nuevos, el tablero es el de la cache.
        del_tablero = estado == "HIT" or completar
        # El aviso del fichero solo es de esta vuelta si esta vuelta cayo al
        # tablero de antes. Un HIT puede traer el de una vuelta anterior.
        if estado in ESTADOS_BUENOS or completar:
            aviso_de_la_vuelta = None
        else:
            aviso_de_la_vuelta = aviso
        parte = {
            "status": estado,
            "error": (str(starter.get("error"))[:500]
                      if starter.get("error") is not None else None),
            "errors": errores[:MAXIMO_DE_ERRORES],
            "n_errors": len(errores),
            "errores_del_tablero": del_tablero,
            "completar_sin_nuevos": completar,
            "pendientes": aviso.get("pendientes") if completar else None,
            "matchday": starter.get("matchday"),
            "matched": starter.get("matched"),
            "targets": starter.get("targets"),
            "updated_at": starter.get("updated_at"),
            "edad_horas": la_edad_en_horas(starter.get("updated_at"), ahora),
            "aviso": aviso_de_la_vuelta,
        }
        parte["ok"] = bool(
            (estado in ESTADOS_BUENOS or completar)
            and (completar or not parte["error"])
            and (del_tablero or not errores)
            and not aviso_de_la_vuelta
        )
        if activa():
            # Con STALE_WRONG_MATCHDAY no se usa ningun tablero: su edad no
            # cuenta (ya se dice que no hay pronostico).
            _edad, texto = (
                (None, None) if estado == ESTADO_OTRA_JORNADA
                else el_aviso_de_edad({"updated_at": starter.get("updated_at")}, ahora)
            )
            parte["aviso_de_edad"] = texto
            if texto:
                parte["ok"] = False
        return parte
    except Exception:                               # noqa: BLE001
        return None


# Cuantos errores van con su texto en el registro de la vuelta
# (`autopilot_log.jsonl`): el resto, solo contados (`n_errors`, `n_errores`).
ERRORES_EN_EL_REGISTRO = 5


def para_el_registro(parte, maximo=ERRORES_EN_EL_REGISTRO):
    """
    El parte para el registro de la vuelta (`autopilot_log.jsonl`), con las
    listas de errores recortadas a los `maximo` primeros (los totales ya van
    en `n_errors` y en `n_errores` del aviso): con FF fallando en todas las
    paginas, cada linea del registro llevaba hasta ~15 KB. El log y el estado
    de V10 llevan el parte entero. Sin nada que recortar, el mismo contenido.
    Con basura, lo mismo que entro. Nunca lanza.
    """
    try:
        if not isinstance(parte, dict):
            return parte
        corto = dict(parte)
        if isinstance(corto.get("errors"), list):
            corto["errors"] = corto["errors"][:maximo]
        aviso = corto.get("aviso")
        if isinstance(aviso, dict):
            aviso = dict(aviso)
            for clave in ("errores", "paginas_sin_filas"):
                if isinstance(aviso.get(clave), list):
                    aviso[clave] = aviso[clave][:maximo]
            corto["aviso"] = aviso
        return corto
    except Exception:                               # noqa: BLE001
        return parte


def _la_lista(errores, total) -> str:
    """`(N): a; b; c (+k)`."""
    resto = total - min(len(errores), 3)
    return (
        f"({total}): " + "; ".join(errores[:3])
        + (f" (+{resto})" if resto > 0 else "")
    )


def _jornada(valor) -> str:
    return "?" if valor is None else str(valor)


def las_lineas(parte) -> list:
    """Lo que se imprime en el log de la vuelta. Nunca lanza."""
    try:
        if not isinstance(parte, dict):
            return []
        estado = parte.get("status")
        cabeza = (
            f"Pronostico de titularidad (FF): {estado or '?'}"
            f" · jornada {_jornada(parte.get('matchday'))}"
            f" · {parte.get('matched') if parte.get('matched') is not None else '?'}"
            f"/{parte.get('targets') if parte.get('targets') is not None else '?'} emparejados"
        )
        if parte.get("updated_at"):
            edad = parte.get("edad_horas")
            cabeza += (
                f" · tablero de {_en_madrid(parte['updated_at'])}"
                + (f" ({str(edad).replace('.', ',')} h)" if edad is not None else "")
            )
        lineas = ["", cabeza]
        hora = _en_madrid(parte.get("updated_at")) or "?"
        aviso = parte.get("aviso") if isinstance(parte.get("aviso"), dict) else {}
        completar = bool(parte.get("completar_sin_nuevos"))
        del_tablero = bool(parte.get("errores_del_tablero"))
        # Si la vuelta cayo al tablero de antes, sus errores son los del
        # aviso: los de `errors` son los del tablero viejo.
        if aviso:
            errores = list(aviso.get("errores") or [])
            total = aviso.get("n_errores") or len(errores)
        else:
            errores = list(parte.get("errors") or [])
            total = parte.get("n_errors") or len(errores)

        if completar:
            pendientes = parte.get("pendientes")
            lineas.append(
                "  Al completar: "
                + (f"{pendientes} objetivos nuevos" if pendientes is not None
                   else "objetivos nuevos")
                + f" que FF no lista. Se sigue con el tablero de {hora}, que "
                "esta dentro de su TTL (no es un fallo de FF)."
            )

        # Los errores de un tablero servido de la cache son de su refresco.
        if del_tablero and errores:
            lineas.append(
                f"  AVISO: el tablero en uso (de {hora}) trae {total} errores de "
                "su refresco; en esta vuelta no se ha bajado FF. "
                + _la_lista(errores, total)
            )

        de_la_vuelta = bool(
            not (estado in ESTADOS_BUENOS or completar)
            or (parte.get("error") and not completar)
            or (errores and not del_tablero)
            or aviso
        )
        if de_la_vuelta:
            if (estado in ESTADOS_BUENOS and not parte.get("error")
                    and not aviso):
                # REFRESHED o TOPPED_UP con paginas con error en esta vuelta.
                lineas.append(
                    f"  AVISO: el refresco de FF de esta vuelta ({estado}) tuvo "
                    f"{total} paginas con error."
                )
            else:
                motivo = aviso.get("motivo") or parte.get("error")
                lineas.append(
                    "  AVISO: FF no se ha refrescado bien en esta vuelta"
                    + (f" ({estado})" if estado else "")
                    + (f": {motivo}" if motivo else ".")
                )
                if estado == ESTADO_OTRA_JORNADA or aviso.get("estado") == ESTADO_OTRA_JORNADA:
                    lineas.append(
                        "         No se usa ningun pronostico: el tablero que hay "
                        f"es de la jornada {_jornada(aviso.get('jornada_del_tablero', parte.get('matchday')))}"
                        f" (de {_en_madrid(aviso.get('tablero_de') or parte.get('updated_at')) or '?'})"
                        + (f" y esta vuelta pide la {aviso.get('jornada_pedida')}"
                           if aviso.get("jornada_pedida") is not None else "")
                        + "."
                    )
                elif aviso.get("tablero_de") or estado == "STALE_FALLBACK":
                    lineas.append(
                        "         Se sigue con el tablero de "
                        f"{_en_madrid(aviso.get('tablero_de') or parte.get('updated_at')) or '?'}"
                        " (sus jugadores, sin tocar)."
                    )
            if errores and not del_tablero:
                lineas.append("  Errores " + _la_lista(errores, total))
            # Con el interruptor ya van como errores: no se repiten.
            sin_filas = list(aviso.get("paginas_sin_filas") or [])
            if sin_filas and not any("sin ni una fila" in str(e) for e in errores):
                lineas.append(
                    f"  Paginas de FF sin ni una fila ({len(sin_filas)}): "
                    + ", ".join(sin_filas[:6])
                    + (f" (+{len(sin_filas) - 6})" if len(sin_filas) > 6 else "")
                    + ". ¿Ha cambiado su HTML?"
                )
        if parte.get("aviso_de_edad"):
            lineas.append(f"  AVISO: {parte['aviso_de_edad']}")
        return lineas
    except Exception:                               # noqa: BLE001
        return []


def el_bloque_del_panel(estado_v10=None, tablero=None, ahora=None) -> dict:
    """
    El bloque `pronostico_de_ff` de status.json: lo de la ultima vuelta (del
    estado de V10, `starter_refresh`) y lo que dice el fichero del tablero
    (hora, edad, jornada, jugadores, `cache.status`, sus errores y el aviso
    del refresco si lo lleva). `nivel` es OK o AVISO; `texto`, la frase para
    la pantalla. Nunca lanza.
    """
    try:
        estado_v10 = estado_v10 if isinstance(estado_v10, dict) else {}
        tablero = tablero if isinstance(tablero, dict) else {}
        vuelta = estado_v10.get("starter_refresh")
        vuelta = vuelta if isinstance(vuelta, dict) else None
        meta = tablero.get("metadata") if isinstance(tablero.get("metadata"), dict) else {}
        cache = tablero.get("cache") if isinstance(tablero.get("cache"), dict) else {}
        aviso = tablero.get(CLAVE_DEL_AVISO)
        aviso = aviso if isinstance(aviso, dict) else None
        # Completar sin nuevos no es un aviso (y no se apunta en el fichero).
        if aviso is not None and aviso.get("estado") == ESTADO_COMPLETAR_SIN_NUEVOS:
            aviso = None
        jugadores = tablero.get("players")
        bloque = {
            "nivel": "OK",
            "texto": None,
            "de_la_vuelta": estado_v10.get("timestamp"),
            "vuelta": vuelta,
            "tablero": {
                "existe": bool(tablero),
                "updated_at": tablero.get("updated_at"),
                "edad_horas": la_edad_en_horas(tablero.get("updated_at"), ahora),
                "jornada": tablero.get("matchday"),
                "jugadores": len(jugadores) if isinstance(jugadores, list) else 0,
                "cache_status": cache.get("status"),
                "errores": _errores(meta.get("errors"))[:MAXIMO_DE_ERRORES],
                "paginas": meta.get("team_pages"),
                "aviso_del_refresco": aviso,
            },
        }
        motivos = []
        # Una vuelta que refresco bien salvo algunas paginas: esos errores
        # son los del fichero, y se dicen una vez (abajo).
        solo_errores = bool(
            vuelta is not None
            and vuelta.get("status") in ESTADOS_BUENOS
            and not vuelta.get("error")
            and not vuelta.get("aviso")
            and not vuelta.get("aviso_de_edad")
            and bloque["tablero"]["errores"]
        )
        if vuelta is not None and not vuelta.get("ok") and not solo_errores:
            motivos.append(
                "la ultima vuelta"
                + (f" ({_en_madrid(estado_v10.get('timestamp'))})"
                   if _en_madrid(estado_v10.get("timestamp")) else "")
                + f" dejo el pronostico en {vuelta.get('status') or '?'}"
                + (f": {_sin_punto(vuelta.get('error'))}" if vuelta.get("error") else "")
            )
        if aviso is not None:
            que = (
                f"el {_en_madrid(aviso.get('at')) or '?'} FF no se pudo refrescar "
                f"({aviso.get('estado')}"
                + (f", {aviso.get('n_errores')} paginas con error"
                   if aviso.get("n_errores") else "")
                + (f", {len(aviso.get('paginas_sin_filas'))} paginas sin filas"
                   if isinstance(aviso.get("paginas_sin_filas"), list)
                   and aviso.get("paginas_sin_filas")
                   # Con el interruptor ya van como errores: no se repiten.
                   and not any("sin ni una fila" in str(e)
                               for e in (aviso.get("errores") or []))
                   else "")
                + ")"
            )
            if aviso.get("estado") == ESTADO_OTRA_JORNADA:
                que += (
                    " y no se usa ningun pronostico: el tablero que hay es de la "
                    f"jornada {_jornada(aviso.get('jornada_del_tablero'))} (de "
                    f"{_en_madrid(aviso.get('tablero_de')) or '?'})"
                    + (f" y se pedia la {aviso.get('jornada_pedida')}"
                       if aviso.get("jornada_pedida") is not None else "")
                )
            else:
                que += (
                    " y se sigue con el tablero de "
                    f"{_en_madrid(aviso.get('tablero_de')) or '?'}"
                )
            motivos.append(que)
        if not tablero:
            motivos.append("no hay tablero de FF")
        elif not bloque["tablero"]["jugadores"]:
            motivos.append("el tablero de FF no tiene jugadores")
        if bloque["tablero"]["errores"]:
            motivos.append(
                f"{len(meta.get('errors') or [])} paginas con error en el ultimo refresco")
        if activa():
            # Si el tablero que hay es de otra jornada no se usa: su edad no
            # cuenta (ya se dice que no hay pronostico).
            _edad, texto = (
                (None, None)
                if (aviso or {}).get("estado") == ESTADO_OTRA_JORNADA
                else el_aviso_de_edad(tablero, ahora)
            )
            bloque["tablero"]["aviso_de_edad"] = texto
            if texto:
                motivos.append(texto)
        if motivos:
            bloque["nivel"] = "AVISO"
            bloque["texto"] = (
                "Pronostico de FF: " + "; ".join(_sin_punto(m) for m in motivos) + ".")
        return bloque
    except Exception as error:                      # noqa: BLE001
        return {"nivel": "AVISO", "texto": f"No se pudo mirar el pronostico de FF: "
                f"{type(error).__name__}", "vuelta": None, "tablero": {}}


# ============================================================
# (b) DETRAS DEL INTERRUPTOR
# ============================================================

# 1. LA PAGINA SIN FILAS

def la_pagina_vacia(equipo) -> str:
    """El error de una pagina de equipo bajada sin ni una fila."""
    return (
        f"{equipo}: la pagina de FF llego sin ni una fila de jugador "
        "(¿ha cambiado su HTML?)"
    )


# 2. EL TABLERO VACIO

ESTADO_VACIO = "VACIO"


def el_motivo_del_vacio(errores=None, paginas=None) -> str:
    errores = _errores(errores)
    return (
        "FutbolFantasy no devolvio ni un jugador emparejado y no hay tablero "
        "anterior con jugadores: el tablero se queda vacio (sin pronostico), "
        "no REFRESHED."
        + (f" {len(errores)} paginas con error." if errores else "")
        + (f" Paginas leidas: {paginas}." if paginas is not None else "")
    )


# 3. LA EDAD DEL TABLERO

HORAS_DE_AVISO = 24


def el_aviso_de_edad(tablero, ahora=None) -> tuple:
    """(edad en horas, texto del aviso o None). Aviso si tiene mas de
    `HORAS_DE_AVISO`, o si trae una hora que no se puede leer. Sin
    `updated_at`, (None, None): sin hora no hay tablero que medir (no hay
    fichero, o la vuelta fallo) y eso ya lo dicen el parte y el panel.
    Nunca lanza."""
    try:
        tablero = tablero if isinstance(tablero, dict) else {}
        if not tablero.get("updated_at"):
            return None, None
        edad = la_edad_en_horas(tablero.get("updated_at"), ahora)
        if edad is None:
            return None, (
                "el tablero de FF no dice cuando se bajo: no se sabe si es de hoy.")
        if edad > HORAS_DE_AVISO:
            return edad, (
                f"el tablero de FF tiene {str(edad).replace('.', ',')} h (es del "
                f"{_en_madrid(tablero.get('updated_at'))}): el pronostico puede "
                "ser viejo."
            )
        return edad, None
    except Exception:                               # noqa: BLE001
        return None, None


# 4. LOS ESTADOS CON APERCIBIDO (ver arriba)

CON_APERCIBIDO = {
    1: ("DISPONIBLE", True),
    31: ("TOCADO", True),
    41: ("DUDA", False),
    51: ("LESIONADO", False),
}


def la_disponibilidad(disponibilidad):
    """
    Con el interruptor, la `availability` de una ficha con codigo 1, 31, 41
    o 51 y etiqueta SIN_CLASIFICAR (o sin etiqueta) sale con su etiqueta, su
    `can_play` y `booked` True. Cualquier otra cosa, tal cual. Apagado, tal
    cual. Devuelve una copia; nunca toca la de entrada. Nunca lanza.
    """
    try:
        if not activa() or not isinstance(disponibilidad, dict):
            return disponibilidad
        codigo = disponibilidad.get("code")
        if isinstance(codigo, bool) or not isinstance(codigo, int):
            return disponibilidad
        if codigo not in CON_APERCIBIDO:
            return disponibilidad
        if disponibilidad.get("label") not in (None, "SIN_CLASIFICAR"):
            return disponibilidad
        etiqueta, puede = CON_APERCIBIDO[codigo]
        nueva = dict(disponibilidad)
        nueva["label"] = etiqueta
        nueva["can_play"] = puede
        nueva["booked"] = True
        return nueva
    except Exception:                               # noqa: BLE001
        return disponibilidad


# 5. EL TTL DE FF

TTL_MINIMO_SEGUNDOS = 55 * 60

# En las 2 h antes del primer partido de una ronda manda el TTL de siempre.
SEGUNDOS_SIN_MINIMO = 2 * 3600


def _dentro(segundos) -> bool:
    try:
        return segundos is not None and 0 < float(segundos) <= SEGUNDOS_SIN_MINIMO
    except (TypeError, ValueError):
        return False


def la_ventana_de_las_confirmadas(
    seconds_to_deadline=None,
    segundos_al_primer_partido=None,
    horas_a_la_ronda=None,
    *,
    ahora=None,
    calendario=None,
) -> bool:
    """
    True si estamos en las 2 h antes del primer partido de una ronda:

        - la ventana de siempre de `calculate_refresh_seconds` (de 2 h antes
          del cierre real, 15 min antes del saque, al cierre);
        - 2 h o menos al primer partido de la jornada objetivo
          (`seconds_to_first_kickoff`, que cubre tambien los 15 min entre el
          cierre real y el saque);
        - 2 h o menos al inicio de la proxima ronda del calendario
          (`la_proxima_jornada.horas_al_proximo_cierre`: aplazados,
          adelantados y fases incluidos). Si no se pasa, se mira el
          calendario (`calendario`, por defecto el de produccion).

    Nunca lanza: si algo falla, lo que se sepa de las dos primeras.
    """
    if _dentro(seconds_to_deadline) or _dentro(segundos_al_primer_partido):
        return True
    try:
        if horas_a_la_ronda is None:
            from src.analysis.la_proxima_jornada import horas_al_proximo_cierre

            horas_a_la_ronda = horas_al_proximo_cierre(_ahora(ahora), calendario)
        if horas_a_la_ronda is None:
            return False
        return _dentro(float(horas_a_la_ronda) * 3600)
    except Exception:                               # noqa: BLE001
        return False


def el_ttl_de_ff(
    ttl,
    seconds_to_deadline=None,
    segundos_al_primer_partido=None,
    horas_a_la_ronda=None,
    *,
    ahora=None,
    calendario=None,
):
    """
    El TTL del tablero de FF. Apagado, `ttl` (el de siempre) tal cual. Con
    el interruptor, como poco `TTL_MINIMO_SEGUNDOS` (55 min), salvo en las
    2 h antes del primer partido de una ronda (`la_ventana_de_las_
    confirmadas`), donde se queda el de siempre (10 min hasta el cierre
    real y 20 min entre el cierre y el saque; con un aplazado o una fase,
    el que toque por la distancia al cierre de la jornada objetivo).

    POR QUE 55 MIN. `calculate_refresh_seconds` se escribio para una vuelta
    cada 15 min: 30 min de TTL entre 12 h y 48 h antes del cierre, 20 min
    entre 2 h y 12 h. Desde el 12/09 hay una vuelta por hora (:07, mas las
    04:45, 04:50 y 07:15), asi que las 48 h antes de cada jornada se bajan
    las 20 paginas en cada vuelta. Con 55 min, una vuelta que llega menos
    de 55 min despues de la que refresco (la de las 08:07 tras la de las
    07:15, o una que arranco tarde) usa el tablero de esa; las de cada hora
    siguen refrescando. Nunca lanza.
    """
    if not activa():
        return ttl
    try:
        if ttl is None or int(ttl) >= TTL_MINIMO_SEGUNDOS:
            return ttl
        if la_ventana_de_las_confirmadas(
            seconds_to_deadline,
            segundos_al_primer_partido,
            horas_a_la_ronda,
            ahora=ahora,
            calendario=calendario,
        ):
            return ttl
        return TTL_MINIMO_SEGUNDOS
    except Exception:                               # noqa: BLE001
        return ttl
