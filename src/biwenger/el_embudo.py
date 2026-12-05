"""
EL EMBUDO DE LAS ESCRITURAS (05/12/2026, hito 6, EN SOMBRA).

POR QUE EXISTE

    Diecisiete escritores posibles por vuelta (revision del 04/12) y de 112
    pujas, 65 sin motor conocido (`bid_outcome_ledger.json`: 191,6 M de
    259 M con `target_source` DESCONOCIDO). No se puede medir que motor gana
    ni que motor rompe la caja.

    Todas las escrituras salen por `BiwengerWriteClient`. Cinco de ellas
    pasan por aqui (`place_bid`, `accept_offer`, `list_player_for_sale`,
    `save_lineup`, `cancel_bid`) con `BORDALAS_LA_VUELTA_CON_TURNO`.

QUE HACE

    1. Apunta cada escritura (con `execute=True`) en
       `data/trading/escrituras.jsonl`: hora, vuelta, metodo, jugador,
       importe, ORIGEN y resultado.
    2. EL ORIGEN: el que se pase (`origen=`, parametro nuevo y opcional de
       los cinco metodos) o, si no, el que se deduce de la pila con
       `inspect`: el primer marco fuera del escritor que no sea una
       pasarela (`*_executor` o `la_orden_del_gestor.ejecutar`, por la que
       pujan la mejora, el cierre, la ronda y los chollos). La `cadena`
       entera tambien se guarda.
    3. Con la caja de ESTA vuelta abierta (`la_caja_de_la_vuelta`): una puja
       deja su RESERVA antes de salir y su RESULTADO despues; una
       cancelacion o una oferta aceptada, su RESULTADO. La caja la abre
       `autopilot.run_cycle` antes de su primera escritura, asi que la
       puja del motor viejo y la respuesta competitiva ya la encuentran.
    4. LA SOMBRA de una puja: la caja_peor del proximo plazo despues de la
       puja, y si quedaria por debajo de 1 M (`bloquearia`). SOLO SE
       APUNTA: no frena nada. Un once de 11 y una cancelacion no se miran
       nunca (`nunca_se_bloquea`).

LO QUE NO HACE

    No cambia lo que el escritor envia ni lo que devuelve. Todo va en
    try/except: si algo de aqui falla, la escritura sale igual. Una
    excepcion de la escritura se apunta y se relanza tal cual.

    Con un cliente que no es el de Biwenger (los de las pruebas) no apunta
    en `data/`, salvo que las dos rutas (`ESCRITURAS` y `CAJA`) se hayan
    llevado a otro sitio: una prueba con el interruptor puesto no puede
    ensuciar los libros de produccion.

    Apagado: la llamada de siempre, sin leer ni escribir nada (el `origen`
    que se pase se descarta).

CON EL MODO SEGURO (integracion del sprint 1, 05/12/2026)

    `BORDALAS_MODO_SEGURO` (hito 3) frena DENTRO del escritor, despues de
    que el embudo haya hecho lo de antes. Una puja frenada no sale, asi que
    no puede dejar RESERVA en la caja: ni un rato, ni colgada si el proceso
    cae entre el antes y el despues (una reserva sin resultado cuenta). El
    embudo pregunta antes lo mismo que luego pregunta el escritor (la misma
    `_bloqueo_del_modo_seguro`, con la operacion del metodo): si la va a
    frenar, la puja no reserva ni mide sombra (`motivo: MODO_SEGURO`) y la
    fila queda `BLOQUEADA: MODO_SEGURO`, `exito: False` (NO hecha). Si aun
    asi saliera (no debe: el modo frena toda puja), se reserva despues y
    cuenta. Con el modo quitado, nada de esto cambia.
"""

from __future__ import annotations

import functools
import inspect
import os

from datetime import datetime, timezone
from pathlib import Path


ENV = "BORDALAS_LA_VUELTA_CON_TURNO"

ESCRITURAS = Path("data") / "trading" / "escrituras.jsonl"

CAJA = Path("data") / "trading" / "la_caja_de_la_vuelta.json"

# Las de produccion, para saber si una prueba las ha llevado a otro sitio.
_ESCRITURAS_DE_PRODUCCION = ESCRITURAS
_CAJA_DE_PRODUCCION = CAJA

# Los marcos que no son el origen: el propio embudo y el escritor.
_PROPIOS = frozenset({"src.biwenger.el_embudo", "src.biwenger.write_client"})

# Por donde pasan las escrituras de otros: no son el origen.
_PASARELAS = frozenset({"src.actions.la_orden_del_gestor.ejecutar"})

# Lo que se mira de la pila (marcos) y lo que se guarda (eslabones).
_MARCOS = 60
_ESLABONES = 6


def activa() -> bool:
    """Si las escrituras pasan por el embudo. Nunca lanza."""
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in {"1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


def _ahora() -> datetime:
    """La hora de la escritura. Una funcion del modulo, y no
    `datetime.now()` suelto dentro de `_antes`, para que una prueba la fije
    (doctrina 50: ninguna guardia depende del reloj del sistema; la sombra
    de una puja depende del proximo plazo, y el proximo plazo de la hora)."""
    return datetime.now(timezone.utc)


def _modulo(marco) -> str | None:
    """El nombre del modulo de un marco; el de `python -m x` es `x`, no
    `__main__`."""
    g = marco.f_globals
    nombre = g.get("__name__")
    if nombre == "__main__":
        nombre = getattr(g.get("__spec__"), "name", None) or "__main__"
    return nombre


def _es_pasarela(eslabon: str) -> bool:
    modulo = eslabon.rsplit(".", 1)[0]
    return eslabon in _PASARELAS or modulo.endswith("_executor")


def el_origen(explicito=None) -> dict:
    """
    {origen, origen_explicito, cadena}: el `explicito` si se pasa; si no,
    el primer eslabon de la pila (`modulo.funcion`, del escritor hacia
    fuera) que no sea una pasarela; si todos lo son, el primero. Nunca
    lanza.
    """
    cadena = []
    marco = None
    try:
        marco = inspect.currentframe()
        actual = marco.f_back if marco is not None else None
        vistos = 0
        while actual is not None and vistos < _MARCOS and len(cadena) < _ESLABONES:
            vistos += 1
            nombre = _modulo(actual)
            if nombre and nombre not in _PROPIOS and not nombre.startswith(
                    ("functools", "contextlib", "importlib")):
                eslabon = f"{nombre}.{actual.f_code.co_name}"
                if not cadena or cadena[-1] != eslabon:
                    cadena.append(eslabon)
            actual = actual.f_back
        actual = None
    except Exception:                               # noqa: BLE001
        pass
    finally:
        del marco
    deducido = next((e for e in cadena if not _es_pasarela(e)), cadena[0] if cadena else None)
    texto = str(explicito).strip() if explicito is not None else ""
    return {"origen": texto or deducido, "origen_explicito": bool(texto), "cadena": cadena}


def _cliente_de_verdad(escritor) -> bool:
    try:
        from src.biwenger.client import BiwengerClient

        return isinstance(getattr(escritor, "client", None), BiwengerClient)
    except Exception:                               # noqa: BLE001
        return False


def _redirigido() -> bool:
    try:
        return (Path(ESCRITURAS) != Path(_ESCRITURAS_DE_PRODUCCION)
                and Path(CAJA) != Path(_CAJA_DE_PRODUCCION))
    except Exception:                               # noqa: BLE001
        return False


def _int(x):
    try:
        if x is None or isinstance(x, bool):
            return None
        return int(x)
    except (TypeError, ValueError, OverflowError):
        return None


# La operacion de la peticion de cada escritura del embudo: la que mira el
# modo seguro del escritor.
_OPERACIONES = {
    "place_bid": "BID",
    "cancel_bid": "CANCEL_BID",
    "accept_offer": "ACCEPT_OFFER",
    "list_player_for_sale": "LIST_FOR_SALE",
    "save_lineup": "LINEUP",
}


def _lo_frena_el_modo_seguro(metodo, argumentos) -> bool:
    """
    Si `BORDALAS_MODO_SEGURO` va a frenar esta escritura (`metodo` del
    embudo y sus argumentos ya ligados). La decision es la del escritor
    (`write_client._bloqueo_del_modo_seguro`) con una peticion de la misma
    operacion: la regla no se copia. Con el modo quitado, False. Nunca
    lanza; si no se sabe, False (lo del hito 6: se reserva y el resultado
    no hecho la suelta).
    """
    try:
        from src.biwenger import write_client as escritor

        if not escritor.modo_seguro():
            return False
        operacion = _OPERACIONES.get(metodo)
        if operacion is None:
            return False
        argumentos = argumentos if isinstance(argumentos, dict) else {}
        peticion = {"operation": operacion}
        if operacion == "LINEUP":
            peticion["json"] = {"lineup": {"playersID": list(argumentos.get("player_ids") or [])}}
        return escritor._bloqueo_del_modo_seguro(
            peticion, argumentos.get("execute"),
            argumentos.get("reparacion_de_caja", False)) is not None
    except Exception:                               # noqa: BLE001
        return False


def _el_resultado(salida, error) -> tuple:
    """(resultado, exito) de lo que devolvio el escritor."""
    if error is not None:
        return f"EXCEPCION: {type(error).__name__}", False
    salida = salida if isinstance(salida, dict) else {}
    if salida.get("blocked"):
        return f"BLOQUEADA: {salida.get('blocked')}", False
    if not salida.get("sent"):
        try:
            from src.biwenger.write_client import en_ensayo

            return ("NO_ENVIADA (ensayo)" if en_ensayo() else "NO_ENVIADA"), False
        except Exception:                           # noqa: BLE001
            return "NO_ENVIADA", False
    if salida.get("success") is True:
        return "OK", True
    return f"FALLO: {salida.get('success_detail') or salida.get('http_status')}", False


def _antes(escritor, metodo, argumentos, origen) -> dict | None:
    """Lo que se apunta antes de escribir (y la reserva y la sombra de una
    puja). None si no se apunta (en seco, o un cliente de prueba). Nunca
    lanza."""
    try:
        if not argumentos.get("execute"):
            return None
        if not (_cliente_de_verdad(escritor) or _redirigido()):
            return None

        from src.analysis import la_caja_de_la_vuelta as libro

        ahora = _ahora()
        vuelta = libro.vuelta_de_ahora()
        fila = {"at": ahora.isoformat(), "vuelta": vuelta, "metodo": metodo,
                "jugador": None, "offer_id": None, "importe": None,
                **el_origen(origen)}
        caja = libro.leer(CAJA)
        de_esta = libro.es_de_esta_vuelta(caja, vuelta, ahora)
        fila["caja"] = "DE_ESTA_VUELTA" if de_esta else ("DE_OTRA_VUELTA" if caja else "SIN_CAJA")

        if metodo == "place_bid":
            fila["jugador"] = _int(argumentos.get("player_id"))
            fila["importe"] = _int(argumentos.get("amount"))
        elif metodo in ("accept_offer", "cancel_bid"):
            fila["offer_id"] = _int(argumentos.get("offer_id"))
            donde = "pujas" if metodo == "cancel_bid" else "cobros"
            quien = libro.jugador_de_la_oferta(caja, fila["offer_id"], donde) if caja else None
            fila["jugador"] = _int(quien)
            if quien is not None:
                foto = (caja or {}).get("foto") or {}
                if metodo == "cancel_bid":
                    fila["importe"] = _int(((foto.get("pujas_vivas") or {}).get(quien) or {})
                                           .get("amount"))
                else:
                    for c in foto.get("cobros_probables") or []:
                        if _int((c or {}).get("offer_id")) == fila["offer_id"]:
                            fila["importe"] = _int(c.get("importe"))
        elif metodo == "list_player_for_sale":
            fila["jugador"] = _int(argumentos.get("player_id"))
            fila["importe"] = _int(argumentos.get("price"))
        elif metodo == "save_lineup":
            ids = argumentos.get("player_ids") or []
            fila["jugadores"] = [_int(i) for i in ids]

        if metodo == "save_lineup":
            fila["nunca_se_bloquea"] = "ONCE" if len(fila["jugadores"]) == 11 else None
        elif metodo == "cancel_bid":
            fila["nunca_se_bloquea"] = "CANCELACION"

        turno = {"fila": fila, "reserva": None, "de_esta": de_esta}

        if metodo == "place_bid":
            if de_esta and _lo_frena_el_modo_seguro(metodo, argumentos):
                # EL MODO SEGURO la va a frenar dentro del escritor: no sale,
                # asi que ni reserva ni sombra.
                fila["sombra"] = {"bloquearia": None, "motivo": "MODO_SEGURO"}
                turno["sin_reserva_por_el_modo_seguro"] = True
            elif de_esta:
                fila["sombra"] = libro.lo_que_bloquearia(caja, fila["jugador"],
                                                         fila["importe"], ahora)
                import uuid

                ident = uuid.uuid4().hex
                if libro.apuntar({"tipo": libro.RESERVA, "id": ident, "metodo": metodo,
                                  "jugador": fila["jugador"], "importe": fila["importe"],
                                  "origen": fila["origen"]},
                                 ruta=CAJA, vuelta=vuelta, ahora=ahora):
                    turno["reserva"] = ident
            else:
                fila["sombra"] = {"bloquearia": None, "motivo": "SIN_CAJA_DE_ESTA_VUELTA"}
        return turno
    except Exception:                               # noqa: BLE001
        return None


def _despues(turno, salida, error) -> None:
    """El resultado, a la caja y al libro de las escrituras. Nunca lanza."""
    try:
        if not turno:
            return
        from src.analysis import la_caja_de_la_vuelta as libro

        fila = turno["fila"]
        resultado, exito = _el_resultado(salida, error)
        fila["resultado"] = resultado
        fila["exito"] = exito
        if isinstance(salida, dict) and salida.get("http_status") is not None:
            fila["http_status"] = salida.get("http_status")
        if (turno.get("sin_reserva_por_el_modo_seguro") and exito
                and turno.get("de_esta") and fila["metodo"] == "place_bid"):
            # No debe pasar (el modo seguro frena toda puja), pero si salio,
            # cuenta: su reserva, ya con su resultado.
            import uuid

            ident = uuid.uuid4().hex
            if libro.apuntar({"tipo": libro.RESERVA, "id": ident, "metodo": fila["metodo"],
                              "jugador": fila.get("jugador"), "importe": fila.get("importe"),
                              "origen": fila.get("origen")},
                             ruta=CAJA, vuelta=fila.get("vuelta"), ahora=_ahora()):
                turno["reserva"] = ident
        if turno.get("de_esta") and fila["metodo"] in ("place_bid", "cancel_bid", "accept_offer"):
            libro.apuntar({"tipo": libro.RESULTADO, "reserva": turno.get("reserva"),
                           "metodo": fila["metodo"], "jugador": fila.get("jugador"),
                           "offer_id": fila.get("offer_id"), "importe": fila.get("importe"),
                           "exito": exito, "enviada": bool((salida or {}).get("sent"))
                           if isinstance(salida, dict) else False,
                           "origen": fila.get("origen")},
                          ruta=CAJA, vuelta=fila.get("vuelta"), ahora=_ahora())
        with libro._cerrojo(CAJA):
            libro._apendar(ESCRITURAS, fila)
    except Exception:                               # noqa: BLE001
        pass


def por_el_embudo(metodo: str):
    """
    El decorador de las cinco escrituras de `BiwengerWriteClient`. Añade el
    parametro `origen=` (solo por nombre). Apagado, la llamada de siempre.
    """

    def decorador(funcion):
        try:
            firma = inspect.signature(funcion)
        except Exception:                           # noqa: BLE001
            firma = None

        @functools.wraps(funcion)
        def envuelta(self, *args, origen=None, **kwargs):
            if not activa():
                return funcion(self, *args, **kwargs)
            turno = None
            try:
                if firma is not None:
                    ligado = firma.bind(self, *args, **kwargs)
                    ligado.apply_defaults()
                    turno = _antes(self, metodo, dict(ligado.arguments), origen)
            except Exception:                       # noqa: BLE001
                turno = None
            try:
                salida = funcion(self, *args, **kwargs)
            except BaseException as error:
                _despues(turno, None, error)
                raise
            _despues(turno, salida, None)
            return salida

        return envuelta

    return decorador
