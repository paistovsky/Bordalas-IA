"""
LOS LIBROS LIMPIOS (26/12/2026, V6)

Dos libros de lectura que guardaban algo distinto de lo que paso en
Biwenger. Este modulo los corrige AL ESCRIBIR, detras de
`BORDALAS_LOS_LIBROS_LIMPIOS` (nace apagado).

1. EL LIBRO DE PUJAS (`data/trading/bid_outcome_ledger.json`)

    SINTOMA (medido el 26/12 con el libro y el tablon de verdad)

        - Ruibal (puesta el 16/12 a las 07:26 de Madrid, 1.429.900) sale
          PERDIDA por 180.100. La orden del gestor lo paso a `no_pujar`
          esa misma mañana y la puja se retiro antes del reset: el
          tablon del 17/12 publica a Manzagool por 1.610.000 SIN
          ninguna puja perdedora. La nuestra ya no estaba: no se perdio,
          se retiro. Igual que Tarrega (dos veces), Otorbi, Larrubia,
          Juan Iglesias, Manu Sanchez, Fortuño y Barrios.
        - El importe es el que quiso pujar el codigo, no el que Biwenger
          tiene registrado. La orden del gestor sube o baja pujas
          (cancela y pone otra) sin pasar por el libro, y la recogida de
          la foto no vuelve a anotar a un jugador que ya tiene fila
          PENDING: Guridi sale ganado por 969.900 y se pago 1.019.900;
          Adrian Niño, perdida contra 4.429.900 cuando el tablon nos
          publica con 4.909.900 (el margen salia 712.400 y era 232.400).

    LA REGLA (con el interruptor puesto)

        a. EL IMPORTE DE LA OFERTA VIVA. En cada vuelta, la puja PENDING
           que la foto (tomada despues de pujar y antes de su reset)
           trae viva con otro importe pasa a ese importe: es el que
           Biwenger tiene registrado. El primero que tenia el libro se
           guarda en `amount_in_book`, y `amount_source` dice de donde
           sale el nuevo (`OFERTA_VIVA`).
        b. EL IMPORTE DEL TABLON. Al resolverse: ganada, lo que se pago
           (`winning_amount`); perdida con nuestra puja entre las
           publicadas, la nuestra del tablon, y el margen contra ella
           (`amount_source` = `TABLON`).
        c. LA RETIRADA ES UN ESTADO PROPIO: `CANCELLED`, el mismo nombre
           que ya usa `el_libro_de_pujas_limpio` para lo mismo («no
           estaba viva en el reset»). Ni ganada ni perdida: no entra en
           el porcentaje de acierto ni en la mediana de «nos ganan por».
           La deciden, por este orden:
             - el tablon del reset (`el_libro_de_pujas_limpio.
               lo_que_dice_el_tablon`): otro se lo lleva, no salimos
               entre las pujas y el tablon publica menos de dos (las
               publica todas), o el ganador pago menos que nuestra puja
               (con ella viva habriamos ganado);
             - si el tablon no lo sabe, la marca de la foto
               (`retirada_vista_en`, `el_libro_de_pujas_limpio.
               marcar_las_retiradas`): una vuelta antes del reset ya no
               la vio viva. Solo si el tablon YA HA PASADO ese reset
               (trae su evento de mercado o uno posterior): un tablon
               vacio (la vuelta lee uno ilegible como `[]`) o que aun no
               publica el reset no sabe nada, y la fila se queda como
               esta hasta la vuelta en que llegue. Una cancelada ya no se
               repasa: cancelar antes de tiempo seria para siempre, y el
               tablon de la vuelta siguiente podria publicar nuestra puja
               entre las perdedoras.
           Lo que el libro decia antes queda en `outcome_in_book`.
        d. Se repasa TODO el libro en cada vuelta, no solo lo que se
           resuelve en ella: asi Ruibal deja de ser una derrota sin
           esperar a nada. Es idempotente y solo va hacia lo que dice
           Biwenger: una fila ya corregida no cambia, una perdida que el
           tablon no sabe juzgar se queda perdida, y una cancelada no
           vuelve a perdida aunque el tablon pierda los eventos viejos.

    Solo pujas al Computer: las de otro manager ni se cancelan ni se
    corrigen sus importes (ni por la oferta viva ni por el tablon). La
    puede rechazar el, y eso no es retirarla; y lo que `reconcile` le
    apunta al resolverla sale de los eventos de mercado del Computer, que
    no dicen a quien se compro.

2. EL LIBRO DE POSICIONES (`data/trading/position_ledger.json`, V10.5)

    SINTOMA

        Cabrera (11800) sigue abierta (`OPEN_POSITION_MISSING_REVIEW`)
        con una entrada de 3.116.031 aunque se vendio el 16/12 por
        4.856.000. Peor: se compro el 19/09 por 3.116.031, se vendio el
        30/09 por 2.432.000, se volvio a comprar el 23/11 por 4.469.900
        y se vendio el 16/12. V10.5 marca «MISSING» cuando sale de la
        plantilla y no cierra nunca («no inventa un precio de venta»), y
        al volver a la plantilla la REABRE con la entrada de agosto: del
        23/11 al 16/12 la sombra de V10.6 le veia un +52 % que era un
        +6 %. Las 41 posiciones `OPEN_POSITION_MISSING_REVIEW` tienen su
        venta en el tablon.

    LA REGLA (con el interruptor puesto)

        Una posicion abierta (`OPEN_POSITION` u `..._MISSING_REVIEW`)
        con una venta nuestra de ese jugador en el tablon (un `transfer`
        con `from` nuestro) DESPUES de abrirse:
          - se CIERRA (`CLOSED`) con la primera venta: `exit_price`,
            `closed_at` (la fecha del tablon), `realized_profit` y
            `realized_roi_percent`. La entrada, la compra del tablon si
            la hay (la que guardaba el libro queda en
            `entry_price_in_book`);
          - cada recompra y reventa posterior que el libro habia metido
            en la misma posicion sale como una posicion CERRADA aparte
            (`origin` = `TABLON`, id `VIAJE-<jugador>-<epoch>`);
          - si el jugador SIGUE en la plantilla, solo se cierra si el
            tablon trae la recompra (sin ella, falta un evento y no se
            toca), y esa recompra abre una posicion nueva
            (`OPEN_POSITION`) con su entrada de verdad;
          - y al reves: si NO esta en la plantilla y el tablon trae una
            recompra sin vender, tampoco se toca (la foto puede ser mas
            vieja que el tablon): se cierra en la vuelta en que la foto
            confirme la recompra, o en la que el tablon traiga su venta.
        `realized` (cuantas cerradas y cuanto se gano) se recalcula de
        las posiciones `CLOSED`. Sin plantilla, sin saber quienes somos o
        sin tablon no se toca nada.

QUE NO HACE

    No escribe en Biwenger. No escribe ficheros: corrige el libro que
    recibe y lo guarda quien llama, en el guardado de siempre. Apagado,
    no hace nada: los dos libros, el resumen, el log y el panel son los
    de siempre byte a byte. Nunca lanza.

QUIEN LO LEE (por eso va detras de un interruptor)

    Del libro de pujas: la calibracion de la puja del gestor
    (`gestor/puja.calibracion`, WON/LOST e importe) y el panel. Del de
    posiciones: la sombra de V10.6, cuyo tablero da a V10 su candidato
    de salida (`_best_exit`). Encendido cambia lo que leen.

AL ENCENDERLO

    1. En UN commit, sobre el ultimo main:
         - la linea `BORDALAS_LOS_LIBROS_LIMPIOS: "1"` en el YAML de
           produccion (`.github/workflows/bordalas-live.yml`);
         - en `src/analysis/test_los_libros_limpios_v1.py`, la guardia
           del YAML al reves: `assert ENV not in yaml, "nace apagado: no
           va en el YAML"` pasa a `assert f'{ENV}: "1"' in yaml,
           "encendido el dd/mm: va en el YAML"` (como
           `test_el_cierre_deja_el_colchon_v1`). Basta con que el YAML
           nombre el interruptor, aunque sea en un comentario, para que
           la de ahora se ponga roja;
         - y `scripts/run_validation_gate.py --paso-0` en ESE arbol, al
           final (`config/paso_0.json`).
       Se anaden por nombre el YAML, la prueba y `config/paso_0.json`
       (nunca `add -A`, nunca `data/`). ANTES de empujar, la verja
       NORMAL (sin `--con`) con ese YAML: el job de produccion corre la
       verja entera antes de la vuelta («Validate optimized production
       cycle») y, con una guardia roja, la vuelta no corre (ni el once,
       ni el cierre de la jornada, ni la orden del gestor, ni el parte).
       La verja con `--con` no lee el YAML: no lo cubre.
    2. Lo que cambia (medido el 26/12 con `scripts/los_libros_limpios.py`,
       los libros y el tablon de ese dia): en el de pujas, 9 filas a
       CANCELLED y 16 importes al de Biwenger (87 ganadas y 47 perdidas
       pasan a 87, 38 y 9 canceladas); en el de posiciones, 41 cerradas
       con su venta, 4 viajes aparte y lo realizado de 0 a 45 cerradas
       y -3.402.609. Volver a medirlo antes de encender.
    3. La calibracion de la puja del gestor (`gestor/puja.el_modelo`,
       que dentro de `src/` solo llama la mejora en sombra, hoy
       apagada; la mide la seccion CALIBRACION del mismo script, con la
       misma llamada): el ajuste gamma pasa de 1,75 (n=50, Brier
       0,2349) a 1,60 (n=45, Brier 0,2429). Son 5 filas menos, no 9:
       la calibracion solo cuenta desde `DESDE_EL_AJUSTE` (20/10) y la
       ultima puja de cada subasta. Con gamma mas baja, la misma prima
       da mas P(ganar), y la prima que pide P >= 0,6 baja algo. Es
       razonable; si la medida de antes de encender se aleja mucho de
       esto, no se enciende sin mirarlo.
"""

from __future__ import annotations

import json
import os

from datetime import datetime, timezone
from pathlib import Path

from src.intelligence import el_libro_de_pujas_limpio as _limpio


ENV = "BORDALAS_LOS_LIBROS_LIMPIOS"

# El estado de una puja que no estaba viva en el reset. El mismo nombre
# que el libro limpio de lectura: un dato, un nombre.
CANCELADA = _limpio.CANCELADA

# Lo que guardaba el libro antes de corregirlo, y de donde sale lo nuevo.
IMPORTE_DEL_LIBRO = "amount_in_book"
FUENTE_DEL_IMPORTE = "amount_source"
RESULTADO_DEL_LIBRO = "outcome_in_book"

DE_LA_OFERTA_VIVA = "OFERTA_VIVA"
DEL_TABLON = "TABLON"

RETIRADA_POR_EL_TABLON = "RETIRADA_TABLON"
RETIRADA_POR_LA_FOTO = "RETIRADA_FOTO"

# Las posiciones.
ABIERTAS = frozenset({"OPEN_POSITION", "OPEN_POSITION_MISSING_REVIEW"})
CERRADA = "CLOSED"
ENTRADA_DEL_LIBRO = "entry_price_in_book"
ORIGEN_DEL_TABLON = "TABLON"

# Una posicion que ya cubre una recompra se busca desde un dia antes de
# la compra: la puja se pone la vispera del reset que la resuelve.
UN_DIA = 24 * 3600

TABLON = Path("data") / "rival_intelligence" / "board_events.json"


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
    """Un `datetime` UTC (UTC si llega sin zona) o `None`."""

    try:
        if marca is None or marca == "":
            return None

        cuando = (
            marca if isinstance(marca, datetime)
            else datetime.fromisoformat(str(marca))
        )

        if cuando.tzinfo is None:
            cuando = cuando.replace(tzinfo=timezone.utc)

        return cuando.astimezone(timezone.utc)

    except (TypeError, ValueError):
        return None


def _iso(epoch):
    try:
        return datetime.fromtimestamp(int(epoch), timezone.utc).isoformat()
    except (TypeError, ValueError, OverflowError, OSError):
        return None


def _roi(beneficio, entrada):
    try:
        if beneficio is None or not entrada:
            return None
        return round(beneficio / entrada * 100.0, 2)
    except (TypeError, ValueError, ZeroDivisionError):
        return None


def leer_el_tablon(ruta=None) -> list:
    """El tablon persistido, o `[]`. Nunca lanza."""

    try:
        return json.loads(Path(ruta or TABLON).read_text(encoding="utf-8"))

    except Exception:                               # noqa: BLE001
        return []


# ============================================================
# 1. EL LIBRO DE PUJAS
# ============================================================

def _corregir_el_importe(entrada, importe, fuente) -> bool:
    """
    Pone en la fila el importe que tiene Biwenger. El primero que tenia
    el libro se guarda una sola vez (`amount_in_book`). `True` si cambio.
    """

    nuevo = _int(importe)
    viejo = _int(entrada.get("amount"))

    if nuevo is None or nuevo <= 0 or nuevo == viejo:
        return False

    if IMPORTE_DEL_LIBRO not in entrada:
        entrada[IMPORTE_DEL_LIBRO] = viejo

    entrada["amount"] = nuevo
    entrada[FUENTE_DEL_IMPORTE] = fuente

    return True


def _ofertas_vivas(snapshot, yo) -> dict | None:
    """
    `{(jugador, vendedor): (importe, creada)}` de nuestras pujas vivas en
    la foto (`vendedor` None = el Computer), o `None` si la foto no lo
    dice. Las mismas que recoge el libro (`build_bid_exposure`).
    """

    try:
        from src.analysis.bid_exposure_engine import build_bid_exposure

        exposicion = build_bid_exposure(snapshot, own_user_id=yo)

        if not exposicion.get("available"):
            return None

        vivas = {}

        for op in exposicion.get("operations") or []:

            importe = _int(op.get("amount"))

            if not importe or importe <= 0:
                continue

            vendedor = _int(op.get("counterparty_id")) or None
            creada = _int(op.get("created")) or 0

            for jugador in op.get("player_ids") or []:

                pid = _int(jugador)

                if not pid:
                    continue

                clave = (pid, vendedor)

                # Dos vivas por el mismo: manda la ultima puesta.
                if clave not in vivas or creada >= vivas[clave][1]:
                    vivas[clave] = (importe, creada)

        return vivas

    except Exception:                               # noqa: BLE001
        return None


def el_importe_de_la_oferta_viva(libro, snapshot, yo, zona=None) -> dict:
    """
    Las pujas PENDING al Computer que la foto trae vivas con otro importe
    pasan al de la foto (regla a de la cabecera; las de otro manager no
    se tocan). Solo si la foto se tomo DESPUES de pujar y ANTES de su
    reset: la foto se toma al principio de la vuelta, y una puja puesta
    despues en esa misma vuelta saldria en ella con el importe de antes
    (o sin salir). La hora de la foto, la LOCAL del proceso si el sello
    llega sin zona (`zona` la fija a mano).

    Escribe en el `libro` que recibe. No mira el interruptor (lo mira
    quien llama). Forma fija. Nunca lanza.
    """

    salida = {"available": False, "corregidas": []}

    try:
        yo = _int(yo)

        if yo is None or not isinstance(libro, dict):
            return salida

        foto = _limpio._hora_de_la_foto(snapshot, zona=zona)

        if foto is None:
            return salida

        vivas = _ofertas_vivas(snapshot, yo)

        if vivas is None:
            return salida

        for entrada in (libro.get("bids") or {}).values():

            if not isinstance(entrada, dict):
                continue

            if entrada.get("outcome") != "PENDING":
                continue

            # Solo pujas al Computer, como el resto del modulo.
            if entrada.get("seller_user_id") is not None:
                continue

            puesta = _instante(entrada.get("placed_at"))
            reset = _limpio._reset(entrada)

            if puesta is None or reset is None or not (puesta < foto < reset):
                continue

            jugador = _int(entrada.get("player_id"))
            viva = vivas.get((jugador, None))

            if viva is None:
                continue

            antes = _int(entrada.get("amount"))

            if _corregir_el_importe(entrada, viva[0], DE_LA_OFERTA_VIVA):
                salida["corregidas"].append({
                    "player_id": jugador,
                    "name": entrada.get("player_name"),
                    "antes": antes,
                    "ahora": viva[0],
                })

        salida["available"] = True

        return salida

    except Exception:                               # noqa: BLE001
        return salida


def antes_de_cerrar(libro, snapshot, yo, zona=None) -> dict:
    """
    Lo que se hace con la foto antes de cerrar las pujas de la vuelta: la
    marca de las retiradas y el importe de la oferta viva. Solo con el
    interruptor puesto. Forma fija. Nunca lanza.
    """

    salida = {"activa": activa(), "retiradas": None, "importes": None}

    try:
        if not salida["activa"]:
            return salida

        salida["retiradas"] = _limpio.marcar_las_retiradas(
            libro, snapshot, yo, zona=zona
        )
        salida["importes"] = el_importe_de_la_oferta_viva(
            libro, snapshot, yo, zona=zona
        )

    except Exception:                               # noqa: BLE001
        pass

    return salida


def _cancelar(entrada, por, cambios=None) -> None:
    if RESULTADO_DEL_LIBRO not in entrada:
        entrada[RESULTADO_DEL_LIBRO] = entrada.get("outcome")

    entrada["outcome"] = CANCELADA
    entrada["resolved_by"] = por
    # Una retirada no tiene «nos ganan por».
    entrada["margin"] = None

    for clave in ("winning_amount", "event_id"):
        if cambios and cambios.get(clave) is not None:
            entrada[clave] = cambios[clave]


def repasar_el_libro(libro, board, yo) -> dict:
    """
    Repasa las pujas ya resueltas del libro contra el tablon y la marca
    de la foto (reglas b, c y d de la cabecera). Escribe en el `libro`
    que recibe. No mira el interruptor (lo mira quien llama).

    `{"available", "canceladas": [...], "importes": [...]}`. Sin saber
    quienes somos no se cancela nada por el tablon (la marca de la foto
    si vale, con el tablon ya pasado ese reset). Las pujas a otro
    manager no se tocan. Forma fija. Nunca lanza.
    """

    salida = {"available": False, "canceladas": [], "importes": []}

    try:
        if not isinstance(libro, dict):
            return salida

        yo = _int(yo)
        mercados = _limpio._mercados(board)

        # HASTA DONDE LLEGA EL TABLON. La marca de la foto solo decide
        # si el tablon ya trae el evento de ese reset (o uno posterior)
        # y no lo sabe juzgar. Un tablon vacio (ilegible: la vuelta lo lee
        # como []) o que aun no publica el reset no sabe nada: la fila se
        # queda perdida y se vuelve a juzgar en la vuelta siguiente. Una
        # cancelada ya no se repasa, asi que cancelar antes de tiempo
        # seria para siempre.
        ultimo = max((f for f, _ev, _ops in mercados), default=None)

        for clave, entrada in (libro.get("bids") or {}).items():

            if not isinstance(entrada, dict):
                continue

            resultado = entrada.get("outcome")
            jugador = _int(entrada.get("player_id"))
            antes = _int(entrada.get("amount"))

            if resultado not in ("WON", "LOST"):
                continue

            # Una puja a otro manager no se mira: la puede rechazar el (no
            # es retirarla), y lo que `reconcile` le apunta al ganarse sale
            # de los eventos del Computer, que no dicen a quien se compro.
            if entrada.get("seller_user_id") is not None:
                continue

            if resultado == "WON":
                # Lo que se pago es lo que pujamos de verdad.
                if _corregir_el_importe(
                    entrada, entrada.get("winning_amount"), DEL_TABLON
                ):
                    salida["importes"].append({
                        "clave": clave,
                        "player_id": jugador,
                        "name": entrada.get("player_name"),
                        "antes": antes,
                        "ahora": entrada["amount"],
                    })
                continue

            veredicto = None
            reset = _limpio._reset(entrada)
            cubre = (
                reset is not None
                and ultimo is not None
                and ultimo >= reset - _limpio.TABLON_ANTES
            )

            if yo is not None and reset is not None and mercados:
                veredicto = _limpio.lo_que_dice_el_tablon(
                    _limpio._ops_del_reset(mercados, reset, jugador),
                    yo,
                    antes,
                )

            if veredicto is not None and veredicto[0] == "LOST":
                cambios = veredicto[1]

                if _corregir_el_importe(
                    entrada, cambios.get("amount"), DEL_TABLON
                ):
                    salida["importes"].append({
                        "clave": clave,
                        "player_id": jugador,
                        "name": entrada.get("player_name"),
                        "antes": antes,
                        "ahora": entrada["amount"],
                    })

                for campo in ("winning_amount", "margin", "event_id"):
                    if cambios.get(campo) is not None:
                        entrada[campo] = cambios[campo]

            elif veredicto is not None and veredicto[0] == CANCELADA:
                _cancelar(entrada, RETIRADA_POR_EL_TABLON, veredicto[1])
                salida["canceladas"].append({
                    "clave": clave,
                    "player_id": jugador,
                    "name": entrada.get("player_name"),
                    "por": RETIRADA_POR_EL_TABLON,
                })

            elif (
                veredicto is None
                and cubre
                and entrada.get(_limpio.MARCA_RETIRADA)
            ):
                _cancelar(entrada, RETIRADA_POR_LA_FOTO)
                salida["canceladas"].append({
                    "clave": clave,
                    "player_id": jugador,
                    "name": entrada.get("player_name"),
                    "por": RETIRADA_POR_LA_FOTO,
                })

        salida["available"] = True

        return salida

    except Exception:                               # noqa: BLE001
        return salida


def despues_de_cerrar(libro, board, yo) -> dict | None:
    """`repasar_el_libro` con el interruptor puesto; `None` quitado."""

    try:
        if not activa():
            return None

        return repasar_el_libro(libro, board, yo)

    except Exception:                               # noqa: BLE001
        return None


def las_canceladas(entradas) -> int | None:
    """
    Cuantas filas CANCELLED, para el resumen, con el interruptor puesto;
    `None` quitado (el resumen no lleva la clave). Nunca lanza.
    """

    try:
        if not activa():
            return None

        return sum(
            1 for e in entradas or []
            if isinstance(e, dict) and e.get("outcome") == CANCELADA
        )

    except Exception:                               # noqa: BLE001
        return None


# ============================================================
# 2. EL LIBRO DE POSICIONES
# ============================================================

def _nuestro_id(snapshot):
    try:
        return _int((((snapshot or {}).get("league") or {}).get("user")
                     or {}).get("id"))
    except Exception:                               # noqa: BLE001
        return None


def _la_plantilla(snapshot) -> dict:
    plantilla = {}

    for ficha in (snapshot or {}).get("my_team") or []:
        if isinstance(ficha, dict):
            pid = _int(ficha.get("id"))
            if pid:
                plantilla[pid] = ficha

    return plantilla


def compras_y_ventas(board, yo) -> tuple[dict, dict]:
    """
    Del tablon: `({jugador: [(epoch, importe, event_id, a_quien)]}`
    compradas, `{...}` vendidas)`, ordenadas por fecha y sin repetidas
    (el tablon trae a veces el mismo traspaso dos veces). Comprado:
    `market` o `transfer` con `to` nuestro. Vendido: `transfer` con
    `from` nuestro (`a_quien` None = el Computer). Nunca lanza.
    """

    compras, ventas = {}, {}

    try:
        eventos = (
            board.get("events") if isinstance(board, dict) else board
        ) or []

        vistas = set()

        for evento in eventos:

            if not isinstance(evento, dict):
                continue

            if evento.get("type") not in (None, "market", "transfer"):
                continue

            fecha = _int(evento.get("date"))

            if fecha is None:
                continue

            for op in evento.get("content") or []:

                if not isinstance(op, dict):
                    continue

                pid = _int(op.get("player"))
                importe = _int(op.get("amount"))

                if not pid or importe is None:
                    continue

                destino = op.get("to") if isinstance(op.get("to"), dict) else {}
                origen = op.get("from") if isinstance(op.get("from"), dict) else {}
                ident = evento.get("event_id") or evento.get("id")

                if _int(destino.get("id")) == yo:
                    firma = ("C", pid, fecha, importe)
                    if firma not in vistas:
                        vistas.add(firma)
                        compras.setdefault(pid, []).append(
                            (fecha, importe, ident, None)
                        )

                elif _int(origen.get("id")) == yo:
                    firma = ("V", pid, fecha, importe)
                    if firma not in vistas:
                        vistas.add(firma)
                        ventas.setdefault(pid, []).append(
                            (fecha, importe, ident, _int(destino.get("id")))
                        )

        for lista in list(compras.values()) + list(ventas.values()):
            lista.sort(key=lambda x: x[0])

    except Exception:                               # noqa: BLE001
        pass

    return compras, ventas


def _desde(posicion):
    """Desde cuando cuenta la posicion: lo primero de creada y abierta."""

    marcas = [
        m for m in (
            _instante(posicion.get("created_at")),
            _instante(posicion.get("opened_at")),
        )
        if m is not None
    ]

    return min(marcas).timestamp() if marcas else None


def _los_viajes(desde, compras, ventas):
    """
    `(primera_venta, entrada, viajes, recompra_sin_vender)` desde ese
    instante: la primera venta despues de `desde`, la compra de antes
    que la abrio (o `None`), los viajes completos de despues
    `[(compra, venta)]` y la ultima recompra sin venta (o `None`).
    """

    vendidas = [v for v in ventas if v[0] > desde]

    if not vendidas:
        return None, None, [], None

    primera = vendidas[0]
    entrada = None

    for c in compras:
        if desde <= c[0] < primera[0]:
            entrada = c

    viajes = []
    sin_vender = None
    corte = primera[0]

    while True:
        compra = next((c for c in compras if c[0] > corte), None)

        if compra is None:
            break

        venta = next((v for v in vendidas if v[0] > compra[0]), None)

        if venta is None:
            sin_vender = compra
            break

        viajes.append((compra, venta))
        corte = venta[0]

    return primera, entrada, viajes, sin_vender


def _ya_la_cubre(posiciones, pid, desde, hasta, salvo) -> bool:
    """
    Otra posicion del mismo jugador abierta en ese tramo. Una `LOST` no
    cuenta: esa puja no se gano, no cubre ninguna compra.
    """

    for p in posiciones:

        if p is salvo or not isinstance(p, dict):
            continue

        if _int(p.get("player_id")) != pid:
            continue

        if str(p.get("status") or "") == "LOST":
            continue

        cuando = _desde(p)

        if cuando is not None and desde - UN_DIA <= cuando <= hasta:
            return True

    return False


def _nueva(original, *, estado, compra, venta, ahora, plantilla=None):
    """Una posicion reconstruida del tablon (un viaje que el libro junto)."""

    entrada = compra[1]
    salida = venta[1] if venta else None
    beneficio = (salida - entrada) if (venta and entrada) else None

    actual = None
    latente = None
    if venta is None and plantilla is not None:
        actual = _int(plantilla.get("price"))
        latente = (actual - entrada) if (actual is not None and entrada) else None

    evento = {
        "type": "POSITION_RECONSTRUCTED",
        "at": ahora,
        "detail": (
            f"Reconstruida del tablon: comprado por {entrada} EUR el "
            f"{_iso(compra[0])}"
            + (f" y vendido por {salida} EUR el {_iso(venta[0])}."
               if venta else "; sigue en la plantilla.")
        ),
        "data": {
            "buy_event_id": compra[2],
            "sale_event_id": venta[2] if venta else None,
            "from_position": original.get("position_id"),
        },
    }

    return {
        "position_id": f"VIAJE-{_int(original.get('player_id'))}-{compra[0]}",
        "player_id": _int(original.get("player_id")),
        "player_name": original.get("player_name"),
        "strategy": original.get("strategy"),
        "origin": ORIGEN_DEL_TABLON,
        "status": estado,
        "offer_id": None,
        "seller_id": None,
        "seller": None,
        "bid_amount": entrada,
        "entry_price": entrada,
        "exit_price": salida,
        "exit_source": DEL_TABLON if venta else None,
        "sold_to": venta[3] if venta else None,
        "current_value": actual,
        "unrealized_profit": latente,
        "unrealized_roi_percent": _roi(latente, entrada),
        "opened_at": _iso(compra[0]),
        "closed_at": _iso(venta[0]) if venta else None,
        "realized_profit": beneficio,
        "realized_roi_percent": _roi(beneficio, entrada),
        "thesis_source": "RECONSTRUIDA_DEL_TABLON",
        "created_at": ahora,
        "updated_at": ahora,
        "events": [evento],
    }


def cerrar_las_vendidas(ledger, snapshot, board, *, ahora=None) -> dict:
    """
    Cierra las posiciones abiertas que el tablon da por vendidas (ver la
    cabecera, parte 2). Escribe en el `ledger` que recibe (lo guarda
    quien llama). No mira el interruptor (lo mira quien llama).

    `{"available", "cerradas", "viajes", "abiertas"}`. Sin plantilla
    (una vacia es una lectura rota: tenemos 15), sin saber quienes somos
    o sin tablon, no se toca nada. Forma fija. Nunca lanza.
    """

    salida = {"available": False, "cerradas": [], "viajes": [], "abiertas": []}

    try:
        if not isinstance(ledger, dict):
            return salida

        yo = _nuestro_id(snapshot)
        plantilla = _la_plantilla(snapshot)

        if yo is None or not plantilla:
            return salida

        compras, ventas = compras_y_ventas(board, yo)

        if not compras and not ventas:
            return salida

        ahora = ahora or datetime.now(timezone.utc).isoformat()
        posiciones = ledger.setdefault("positions", [])
        nuevas = []

        for p in list(posiciones):

            if not isinstance(p, dict):
                continue

            if str(p.get("status") or "") not in ABIERTAS:
                continue

            pid = _int(p.get("player_id"))
            desde = _desde(p)

            if not pid or desde is None:
                continue

            primera, entrada, viajes, sin_vender = _los_viajes(
                desde, compras.get(pid) or [], ventas.get(pid) or []
            )

            if primera is None:
                continue

            en_la_plantilla = pid in plantilla

            # FALTA UN EVENTO, NO SE TOCA. Las dos caras:
            #   - SIGUE EN LA PLANTILLA sin recompra en el tablon: cerrar
            #     seria inventar.
            #   - NO ESTA EN LA PLANTILLA y el tablon trae una recompra sin
            #     vender: la foto puede ser mas vieja que el tablon (la de
            #     la vuelta anterior, si fallo la descarga). Cerrar ahora
            #     dejaria la recompra sin abrir para siempre (una CLOSED
            #     no se repasa); se cierra en la vuelta en que la foto la
            #     confirme, o en la que el tablon traiga su venta.
            if en_la_plantilla and sin_vender is None:
                continue

            if not en_la_plantilla and sin_vender is not None:
                continue

            # LA PRIMERA VENTA CIERRA LA POSICION.
            if entrada is not None and _int(p.get("entry_price")) != entrada[1]:
                if ENTRADA_DEL_LIBRO not in p:
                    p[ENTRADA_DEL_LIBRO] = p.get("entry_price")
                p["entry_price"] = entrada[1]

            coste = _int(p.get("entry_price"))
            beneficio = (primera[1] - coste) if coste else None

            antes = p.get("status")
            p["status"] = CERRADA
            p["exit_price"] = primera[1]
            p["exit_source"] = DEL_TABLON
            p["sold_to"] = primera[3]
            p["closed_at"] = _iso(primera[0])
            p["realized_profit"] = beneficio
            p["realized_roi_percent"] = _roi(beneficio, coste)
            p["unrealized_profit"] = None
            p["unrealized_roi_percent"] = None
            p["updated_at"] = ahora
            p.setdefault("events", []).append({
                "type": "POSITION_CLOSED",
                "at": ahora,
                "detail": (
                    f"Vendido por {primera[1]} EUR el {_iso(primera[0])} "
                    f"(tablon). Beneficio realizado: {beneficio} EUR."
                ),
                "data": {
                    "sale_event_id": primera[2],
                    "exit_price": primera[1],
                    "entry_price": coste,
                    "sold_to": primera[3],
                    "from_status": antes,
                },
            })

            salida["cerradas"].append({
                "player_id": pid,
                "name": p.get("player_name"),
                "entry": coste,
                "exit": primera[1],
                "closed_at": p["closed_at"],
                "realized_profit": beneficio,
            })

            # LOS VIAJES QUE EL LIBRO HABIA JUNTADO EN ESTA.
            for compra, venta in viajes:

                ident = f"VIAJE-{pid}-{compra[0]}"

                if any(isinstance(x, dict) and x.get("position_id") == ident
                       for x in posiciones + nuevas):
                    continue

                if _ya_la_cubre(posiciones + nuevas, pid, compra[0], venta[0], p):
                    continue

                nueva = _nueva(p, estado=CERRADA, compra=compra, venta=venta,
                               ahora=ahora)
                nuevas.append(nueva)
                salida["viajes"].append({
                    "player_id": pid,
                    "name": p.get("player_name"),
                    "entry": compra[1],
                    "exit": venta[1],
                    "realized_profit": nueva["realized_profit"],
                })

            # Y LA RECOMPRA QUE SIGUE EN LA PLANTILLA, ABIERTA.
            if en_la_plantilla and sin_vender is not None:

                ident = f"VIAJE-{pid}-{sin_vender[0]}"
                hasta = (_instante(ahora) or datetime.now(timezone.utc)).timestamp()

                if not any(isinstance(x, dict) and x.get("position_id") == ident
                           for x in posiciones + nuevas) and not _ya_la_cubre(
                               posiciones + nuevas, pid, sin_vender[0], hasta, p):
                    nueva = _nueva(p, estado="OPEN_POSITION", compra=sin_vender,
                                   venta=None, ahora=ahora,
                                   plantilla=plantilla.get(pid))
                    nuevas.append(nueva)
                    salida["abiertas"].append({
                        "player_id": pid,
                        "name": p.get("player_name"),
                        "entry": sin_vender[1],
                    })

        posiciones.extend(nuevas)

        # LO REALIZADO, DE LAS CERRADAS.
        cerradas = [
            x for x in posiciones
            if isinstance(x, dict) and x.get("status") == CERRADA
        ]
        ledger["realized"] = {
            "closed_positions": len(cerradas),
            "profit_eur": int(sum(
                _int(x.get("realized_profit")) or 0 for x in cerradas
            )),
        }

        salida["available"] = True

        return salida

    except Exception:                               # noqa: BLE001
        return salida


def al_sincronizar_las_posiciones(ledger, snapshot, board=None,
                                  del_disco=False) -> dict | None:
    """
    El enganche de V10.5 (`sync_position_ledger_snapshot`): con el
    interruptor puesto, `cerrar_las_vendidas`; quitado, `None` y no se
    toca nada. Sin tablon, solo lee el de produccion si el libro tambien
    es el del disco (`del_disco`): a un libro de otra ruta no se le
    cruza el tablon de verdad. Nunca lanza.
    """

    try:
        if not activa():
            return None

        if board is None and del_disco:
            board = leer_el_tablon()

        return cerrar_las_vendidas(ledger, snapshot, board)

    except Exception:                               # noqa: BLE001
        return None
