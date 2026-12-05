"""
El once que de verdad jugo, anotado antes del primer partido.

SINTOMA (14/09/2026)

    El marcador lleva siete jornadas observadas y CERO fiables.
    Todas descartadas por lo mismo:

        "No se anoto que once jugo esa jornada."

    Sin marcador, "mejorar el once" no tiene ningun numero que
    oponer a "+2 % de prima al revender", asi que pierde todas
    las discusiones internas — aunque sea la via buena.

CAUSA

    `marcador.observar()` anota la alineacion EN CADA VUELTA y
    sobreescribe. La que sobrevive es la ultima que se escribio,
    que puede ser:

        de mucho antes del partido, si el ciclo se paro
        de despues de empezar, si el dueño la cambio a mano
        de ninguna parte, si esa jornada no corrio ningun ciclo

    Tres formas distintas de anotar algo que no es el once que
    jugo, y ninguna se distingue de las otras al mirarlo.

LO QUE HACE ESTE LIBRO

    Una entrada por jornada, escrita en la ULTIMA VUELTA ANTES
    DEL PRIMER PARTIDO, y nunca reescrita despues.

    A partir de ese momento el once ya no puede cambiar sin que
    Biwenger lo sepa, asi que lo que hay ahi es lo que jugo.

EL ONCE DE BIWENGER, NO EL NUESTRO

    Se anota lo que Biwenger tiene puesto, NO la recomendacion
    del motor. Si anotaramos la nuestra y el dueño la cambiara a
    mano, el marcador compararia nuestra idea contra los puntos
    que pago Biwenger por OTRO once: volveria a descuadrar, y
    esta vez sin enterarnos, porque los once nombres estarian
    ahi y pareceria que cuadra.

Y DE LOS DOS SITIOS DE BIWENGER, EL VIVO

    Biwenger publica nuestra alineacion en dos sitios, y NO
    dicen lo mismo. Medido en la foto del 13/09 a las 17:17:

        standings[mi].lineup   4-4-2, fechado el 08/09 05:20
        user_lineup.lineup     3-5-2, fechado el 13/09 06:26

    Cinco dias de diferencia y once nombres distintos. El vivo es
    `user_lineup`; el de `standings` va por detras.

    Esto importa mas de lo que parece: `marcador.observar()` lee
    el de `standings`, asi que lleva anotando una alineacion
    vieja. Es la explicacion mas probable de "el once que
    anotamos no es el que jugo" — el descuadre que tiene el
    marcador a cero jornadas fiables.

    NO SE TOCA `observar()` EN ESTE ENCARGO. Queda dicho aqui y
    en el informe.

LO QUE NO SE HACE

    NO SE RECONSTRUYEN LAS JORNADAS PERDIDAS. Estan perdidas. Un
    once reconstruido a ojo daria una nota inventada, y una nota
    inventada es peor que no tener nota: se usa para decidir.

    La pantalla dice cuantas se perdieron y desde cual se mide.

REGLA 23 Y DOCTRINA 50

    Ni la hora ni la ruta se buscan: las dos entran por la
    puerta. Sin hora no se anota nada — un respaldo que mira el
    reloj falla solo a medianoche.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


LIBRO = (
    Path("data")
    / "intelligence"
    / "onces_de_la_jornada.jsonl"
)

# Cuantos jugadores tiene un once. Biwenger no acepta otra cosa,
# asi que un numero distinto es una foto a medio cargar y no un
# once: se rechaza en vez de guardarlo.
SON_ONCE = 11


def safe_int(value, default: int = 0) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return default


def ids_del_once(once) -> list:
    """
    Los once ids, venga la lista como venga.

    DOS FORMAS, Y LAS DOS LLEGAN (14/09/2026)

        `standings[mi].lineup.players` trae ids sueltos:

            [17482, 1599, 1721, ...]

        `user_lineup.data.lineup.players` trae la ficha entera:

            [{"id": 17482, "name": "Dituro", ...}, ...]

        Tratar la segunda como la primera da `safe_int(dict)` =
        0 en los once, se filtran los ceros, y el once sale
        VACIO. No es un fallo ruidoso: es una jornada que no se
        anota y un motivo que dice "alineacion a medias" cuando
        la alineacion estaba entera.
    """

    salida = []

    for jugador in ((once or {}).get("players") or []):

        pid = safe_int(
            jugador.get("id")
            if isinstance(jugador, dict)
            else jugador
        )

        if pid:
            salida.append(pid)

    return salida


def once_del_dueno(snapshot) -> dict:
    """La alineacion vigente del dueño. LA FUENTE, en singular.

    Forma fija —siempre un dict— y nunca lanza.

    POR QUE ESTA FUNCION EXISTE (14/09/2026)

        Biwenger publica nuestro once en DOS sitios y no dicen lo
        mismo. Medido en la foto del 13/09 a las 17:17:

            standings[mi].lineup      4-4-2, guardado el 08/09
            user_lineup.data.lineup   3-5-2, guardado el 13/09

        Coinciden 10 de los 11. Cambia el dibujo y cambia un
        nombre: Zubeldia (defensa) por Ruben Garcia (medio),
        coherente con el paso de 4-4-2 a 3-5-2.

        Y el motor leia de los dos: `marcador.observar()` de
        `standings`, el libro de las jornadas de `user_lineup`.
        Dos ideas distintas de "el once de esa jornada" viviendo
        en el mismo sitio.

    POR QUE GANA `user_lineup`, Y NO ES CUESTION DE GUSTO

        Es la alineacion VIGENTE del dueño, la que Biwenger usa
        para pagar. `standings` es una copia que se quedo parada
        el 08/09: cinco dias mirando un once que ya no existia.

    UNA FUENTE, UN SITIO. Quien quiera el once del dueño llama
    aqui. Si algun dia cambia la ruta, cambia en una linea.
    """

    try:
        return (
            (
                (snapshot or {}).get("user_lineup") or {}
            ).get("data")
            or {}
        ).get("lineup") or {}

    except (AttributeError, TypeError):
        return {}


def _momento(valor):
    """Una marca de tiempo con zona, o `None`. Nunca lanza."""

    if valor is None:
        return None

    if isinstance(valor, datetime):
        cuando = valor

    else:
        try:
            cuando = datetime.fromisoformat(str(valor))

        except (TypeError, ValueError):
            return None

    if cuando.tzinfo is None:
        return cuando.replace(tzinfo=timezone.utc)

    return cuando


def _ruta(ruta) -> Path:
    return Path(ruta) if ruta else LIBRO


def onces_anotados(ruta=None) -> dict:
    """
    Lo que hay en el libro, por jornada. Nunca lanza.

    Si una jornada tuviera dos lineas —no deberia, pero un
    fichero se puede editar a mano— gana la PRIMERA: es la que se
    escribio antes del partido, y la segunda solo puede ser
    posterior.
    """

    libro = _ruta(ruta)

    anotados = {}

    try:
        if not libro.exists():
            return anotados

        for linea in libro.read_text(
            encoding="utf-8"
        ).splitlines():

            linea = linea.strip()

            if not linea:
                continue

            try:
                fila = json.loads(linea)

            except json.JSONDecodeError:
                continue

            if not isinstance(fila, dict):
                continue

            ronda = safe_int(fila.get("round_id"))

            if ronda and ronda not in anotados:
                anotados[ronda] = fila

        return anotados

    except OSError:
        return anotados


def hay_que_anotar(
    round_id,
    primer_partido,
    ahora,
    once=None,
    desde=None,
    ruta=None,
) -> dict:
    """
    ¿Toca anotar el once de esta jornada? Forma fija.

    Seis puertas, y cada una dice cual es. Nunca lanza.

    LA VENTANA, Y POR QUE NO VALE ANOTAR ANTES

        La primera version anotaba en cuanto veia la jornada. En
        la foto del 13/09 eso eran SIETE MIL TRESCIENTOS MINUTOS
        antes del primer partido: cinco dias en los que el dueño
        puede cambiar la alineacion veinte veces.

        Un once congelado cinco dias antes no prueba nada, que es
        exactamente el problema que este libro venia a arreglar.

        `desde` es el momento a partir del cual se anota. Sale
        del `safety_deadline` que ya calcula el motor de
        calendario — no se inventa otro reloj aqui.
    """

    salida = {
        "anota": False,
        "round_id": safe_int(round_id),
        "reason": None,
    }

    ronda = safe_int(round_id)

    if not ronda:
        return {
            **salida,
            "reason": "El snapshot no trae jornada.",
        }

    # 1. LA HORA ENTRA POR LA PUERTA (doctrina 50).
    cuando = _momento(ahora)

    if cuando is None:
        return {
            **salida,
            "reason": (
                "No se ha pasado la hora: sin ella no se puede "
                "saber si el partido ya ha empezado."
            ),
        }

    # 2. SIN HORA DE PARTIDO NO SE ANOTA.
    #
    #     Anotar "por si acaso" es exactamente lo que ya se hace
    #     y lo que no funciona: lo que da valor a esta entrada es
    #     saber que se escribio ANTES.
    arranque = _momento(primer_partido)

    if arranque is None:
        return {
            **salida,
            "reason": (
                "No se sabe cuando empieza el primer partido de "
                "la jornada: sin esa hora, anotar el once no "
                "prueba que sea el que jugo."
            ),
        }

    # 3. YA EMPEZADO, NO SE TOCA.
    if cuando >= arranque:
        return {
            **salida,
            "reason": (
                f"El primer partido ya empezo "
                f"({arranque.isoformat()}): lo que haya puesto "
                f"ahora no es necesariamente lo que jugo."
            ),
        }

    # 4. LA VENTANA. Antes de ella, todavia puede cambiar.
    apertura = _momento(desde)

    if apertura is None:
        return {
            **salida,
            "reason": (
                "No se ha pasado desde cuando se puede anotar: "
                "sin esa ventana, el once se congelaria dias "
                "antes y el dueño aun podria cambiarlo."
            ),
        }

    if cuando < apertura:
        return {
            **salida,
            "reason": (
                f"Todavia no toca: la ventana se abre a las "
                f"{apertura.isoformat()} y faltan "
                f"{round((apertura - cuando).total_seconds() / 60)}"
                f" min."
            ),
        }

    # 5. IDEMPOTENTE: una jornada, un once.
    ya = onces_anotados(ruta)

    if ronda in ya:
        return {
            **salida,
            "reason": (
                f"La jornada {ronda} ya esta anotada "
                f"({ya[ronda].get('anotado_en')})."
            ),
        }

    # 6. UN ONCE A MEDIAS NO ES UN ONCE (regla 24).
    #
    #     Guardar ocho nombres dejaria una entrada que parece
    #     buena y da una nota coja. Mejor no anotar y que la
    #     pantalla diga que falta.
    jugadores = ids_del_once(once)

    if len(jugadores) != SON_ONCE:
        return {
            **salida,
            "reason": (
                f"El once trae {len(jugadores)} jugadores y no "
                f"{SON_ONCE}: no se anota una alineacion a "
                f"medias."
            ),
        }

    return {
        "anota": True,
        "round_id": ronda,
        "reason": (
            f"Faltan "
            f"{round((arranque - cuando).total_seconds() / 60)} "
            f"min para el primer partido y la jornada {ronda} no "
            f"esta anotada."
        ),
    }


def anotar_el_once(
    round_id,
    once,
    primer_partido,
    ahora,
    desde=None,
    ruta=None,
    matchday=None,
    extra=None,
) -> dict:
    """
    Escribe una linea con el once de esta jornada. Forma fija.

    Nunca lanza. Si no toca, lo dice y no escribe: este libro es
    la unica prueba de que el once se fijo antes del partido, y
    una linea de mas lo convierte en otra memoria mas.

    LAS DOS NUMERACIONES, Y POR QUE SE GUARDAN LAS DOS
    (18/09/2026)

        `round_id` es el round de BIWENGER —4899, 4903, 5125— y
        sale de `rounds.data.round.id`, que es el que Biwenger
        dice que esta en curso AHORA.

        `matchday` es la jornada de LALIGA —1..38— y es de donde
        salen `primer_partido` y `desde`.

        SON DOS FUENTES DISTINTAS Y NADIE LAS CRUZABA. El 17/09
        la foto traia `round_id: 5125` -la jornada 6 aplazada, ya
        jugada- mientras la ventana abierta era la de la jornada
        7. Si el round de Biwenger va retrasado cuando se cruza
        la ventana, el once se anotaba bajo la jornada
        EQUIVOCADA y la linea no tenia forma de decirlo.

        NO SE ARREGLA NEGANDOSE A ANOTAR: perder la jornada es
        peor que una etiqueta dudosa, y la jornada no vuelve. Se
        arregla GUARDANDO LAS DOS. La ventana sabe de que jornada
        es —viene del calendario de LaLiga— asi que `matchday` es
        la etiqueta buena, y `round_id` se conserva tal cual para
        poder cruzarlo con el libro del marcador.
    """

    salida = {
        "anotado": False,
        "round_id": safe_int(round_id),
        "reason": None,
    }

    try:
        veredicto = hay_que_anotar(
            round_id,
            primer_partido,
            ahora,
            once=once,
            desde=desde,
            ruta=ruta,
        )

        if not veredicto["anota"]:
            return {**salida, "reason": veredicto["reason"]}

        cuando = _momento(ahora)

        arranque = _momento(primer_partido)

        fila = {
            "round_id": safe_int(round_id),

            # LA JORNADA DE LALIGA, que es de donde sale la
            # ventana. Es la etiqueta que no depende de que el
            # round de Biwenger vaya al dia.
            "matchday": safe_int(matchday) or None,
            # BIWENGER LA LLAMA `type`. `formation` es como la
            # llamamos nosotros: se aceptan las dos o la fila
            # sale con la formacion en blanco y nadie se entera.
            "formation": (
                (once or {}).get("formation")
                or (once or {}).get("type")
            ),
            "players": ids_del_once(once),
            "anotado_en": cuando.isoformat(),
            "primer_partido": arranque.isoformat(),
            "minutos_de_margen": round(
                (arranque - cuando).total_seconds() / 60
            ),

            # Desde cuando se podia anotar. Deja la ventana
            # escrita en la propia linea: el dia que alguien la
            # cambie, las viejas siguen diciendo cual tenian.
            "ventana_desde": _momento(desde).isoformat(),

            # CUANDO LO GUARDO EL DUEÑO. Biwenger lo publica en
            # `lineup.date`, y es la prueba de que el once que se
            # congela es el vigente y no uno de hace cinco dias.
            "guardado_en": (
                datetime.fromtimestamp(
                    safe_int((once or {}).get("date")),
                    timezone.utc,
                ).isoformat()
                if safe_int((once or {}).get("date"))
                else None
            ),

            # DE DONDE SALE. El dia que alguien cambie la fuente,
            # las lineas viejas siguen diciendo cual era la suya.
            #
            #     `USER_LINEUP` es el once vivo. El de
            #     `standings` va cinco dias por detras: medido el
            #     13/09, decia 4-4-2 del 08/09 cuando el vigente
            #     era un 3-5-2 del 13/09.
            "origen": "BIWENGER_USER_LINEUP",

            # Solo EL ONCE SE APUNTA DESPUES (05/12/2026) pasa algo
            # aqui; sin `extra`, la linea de siempre.
            **(extra if isinstance(extra, dict) else {}),
        }

        libro = _ruta(ruta)

        libro.parent.mkdir(parents=True, exist_ok=True)

        with libro.open("a", encoding="utf-8") as mano:
            mano.write(
                json.dumps(fila, ensure_ascii=False) + "\n"
            )

        return {
            "anotado": True,
            "round_id": fila["round_id"],
            "players": fila["players"],
            "formation": fila["formation"],
            "minutos_de_margen": fila["minutos_de_margen"],
            "reason": (
                f"Once de la jornada "
                f"{fila['matchday'] or fila['round_id']}"
                f"{'' if fila['matchday'] else ' (round de Biwenger)'}"
                f" anotado a "
                f"{fila['minutos_de_margen']} min del primer "
                f"partido."
            ),
        }

    except Exception as error:                      # noqa: BLE001
        return {
            **salida,
            "reason": (
                f"No se pudo anotar el once: "
                f"{type(error).__name__}: {error}"
            ),
        }


# ============================================================
# EL ONCE SE APUNTA DESPUES (05/12/2026)
# ============================================================
#
# Interruptor `BORDALAS_EL_ONCE_SE_APUNTA_DESPUES`, nace APAGADO.
#
# EL CASO (J15, vie 04/12)
#
#     El libro dice: 5-3-2 con Cabrera, `anotado_en` 19:11:03Z, 49 min
#     de margen. Biwenger pago un 4-4-2 con Ramon, guardado a las
#     19:13:06Z por la vuelta de las 20:07 de Madrid.
#
#     Se penso que el panel anotaba ANTES de la escritura de su misma
#     vuelta. No: el panel corre DESPUES de v10 y lee la foto de despues
#     de escribir (la del artefacto de las 20:13 es
#     `snapshot_20261204_201317`). Y esa vuelta NO anoto: su veredicto
#     fue «El primer partido ya empezo», a 47 minutos del saque.
#
# LA CAUSA: EL RELOJ DE LA FOTO VA UNA HORA ADELANTADO
#
#     El colector sella la foto con `datetime.now()` SIN zona, y el
#     runner corre con `TZ: Europe/Madrid` (bordalas-live.yml): el sello
#     es hora de Madrid. `dashboard_state._momento_de_la_foto` lo toma
#     por UTC. En invierno el reloj del libro va 1 h adelantado (2 h en
#     verano). Asi que:
#
#         19:11 de Madrid (18:11 UTC) se lee 19:11 UTC: «dentro de la
#         ventana, 49 min antes» -> se anota el once de la vuelta de
#         las 19:07, 109 min antes del saque y ANTES de que se abra la
#         ventana de verdad (19:30 de Madrid).
#
#         20:13 de Madrid (19:13 UTC) se lee 20:13 UTC: «ya empezo» ->
#         la ultima vuelta, la que guarda el once bueno, no anota.
#
#     Pasa en TODAS las lineas del libro (J9-J15: todas a las 18:09-
#     19:12 «UTC», o sea una vuelta antes). Cualquier once que la ultima
#     vuelta cambie se queda sin apuntar.
#
# LO QUE HACE, CON EL INTERRUPTOR PUESTO
#
#     1. LA HORA BUENA (`la_hora_de_la_foto`): un sello sin zona es la
#        hora local del proceso, la del `TZ` del job (Madrid); con zona,
#        tal cual. Solo para este libro: el resto del panel sigue con su
#        reloj (eso queda dicho, no arreglado).
#
#     2. SE APUNTA LO ULTIMO ANTES DEL SAQUE (`anotar_el_once_despues`).
#        Con la hora buena, la primera vuelta dentro de la ventana anota
#        como siempre. Si una vuelta POSTERIOR, aun antes del primer
#        partido y dentro de la ventana, ve en Biwenger un once distinto
#        del apuntado (otro dibujo u otros once), REESCRIBE la linea de
#        esa jornada (una sola linea por jornada, como siempre) con
#        `reanotado_en` y el `primer_apunte`. Con saques a las 16:15 o
#        18:30 caben dos vueltas en la ventana: la buena es la ultima.
#        Despues del saque no se toca nada, igual que hoy.
#
#     3. LA LINEA SE BUSCA POR LA JORNADA DE LALIGA, NO POR EL ROUND
#        (revision del 05/12). El round de Biwenger puede ir retrasado
#        (17/09: 5125, la J6 aplazada, con la ventana de la J7 abierta) o
#        saltar a mitad de jornada (4912, 4913, 4921). Buscando solo por
#        round, la J6 se reescribia con el once y la jornada de la J7, y
#        dos rounds en la misma ventana dejaban dos lineas de la J16. Ahora
#        la linea que se reescribe es la de la MISMA jornada de LaLiga y el
#        mismo primer partido (`_de_esta_jornada`); la de otra jornada no se
#        toca nunca, igual que sin el interruptor.
#
# LO QUE NO HACE
#
#     No arregla las lineas viejas (J9-J15), no cambia el reloj del
#     resto del panel ni de `marcador.observar` (sus `datos_de` llevan el
#     mismo sello de Madrid con «+00:00») y no ve un once que `la_rotacion`
#     escriba DESPUES del panel en la ultima vuelta (corre detras).
#
#     Tampoco apunta la jornada nueva cuando el round va retrasado y ya
#     tiene la linea de otra: se pierde, como hoy sin el interruptor.
#
# Apagado, el panel llama a `anotar_el_once` con su reloj de siempre y
# la linea es la de hoy. Nunca lanza.

ENV_SE_APUNTA_DESPUES = "BORDALAS_EL_ONCE_SE_APUNTA_DESPUES"   # APAGADO

# La zona del `TZ` del job. `la_hora_de_la_foto` ya no la fija (lee la
# local del proceso); la pasan las pruebas para no depender de la maquina.
MADRID = ZoneInfo("Europe/Madrid")


def se_apunta_despues() -> bool:
    """`BORDALAS_EL_ONCE_SE_APUNTA_DESPUES`, leido al llamarse. Nunca
    lanza."""

    try:
        return str(
            os.environ.get(ENV_SE_APUNTA_DESPUES, "")
        ).strip().lower() in {"1", "true", "si", "yes"}

    except Exception:                               # noqa: BLE001
        return False


def la_hora_de_la_foto(snapshot, zona=None):
    """
    Cuando se tomo la foto, en UTC. `None` si no se puede saber.

    El colector escribe `timestamp` con `datetime.now()` sin zona: la hora
    LOCAL de su proceso. Con zona, se respeta. Nunca lanza.

    SIN ZONA, LA HORA LOCAL DEL PROCESO, NO MADRID FIJA (revision 05/12)

        Colector (v10) y panel (`build_dashboard`) corren en el mismo job
        de bordalas-live.yml, que pone `TZ: Europe/Madrid` a todo el job:
        el sello se lee con la zona local del proceso que lo lee, y hoy
        eso es Madrid. Con Madrid fija, el dia que el job corriera sin TZ
        (en UTC) el sello UTC se leeria como Madrid, el reloj iria una hora
        ATRASADO y el libro podria apuntar un once hasta 60 min despues
        del saque, justo lo que existe para evitar. Leido como hora local,
        sale bien en los dos casos.

    `zona` fija la zona del sello a mano (las pruebas, que no pueden
    depender del TZ de la maquina que corre la verja).
    """

    try:
        marca = (snapshot or {}).get("timestamp")

        if not marca:
            return None

        cuando = (
            marca
            if isinstance(marca, datetime)
            else datetime.fromisoformat(str(marca))
        )

        if cuando.tzinfo is None:
            cuando = (
                cuando.replace(tzinfo=zona)
                if zona is not None
                # Sin zona, `astimezone()` lo toma por hora local del
                # proceso (la del `TZ` del job).
                else cuando.astimezone()
            )

        return cuando.astimezone(timezone.utc)

    except Exception:                               # noqa: BLE001
        return None


def _mismo_once(fila, once) -> bool:
    """El once de Biwenger es el apuntado: mismos once y mismo dibujo."""

    try:
        dibujo = (once or {}).get("formation") or (once or {}).get("type")

        return (
            sorted(safe_int(x) for x in (fila.get("players") or []))
            == sorted(ids_del_once(once))
            and str(fila.get("formation") or "") == str(dibujo or "")
        )

    except Exception:                               # noqa: BLE001
        return False


def _de_esta_jornada(fila, ronda, matchday=None, arranque=None) -> bool:
    """
    ¿La linea `fila` es la de la jornada que se esta anotando? Nunca lanza.

    LA JORNADA ES LA DE LALIGA, NO EL ROUND DE BIWENGER (revision 05/12)

        La ventana y el primer partido salen del calendario de LaLiga; el
        round es lo que Biwenger decia que estaba en curso, y puede ir
        retrasado o saltar a mitad de jornada. Asi que:

        - Las dos traen jornada de LaLiga y no coinciden: es OTRA.
        - Las dos traen primer partido y no coinciden: es OTRA (u otra
          temporada con el mismo numero de jornada).
        - Misma jornada de LaLiga: es ESTA, aunque el round haya cambiado.
        - A alguna le falta la jornada de LaLiga (lineas de antes del
          18/09, o llamadas sin ella): por el round, como siempre.
    """

    try:
        if not isinstance(fila, dict):
            return False

        suya = safe_int(fila.get("matchday"))
        esta = safe_int(matchday)

        if suya and esta and suya != esta:
            return False

        su_partido = _momento(fila.get("primer_partido"))
        este_partido = _momento(arranque)

        if (
            su_partido is not None
            and este_partido is not None
            and su_partido != este_partido
        ):
            return False

        if suya and esta:
            return True

        return bool(safe_int(ronda)) and (
            safe_int(fila.get("round_id")) == safe_int(ronda)
        )

    except Exception:                               # noqa: BLE001
        return False


def _la_linea_de_esta_jornada(ruta, ronda, matchday=None, arranque=None):
    """
    La PRIMERA linea del libro que es de esta jornada (`_de_esta_jornada`),
    o `None`. La primera, como `onces_anotados`. Nunca lanza.
    """

    try:
        libro = _ruta(ruta)

        if not libro.exists():
            return None

        for linea in libro.read_text(encoding="utf-8").splitlines():

            if not linea.strip():
                continue

            try:
                fila = json.loads(linea)

            except json.JSONDecodeError:
                continue

            if _de_esta_jornada(fila, ronda, matchday, arranque):
                return fila

        return None

    except Exception:                               # noqa: BLE001
        return None


def _reescribir_la_jornada(
    libro: Path,
    ronda: int,
    fila_nueva: dict,
    matchday=None,
    arranque=None,
) -> bool:
    """
    Sustituye la PRIMERA linea de esta jornada (`_de_esta_jornada`, la
    misma que encuentra `_la_linea_de_esta_jornada`) por `fila_nueva`.
    Sin `matchday` ni `arranque`, la primera del round `ronda`, la que lee
    `onces_anotados`. Las demas lineas, tal cual. Se escribe a un temporal
    y se cambia de un golpe. Nunca lanza.
    """

    try:
        lineas = libro.read_text(encoding="utf-8").splitlines()

        salida = []
        hecha = False

        for linea in lineas:

            if not hecha and linea.strip():

                try:
                    fila = json.loads(linea)

                except json.JSONDecodeError:
                    fila = None

                if _de_esta_jornada(fila, ronda, matchday, arranque):
                    salida.append(
                        json.dumps(fila_nueva, ensure_ascii=False)
                    )
                    hecha = True
                    continue

            salida.append(linea)

        if not hecha:
            return False

        temporal = libro.with_name(libro.name + ".tmp")

        temporal.write_text(
            "\n".join(salida) + "\n",
            encoding="utf-8",
        )

        os.replace(temporal, libro)

        return True

    except Exception:                               # noqa: BLE001
        return False


def anotar_el_once_despues(
    round_id,
    once,
    primer_partido,
    ahora,
    desde=None,
    ruta=None,
    matchday=None,
) -> dict:
    """
    EL ONCE SE APUNTA DESPUES (ver el bloque de arriba). Forma fija, la
    de `anotar_el_once`, mas `reanotado`. `ahora` tiene que venir ya con
    la hora buena (`la_hora_de_la_foto`). Nunca lanza.
    """

    salida = {
        "anotado": False,
        "reanotado": False,
        "round_id": safe_int(round_id),
        "reason": None,
    }

    try:
        marca = {"se_apunta_despues": True}

        ronda = safe_int(round_id)
        cuando = _momento(ahora)
        arranque = _momento(primer_partido)
        apertura = _momento(desde)

        veredicto = hay_que_anotar(
            round_id,
            primer_partido,
            ahora,
            once=once,
            desde=desde,
            ruta=ruta,
        )

        dentro = (
            cuando is not None
            and arranque is not None
            and apertura is not None
            and apertura <= cuando < arranque
        )

        # Sin round, fuera de la ventana o con un once a medias no se
        # añade ni se reescribe nada: lo que diga `hay_que_anotar`, y sin
        # abrir el libro. (Si `hay_que_anotar` dice que toca, las tres
        # cosas se cumplen.)
        if not ronda or not dentro or len(ids_del_once(once)) != SON_ONCE:
            return {**salida, "reason": veredicto["reason"]}

        # LA LINEA QUE YA TIENE ESTA JORNADA DE LALIGA, si tiene una. Por
        # jornada y primer partido, no solo por round (ver el bloque de
        # arriba, punto 3).
        ya = _la_linea_de_esta_jornada(ruta, ronda, matchday, arranque)

        # Jornada sin linea y toca: la linea de siempre, añadida.
        if veredicto["anota"] and ya is None:
            return {
                **salida,
                **anotar_el_once(
                    round_id,
                    once,
                    primer_partido,
                    ahora,
                    desde=desde,
                    ruta=ruta,
                    matchday=matchday,
                    extra=marca,
                ),
                "reanotado": False,
            }

        if ya is None:

            # EL ROUND YA TIENE LA LINEA DE OTRA JORNADA (round
            # retrasado, el caso del 17/09). No se toca: es el once que
            # jugo esa otra jornada. Lo mismo que sin el interruptor.
            otra = onces_anotados(ruta).get(ronda)

            if otra is not None:
                return {
                    **salida,
                    "reason": (
                        f"El round {ronda} de Biwenger ya tiene la linea "
                        f"de la jornada "
                        f"{otra.get('matchday') or '?'} de LaLiga "
                        f"({otra.get('anotado_en')}) y la ventana es de "
                        f"la {safe_int(matchday) or '?'}: no se toca (el "
                        f"round va retrasado)."
                    ),
                }

            return {**salida, "reason": veredicto["reason"]}

        # Ya apuntada: ¿ha cambiado el once antes del saque?
        if _mismo_once(ya, once):
            return {
                **salida,
                "reason": (
                    f"La jornada {safe_int(matchday) or ronda} ya esta "
                    f"anotada ({ya.get('anotado_en')}) y Biwenger tiene el "
                    f"mismo once."
                ),
            }

        # EL ROUND DE LA LINEA NUEVA: el de ahora (la jornada pudo
        # empezar con otro, 4912 -> 4922), salvo que en el libro ese
        # round ya sea de OTRA jornada (va retrasado): entonces se queda
        # el que tenia la linea.
        de_la_ronda = onces_anotados(ruta).get(ronda) if ronda else None

        ronda_nueva = (
            ronda
            if ronda and (
                de_la_ronda is None
                or _de_esta_jornada(de_la_ronda, ronda, matchday, arranque)
            )
            else safe_int(ya.get("round_id")) or ronda
        )

        # EL PRIMER APUNTE ES EL PRIMERO: si la linea ya se reescribio,
        # se conserva el suyo.
        primer_apunte = (
            ya.get("primer_apunte")
            if isinstance(ya.get("primer_apunte"), dict)
            else {
                "round_id": safe_int(ya.get("round_id")) or None,
                "anotado_en": ya.get("anotado_en"),
                "formation": ya.get("formation"),
                "players": ya.get("players"),
            }
        )

        # Se escribe la linea nueva en un libro aparte (la forma de
        # siempre) y se pasa a su sitio en el de verdad.
        import tempfile

        with tempfile.TemporaryDirectory() as carpeta:

            borrador = Path(carpeta) / "linea.jsonl"

            hecho = anotar_el_once(
                ronda_nueva,
                once,
                primer_partido,
                ahora,
                desde=desde,
                ruta=borrador,
                matchday=matchday or ya.get("matchday"),
                extra={
                    **marca,
                    "reanotado_en": cuando.isoformat(),
                    "primer_apunte": primer_apunte,
                },
            )

            if not hecho.get("anotado"):
                return {**salida, "reason": hecho.get("reason")}

            fila_nueva = json.loads(
                borrador.read_text(encoding="utf-8").splitlines()[0]
            )

        if not _reescribir_la_jornada(
            _ruta(ruta),
            ronda,
            fila_nueva,
            matchday=matchday,
            arranque=arranque,
        ):
            return {
                **salida,
                "reason": (
                    f"No se pudo reescribir la jornada "
                    f"{safe_int(matchday) or ronda}: se queda la linea de "
                    f"antes."
                ),
            }

        return {
            **salida,
            "anotado": True,
            "reanotado": True,
            "round_id": fila_nueva["round_id"],
            "players": fila_nueva["players"],
            "formation": fila_nueva["formation"],
            "minutos_de_margen": fila_nueva["minutos_de_margen"],
            "reason": (
                f"Once de la jornada {fila_nueva.get('matchday') or ronda} "
                f"REANOTADO a {fila_nueva['minutos_de_margen']} min del "
                f"primer partido: Biwenger ya no tenia el once apuntado a "
                f"las {ya.get('anotado_en')}"
                + (
                    f" (round {safe_int(ya.get('round_id'))} -> "
                    f"{fila_nueva['round_id']})"
                    if safe_int(ya.get("round_id")) != fila_nueva["round_id"]
                    else ""
                )
                + "."
            ),
        }

    except Exception as error:                      # noqa: BLE001
        return {
            **salida,
            "reason": (
                f"No se pudo anotar el once: "
                f"{type(error).__name__}: {error}"
            ),
        }


def lo_que_se_perdio(observadas, ruta=None) -> dict:
    """
    Cuantas jornadas no tienen once anotado, y desde cual se mide.

    SE CUENTA, NO SE ESCRIBE (regla 18). "6 jornadas perdidas"
    escrito a mano es verdad hoy y mentira la semana que viene, y
    justo entonces nadie estara mirando este numero.

    Las perdidas son IRRECUPERABLES y se dice: reconstruir un
    once a ojo daria una nota inventada.
    """

    try:
        anotadas = set(onces_anotados(ruta))

        rondas = sorted(
            {
                safe_int(r)
                for r in (observadas or [])
                if safe_int(r)
            }
        )

        sin_once = [r for r in rondas if r not in anotadas]

        desde = min(anotadas) if anotadas else None

        return {
            "available": True,
            "observadas": len(rondas),
            "anotadas": len([r for r in rondas if r in anotadas]),
            "sin_once": sin_once,
            "irrecuperables": len(sin_once),
            "desde": desde,
            "reason": (
                (
                    f"{len(sin_once)} jornada(s) sin once "
                    f"anotado, irrecuperables. La medicion "
                    f"empieza en la jornada {desde}."
                )
                if sin_once and desde
                else (
                    f"{len(sin_once)} jornada(s) sin once "
                    f"anotado, irrecuperables. Todavia no hay "
                    f"ninguna anotada: la medicion no ha "
                    f"empezado."
                )
                if sin_once
                else (
                    f"Las {len(rondas)} jornadas observadas "
                    f"tienen su once anotado."
                )
            ),
        }

    except Exception as error:                      # noqa: BLE001
        return {
            "available": False,
            "observadas": 0,
            "anotadas": 0,
            "sin_once": [],
            "irrecuperables": 0,
            "desde": None,
            "reason": (
                f"No se pudo contar lo que falta: "
                f"{type(error).__name__}: {error}"
            ),
        }
