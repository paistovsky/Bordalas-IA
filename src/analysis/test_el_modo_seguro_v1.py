"""
El modo seguro: el once y la caja si, el dinero nuevo no.

QUE SE PRUEBA (05/12/2026, hito 3: «la vuelta no se cae ni se queda ciega»)

    `BORDALAS_MODO_SEGURO=1` es para la vuelta que corre con la verja de
    CI en rojo, en curso o sin check. NO es el ensayo (`BORDALAS_ENSAYO`),
    que corta tambien el once y devuelve `success` True o nada, y deja el
    estado de la vuelta falso. En modo seguro, con execute=True:

        PASAN     el once de 11 (`save_lineup`), `cancel_bid`, la racha
                  (`redeem_daily_streak`: solo cobra) y las ventas que el
                  llamador marca con `reparacion_de_caja=True`
                  (`accept_offer`, `list_player_for_sale`).
        NO PASAN  `place_bid`, `counter_offer`, `reject_offer` y las
                  ventas o publicaciones sin esa marca: `sent` False,
                  `success` False, `blocked` "MODO_SEGURO", y ni una
                  peticion a la sesion.

    Y lo que mas importa: APAGADO ES LO DE HOY. Las ocho escrituras
    salen, con las mismas claves en la respuesta, y los llamadores
    marcados (la orden con el cierre, la liquidez y la solvencia del
    piloto) llaman EXACTAMENTE igual que antes.

    Sin red, sin login, sin tocar `data/` y sin reloj. Pone y quita ella
    misma los interruptores: TODO `BORDALAS_*` del entorno se quita dentro
    y vuelve al salir (doctrina 104).
"""

from __future__ import annotations

import os
import sys

from pathlib import Path


RAIZ = Path(__file__).parents[2]

if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))


import src.biwenger.write_client as escritura              # noqa: E402


ENV = escritura.MODO_SEGURO_ENV

# El vigilante de `data/` es de la verja, no del bot: no se toca.
DE_LA_VERJA = frozenset({"BORDALAS_VIGILA_DATA"})


class _Respuesta:
    status_code = 200

    def json(self):
        return {"status": 200}

    text = '{"status": 200}'


class _SesionEspia:
    """Apunta cada escritura que le llega. No sale a la red."""

    def __init__(self):
        self.escrituras = []
        self.headers = {}

    def _apunta(self, metodo):
        def llamada(url, *args, **kwargs):
            self.escrituras.append((metodo, url))
            return _Respuesta()
        return llamada

    def __getattr__(self, nombre):
        if nombre in {"post", "put", "delete", "patch"}:
            return self._apunta(nombre)
        raise AttributeError(nombre)


class _ClienteFalso:
    BASE_URL = "https://biwenger.invalid/api/v2"

    def __init__(self):
        self.session = _SesionEspia()


def _escritor():
    """Un BiwengerWriteClient sin login ni red."""

    cliente = object.__new__(escritura.BiwengerWriteClient)
    cliente.client = _ClienteFalso()
    cliente.version = "0"
    cliente.league_id = 1
    cliente.user_id = 2
    cliente.league = {}
    return cliente


# Jugadores que no estan en ninguna orden: ids de mentira.
JUGADOR = 9_990_001


class _Entorno:
    """Quita todo `BORDALAS_*` y pone solo lo pedido; al salir, lo de antes."""

    def __init__(self, **puestos):
        self.puestos = {k: str(v) for k, v in puestos.items()}

    def __enter__(self):
        self.antes = {
            k: v for k, v in os.environ.items()
            if k.startswith("BORDALAS_") and k not in DE_LA_VERJA
        }
        for k in self.antes:
            os.environ.pop(k, None)
        os.environ.update(self.puestos)
        return self

    def __exit__(self, *_):
        for k in list(os.environ):
            if k.startswith("BORDALAS_") and k not in DE_LA_VERJA:
                os.environ.pop(k, None)
        os.environ.update(self.antes)


def _las_ocho(cliente, **caja):
    """Las ocho escrituras con execute=True, en orden fijo."""

    return {
        "BID": cliente.place_bid(
            player_id=JUGADOR, amount=1_000_000, execute=True
        ),
        "COUNTER_OFFER": cliente.counter_offer(
            offer_id=20, amount=900_000, execute=True
        ),
        "CANCEL_BID": cliente.cancel_bid(offer_id=30, execute=True),
        "ACCEPT_OFFER": cliente.accept_offer(
            offer_id=40, execute=True, **caja
        ),
        "REJECT_OFFER": cliente.reject_offer(offer_id=50, execute=True),
        "LIST_FOR_SALE": cliente.list_player_for_sale(
            player_id=JUGADOR, price=2_000_000, execute=True, **caja
        ),
        "LINEUP": cliente.save_lineup(
            player_ids=list(range(100, 111)),
            formation="4-4-2",
            execute=True,
        ),
        "REDEEM_DAILY_STREAK": cliente.redeem_daily_streak(
            league_id=1, execute=True
        ),
    }


# La forma de la respuesta de una escritura enviada, la de hoy. Si el
# modo seguro apagado añadiera o quitara una clave, esto lo ve.
ENVIADA = {"sent", "http_status", "response", "success", "success_detail"}


# ============================================================
# 1. APAGADO ES LO DE HOY
# ============================================================


def test_apagado_salen_las_ocho_como_siempre() -> None:

    with _Entorno():
        cliente = _escritor()
        salidas = _las_ocho(cliente)

        assert len(cliente.client.session.escrituras) == 8, (
            "apagado, las ocho escrituras tenian que salir y salieron "
            f"{cliente.client.session.escrituras}"
        )

        for operacion, salida in salidas.items():
            assert salida.get("sent") is True, (operacion, salida)
            assert salida.get("success") is True, (operacion, salida)
            assert "blocked" not in salida, (operacion, salida)
            assert ENVIADA <= set(salida), (operacion, sorted(salida))
            assert salida.get("operation") == operacion, salida


def test_apagado_el_parametro_no_cambia_nada() -> None:
    """Con la marca puesta y el modo apagado, la misma respuesta."""

    with _Entorno():
        sin = _las_ocho(_escritor())
        con = _las_ocho(_escritor(), reparacion_de_caja=True)

        for operacion in sin:
            assert sin[operacion] == con[operacion], operacion


def test_apagado_el_dry_run_es_el_de_siempre() -> None:

    for puesto in (False, True):
        entorno = {ENV: "1"} if puesto else {}

        with _Entorno(**entorno):
            cliente = _escritor()
            r = cliente.place_bid(player_id=JUGADOR, amount=10, execute=False)

            assert r.get("sent") is False and "blocked" not in r, r
            assert cliente.client.session.escrituras == [], (
                "un DRY-RUN no escribe nunca"
            )


def test_apagado_no_hay_marca_para_los_llamadores() -> None:

    with _Entorno():
        assert escritura.modo_seguro() is False
        assert escritura.de_reparacion_de_caja(
            _escritor().accept_offer
        ) == {}


# ============================================================
# 2. ENCENDIDO: LO QUE PASA Y LO QUE NO
# ============================================================


def test_encendido_pasan_el_once_las_cancelaciones_y_la_racha() -> None:

    with _Entorno(**{ENV: "1"}):
        cliente = _escritor()
        salidas = _las_ocho(cliente)

        for operacion in ("LINEUP", "CANCEL_BID", "REDEEM_DAILY_STREAK"):
            assert salidas[operacion].get("sent") is True, salidas[operacion]
            assert salidas[operacion].get("success") is True

        assert len(cliente.client.session.escrituras) == 3, (
            "en modo seguro solo podian salir el once, la cancelacion y "
            f"la racha: {cliente.client.session.escrituras}"
        )


def test_encendido_no_pasan_pujas_ni_ventas_sin_marca() -> None:

    with _Entorno(**{ENV: "1"}):
        cliente = _escritor()
        salidas = _las_ocho(cliente)

        for operacion in (
            "BID", "COUNTER_OFFER", "REJECT_OFFER", "ACCEPT_OFFER",
            "LIST_FOR_SALE",
        ):
            s = salidas[operacion]
            assert s.get("sent") is False, (operacion, s)
            assert s.get("success") is False, (operacion, s)
            assert s.get("blocked") == "MODO_SEGURO", (operacion, s)
            assert "MODO_SEGURO" in str(s.get("reason")), s
            assert escritura.frenado_por_el_modo_seguro(s)

        base = _ClienteFalso.BASE_URL
        assert sorted(cliente.client.session.escrituras) == sorted([
            ("delete", f"{base}/offers/30"),
            ("put", f"{base}/user"),
            ("post", f"{base}/account/dailyStreak/redeem"),
        ]), cliente.client.session.escrituras


def test_encendido_pasan_las_ventas_de_reparacion_de_caja() -> None:

    with _Entorno(**{ENV: "1"}):
        cliente = _escritor()
        a = cliente.accept_offer(
            offer_id=40, execute=True, reparacion_de_caja=True
        )
        p = cliente.list_player_for_sale(
            player_id=JUGADOR, price=2_000_000, execute=True,
            reparacion_de_caja=True,
        )

        assert a.get("sent") is True and a.get("success") is True, a
        assert p.get("sent") is True and p.get("success") is True, p
        assert len(cliente.client.session.escrituras) == 2

        # La marca no abre la puerta a una puja.
        b = cliente.place_bid(player_id=JUGADOR, amount=10, execute=True)
        assert b.get("blocked") == "MODO_SEGURO", b


def test_encendido_un_once_que_no_es_de_11_no_pasa() -> None:

    with _Entorno(**{ENV: "1"}):
        peticion = {
            "operation": "LINEUP",
            "json": {"lineup": {"playersID": list(range(10))}},
        }
        frenada = escritura._bloqueo_del_modo_seguro(peticion, True)
        assert frenada is not None and frenada["success"] is False

        peticion["json"]["lineup"]["playersID"] = list(range(11))
        assert escritura._bloqueo_del_modo_seguro(peticion, True) is None


def test_los_valores_de_la_casa() -> None:

    for valor, esperado in (
        ("1", True), ("true", True), ("si", True), ("yes", True),
        (" TRUE ", True), ("0", False), ("", False), ("no", False),
    ):
        with _Entorno(**{ENV: valor}):
            assert escritura.modo_seguro() is esperado, (valor, esperado)


def test_con_el_ensayo_tambien_manda_el_modo_seguro() -> None:
    """Los dos puestos: lo bloqueado dice MODO_SEGURO y nada sale."""

    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        antes = escritura.ESCRITURAS_DEL_ENSAYO
        escritura.ESCRITURAS_DEL_ENSAYO = str(Path(tmp) / "e.jsonl")
        try:
            with _Entorno(**{ENV: "1", escritura.ENSAYO_ENV: "1"}):
                cliente = _escritor()
                salidas = _las_ocho(cliente)
                assert cliente.client.session.escrituras == []
                assert salidas["BID"].get("blocked") == "MODO_SEGURO"
                assert salidas["LINEUP"].get("sent") is False
        finally:
            escritura.ESCRITURAS_DEL_ENSAYO = antes


# ============================================================
# 3. LA MARCA DE LOS LLAMADORES
# ============================================================


def test_la_marca_solo_a_quien_la_acepta() -> None:

    def sin_parametro(offer_id, execute=False):
        return None

    def con_kwargs(**k):
        return None

    with _Entorno(**{ENV: "1"}):
        assert escritura.de_reparacion_de_caja(
            _escritor().accept_offer
        ) == {"reparacion_de_caja": True}
        assert escritura.de_reparacion_de_caja(
            _escritor().list_player_for_sale
        ) == {"reparacion_de_caja": True}
        assert escritura.de_reparacion_de_caja(sin_parametro) == {}
        assert escritura.de_reparacion_de_caja(con_kwargs) == {
            "reparacion_de_caja": True
        }
        assert escritura.de_reparacion_de_caja(None) == {}


class _EscritorQueApunta:
    """Un escritor de mentira que guarda los argumentos de cada llamada."""

    def __init__(self):
        self.llamadas = []

    def accept_offer(self, **k):
        self.llamadas.append(("accept_offer", dict(k)))
        return {"sent": True, "success": True}

    def list_player_for_sale(self, **k):
        self.llamadas.append(("list_player_for_sale", dict(k)))
        return {"sent": True, "success": True}


ACCIONES = [
    {"accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "player_id": 1,
     "offer_id": 11, "cierre": True},
    {"accion": "PONER_A_LA_VENTA", "player_id": 2, "precio": 5,
     "cierre": True},
    {"accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "player_id": 3,
     "offer_id": 13},
    {"accion": "PONER_A_LA_VENTA", "player_id": 4, "precio": 5},
]


def test_la_orden_marca_solo_las_ventas_del_cierre() -> None:

    from src.actions.la_orden_del_gestor import ejecutar

    with _Entorno(**{ENV: "1"}):
        e = _EscritorQueApunta()
        ejecutar([dict(a) for a in ACCIONES], e)
        marcas = [k.get("reparacion_de_caja") for _, k in e.llamadas]
        assert marcas == [True, True, None, None], e.llamadas


def test_la_orden_apagada_llama_como_siempre() -> None:

    from src.actions.la_orden_del_gestor import ejecutar

    with _Entorno():
        e = _EscritorQueApunta()
        hechas = ejecutar([dict(a) for a in ACCIONES], e)
        assert all(
            "reparacion_de_caja" not in k for _, k in e.llamadas
        ), e.llamadas
        assert e.llamadas[0] == (
            "accept_offer", {"offer_id": 11, "execute": True}
        ), e.llamadas[0]
        assert e.llamadas[1] == (
            "list_player_for_sale",
            {"player_id": 2, "price": 5, "execute": True},
        ), e.llamadas[1]
        assert all(h.get("exito") is True for h in hechas), hechas


def test_la_orden_no_apunta_como_hecha_la_puja_frenada() -> None:
    """Con el escritor de verdad: la puja frenada sale enviada False y exito False."""

    from src.actions.la_orden_del_gestor import ejecutar

    with _Entorno(**{ENV: "1"}):
        cliente = _escritor()
        hechas = ejecutar(
            [
                {"accion": "PUJAR", "player_id": JUGADOR, "importe": 100},
                {"accion": "CANCELAR_PUJA", "player_id": JUGADOR,
                 "offer_id": 77},
                {"accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "player_id": 5,
                 "offer_id": 15, "cierre": True},
                {"accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "player_id": 6,
                 "offer_id": 16},
            ],
            cliente,
        )

        assert hechas[0]["enviada"] is False and hechas[0]["exito"] is False
        assert hechas[1]["enviada"] is True and hechas[1]["exito"] is True
        assert hechas[2]["enviada"] is True and hechas[2]["exito"] is True
        assert hechas[3]["enviada"] is False and hechas[3]["exito"] is False
        assert len(cliente.client.session.escrituras) == 2, (
            cliente.client.session.escrituras
        )


class _EscritorFrenado:
    """Lo que devuelve el escritor de verdad en modo seguro, sin red."""

    def __init__(self):
        self.pujas = []

    def place_bid(self, *, player_id, amount, execute=True):
        self.pujas.append({"player_id": player_id, "amount": amount})
        return escritura._bloqueo_del_modo_seguro(
            {"operation": "BID"}, True
        )


def test_el_carril_no_apunta_la_puja_frenada() -> None:
    """
    El carril apuntaba la puja en `bid_outcome_ledger` ANTES de mirar si
    Biwenger la acepto. Frenada por el modo seguro no ha salido: ni libro
    de pujas, ni libro del carril, y va a `failed`.
    """

    import tempfile

    import src.analysis.test_la_puja_del_carril_v1 as carril

    with _Entorno(**{ENV: "1"}):
        libro = {"version": 1, "bids": {}}
        escritor = _EscritorFrenado()

        with tempfile.TemporaryDirectory() as tmp:
            salida = carril._correr(libro, escritor, Path(tmp))
            libro_del_carril = Path(tmp) / "libro_del_carril.jsonl"
            apuntado = (
                libro_del_carril.read_text(encoding="utf-8")
                if libro_del_carril.exists() else ""
            )

        assert escritor.pujas, (
            f"el carril no llego a pujar, la prueba no prueba nada: "
            f"{salida.get('reason')}"
        )
        assert libro["bids"] == {}, libro
        assert apuntado.strip() == "", apuntado
        assert salida.get("bids") == [], salida.get("bids")
        assert salida.get("executed") is False, salida
        assert "MODO_SEGURO" in str(salida.get("failed")), salida.get("failed")


# ============================================================
# 4. ES UN MODO, NO UN INTERRUPTOR DEL PASO 0
# ============================================================


def test_el_paso_0_no_lo_enciende() -> None:
    """
    El paso 0 enciende TODOS los interruptores a la vez para ver que la
    verja da lo mismo. Con el modo seguro puesto las pujas no salen y
    las guardias de los motores cambian de veredicto: es un MODO, como
    el ensayo, y va en `NO_SON_INTERRUPTORES`.
    """

    from src.analysis.test_ninguna_guardia_depende_del_entorno_v1 import (
        NO_SON_INTERRUPTORES,
    )

    assert ENV in NO_SON_INTERRUPTORES, NO_SON_INTERRUPTORES


def test_no_se_lee_al_importarse() -> None:
    """El modulo no guarda el modo al importarse: se mira en cada escritura."""

    with _Entorno(**{ENV: "1"}):
        assert escritura.modo_seguro() is True

    with _Entorno():
        assert escritura.modo_seguro() is False


TESTS = [
    test_apagado_salen_las_ocho_como_siempre,
    test_apagado_el_parametro_no_cambia_nada,
    test_apagado_el_dry_run_es_el_de_siempre,
    test_apagado_no_hay_marca_para_los_llamadores,
    test_encendido_pasan_el_once_las_cancelaciones_y_la_racha,
    test_encendido_no_pasan_pujas_ni_ventas_sin_marca,
    test_encendido_pasan_las_ventas_de_reparacion_de_caja,
    test_encendido_un_once_que_no_es_de_11_no_pasa,
    test_los_valores_de_la_casa,
    test_con_el_ensayo_tambien_manda_el_modo_seguro,
    test_la_marca_solo_a_quien_la_acepta,
    test_la_orden_marca_solo_las_ventas_del_cierre,
    test_la_orden_apagada_llama_como_siempre,
    test_la_orden_no_apunta_como_hecha_la_puja_frenada,
    test_el_carril_no_apunta_la_puja_frenada,
    test_el_paso_0_no_lo_enciende,
    test_no_se_lee_al_importarse,
]


def main() -> None:
    fallos = 0

    for test in TESTS:
        try:
            test()
            print(f"OK   {test.__name__}")

        except AssertionError as error:
            fallos += 1
            print(f"FALLA {test.__name__}: {error}")

        except Exception as error:                  # noqa: BLE001
            fallos += 1
            print(f"FALLA {test.__name__}: {type(error).__name__}: {error}")

    print("=" * 60)
    print(f"{len(TESTS) - fallos}/{len(TESTS)} en verde")

    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
