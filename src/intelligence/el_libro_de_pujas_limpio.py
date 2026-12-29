"""
EL LIBRO DE PUJAS LIMPIO (12/12/2026, V3.1)

SINTOMA (medido el 12/12 con el libro y el tablon de verdad)

    La linea del log y el panel dicen «Libro de pujas: 83 ganadas y 40
    perdidas; nos ganan por 155.832 de mediana». Las derrotas salen
    infladas por dos lados:

    1. LAS QUE RETIRAMOS NOSOTROS CUENTAN COMO PERDIDAS. Tarrega (la
       orden la cancelo el sab 05/12 a la 01:13 con `no_pujar`), Fortuño
       (la retiro el gestor el 28/10), Otorbi (el gestor la cancelo el
       07/12 para que aguantara la caja)... En el reset otro se lleva al
       jugador, `reconcile` ve la operacion y apunta LOST con margen
       contra nuestra puja: Tarrega sale perdida dos veces (por 67.457 y
       por 66.717) y Otorbi «por -3.000», pujando MAS que el ganador.
       Esas pujas ya no estaban vivas: no se perdieron, se retiraron.
    2. UNA PUJA ENTRA DOS VECES. La clave del libro es (jugador, importe)
       mientras sigue PENDING: si se vuelve a pujar por el mismo con otro
       importe en el mismo mercado (el carril que la repone, la orden que
       la sube), entra otra fila. Boyomo (1.493.924 y 1.493.559), Tarrega
       y Sergio Herrera salen dos veces.

LA REGLA (con el interruptor puesto)

    Se aplica AL LEER, no al escribir: el libro de siempre
    (`data/trading/bid_outcome_ledger.json`) guarda cada anotacion tal
    cual y nadie lo reescribe. La cuenta limpia sale de aqui.

    1. UNA PUJA, UNA FILA. Las anotaciones del mismo jugador que resuelve
       el mismo reset (las 07:00 de Madrid) son la misma puja. Manda la
       ultima (la subida sustituye a la anterior); se guarda cuando se
       vio la primera y cuantas anotaciones eran. Sin reset legible no se
       junta con nada.
    2. EL TABLON MANDA, CUANDO LO SABE. El evento de mercado del reset
       (`board_events.json`, publicado de 2 a 12 minutos despues de las
       07:00) trae, por jugador, el ganador y hasta las dos mejores pujas
       perdedoras:
         - el ganador somos nosotros: GANADA, con lo que se pago;
         - salimos entre las pujas: PERDIDA, y el margen se mide contra
           NUESTRA puja del tablon (la ultima de verdad);
         - no salimos y el tablon publica menos de dos pujas (las publica
           todas), o el ganador pago menos que nuestra puja (con ella
           viva habriamos ganado): nuestra puja NO estaba viva en el
           reset. CANCELADA: ni ganada ni perdida;
         - no salimos y hay dos publicadas que nos superan: pudimos ser
           la tercera. El tablon no lo sabe, y se sigue con lo de abajo.
       Una puja que el libro da por GANADA (la plantilla o el tablon lo
       probaron al cerrarla) sigue ganada.
    3. LA FOTO, SI EL TABLON NO LO SABE. `sync_bid_outcomes` apunta en
       la puja PENDING `retirada_vista_en` cuando la foto de una vuelta,
       tomada despues de pujar y antes de su reset, ya no trae ninguna
       puja nuestra por ese jugador; y lo borra si la vuelve a ver viva.
       Con esa marca y sin veredicto del tablon: CANCELADA.

       LA HORA DE LA FOTO ES LA LOCAL DEL PROCESO, NO UTC (revision
       12/12). El colector sella la foto con `datetime.now()` sin zona y
       el job de bordalas-live.yml corre con `TZ: Europe/Madrid`: el
       sello es hora de Madrid. Leido como UTC, la foto del principio de
       la vuelta parecia una o dos horas posterior a las pujas que el
       ejecutor pone DESPUES en esa misma vuelta, y todas salian
       «retiradas» al cerrar la vuelta (y la de la ultima vuelta antes
       del reset ya no se desmarcaba: una derrota de verdad acababa
       CANCELADA). Se lee con `el_once_que_jugo.la_hora_de_la_foto`, la
       misma que ya arreglo esto para el once (05/12).
    4. Lo demas, como lo dice el libro.

    CANCELADA significa «no estaba viva en el reset». En este libro es lo
    que retiramos nosotros (la orden, la revision de pujas, la ronda, el
    cierre o el dueño a mano). Si Biwenger anulara alguna vez una puja
    (por caja, por ejemplo) caeria aqui tambien, y tampoco seria una
    derrota contra un rival.

QUE CAMBIA

    El resumen (`bid_outcome_ledger.summary`), con el que salen la linea
    del log («Libro de pujas: ...»), `bid_outcomes` y `subasta.outcomes`
    del status.json, cuenta las filas limpias: las canceladas no entran
    en ganadas ni en perdidas ni en la mediana de «nos ganan por», y
    salen aparte (`cancelled`). La lista con nombre del panel
    (`subasta.bids_book`) tambien sale limpia.

QUE NO HACE

    No escribe en Biwenger. No reescribe ninguna anotacion del libro: la
    unica escritura nueva es la marca de la foto, dentro del mismo
    guardado de siempre de `sync_bid_outcomes`. No decide nada: ningun
    motor lee este resumen para pujar (lo vigila
    `test_el_libro_sabe_perder_v1`). Las pujas a otro manager
    (`seller_user_id`) no se miran contra el tablon de mercado ni contra
    la foto: las puede rechazar el otro, y eso no es retirarla.

    Nace APAGADO: `BORDALAS_EL_LIBRO_DE_PUJAS_LIMPIO`. Apagado, el
    resumen, la linea del log, el panel y el libro son los de siempre
    byte a byte. Nunca lanza.

LIMITES CONOCIDOS

    - EL IMPORTE DEL LIBRO PUEDE IR POR ENCIMA DE LA PUJA VIVA. La regla
      del tablon «el ganador pago menos que nuestra puja» supone que el
      importe del libro es el de la puja viva. No siempre: la orden del
      gestor (y el dueño a mano) recoloca pujas (cancela y pone otra)
      sin `record_bid`, y `recoger_pujas_vivas` no anota un jugador que
      ya tiene fila PENDING. Una puja BAJADA asi se queda en el libro con
      el importe viejo, mas alto (Diego Rico: libro 620.000, pagado
      580.001; Sergio Herrera: libro 1.858.990, pagado 1.579.900). Si con ella
      salimos terceros y el ganador pago menos que ese importe viejo, la
      fila sale CANCELADA cuando fue PERDIDA. Por lo mismo, «la subida
      sustituye a la anterior» solo vale si las dos se anotaron. Poco
      frecuente, y solo toca la cuenta.
    - X, Y, X. `record_bid` reutiliza la clave de una fila PENDING con el
      mismo jugador e importe y le deja su primer `placed_at`: si se puja
      X, luego Y y otra vez X, la ultima por fecha es Y. Raro.
    - Lo que nadie compro en el reset (sin operacion del jugador en el
      tablon) se queda como lo dice el libro: el tablon solo no prueba
      que la nuestra no estuviera viva. Se prefiere no apartarla.
"""

from __future__ import annotations

import json
import os

from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path


ENV = "BORDALAS_EL_LIBRO_DE_PUJAS_LIMPIO"

# El resultado nuevo. En ingles, como los de siempre del libro (WON,
# LOST, PENDING, UNKNOWN): un dato, un nombre.
CANCELADA = "CANCELLED"

# La marca de la foto, en la anotacion PENDING.
MARCA_RETIRADA = "retirada_vista_en"

# El evento de mercado de un reset sale de 2 a 12 minutos despues de las
# 07:00 (medido el 12/12 sobre 119 eventos del 10/08 al 12/12; uno, a
# los 64). Se busca desde 10 minutos antes hasta 3 horas despues.
TABLON_ANTES = timedelta(minutes=10)
TABLON_DESPUES = timedelta(hours=3)

# Lo que se cuenta como puja nuestra viva en la foto: los mismos estados
# que `bid_exposure_engine` (una puja sin estado tambien cuenta).
ESTADOS_VIVOS = frozenset({"waiting", "pending", ""})


def activa() -> bool:
    """El interruptor, leido al llamarse. Nunca lanza."""

    try:
        return str(os.environ.get(ENV, "")).strip().lower() in {
            "1", "true", "si", "yes",
        }

    except Exception:                               # noqa: BLE001
        return False


# ============================================================
# AYUDAS QUE NUNCA LANZAN
# ============================================================

def _int(valor):
    try:
        if valor is None or isinstance(valor, bool):
            return None
        return int(valor)
    except (TypeError, ValueError):
        return None


def _instante(marca):
    """
    Un `datetime` con zona (UTC si llega sin ella) o `None`.

    Solo para las marcas del LIBRO (`placed_at`), que se escriben con
    zona y en UTC, igual que las lee `_reset_que_la_resuelve`. La hora
    de la FOTO no pasa por aqui: ver `_hora_de_la_foto`.
    """

    try:
        if marca is None or marca == "":
            return None

        if isinstance(marca, datetime):
            cuando = marca

        else:
            cuando = datetime.fromisoformat(str(marca))

        if cuando.tzinfo is None:
            cuando = cuando.replace(tzinfo=timezone.utc)

        return cuando

    except (TypeError, ValueError):
        return None


def _hora_de_la_foto(snapshot, zona=None):
    """
    Cuando se tomo la foto, en UTC, o `None`. Nunca lanza.

    El sello (`timestamp`) llega sin zona: el colector lo escribe con
    `datetime.now()`, la hora LOCAL de su proceso, y el job corre con
    `TZ: Europe/Madrid`. Se lee como hora local del proceso que lo lee
    (el mismo job), no como UTC: es `el_once_que_jugo.la_hora_de_la_foto`,
    que ya lo arreglo para el once (revision 05/12). Con zona, se
    respeta.

    `zona` fija la zona del sello a mano (las pruebas, que no pueden
    depender del TZ de la maquina que corre la verja).
    """

    try:
        from src.analysis.el_once_que_jugo import la_hora_de_la_foto

        return la_hora_de_la_foto(snapshot, zona=zona)

    except Exception:                               # noqa: BLE001
        return None


def _reset(entrada):
    """El reset que resuelve esta anotacion, o `None`."""

    try:
        puesta = entrada.get("placed_at")

        if not puesta:
            return None

        from src.intelligence.bid_outcome_ledger import (
            _reset_que_la_resuelve,
        )

        return _reset_que_la_resuelve(str(puesta))

    except Exception:                               # noqa: BLE001
        return None


def _eventos(board) -> list:
    """El tablon como lista: la pelada del disco o el dict con `events`."""

    if isinstance(board, dict):
        eventos = board.get("events") or []

    elif isinstance(board, list):
        eventos = board

    else:
        return []

    return [e for e in eventos if isinstance(e, dict)]


def _mercados(board) -> list:
    """[(fecha UTC, event_id, operaciones)] de los eventos de mercado."""

    salida = []

    for evento in _eventos(board):

        # Los mismos que acepta `_operaciones`: el reset del Computer.
        if evento.get("type") not in (None, "market"):
            continue

        try:
            fecha = datetime.fromtimestamp(
                int(evento.get("date")), timezone.utc
            )
        except (TypeError, ValueError, OverflowError, OSError):
            continue

        operaciones = [
            o for o in (evento.get("content") or [])
            if isinstance(o, dict)
        ]

        salida.append(
            (fecha, evento.get("event_id") or evento.get("id"),
             operaciones)
        )

    return salida


def leer_el_tablon(ruta=None) -> list:
    """El tablon persistido, o `[]`. Nunca lanza."""

    try:
        if ruta is None:
            from src.intelligence.bid_outcome_ledger import (
                BOARD_EVENTS_PATH,
            )

            ruta = BOARD_EVENTS_PATH

        return json.loads(Path(ruta).read_text(encoding="utf-8"))

    except Exception:                               # noqa: BLE001
        return []


# ============================================================
# QUIENES SOMOS EN EL TABLON
# ============================================================

def quienes_somos(libro, board):
    """
    Nuestro id de usuario, deducido del propio libro: el comprador de
    las operaciones del tablon que el libro ya cerro como GANADAS
    (`reconcile` las cerro comparando con nuestro id). El mas repetido.

    `None` si no se puede probar: sin el, el tablon no decide nada.
    Nunca lanza.
    """

    try:
        ganadas = set()

        for e in ((libro or {}).get("bids") or {}).values():

            if not isinstance(e, dict) or e.get("outcome") != "WON":
                continue

            if not e.get("event_id"):
                continue

            ganadas.add((str(e.get("event_id")), _int(e.get("player_id"))))

        if not ganadas:
            return None

        cuenta = Counter()

        for _fecha, evento, operaciones in _mercados(board):

            for op in operaciones:

                if (str(evento), _int(op.get("player"))) not in ganadas:
                    continue

                comprador = _int((op.get("to") or {}).get("id"))

                if comprador:
                    cuenta[comprador] += 1

        if not cuenta:
            return None

        return cuenta.most_common(1)[0][0]

    except Exception:                               # noqa: BLE001
        return None


# ============================================================
# LO QUE DICE EL TABLON DE UNA PUJA
# ============================================================

def _ops_del_reset(mercados, reset, jugador) -> list:
    """Las operaciones de ese jugador en el evento de ese reset."""

    salida = []

    # Sin jugador no hay operacion suya: `None == None` casaria con las
    # operaciones del tablon que no traen jugador.
    if jugador is None:
        return salida

    for fecha, evento, operaciones in mercados:

        if not (reset - TABLON_ANTES <= fecha <= reset + TABLON_DESPUES):
            continue

        for op in operaciones:
            if _int(op.get("player")) == jugador:
                salida.append((evento, op))

    return salida


def lo_que_dice_el_tablon(operaciones, yo, importe):
    """
    `(resultado, cambios)` si el tablon lo sabe; `None` si no.

    `operaciones` son las del jugador en el evento del reset;
    `importe`, nuestra ultima puja del libro. Nunca lanza.
    """

    try:
        from src.intelligence.bid_outcome_ledger import (
            PUJAS_PERDEDORAS_PUBLICADAS,
        )

        yo = _int(yo)

        if yo is None:
            return None

        for evento, op in operaciones:

            ganador = _int((op.get("to") or {}).get("id"))
            pago = _int(op.get("amount"))
            pujas = [p for p in (op.get("bids") or []) if isinstance(p, dict)]

            if ganador == yo:
                return "WON", {
                    "amount": pago if pago else importe,
                    "winning_amount": pago,
                    "margin": 0,
                    "event_id": evento,
                }

            nuestra = next(
                (
                    p for p in pujas
                    if _int((p.get("user") or {}).get("id")) == yo
                ),
                None,
            )

            if nuestra is not None:
                cuanto = _int(nuestra.get("amount")) or importe

                return "LOST", {
                    "amount": cuanto,
                    "winning_amount": pago,
                    "margin": (
                        pago - cuanto
                        if pago is not None and cuanto is not None
                        else None
                    ),
                    "event_id": evento,
                }

            # NO SALIMOS. Si el tablon las publica todas (menos de dos)
            # o el ganador pago menos que nosotros, la nuestra no estaba
            # viva en el reset.
            no_estaba = len(pujas) < PUJAS_PERDEDORAS_PUBLICADAS or (
                pago is not None and importe is not None and pago < importe
            )

            if no_estaba:
                return CANCELADA, {
                    "winning_amount": pago,
                    "margin": None,
                    "event_id": evento,
                }

        return None

    except Exception:                               # noqa: BLE001
        return None


# ============================================================
# EL LIBRO LIMPIO
# ============================================================

def limpiar(libro, board=None, yo=None) -> list:
    """
    Una fila por puja, con su resultado limpio. Ver la cabecera.

    Cada fila es la anotacion que manda (la ultima) con los cambios del
    tablon o de la foto, y cinco claves mas: `clave` (la del libro),
    `first_placed_at` (la primera vez que se vio), `merged` (cuantas
    anotaciones eran esta puja), `outcome_in_book` (lo que decia el
    libro) y `decided_by` (`TABLON`, `FOTO` o `LIBRO`).

    Sin `yo`, se deduce del libro (`quienes_somos`); sin `yo` ni
    tablon, solo se junta. No toca el libro que recibe. Nunca lanza: si
    algo falla, las anotaciones tal cual.
    """

    try:
        if not isinstance(libro, dict):
            return []

        anotaciones = [
            (clave, e)
            for clave, e in (libro.get("bids") or {}).items()
            if isinstance(e, dict)
        ]

        mercados = _mercados(board)

        yo = _int(yo)

        if yo is None and mercados:
            yo = quienes_somos(libro, board)

        grupos = {}

        for clave, e in anotaciones:

            jugador = _int(e.get("player_id"))
            reset = _reset(e)

            firma = (
                ("PUJA", jugador, reset.isoformat())
                if jugador and reset is not None
                else ("SOLA", str(clave))
            )

            grupos.setdefault(firma, []).append((clave, e, reset))

        filas = []

        for miembros in grupos.values():

            miembros.sort(key=lambda m: str(m[1].get("placed_at") or ""))

            clave, vigente, reset = miembros[-1]

            # LO QUE EL LIBRO YA DIO POR GANADO, GANADO SE QUEDA: si una
            # de las anotaciones es la ganada, es ella la que manda (trae
            # lo cerrado), aunque haya otra despues.
            ganadas = [m for m in miembros if m[1].get("outcome") == "WON"]

            if ganadas:
                clave, vigente, reset = ganadas[-1]

            fila = dict(vigente)
            fila["clave"] = clave
            fila["first_placed_at"] = miembros[0][1].get("placed_at")
            fila["merged"] = len(miembros)
            fila["outcome_in_book"] = vigente.get("outcome")
            fila["decided_by"] = "LIBRO"

            veredicto = None

            if (
                yo is not None
                and reset is not None
                and mercados
                and vigente.get("seller_user_id") is None
            ):
                veredicto = lo_que_dice_el_tablon(
                    _ops_del_reset(
                        mercados, reset, _int(vigente.get("player_id"))
                    ),
                    yo,
                    _int(vigente.get("amount")),
                )

            if ganadas:
                # Del tablon, si lo confirma, solo lo que se pago.
                if veredicto and veredicto[0] == "WON":
                    fila.update(veredicto[1])
                    fila["decided_by"] = "TABLON"

            elif veredicto is not None:
                fila["outcome"] = veredicto[0]
                fila.update(veredicto[1])
                fila["decided_by"] = "TABLON"

            elif vigente.get(MARCA_RETIRADA):
                fila["outcome"] = CANCELADA
                fila["decided_by"] = "FOTO"

            if fila["outcome"] == CANCELADA:
                # Una retirada no tiene «nos ganan por».
                fila["margin"] = None

            filas.append(fila)

        filas.sort(key=lambda f: str(f.get("placed_at") or ""))

        return filas

    except Exception:                               # noqa: BLE001
        try:
            return [
                dict(e)
                for e in (libro.get("bids") or {}).values()
                if isinstance(e, dict)
            ]

        except Exception:                           # noqa: BLE001
            return []


# ============================================================
# LA MARCA DE LA FOTO
# ============================================================

def _pujas_vivas_de_la_foto(snapshot, yo):
    """
    Los jugadores con puja nuestra viva en la foto, o `None` si la foto
    no lo dice (sin lista de ofertas: no es «ninguna», es «no se sabe»).
    """

    try:
        ofertas = ((snapshot or {}).get("market") or {}).get("offers")

        if not isinstance(ofertas, list):
            return None

        from src.analysis.bid_exposure_engine import (
            _offer_source_id,
            _requested_player_ids,
        )

        vivas = set()

        for oferta in ofertas:

            if not isinstance(oferta, dict):
                continue

            if _int(_offer_source_id(oferta)) != yo:
                continue

            if str(oferta.get("status") or "").lower() not in ESTADOS_VIVOS:
                continue

            for jugador in (_requested_player_ids(oferta) or []):
                pid = _int(jugador)

                if pid:
                    vivas.add(pid)

        return vivas

    except Exception:                               # noqa: BLE001
        return None


def anotar_las_retiradas(libro, snapshot, yo, zona=None) -> dict:
    """
    Marca (o desmarca) en el libro las pujas PENDING que la foto ya no
    trae antes de su reset. Solo con el interruptor puesto: quitado,
    `{"available": False, ...}` y el libro no se toca. La regla es la de
    `marcar_las_retiradas`. Forma fija. Nunca lanza.
    """

    if not activa():
        return {"available": False, "marcadas": [], "desmarcadas": []}

    return marcar_las_retiradas(libro, snapshot, yo, zona=zona)


def marcar_las_retiradas(libro, snapshot, yo, zona=None) -> dict:
    """
    La marca de la foto, sin mirar ningun interruptor: lo mira quien
    llama (`anotar_las_retiradas` el de este modulo; `los_libros_limpios`
    el suyo, 26/12/2026, V6).

    Una puja se marca si: es al Computer (`seller_user_id` vacio), la
    foto se tomo DESPUES de pujar y ANTES de su reset, y la foto no trae
    ninguna puja nuestra viva por ese jugador. Si una vuelta despues la
    vuelve a ver viva (se repuso), la marca se borra.

    La hora de la foto es la LOCAL del proceso si el sello llega sin
    zona (`_hora_de_la_foto`): la foto se toma al principio de la vuelta
    y las pujas que el ejecutor pone despues, en esa misma vuelta, no
    salen en ella. Leida como UTC parecian retiradas. `zona` fija la
    zona del sello a mano (las pruebas).

    Sin hora de la foto, sin lista de ofertas o sin saber quienes somos
    no se marca nada. Escribe en el `libro` que recibe (lo guarda quien
    llama). Forma fija. Nunca lanza.
    """

    salida = {"available": False, "marcadas": [], "desmarcadas": []}

    try:
        yo = _int(yo)

        if yo is None or not isinstance(libro, dict):
            return salida

        foto = _hora_de_la_foto(snapshot, zona=zona)

        if foto is None:
            return salida

        vivas = _pujas_vivas_de_la_foto(snapshot, yo)

        if vivas is None:
            return salida

        for e in (libro.get("bids") or {}).values():

            if not isinstance(e, dict) or e.get("outcome") != "PENDING":
                continue

            if e.get("seller_user_id") is not None:
                continue

            puesta = _instante(e.get("placed_at"))
            reset = _reset(e)

            if puesta is None or reset is None:
                continue

            if not (puesta < foto < reset):
                continue

            jugador = _int(e.get("player_id"))

            if jugador in vivas:
                if MARCA_RETIRADA in e:
                    e.pop(MARCA_RETIRADA, None)
                    salida["desmarcadas"].append(jugador)

            elif not e.get(MARCA_RETIRADA):
                e[MARCA_RETIRADA] = foto.isoformat()
                salida["marcadas"].append(jugador)

        salida["available"] = True

        return salida

    except Exception:                               # noqa: BLE001
        return salida


# ============================================================
# LA LISTA CON NOMBRE DEL PANEL
# ============================================================

def filas_del_panel(limite: int = 8, ruta_libro=None, ruta_tablon=None):
    """
    Las ultimas pujas del libro limpio, con las claves de siempre de
    `dashboard_state._libro_de_pujas`. `None` con el interruptor
    quitado o si algo falla (y el panel hace lo de siempre: mejor la
    lista de antes que un libro vacio). Nunca lanza.
    """

    if not activa():
        return None

    try:
        from src.intelligence.bid_outcome_ledger import (
            load_ledger,
            safe_int,
        )

        filas = [
            {
                "name": f.get("player_name"),
                "amount": safe_int(f.get("amount")),
                "outcome": f.get("outcome"),
                "source": f.get("target_source"),
                "margin": f.get("margin"),
                "placed_at": f.get("placed_at"),
            }
            for f in limpiar(
                load_ledger(ruta_libro), leer_el_tablon(ruta_tablon)
            )
        ]

        filas.sort(
            key=lambda f: str(f.get("placed_at") or ""),
            reverse=True,
        )

        return filas[:limite]

    except Exception:                               # noqa: BLE001
        return None
