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
       sube como sube la orden una puja del Computer (`sustituye`).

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
       mas lo que la orden ya pujo en esta vuelta. Si se sube una oferta
       nuestra, la vieja se descuenta solo del tablon (la resta no se sabe
       si la lleva: se cuenta de mas, nunca de menos). El cobro de
       `vender_si_ficha` NO cuenta como credito (ni aqui ni en el cierre:
       `no_tiene_credito`). Sin saldo o sin saber las vivas, no sale
       (LA_CAJA_NO_LA_PAGA).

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
         - el jugador entra en `no_pujar`.
       Sin oferta viva, lo mismo es un NADA con el motivo. Y si la orden
       deja de valer (caducada o mal escrita), se retiran las ofertas vivas
       de sus lineas con vendedor (LA_ORDEN_NO_VALE): una oferta a un
       manager no caduca sola a las 07:00 como una puja al Computer. Una
       oferta cuya linea se borra de la orden ya no es de la orden: para
       retirarla, a `no_pujar` (que ya retira cualquier puja viva nuestra,
       tambien a un manager).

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

QUE NO HACE

    No elige a quien comprar ni cuanto pagar: lo escribe el gestor. No
    acepta ni contesta ofertas de managers (eso es Competitive V2). No mira
    lo que pide el manager: la oferta es la `puja` de la linea. No usa
    `hasta` en una linea sin vendedor. No escribe en `data/` ni en la
    orden.

APAGADO

    Ni se lee nada ni cambia nada: `la_orden_del_gestor` llama a `decidir`
    como siempre (sin `a_managers`), `validar` no mira los campos nuevos y
    la linea con vendedor se ignora como hoy (no esta en el mercado del
    Computer: nada, en silencio). Huella de
    `test_la_orden_oferta_a_managers_v1`, igual a la base de la V8.

NUNCA LANZA. El interruptor se lee aqui y solo aqui, al llamarse.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone


ENV = "BORDALAS_LA_ORDEN_OFERTA_A_MANAGERS"   # nace APAGADO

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
    manager, 'waiting', de compra, por UN jugador que no es nuestro). Las
    del Computer (`to` vacio) no van: no son de esta pieza. Nunca lanza.
    """
    salida = {}
    try:
        foto = _dict(snapshot)
        mios = {_id(j) for j in foto.get("my_team") or [] if _id(j) is not None}
        for o in (_dict(foto.get("market")).get("offers") or []):
            if not isinstance(o, dict) or yo is None or _id(o.get("from")) != yo:
                continue
            if str(o.get("status", "waiting")) != "waiting":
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


def lo_de_la_vuelta(cycle, orden, de_managers) -> dict:
    """
    Lo que `la_orden_del_gestor.correr` le pasa a `decidir` como
    `a_managers` (solo encendido):

        de_managers  {player_id: {"precio", "vendedor"}} de la foto
        ofertas      `las_ofertas_a_managers`
        sin_rescate  {user_id} de la orden
        cajas        `las_cajas_de_los_rivales` ({} = no se sabe)
        vivas        `las_pujas_vivas`

    Nunca lanza.
    """
    salida = {"de_managers": {}, "ofertas": {}, "sin_rescate": set(), "cajas": {},
              "vivas": {"tablon": None, "resta": None, "committed": 0,
                        "source": None, "available": False}}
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
    except Exception:                               # noqa: BLE001
        pass
    return salida


def el_resumen(a_managers) -> dict:
    """Lo que la salida de `correr` dice de esta pieza (solo encendida)."""
    try:
        a = _dict(a_managers)
        vivas = _dict(a.get("vivas"))
        return {
            "activa": True,
            "cajas_de_los_rivales": "FIABLES" if a.get("cajas") else "NO_SE_SABE",
            "ofertas_vivas": sorted(_dict(a.get("ofertas"))),
            "comprometido": vivas.get("committed"),
            "fuente": vivas.get("source"),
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
    `[]` (nada), `[NADA]`, `[CANCELAR_PUJA]` o `[PUJAR]` con `vendedor` y
    `sustituye` (la hucha la mira `decidir` despues). `acciones` son las
    que la orden ya decidio en esta vuelta (lo pujado cuenta en la caja).
    Pura. Nunca lanza: con basura, `[]`.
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

        # 4. LA RETIRADA AUTOMATICA (y el NADA si no hay nada que retirar).
        no = _por_que_no(linea, pid, vendedor, a_managers=a_managers, mercado=mercado,
                         ahora=ahora, horas_jornada=horas_jornada, estados=estados,
                         no_pujar=no_pujar)
        if no is not None:
            guardia, texto = no
            if ya_offer:
                return [{
                    "accion": "CANCELAR_PUJA", "player_id": pid, "nombre": nombre,
                    "offer_id": ya_offer, "vendedor": vendedor, "guardia": guardia,
                    "motivo": f"{guardia}: {texto}; se retira la oferta viva ({_euros(ya_importe)})",
                }]
            return [_la_nada(pid, nombre, vendedor, guardia, texto)]

        # 1. Ya hay una oferta nuestra igual o mayor: nada.
        if ya and ya_importe >= puja:
            return []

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

        # 3. LA CAJA: la paga la caja propia, con todas las vivas y el colchon.
        vivas = _dict(a_managers.get("vivas"))
        tablon, resta = vivas.get("tablon"), vivas.get("resta")
        de_la_foto = [x for x in (
            None if tablon is None else max(0, tablon - ya_importe),
            resta,
        ) if x is not None]
        pujado_aqui = sum(
            (_int(x.get("importe"), 0) or 0)
            - (_int(_dict(x.get("sustituye")).get("amount"), 0) or 0)
            for x in acciones or [] if isinstance(x, dict) and x.get("accion") == "PUJAR")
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

        return [{
            "accion": "PUJAR", "player_id": pid, "nombre": nombre, "importe": puja,
            "sustituye": ({"offer_id": ya_offer, "amount": ya_importe} if ya else None),
            "vendedor": vendedor, "guardia": GUARDIA,
        }]
    except Exception:                               # noqa: BLE001
        return []


# ============================================================
# 4. LA RETIRADA CUANDO LA ORDEN YA NO VALE
# ============================================================

def la_retirada_sin_orden(orden, cycle, motivo) -> list:
    """
    Con la orden caducada o mal escrita no se decide nada, pero una oferta
    a un manager no caduca sola como una puja al Computer (se puede aceptar
    cualquier dia): `CANCELAR_PUJA` de nuestras ofertas vivas a un manager
    cuyo jugador y vendedor estan en una linea de `fichar` de esa orden.
    Las demas no son de la orden y no se tocan. Pura. Nunca lanza.
    """
    try:
        snapshot = _dict(_dict(cycle).get("snapshot"))
        yo = _id(_dict(snapshot.get("league")).get("user"))
        ofertas = las_ofertas_a_managers(snapshot, yo)
        acciones, vistas = [], set()
        for f in (_dict(orden).get("fichar") or []):
            if not isinstance(f, dict):
                continue
            pid, vendedor = _int(f.get("player_id")), f.get("vendedor")
            if pid is None or not _un_entero_de_verdad(vendedor):
                continue
            for o in ofertas.get(pid) or []:
                oid = _int(o.get("offer_id"))
                if oid is None or oid in vistas or _int(o.get("vendedor")) != vendedor:
                    continue
                vistas.add(oid)
                acciones.append({
                    "accion": "CANCELAR_PUJA", "player_id": pid, "nombre": f.get("nombre"),
                    "offer_id": oid, "vendedor": vendedor, "guardia": LA_ORDEN_NO_VALE,
                    "motivo": (
                        f"{LA_ORDEN_NO_VALE}: la orden no vale ({motivo}); se retira la "
                        f"oferta viva ({_euros(o.get('amount'))}) que nadie vigilaria"
                    ),
                })
        return acciones
    except Exception:                               # noqa: BLE001
        return []
