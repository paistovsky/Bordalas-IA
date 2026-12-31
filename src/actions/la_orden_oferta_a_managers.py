"""
LA ORDEN OFERTA A MANAGERS (31/12/2026, V8). Nace APAGADA.

POR QUE EXISTE

    Los mejores refuerzos a nuestro alcance no los vende el Computer: los
    vende un manager. Suazo (defensa del Sevilla, 4,73 M) y Pape Gueye
    (medio del Villarreal, ~10 M) estan en la lista de Manzagool. Y nada
    de lo encendido puede comprarle a un manager:

      - `la_orden_del_gestor.correr` borra lo de los managers de la foto
        antes de decidir («La orden solo ficha del Computer»);
      - `decidir` se salta EN SILENCIO una linea de `fichar` que no esta en
        el mercado del Computer (punto (8) de la V7);
      - la puerta de la ronda (`BORDALAS_LA_PUERTA_A_PRECIO_DE_MERCADO`)
        se apago el 20/10 y elige ella, no el gestor.

    El dueño no quiere hacer ofertas a mano. Con esto, el gestor escribe la
    oferta en la orden y Pepe la hace, la vigila y la retira.

QUE HACE, ENCENDIDA

    1. LA LINEA CON VENDEDOR. Una linea de `fichar` puede llevar
       `"vendedor": <user_id del manager>` y, si se quiere,
       `"hasta": <fecha ISO>` (cuando se retira la oferta). Si ese jugador
       esta a la venta por ESE manager en el mercado de la foto de la
       vuelta, la orden le hace la oferta: `PUJAR` con `vendedor`, que
       `la_orden_del_gestor.ejecutar` manda como
       `write_client.place_bid(player_id, puja, seller_user_id=vendedor)`
       (`build_bid_request`: `"to": vendedor`), por el embudo de siempre
       (modo seguro, ensayo, la caja de la vuelta). Una escritura por
       jugador y vuelta como mucho; si ya hay una oferta nuestra viva a ese
       manager por ese jugador, igual o mayor, nada. Si la hay menor, se
       sube en dos vueltas (revision del 31/12): en esta se retira la vieja
       (`CANCELAR_PUJA`, SE_SUBE) y en la siguiente sale la nueva, si la
       caja la sigue pagando. Nunca `sustituye`: lo de «Biwenger no admite
       dos pujas por el mismo» esta medido para el Computer, no para un
       manager, y poner, retirar y volver a poner eran hasta tres
       escrituras (y la vieja perdida si fallaba la tercera).

    2. SI LA LINEA NO SE PUEDE CUMPLIR, UN NADA CON MOTIVO (punto (8) de
       la V7), en `guardia` y al principio de `motivo`:
         NO_ESTA_EN_EL_MERCADO  nadie lo vende;
         LO_VENDE_OTRO_MANAGER  lo vende otro manager, no el de la linea;
         LO_VENDE_EL_COMPUTER   lo vende el Computer (la linea tiene que ir
                                sin vendedor);
         LO_VENDE_UN_MANAGER    la linea es del Computer (sin vendedor) y lo
                                vende un manager (`vendedor_en_la_foto` dice
                                quien, para escribirlo).
       Nunca se deja una oferta esperando a un jugador que no esta a la
       venta: si la hay, se retira (ver 4).

    3. LA CAJA. Un manager puede aceptar en cualquier momento, no solo a
       las 07:00. Por eso la oferta solo sale si la paga la caja propia:

           puja <= saldo - todas las pujas y ofertas vivas - COLCHON

       Las vivas son las de la foto con la funcion del reloj del panel
       (`pujas_del_dueno.pujas_comprometidas`, con el tablon y la resta de
       la linea de credito, la mayor; como `el_motor_viejo_mira_el_plazo`),
       mas TODO lo que la orden puja al Computer en esta vuelta: `decidir`
       mira las lineas con vendedor DESPUES de todas las del Computer
       (revision del 31/12; antes, un PUJAR del Computer de una linea que
       venia detras no contaba, y con 7 M de saldo salian 4,9 M al manager
       y 5 M al Computer). Si se sube una oferta nuestra, la vieja se
       descuenta solo del tablon (la resta no se sabe si la lleva: se
       cuenta de mas, nunca de menos). El cobro de `vender_si_ficha` NO
       cuenta como credito (ni aqui ni en el cierre: `no_tiene_credito`).
       Sin saldo o sin saber las vivas, no sale (LA_CAJA_NO_LA_PAGA).

       LA VIVA SE VUELVE A MIRAR CADA VUELTA (revision del 31/12). Si la
       caja baja despues (una puja ganada a las 07:00, una puja de esta
       vuelta), la oferta viva que ya no paga la caja propia se retira
       (CANCELAR_PUJA, LA_CAJA_NO_LA_PAGA):

           su importe > saldo - (tablon - ella) - lo de esta vuelta - COLCHON

       Solo con el tablon, que sabe cuanto es ella (la resta no se sabe si
       la lleva y la retiraria de mas). Sin saldo o sin tablon, se queda:
       no se retira por no saber. Como para ponerla hace falta la misma
       cuenta con la mayor de las dos vias, lo que se pone no se retira en
       la vuelta siguiente si nada cambia.

       LA OFERTA VIVA YA CUENTA COMO PUJA VIVA. Biwenger pone nuestras
       ofertas a un manager en `market.offers`, con `from` = nosotros y
       `to` = el manager (medido el 23/08 con nuestra contraoferta a
       Pollo17; `bid_exposure_engine` ya guarda a quien se puja,
       `counterparty_id`). Y todas las cuentas de caja leen nuestras pujas
       de ahi sin mirar `to`: el tablon de la solvencia y del panel
       (`build_bid_exposure` -> `pujas_comprometidas` -> `solvency_clock`),
       la foto de la orden, de la ronda (y su NO_PISA) y del cierre
       (`la_orden_del_gestor.leer_la_foto`, `nuestras_pujas`). La de esta
       vuelta es un `PUJAR` de la orden, y la cuentan como cualquier otro
       la caja ve la orden (`las_pujas_de_la_vuelta`), la ronda NO_PISA
       (`la_hucha.lo_pujado_en`), la hucha, la mejora y el cierre
       (`lo_de_esta_vuelta`). Biwenger no tiene `status.committed`; si
       `maximumBid` la descuenta no se ha podido medir (ninguna oferta a un
       manager desde el 16/10): la regla de arriba no depende de eso, y la
       resta del panel solo puede contar de mas. Por eso no hace falta
       sumarla en ningun otro sitio. Lo comprueba la prueba.

    4. LA RETIRADA AUTOMATICA. La orden retira nuestra oferta viva a ese
       manager por ese jugador (`CANCELAR_PUJA`, como las de `no_pujar`)
       si:
         - faltan `HORAS_DE_LA_RETIRADA` (64) o menos para el primer partido
           de la proxima jornada (las horas del reloj de la orden, las de
           `la_proxima_jornada`, aplazados incluidos), o no se sabe
           (SIN_CALENDARIO): a menos de 64 h manda el cierre, y una oferta
           que se acepta sola le cambia la caja;
         - paso el `hasta`;
         - el jugador ya no esta a la venta por ese manager;
         - el fichaje cae lesionado, en duda o sancionado (el parte);
         - el vendedor esta en `sin_rescate` y su caja esta en rojo o no se
           sabe;
         - el jugador entra en `no_pujar`;
         - la caja propia ya no la paga (ver 3).
       Sin oferta viva, lo mismo es un NADA con el motivo.

       LAS QUE NADIE VIGILARIA (revision del 31/12, con el libro del
       punto 8). Una oferta a un manager no caduca sola a las 07:00 como
       una puja al Computer. Por eso tambien se retira cualquier oferta
       viva del libro (las que puso la orden), este o no su linea:
         - si su linea ya no esta en la orden valida (el gestor la borro o
           le quito el vendedor, que es la forma natural de pararla):
           YA_NO_ESTA_EN_LA_ORDEN, a cualquier hora;
         - si la orden deja de valer (caducada, mal escrita o que no se
           puede leer, SIN_ORDEN): LA_ORDEN_NO_VALE, las del libro y las
           de sus lineas con vendedor;
         - si se apaga la orden (`BORDALAS_LA_ORDEN_DEL_GESTOR` fuera) con
           este interruptor puesto: LA_ORDEN_APAGADA, las del libro.
       Las ofertas nuestras a un manager que no estan en el libro ni en
       una linea (las de la mano del dueño) no se tocan.

       LA MARCHA ATRAS. Quitado este interruptor, nada de esto corre (nace
       apagado y apagado es la base): las ofertas vivas se quedarian sin
       nadie que las retire. Antes de quitarlo, borrar de la orden las
       lineas con vendedor (o poner esos jugadores en `no_pujar`) y dejar
       pasar una vuelta: la orden retira sus ofertas. Lo dice el tablon.

    5. SIN RESCATES. La orden puede llevar `"sin_rescate": [user_id, ...]`
       (Pollo17 y Luismi_Haz: 14145555 y 14156489). A uno de esos no se le
       oferta si su saldo reconstruido es < 0 o no se sabe (SIN_RESCATE):
       comprarle un jugador con la caja en rojo es pagarle la jornada. La
       caja de los rivales es la del retrato de la competencia de la vuelta
       (`cycle["competitive_observer"]["rival_intelligence"]`, la que el
       panel cita como «Caja de los rivales»: `caja_de_la_liga`, desde el
       tablon). Solo se fia si nuestra propia caja reconstruida cuadra con
       el saldo de la API (`cash_check.ok`) y la del rival es
       RECONSTRUIDA; si no, «no se sabe». No pide nada a la red.

    6. LAS GUARDIAS DEL FICHAR, DONDE APLICAN. El parte del catalogo
       (lesionado, en duda o sancionado: no se oferta y la viva se retira;
       sin estado: no se pone ni se sube), el tope de `maximumBid`,
       `no_pujar`, la hucha (con su interruptor; sin credito de ventas) y
       EL RELOJ: la oferta solo vive a mas de 64 h, por encima de las 40 h
       de `HORAS_SIN_FICHAR`. Ganado, el jugador ya es de `fichar`:
       `protegidos` y `conservados` lo guardan como a cualquier fichaje.

    7. `validar` (el de la orden, con esto encendido) rechaza la orden con
       un `vendedor` que no sea un entero positivo (VENDEDOR_MAL_ESCRITO),
       un `hasta` que no sea una fecha ISO (HASTA_MAL_ESCRITO) o un
       `sin_rescate` que no sea una lista de enteros
       (SIN_RESCATE_MAL_ESCRITO), como rechaza un fichaje mal escrito.
       OJO (revision del 31/12): es la orden ENTERA la que deja de valer,
       como con FICHAJE_MAL_ESCRITO. Mientras, `proteger`, `conservar` y
       `no_pujar` tampoco valen (`protegidos`, `conservados` y `vetados`
       dan vacio) y la ronda, la rotacion o el parte podrian vender a uno
       de `proteger`. Se pidio asi («rechaza los malos») y se deja; lo
       dice el tablon para que el gestor revise esos campos al escribirlos.

    8. EL LIBRO DE LAS OFERTAS (revision del 31/12). Solo con el
       interruptor, la orden apunta en `LIBRO`
       (`data/trading/las_ofertas_a_managers.json`, en la cache del estado
       como el resto de `data/trading`) las ofertas que puso:

           {"puestas":    [{player_id, vendedor, importe, nombre, cuando,
                            offer_id}],
            "rechazadas": [{player_id, vendedor, importe, nombre, cuando}]}

       Cada vuelta se casa con la foto (`casar_el_libro`): una puesta que
       sigue viva se queda (con su `offer_id`); si el jugador ya es
       nuestro, se borra (ganada); si desaparecio sin que la retiraramos,
       el manager la rechazo (o caduco) y pasa a `rechazadas`. Una
       rechazada vale mientras ese manager siga vendiendo al jugador.
       Con una rechazada igual o mayor que la puja de la linea, no se
       vuelve a ofertar (NADA, LA_RECHAZO): antes se mandaba la misma
       oferta cada hora, 24 escrituras al dia y un aviso al rival cada
       vez. Para volver, el gestor sube la puja por encima. Lo que se
       retira con exito sale del libro (no es un rechazo). El libro solo
       se escribe si cambia. Sin el libro (cache perdida) se vuelve a
       empezar: la primera oferta sale y la rechazada se recuerda otra vez.

QUE NO HACE

    No elige a quien comprar ni cuanto pagar: lo escribe el gestor. No
    acepta ni contesta ofertas de managers (eso es Competitive V2). No mira
    lo que pide el manager: la oferta es la `puja` de la linea. No usa
    `hasta` en una linea sin vendedor. No escribe en la orden. En `data/`
    solo escribe su libro, y solo encendida.

APAGADO

    Ni se lee nada ni cambia nada: `la_orden_del_gestor` llama a `decidir`
    como siempre (sin `a_managers`), `validar` no mira los campos nuevos,
    la linea con vendedor se ignora como hoy (no esta en el mercado del
    Computer: nada, en silencio) y el libro ni se abre. Huella de
    `test_la_orden_oferta_a_managers_v1`, igual a la base de la V8.

NUNCA LANZA. El interruptor se lee aqui y solo aqui, al llamarse.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path


ENV = "BORDALAS_LA_ORDEN_OFERTA_A_MANAGERS"   # nace APAGADO

RAIZ = Path(__file__).parents[2]

# 8. EL LIBRO DE LAS OFERTAS (revision del 31/12/2026): solo se lee y se
# escribe con el interruptor. Las pruebas lo mandan a una carpeta temporal.
LIBRO = RAIZ / "data" / "trading" / "las_ofertas_a_managers.json"

# Desde cuantas horas al primer partido de la proxima jornada se retira la
# oferta (= el_cierre_de_la_jornada.HORAS_CIERRE): ahi manda el cierre.
HORAS_DE_LA_RETIRADA = 64

# Lo que tiene que quedar en caja despues de pagar la oferta entera, con
# todas las pujas vivas pagadas (= el_cierre_de_la_jornada.COLCHON_DEL_CIERRE).
COLCHON = 1_000_000

GUARDIA = "LA_ORDEN_OFERTA_A_MANAGERS"

# Los motivos (en `guardia` y al principio de `motivo`).
NO_ESTA_EN_EL_MERCADO = "NO_ESTA_EN_EL_MERCADO"
LO_VENDE_OTRO_MANAGER = "LO_VENDE_OTRO_MANAGER"
LO_VENDE_UN_MANAGER = "LO_VENDE_UN_MANAGER"
LO_VENDE_EL_COMPUTER = "LO_VENDE_EL_COMPUTER"
PASO_EL_HASTA = "PASO_EL_HASTA"
SIN_CALENDARIO = "SIN_CALENDARIO"
CERCA_DE_LA_JORNADA = "CERCA_DE_LA_JORNADA"
EL_PARTE_DEL_FICHAJE = "EL_PARTE_DEL_FICHAJE"     # = el de la orden
SIN_RESCATE = "SIN_RESCATE"
EN_NO_PUJAR = "EN_NO_PUJAR"
SUPERA_EL_TOPE = "SUPERA_EL_TOPE"
LA_CAJA_NO_LA_PAGA = "LA_CAJA_NO_LA_PAGA"
LA_ORDEN_NO_VALE = "LA_ORDEN_NO_VALE"
# Los de la revision del 31/12.
LA_RECHAZO = "LA_RECHAZO"                       # 8: ya nos la rechazo
SE_SUBE = "SE_SUBE"                             # 1: se retira para subirla
YA_NO_ESTA_EN_LA_ORDEN = "YA_NO_ESTA_EN_LA_ORDEN"   # 4: su linea se borro
LA_ORDEN_APAGADA = "LA_ORDEN_APAGADA"           # 4: la orden se apago

# Los de `validar`.
VENDEDOR_MAL_ESCRITO = "VENDEDOR_MAL_ESCRITO"
HASTA_MAL_ESCRITO = "HASTA_MAL_ESCRITO"
SIN_RESCATE_MAL_ESCRITO = "SIN_RESCATE_MAL_ESCRITO"


def activo() -> bool:
    """El interruptor, leido al llamarse. Nunca lanza."""
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in {
            "1", "true", "yes", "si", "sí", "on"}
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


def _dict(x) -> dict:
    return x if isinstance(x, dict) else {}


def _lista(x) -> list:
    return [e for e in x if isinstance(e, dict)] if isinstance(x, list) else []


def _id(x):
    """El id de `{"id": ...}` o de un numero suelto (como `_pid` de la orden)."""
    if isinstance(x, dict):
        return _int(x.get("id"))
    return _int(x)


def _un_entero_de_verdad(x) -> bool:
    return isinstance(x, int) and not isinstance(x, bool) and x > 0


def _euros(x) -> str:
    try:
        return f"{int(x):,}".replace(",", ".")
    except Exception:                               # noqa: BLE001
        return "?"


# ============================================================
# 7. LOS CAMPOS NUEVOS DE LA ORDEN
# ============================================================

def es_de_manager(linea) -> bool:
    """La linea de `fichar` lleva vendedor (puesto, aunque este mal)."""
    return isinstance(linea, dict) and linea.get("vendedor") is not None


def validar(orden) -> str | None:
    """
    None si los campos nuevos estan bien escritos (o no estan); si no, el
    motivo. Solo lo llama `la_orden_del_gestor.validar`, y solo encendido.
    Nunca lanza: con basura que no es suya, None (de eso se ocupa el
    `validar` de la orden).
    """
    try:
        if not isinstance(orden, dict):
            return None
        for f in orden.get("fichar") or []:
            if not isinstance(f, dict):
                continue
            if "vendedor" in f and not _un_entero_de_verdad(f.get("vendedor")):
                return VENDEDOR_MAL_ESCRITO
            if "hasta" in f:
                from src.actions.la_orden_del_gestor import _cuando

                if not isinstance(f.get("hasta"), str) or _cuando(f.get("hasta")) is None:
                    return HASTA_MAL_ESCRITO
        if "sin_rescate" in orden:
            lista = orden.get("sin_rescate")
            if not isinstance(lista, list) or not all(_un_entero_de_verdad(u) for u in lista):
                return SIN_RESCATE_MAL_ESCRITO
        return None
    except Exception:                               # noqa: BLE001
        return None


def no_tiene_credito(linea) -> bool:
    """
    3. EL COBRO DE `vender_si_ficha` NO ES CREDITO para una oferta a un
    manager: True si esta encendido y la linea lleva vendedor. Lo miran el
    credito del cierre (`la_orden_del_gestor.el_credito_de_sus_ventas`) y
    el de la caja ve la orden (`la_caja_ve_la_orden.el_credito`). Apagado,
    False: el credito de siempre. Nunca lanza.
    """
    try:
        return activo() and es_de_manager(linea)
    except Exception:                               # noqa: BLE001
        return False


# ============================================================
# DE LA VUELTA A LO QUE `decidir` NECESITA
# ============================================================

def las_ofertas_a_managers(snapshot, yo) -> dict:
    """
    `{player_id: [{"offer_id", "amount", "vendedor"}]}`: nuestras ofertas
    vivas a un manager en `market.offers` (`from` nosotros, `to` un
    manager, viva, de compra, por UN jugador que no es nuestro). Las del
    Computer (`to` vacio) no van: no son de esta pieza. Nunca lanza.

    VIVA = LA DEL TABLON (revision del 31/12): los estados de
    `bid_exposure_engine.ACTIVE_BID_STATUS` ('waiting', 'pending' y sin
    estado). Con solo 'waiting', una oferta 'pending' contaba en la caja
    (el tablon) pero aqui no se veia y se mandaba otra.
    """
    salida = {}
    try:
        from src.analysis.bid_exposure_engine import ACTIVE_BID_STATUS

        foto = _dict(snapshot)
        mios = {_id(j) for j in foto.get("my_team") or [] if _id(j) is not None}
        for o in (_dict(foto.get("market")).get("offers") or []):
            if not isinstance(o, dict) or yo is None or _id(o.get("from")) != yo:
                continue
            if str(o.get("status") or "").lower() not in ACTIVE_BID_STATUS:
                continue
            if str(o.get("type") or "purchase").lower() == "counteroffer":
                continue
            vendedor = _id(o.get("to"))
            jugadores = o.get("requestedPlayers") or []
            if vendedor is None or len(jugadores) != 1:
                continue
            pid = _id(jugadores[0])
            importe = _int(o.get("amount"), 0) or 0
            if pid is None or pid in mios or importe <= 0:
                continue
            salida.setdefault(pid, []).append({
                "offer_id": _int(o.get("id")), "amount": importe, "vendedor": vendedor,
            })
    except Exception:                               # noqa: BLE001
        return {}
    return salida


def las_cajas_de_los_rivales(cycle) -> dict:
    """
    5. `{user_id: saldo}` de la caja reconstruida de los rivales, la del
    retrato de la competencia de la vuelta. Vacio si no hay dato fiable:
    sin retrato, sin `cash_check.ok` (nuestra propia caja reconstruida no
    cuadra con la API, o no se pudo mirar) o un rival sin caja
    RECONSTRUIDA. No pide nada a la red. Nunca lanza.
    """
    try:
        retrato = _dict(_dict(_dict(cycle).get("competitive_observer")).get("rival_intelligence"))
        if _dict(retrato.get("cash_check")).get("ok") is not True:
            return {}
        cajas = {}
        for m in _lista(retrato.get("managers")):
            uid = _int(m.get("user_id"))
            saldo = m.get("balance")
            if (uid is None or m.get("cash_source") != "RECONSTRUIDA"
                    or not isinstance(saldo, (int, float)) or isinstance(saldo, bool)
                    or saldo != saldo):
                continue
            cajas[uid] = int(saldo)
        return cajas
    except Exception:                               # noqa: BLE001
        return {}


def las_pujas_vivas(snapshot) -> dict:
    """
    3. Lo comprometido en pujas y ofertas vivas de la foto, con la funcion
    del reloj del panel (`pujas_del_dueno.pujas_comprometidas`) y dos de
    sus tres vias, el tablon y la resta de la linea de credito (como
    `el_motor_viejo_mira_el_plazo.las_pujas_vivas`; la tercera necesita la
    foto anterior del disco). `{"tablon", "resta", "committed", "source",
    "available"}`: el tablon y la resta, None si esa via no mide. Nunca
    lanza.
    """
    try:
        from src.analysis.bid_exposure_engine import build_bid_exposure
        from src.analysis.pujas_del_dueno import (
            RESTA, TABLON, pujas_comprometidas, valor_de_plantilla,
        )

        foto = _dict(snapshot)
        estado = _dict(_dict(foto.get("market")).get("status"))
        pujas = pujas_comprometidas(
            exposicion=build_bid_exposure(foto),
            balance=estado.get("balance"),
            maximum_bid=estado.get("maximumBid"),
            valor_plantilla=valor_de_plantilla(foto.get("my_team")),
        )
        vias = _dict(pujas.get("sources"))

        def _via(nombre):
            v = _dict(vias.get(nombre))
            return max(0, _int(v.get("committed"), 0) or 0) if v.get("available") else None

        return {
            "tablon": _via(TABLON), "resta": _via(RESTA),
            "committed": max(0, _int(pujas.get("committed"), 0) or 0),
            "source": pujas.get("source"),
            "available": bool(pujas.get("available")),
        }
    except Exception as error:                      # noqa: BLE001
        return {"tablon": None, "resta": None, "committed": 0, "source": None,
                "available": False, "error": f"{type(error).__name__}: {error}"}


# ============================================================
# 8. EL LIBRO DE LAS OFERTAS (revision del 31/12/2026)
# ============================================================

def _libro_vacio() -> dict:
    return {"puestas": [], "rechazadas": []}


def _la_fila(x, *campos) -> dict | None:
    """Una fila del libro con `player_id` y `vendedor` enteros, o None."""
    if not isinstance(x, dict):
        return None
    pid, vendedor = _int(x.get("player_id")), _int(x.get("vendedor"))
    if pid is None or vendedor is None:
        return None
    fila = {"player_id": pid, "vendedor": vendedor,
            "importe": max(0, _int(x.get("importe"), 0) or 0),
            "nombre": x.get("nombre") if isinstance(x.get("nombre"), str) else None,
            "cuando": x.get("cuando") if isinstance(x.get("cuando"), str) else None}
    for c in campos:
        fila[c] = _int(x.get(c))
    return fila


def el_libro(x) -> dict:
    """El libro bien formado (lo que no se entiende, fuera). Nunca lanza."""
    try:
        x = _dict(x)
        libro = _libro_vacio()
        for f in x.get("puestas") or []:
            fila = _la_fila(f, "offer_id")
            if fila is not None:
                libro["puestas"].append(fila)
        for f in x.get("rechazadas") or []:
            fila = _la_fila(f)
            if fila is not None:
                libro["rechazadas"].append(fila)
        return libro
    except Exception:                               # noqa: BLE001
        return _libro_vacio()


def leer_el_libro(ruta=None) -> dict:
    """
    El libro del disco (`LIBRO`, leido al llamarse). Si no existe, vacio
    y sin abrir nada; si no se entiende, vacio. Solo se llama encendida.
    Nunca lanza.
    """
    try:
        ruta = Path(LIBRO if ruta is None else ruta)
        if not ruta.exists():
            return _libro_vacio()
        return el_libro(json.loads(ruta.read_text(encoding="utf-8")))
    except Exception:                               # noqa: BLE001
        return _libro_vacio()


def guardar_el_libro(libro, antes, ruta=None) -> str | None:
    """
    Escribe el libro si cambio respecto de `antes` (de una vez: a un
    `.tmp` y `os.replace`). None si fue bien o no hacia falta; si no, el
    error. Solo se llama encendida. Nunca lanza.
    """
    try:
        libro, antes = el_libro(libro), el_libro(antes)
        if libro == antes:
            return None
        ruta = Path(LIBRO if ruta is None else ruta)
        ruta.parent.mkdir(parents=True, exist_ok=True)
        tmp = ruta.with_name(ruta.name + ".tmp")
        tmp.write_text(json.dumps(libro, indent=2, ensure_ascii=False) + "\n",
                       encoding="utf-8")
        os.replace(tmp, ruta)
        return None
    except Exception as error:                      # noqa: BLE001
        return f"{type(error).__name__}: {error}"


def casar_el_libro(libro, snapshot, yo, ahora=None) -> dict:
    """
    El libro con la foto de la vuelta. Pura. Nunca lanza.

      - una puesta viva en la foto (nuestra, a ese manager, por ese
        jugador) se queda, con el `offer_id` y el importe de la foto;
      - si el jugador ya es nuestro, se borra (la gano);
      - si no esta viva y no la retiramos nosotros (eso ya la borro
        `apuntar_lo_hecho`), el manager la rechazo o caduco: pasa a
        `rechazadas` (la mayor por jugador y manager);
      - una rechazada vale mientras ese manager siga vendiendo al jugador
        (si deja de venderlo y lo vuelve a poner, es otra venta).

    Sin saber quien somos, o con una foto sin `market.offers`, no se toca
    nada: no se apunta un rechazo por no ver.
    """
    libro = el_libro(libro)
    try:
        foto = _dict(snapshot)
        mercado = _dict(foto.get("market"))
        if yo is None or not isinstance(mercado.get("offers"), list):
            return libro
        vivas = las_ofertas_a_managers(foto, yo)
        mios = {_id(j) for j in foto.get("my_team") or [] if _id(j) is not None}
        vende = {}
        for venta in mercado.get("sales") or []:
            if not isinstance(venta, dict) or venta.get("user") is None:
                continue
            pid, quien = _id(venta.get("player")), _id(venta.get("user"))
            if pid is not None and quien is not None and quien != yo:
                vende[pid] = quien
        cuando = ahora.isoformat() if isinstance(ahora, datetime) else None

        rechazadas = {(r["player_id"], r["vendedor"]): r for r in libro["rechazadas"]}
        puestas = []
        for p in libro["puestas"]:
            pid, vendedor = p["player_id"], p["vendedor"]
            if pid in mios:
                continue
            suyas = [o for o in vivas.get(pid) or [] if o.get("vendedor") == vendedor]
            if suyas:
                o = max(suyas, key=lambda o: _int(o.get("amount"), 0) or 0)
                puestas.append({**p, "offer_id": _int(o.get("offer_id")),
                                "importe": _int(o.get("amount"), 0) or p["importe"]})
                continue
            ya = rechazadas.get((pid, vendedor))
            if ya is None or p["importe"] > ya["importe"]:
                rechazadas[(pid, vendedor)] = {
                    "player_id": pid, "vendedor": vendedor, "importe": p["importe"],
                    "nombre": p.get("nombre"), "cuando": cuando or p.get("cuando"),
                }
        return {
            "puestas": puestas,
            "rechazadas": [r for (pid, vendedor), r in rechazadas.items()
                           if pid not in mios and vende.get(pid) == vendedor],
        }
    except Exception:                               # noqa: BLE001
        return libro


def apuntar_lo_hecho(libro, hechas, ahora=None) -> dict:
    """
    El libro despues de las escrituras de la vuelta (`hechas` de
    `la_orden_del_gestor.ejecutar`). Solo cuenta lo enviado con exito:

      - un `PUJAR` con `vendedor` es una puesta (sin `offer_id`: lo da la
        foto de la vuelta siguiente);
      - un `CANCELAR_PUJA` borra la puesta de ese `offer_id` o, si lleva
        `vendedor`, la de ese jugador y manager: retirada por nosotros, no
        rechazada.

    Pura. Nunca lanza.
    """
    libro = el_libro(libro)
    try:
        cuando = ahora.isoformat() if isinstance(ahora, datetime) else None
        for h in hechas or []:
            if not (isinstance(h, dict) and h.get("enviada") and h.get("exito")):
                continue
            pid, vendedor = _int(h.get("player_id")), _int(h.get("vendedor"))
            if h.get("accion") == "PUJAR" and pid is not None and vendedor is not None:
                libro["puestas"] = [p for p in libro["puestas"]
                                    if (p["player_id"], p["vendedor"]) != (pid, vendedor)]
                libro["puestas"].append({
                    "player_id": pid, "vendedor": vendedor,
                    "importe": max(0, _int(h.get("importe"), 0) or 0),
                    "nombre": h.get("nombre") if isinstance(h.get("nombre"), str) else None,
                    "cuando": cuando, "offer_id": None,
                })
            elif h.get("accion") == "CANCELAR_PUJA":
                oid = _int(h.get("offer_id"))
                libro["puestas"] = [
                    p for p in libro["puestas"]
                    if not ((oid is not None and p.get("offer_id") == oid)
                            or (vendedor is not None
                                and (p["player_id"], p["vendedor"]) == (pid, vendedor)))
                ]
        return libro
    except Exception:                               # noqa: BLE001
        return libro


def el_libro_de_la_vuelta(cycle, ahora=None, ruta=None) -> dict:
    """`{"leido", "libro"}`: el del disco y el casado con la foto de la
    vuelta. Solo se llama encendida. Nunca lanza."""
    try:
        snapshot = _dict(_dict(cycle).get("snapshot"))
        yo = _id(_dict(snapshot.get("league")).get("user"))
        leido = leer_el_libro(ruta)
        return {"leido": leido, "libro": casar_el_libro(leido, snapshot, yo, ahora)}
    except Exception:                               # noqa: BLE001
        return {"leido": _libro_vacio(), "libro": _libro_vacio()}


def cerrar_el_libro(a_managers, hechas, ahora=None, ruta=None) -> str | None:
    """
    Al final de la vuelta (encendida): apunta lo hecho en el libro casado
    y lo guarda si cambio respecto del leido. None o el error. Nunca lanza.
    """
    try:
        a = _dict(a_managers)
        libro = apuntar_lo_hecho(a.get("libro"), hechas, ahora)
        return guardar_el_libro(libro, a.get("libro_leido"), ruta)
    except Exception as error:                      # noqa: BLE001
        return f"{type(error).__name__}: {error}"


def lo_de_la_vuelta(cycle, orden, de_managers, ahora=None) -> dict:
    """
    Lo que `la_orden_del_gestor.correr` le pasa a `decidir` como
    `a_managers` (solo encendido):

        de_managers  {player_id: {"precio", "vendedor"}} de la foto
        ofertas      `las_ofertas_a_managers`
        sin_rescate  {user_id} de la orden
        cajas        `las_cajas_de_los_rivales` ({} = no se sabe)
        vivas        `las_pujas_vivas`
        libro        el libro casado con la foto (8)
        libro_leido  el del disco (para no escribirlo si no cambia)

    Nunca lanza.
    """
    salida = {"de_managers": {}, "ofertas": {}, "sin_rescate": set(), "cajas": {},
              "vivas": {"tablon": None, "resta": None, "committed": 0,
                        "source": None, "available": False},
              "libro": _libro_vacio(), "libro_leido": _libro_vacio()}
    try:
        snapshot = _dict(_dict(cycle).get("snapshot"))
        yo = _id(_dict(snapshot.get("league")).get("user"))
        salida["de_managers"] = {
            _int(p): dict(v) for p, v in _dict(de_managers).items()
            if _int(p) is not None and isinstance(v, dict)
        }
        salida["ofertas"] = las_ofertas_a_managers(snapshot, yo)
        lista = _dict(orden).get("sin_rescate")
        salida["sin_rescate"] = {
            u for u in (lista if isinstance(lista, list) else []) if _un_entero_de_verdad(u)
        }
        salida["cajas"] = las_cajas_de_los_rivales(cycle)
        salida["vivas"] = las_pujas_vivas(snapshot)
        libro = el_libro_de_la_vuelta(cycle, ahora)
        salida["libro"], salida["libro_leido"] = libro["libro"], libro["leido"]
    except Exception:                               # noqa: BLE001
        pass
    return salida


def el_resumen(a_managers) -> dict:
    """Lo que la salida de `correr` dice de esta pieza (solo encendida)."""
    try:
        a = _dict(a_managers)
        vivas = _dict(a.get("vivas"))
        libro = el_libro(a.get("libro"))
        return {
            "activa": True,
            "cajas_de_los_rivales": "FIABLES" if a.get("cajas") else "NO_SE_SABE",
            "ofertas_vivas": sorted(_dict(a.get("ofertas"))),
            "comprometido": vivas.get("committed"),
            "fuente": vivas.get("source"),
            "libro": {"puestas": len(libro["puestas"]),
                      "rechazadas": len(libro["rechazadas"])},
        }
    except Exception:                               # noqa: BLE001
        return {"activa": True}


# ============================================================
# 2. LA LINEA DEL COMPUTER QUE NO ESTA EN SU MERCADO
# ============================================================

def fuera_del_mercado(linea, pid, a_managers) -> dict:
    """
    El NADA de una linea sin vendedor cuyo jugador no vende el Computer:
    LO_VENDE_UN_MANAGER (con quien, `vendedor_en_la_foto`) o
    NO_ESTA_EN_EL_MERCADO. Nunca lanza.
    """
    nombre = _dict(linea).get("nombre")
    try:
        venta = _dict(_dict(_dict(a_managers).get("de_managers")).get(pid))
        if venta:
            quien = _int(venta.get("vendedor"))
            return {
                "accion": "NADA", "player_id": pid, "nombre": nombre,
                "guardia": LO_VENDE_UN_MANAGER, "vendedor_en_la_foto": quien,
                "pide": _int(venta.get("precio")),
                "motivo": (
                    f"{LO_VENDE_UN_MANAGER}: no lo vende el Computer, lo vende el "
                    f"manager {quien}; la linea no tiene vendedor y no se le oferta"
                ),
            }
    except Exception:                               # noqa: BLE001
        pass
    return {
        "accion": "NADA", "player_id": pid, "nombre": nombre,
        "guardia": NO_ESTA_EN_EL_MERCADO,
        "motivo": f"{NO_ESTA_EN_EL_MERCADO}: nadie lo vende",
    }


# ============================================================
# 1-6. LA LINEA CON VENDEDOR
# ============================================================

def _la_nada(pid, nombre, vendedor, guardia, texto, **extra) -> dict:
    return {"accion": "NADA", "player_id": pid, "nombre": nombre, "vendedor": vendedor,
            "guardia": guardia, "motivo": f"{guardia}: {texto}", **extra}


def _por_que_no(linea, pid, vendedor, *, a_managers, mercado, ahora, horas_jornada,
                estados, no_pujar):
    """(guardia, texto) por el que la oferta no puede estar viva, o None."""
    from src.actions.la_orden_del_gestor import NO_SE_FICHA, _cuando

    venta = _dict(_dict(a_managers.get("de_managers")).get(pid))
    if not venta or _int(venta.get("vendedor")) != vendedor:
        if pid in (mercado or {}):
            return LO_VENDE_EL_COMPUTER, (
                f"no lo vende el manager {vendedor}, lo vende el Computer (la "
                "linea tiene que ir sin vendedor)")
        if venta:
            return LO_VENDE_OTRO_MANAGER, (
                f"no lo vende el manager {vendedor}, lo vende el {_int(venta.get('vendedor'))}")
        return NO_ESTA_EN_EL_MERCADO, f"nadie lo vende (el manager {vendedor} tampoco)"

    if isinstance(ahora, datetime) and ahora.tzinfo is None:
        ahora = ahora.replace(tzinfo=timezone.utc)
    hasta = _cuando(linea.get("hasta")) if linea.get("hasta") is not None else None
    if linea.get("hasta") is not None and (
            hasta is None or not isinstance(ahora, datetime) or ahora >= hasta):
        return PASO_EL_HASTA, f"la oferta era hasta {linea.get('hasta')}"

    if horas_jornada is None or isinstance(horas_jornada, bool):
        return SIN_CALENDARIO, (
            "sin calendario no se sabe cuanto falta para la jornada: no se deja una "
            "oferta que el manager puede aceptar en cualquier momento")
    if float(horas_jornada) <= HORAS_DE_LA_RETIRADA:
        return CERCA_DE_LA_JORNADA, (
            f"la jornada empieza en {float(horas_jornada):.1f} h ({HORAS_DE_LA_RETIRADA} o "
            "menos): manda el cierre y la oferta se retira")

    if estados is not None:
        parte = str(estados.get(pid) or "").strip().lower()
        if parte in NO_SE_FICHA:
            return EL_PARTE_DEL_FICHAJE, f"el fichaje esta '{parte}' en el catalogo"

    if vendedor in a_managers.get("sin_rescate", set()):
        caja = _dict(a_managers.get("cajas")).get(vendedor)
        if caja is None:
            return SIN_RESCATE, (
                f"el manager {vendedor} esta en sin_rescate y no se sabe su caja")
        if caja < 0:
            return SIN_RESCATE, (
                f"el manager {vendedor} esta en sin_rescate y tiene la caja en rojo "
                f"({_euros(caja)}): comprarle es pagarle la jornada")

    if pid in (no_pujar or set()):
        return EN_NO_PUJAR, "esta en no_pujar"

    return None


def la_linea(linea, *, a_managers, mercado, saldo, maximo_de_puja, ahora,
             horas_jornada, estados, acciones, no_pujar=frozenset()) -> list:
    """
    Lo que toca en esta vuelta con una linea de `fichar` con vendedor:
    `[]` (nada), `[NADA]`, `[CANCELAR_PUJA]` o `[PUJAR]` con `vendedor`
    (la hucha la mira `decidir` despues). Nunca `sustituye`: subir una
    oferta es retirarla en esta vuelta (SE_SUBE, con `puja_nueva`) y
    ponerla en la siguiente. `acciones` son las que la orden ya decidio en
    esta vuelta: `decidir` mira las lineas con vendedor despues de todas
    las del Computer, asi que lo pujado al Computer en la vuelta cuenta
    entero en la caja. Pura. Nunca lanza: con basura, `[]`.
    """
    try:
        a_managers = _dict(a_managers)
        pid = _int(linea.get("player_id"))
        puja = _int(linea.get("puja"))
        vendedor = _int(linea.get("vendedor"))
        nombre = linea.get("nombre")
        if pid is None or puja is None or puja <= 0 or vendedor is None:
            return []

        # Nuestra oferta viva a ESE manager por ese jugador (la mayor).
        suyas = [o for o in _dict(a_managers.get("ofertas")).get(pid) or []
                 if _int(o.get("vendedor")) == vendedor]
        ya = max(suyas, key=lambda o: _int(o.get("amount"), 0) or 0) if suyas else None
        ya_offer = _int((ya or {}).get("offer_id"))
        ya_importe = _int((ya or {}).get("amount"), 0) or 0

        def _retirar(guardia, texto, **extra):
            return [{
                "accion": "CANCELAR_PUJA", "player_id": pid, "nombre": nombre,
                "offer_id": ya_offer, "vendedor": vendedor, "guardia": guardia,
                "motivo": f"{guardia}: {texto}; se retira la oferta viva ({_euros(ya_importe)})",
                **extra,
            }]

        # 4. LA RETIRADA AUTOMATICA (y el NADA si no hay nada que retirar).
        no = _por_que_no(linea, pid, vendedor, a_managers=a_managers, mercado=mercado,
                         ahora=ahora, horas_jornada=horas_jornada, estados=estados,
                         no_pujar=no_pujar)
        if no is not None:
            guardia, texto = no
            if ya_offer:
                return _retirar(guardia, texto)
            return [_la_nada(pid, nombre, vendedor, guardia, texto)]

        # 3. LA CAJA: lo que ya esta vivo y lo de esta vuelta.
        vivas = _dict(a_managers.get("vivas"))
        tablon, resta = vivas.get("tablon"), vivas.get("resta")
        pujado_aqui = sum(
            (_int(x.get("importe"), 0) or 0)
            - (_int(_dict(x.get("sustituye")).get("amount"), 0) or 0)
            for x in acciones or [] if isinstance(x, dict) and x.get("accion") == "PUJAR")

        # 3. LA VIVA SE VUELVE A MIRAR (revision del 31/12): si la caja
        # propia ya no la paga, se retira. Solo con el tablon (sabe cuanto
        # es ella); sin saldo o sin tablon, se queda.
        if ya_offer and saldo is not None and tablon is not None:
            libre_viva = saldo - max(0, tablon - ya_importe) - pujado_aqui - COLCHON
            if ya_importe > libre_viva:
                return _retirar(
                    LA_CAJA_NO_LA_PAGA,
                    f"saldo {_euros(saldo)} - las demas pujas vivas "
                    f"{_euros(max(0, tablon - ya_importe) + pujado_aqui)} - colchon "
                    f"{_euros(COLCHON)} = {_euros(libre_viva)}, menos que la oferta viva "
                    "(el manager puede aceptarla en cualquier momento)",
                    libre=libre_viva)

        # 1. Ya hay una oferta nuestra igual o mayor: nada.
        if ya and ya_importe >= puja:
            return []

        # 8. YA NOS LA RECHAZO (revision del 31/12): con una rechazada igual
        # o mayor, no se vuelve a mandar cada hora la misma oferta.
        rechazada = max(
            (r["importe"] for r in el_libro(a_managers.get("libro"))["rechazadas"]
             if (r["player_id"], r["vendedor"]) == (pid, vendedor)),
            default=None)
        if rechazada is not None and rechazada >= puja:
            return [_la_nada(pid, nombre, vendedor, LA_RECHAZO,
                             f"el manager {vendedor} ya rechazo (o dejo caducar) una oferta "
                             f"nuestra de {_euros(rechazada)}: no se le vuelve a mandar "
                             f"{_euros(puja)}; para volver, sube la puja por encima",
                             rechazada=rechazada)]

        # 6. EL PARTE: sin estado, no se pone ni se sube (la viva se queda).
        if estados is not None:
            from src.actions.la_orden_del_gestor import SANOS

            parte = str(estados.get(pid) or "").strip().lower()
            if parte not in SANOS:
                return [_la_nada(pid, nombre, vendedor, EL_PARTE_DEL_FICHAJE,
                                 "el fichaje no tiene estado en el catalogo: no se pone "
                                 "ni se sube la oferta (la viva se queda)",
                                 estado_del_fichaje=parte or None)]

        # 6. EL TOPE de `maximumBid` (con la viva que se sustituye dentro).
        tope = None if maximo_de_puja is None else maximo_de_puja + ya_importe
        if tope is not None and puja > tope:
            return [_la_nada(pid, nombre, vendedor, SUPERA_EL_TOPE,
                             f"la oferta {_euros(puja)} supera el tope {_euros(tope)}")]

        # 3. LA CAJA de la nueva: la paga la caja propia, con todas las vivas
        # (la que se sube, fuera del tablon) y el colchon.
        de_la_foto = [x for x in (
            None if tablon is None else max(0, tablon - ya_importe),
            resta,
        ) if x is not None]
        if saldo is None or not de_la_foto:
            return [_la_nada(pid, nombre, vendedor, LA_CAJA_NO_LA_PAGA,
                             "sin saldo o sin saber las pujas vivas no se oferta")]
        libre = saldo - max(de_la_foto) - pujado_aqui - COLCHON
        if puja > libre:
            return [_la_nada(
                pid, nombre, vendedor, LA_CAJA_NO_LA_PAGA,
                f"saldo {_euros(saldo)} - pujas vivas {_euros(max(de_la_foto) + pujado_aqui)} - "
                f"colchon {_euros(COLCHON)} = {_euros(libre)}, menos que la oferta "
                f"{_euros(puja)} (el manager puede aceptar en cualquier momento)",
                libre=libre)]

        # 1. SUBIR (revision del 31/12): primero se retira la vieja; la nueva,
        # en la vuelta siguiente. Una escritura por jugador y vuelta.
        if ya_offer:
            return _retirar(
                SE_SUBE,
                f"la linea sube la oferta a {_euros(puja)}: se retira la viva en esta "
                "vuelta y la nueva sale en la siguiente si la caja la sigue pagando "
                "(una escritura por jugador y vuelta)",
                puja_nueva=puja, importe_viejo=ya_importe)

        return [{
            "accion": "PUJAR", "player_id": pid, "nombre": nombre, "importe": puja,
            "sustituye": None, "vendedor": vendedor, "guardia": GUARDIA,
        }]
    except Exception:                               # noqa: BLE001
        return []


# ============================================================
# 4. LAS QUE NADIE VIGILARIA: SU LINEA SE BORRO, LA ORDEN NO VALE O SE APAGO
# ============================================================

def _las_lineas_con_vendedor(orden) -> dict:
    """`{(player_id, vendedor): linea}` de las lineas de `fichar` con un
    vendedor bien escrito. Nunca lanza."""
    salida = {}
    try:
        for f in (_dict(orden).get("fichar") or []):
            if not isinstance(f, dict):
                continue
            pid, vendedor = _int(f.get("player_id")), f.get("vendedor")
            if pid is not None and _un_entero_de_verdad(vendedor):
                salida.setdefault((pid, vendedor), f)
    except Exception:                               # noqa: BLE001
        return {}
    return salida


def _cancelar(pid, nombre, oferta, vendedor, guardia, texto) -> dict:
    return {
        "accion": "CANCELAR_PUJA", "player_id": pid, "nombre": nombre,
        "offer_id": _int(oferta.get("offer_id")), "vendedor": vendedor, "guardia": guardia,
        "motivo": f"{guardia}: {texto}; se retira la oferta viva ({_euros(oferta.get('amount'))})",
    }


def las_huerfanas(orden, a_managers) -> list:
    """
    4. Con la orden valida: `CANCELAR_PUJA` de las ofertas vivas del libro
    (las que puso la orden) cuya linea ya no esta en `fichar` con ese
    vendedor: el gestor la borro (o le quito el vendedor) para pararla.
    YA_NO_ESTA_EN_LA_ORDEN, a cualquier hora. Las nuestras que no estan en
    el libro no se tocan. Pura. Nunca lanza.
    """
    try:
        a = _dict(a_managers)
        lineas = _las_lineas_con_vendedor(orden)
        ofertas = _dict(a.get("ofertas"))
        acciones, vistas = [], set()
        for p in el_libro(a.get("libro"))["puestas"]:
            pid, vendedor = p["player_id"], p["vendedor"]
            if (pid, vendedor) in lineas:
                continue
            for o in ofertas.get(pid) or []:
                oid = _int(o.get("offer_id"))
                if oid is None or oid in vistas or _int(o.get("vendedor")) != vendedor:
                    continue
                vistas.add(oid)
                acciones.append(_cancelar(
                    pid, p.get("nombre"), o, vendedor, YA_NO_ESTA_EN_LA_ORDEN,
                    f"la puso la orden y su linea (jugador {pid}, vendedor {vendedor}) ya "
                    "no esta en `fichar`"))
        return acciones
    except Exception:                               # noqa: BLE001
        return []


def la_retirada_sin_orden(orden, cycle, motivo, libro=None) -> list:
    """
    Con la orden caducada, mal escrita, sin leer (SIN_ORDEN) o apagada
    (`motivo` "APAGADA") no se decide nada, pero una oferta a un manager no
    caduca sola como una puja al Computer (se puede aceptar cualquier dia):
    `CANCELAR_PUJA` de nuestras ofertas vivas a un manager que puso la orden
    (en el `libro`, casado con la foto) o cuyo jugador y vendedor estan en
    una linea de `fichar` de esa orden. Las demas no son de la orden y no
    se tocan. Pura. Nunca lanza.
    """
    try:
        snapshot = _dict(_dict(cycle).get("snapshot"))
        yo = _id(_dict(snapshot.get("league")).get("user"))
        ofertas = las_ofertas_a_managers(snapshot, yo)
        if motivo == "APAGADA":
            guardia = LA_ORDEN_APAGADA
            texto = ("la orden esta apagada y este interruptor no: nadie vigilaria la "
                     "oferta que puso")
        else:
            guardia = LA_ORDEN_NO_VALE
            texto = f"la orden no vale ({motivo}) y nadie vigilaria la oferta"
        de_quien = {}
        for p in el_libro(libro)["puestas"]:
            de_quien.setdefault((p["player_id"], p["vendedor"]), p.get("nombre"))
        for (pid, vendedor), f in _las_lineas_con_vendedor(orden).items():
            de_quien.setdefault((pid, vendedor), f.get("nombre"))
        acciones, vistas = [], set()
        for (pid, vendedor), nombre in de_quien.items():
            for o in ofertas.get(pid) or []:
                oid = _int(o.get("offer_id"))
                if oid is None or oid in vistas or _int(o.get("vendedor")) != vendedor:
                    continue
                vistas.add(oid)
                acciones.append(_cancelar(pid, nombre, o, vendedor, guardia, texto))
        return acciones
    except Exception:                               # noqa: BLE001
        return []
