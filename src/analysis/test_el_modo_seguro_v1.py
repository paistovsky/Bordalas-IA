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
    marcados (la orden con el cierre; la liquidez, la solvencia y el
    grupo de ofertas antes de caducar del piloto) llaman EXACTAMENTE
    igual que antes.

    LA REVISION DEL 05/12. En modo seguro la caja no se queda sin
    vendedor: lo que la mejora y la orden no pueden vender (sin marca),
    lo vende el cierre, que deja de apartarlo. Y el grupo de ofertas
    antes de caducar (1110, gana al once) lleva la marca: si se frenara,
    se comeria la escritura de cada vuelta sin backoff.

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


# La forma de la respuesta de una escritura enviada, la de hoy: lo que
# añade el escritor al enviar, mas la peticion de cada operacion. Medido
# en main (c1f16f0f, sin el modo seguro) con estas mismas ocho llamadas.
# Se compara por IGUALDAD: si el modo seguro apagado añadiera o quitara
# una clave, esto lo ve.
ENVIADA = {"sent", "http_status", "response", "success", "success_detail"}

PETICION = {"execute", "headers", "method", "operation", "url"}

CLAVES_DE_HOY = {
    "BID": PETICION | {"json"},
    "COUNTER_OFFER": PETICION | {"json", "amount", "offer_id"},
    "CANCEL_BID": PETICION | {"offer_id"},
    "ACCEPT_OFFER": PETICION | {"json", "offer_id"},
    "REJECT_OFFER": PETICION | {"json", "offer_id"},
    "LIST_FOR_SALE": PETICION | {"json"},
    "LINEUP": PETICION | {"json", "params"},
    "REDEEM_DAILY_STREAK": PETICION | {"json"},
}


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

        assert set(salidas) == set(CLAVES_DE_HOY), sorted(salidas)

        for operacion, salida in salidas.items():
            assert salida.get("sent") is True, (operacion, salida)
            assert salida.get("success") is True, (operacion, salida)
            assert "blocked" not in salida, (operacion, salida)
            assert set(salida) == CLAVES_DE_HOY[operacion] | ENVIADA, (
                operacion, sorted(set(salida) ^ (CLAVES_DE_HOY[operacion] | ENVIADA))
            )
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
# 3-BIS. LA REVISION DEL 05/12: LA CAJA NO SE QUEDA SIN VENDEDOR
# ============================================================
#
#     La venta del que sale por la mejora (`mejora: True`, suelo 0 en
#     rojo a menos de 20 h) y las de `vender_si_ficha` no llevan la
#     marca: el modo seguro las frena. Y el cierre las dejaba fuera de
#     sus candidatos (`no_vender`). Con la plantilla de 13, nadie vendia
#     al que sale y la ronda empezaba en rojo: 0 puntos para todo el
#     once. Arreglo: en modo seguro el cierre no aparta a nadie y vende
#     el, con su marca, solo lo que falta.

# Viernes 16/10/2026 a las 09:00 de Madrid: a 12 h del partido de la J9
# del calendario de mentira de `test_el_cierre_de_la_jornada_v1` (ese
# viernes a las 21:00), fuera de la zona de silencio.
DOCE_HORAS_ANTES = (2026, 10, 16, 7, 0)


def _el_fixture_del_cierre():
    """
    El de `test_el_cierre_de_la_jornada_v1`. Se importa FUERA de `_Entorno`:
    al importarse por primera vez quita `BORDALAS_MODO_SEGURO` del entorno
    (doctrina 104), y dentro se llevaria el modo que esta prueba pone.
    """

    import src.analysis.test_el_cierre_de_la_jornada_v1 as T

    return T


def _el_cierre_en_rojo(T):
    """
    El caso de la revision, con `el_cierre_de_la_jornada.correr` y el
    escritor de verdad (sin red): los 11 del once + B1 (13, sale por la
    mejora: su relevo, 12, ya esta dentro) + B3 (15), saldo -3 M, ofertas
    del Computer de 3,8 M por B1 y 0,48 M por B3. Devuelve la salida del
    cierre y el escritor.
    """

    import tempfile

    from datetime import datetime, timezone

    from src.actions import el_cierre_de_la_jornada as cierre

    ahora = datetime(*DOCE_HORAS_ANTES, tzinfo=timezone.utc)
    trece = [p for p in T.PLANTILLA if p["id"] in T.ONCE | {13, 15}]
    cliente = _escritor()

    with tempfile.TemporaryDirectory() as tmp:
        salida = cierre.correr(
            status=T._status_con(trece, T.ONCE),
            snapshot=T._foto_con(
                ofertas=[(77, 13, 3_800_000), (78, 15, 480_000)],
                saldo=-3_000_000, plantilla=trece,
            ),
            v10={},
            libros={"ronda": {}, "chollos": {}, "mejora": {"12": {"sale": 13}}},
            calendario=T.CAL, orden_ruta=Path(tmp) / "sin_orden.json",
            escritor_factory=lambda: cliente, ahora=ahora,
            plan_ruta=Path(tmp) / "el_cierre.json",
        )

    return salida, cliente


def test_la_venta_de_la_mejora_sola_no_pasa() -> None:
    """La de la mejora, tal cual (la_mejora_del_once.py), se frena: no es
    del cierre. Por eso tiene que poder venderla el cierre."""

    from src.actions.la_orden_del_gestor import ejecutar

    mejora = {"accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "player_id": 13,
              "offer_id": 77, "importe": 3_800_000, "suelo": 0,
              "relevo": 12, "mejora": True}

    with _Entorno(**{ENV: "1"}):
        cliente = _escritor()
        hechas = ejecutar([dict(mejora)], cliente)
        assert hechas[0]["enviada"] is False and hechas[0]["exito"] is False
        assert cliente.client.session.escrituras == []


def test_en_modo_seguro_el_cierre_vende_al_que_sale_por_la_mejora() -> None:

    from src.actions import el_cierre_de_la_jornada as cierre

    T = _el_fixture_del_cierre()
    with _Entorno(**{ENV: "1", cierre.ENV: "1"}):
        assert escritura.modo_seguro() is True
        salida, cliente = _el_cierre_en_rojo(T)

    d = salida["decision"]
    assert salida["motivo"] == "EN_ROJO_SE_VENDE", salida["motivo"]
    assert d["deficit"] == 3_000_000 and d["vender"] == [13], d["vender"]
    assert d["falta"] == 0, d["falta"]
    hechas = {(h["accion"], h["player_id"]): h for h in salida["hechas"]}
    cobro = hechas[("ACEPTAR_OFERTA_DEL_COMPUTER", 13)]
    assert cobro["enviada"] is True and cobro["exito"] is True, cobro
    assert all(h["exito"] is True for h in salida["hechas"]), salida["hechas"]
    base = _ClienteFalso.BASE_URL
    assert ("put", f"{base}/offers/77") in cliente.client.session.escrituras
    # Y lo dice, en la salida y en el plan publicado.
    assert salida["modo_seguro_no_vender"] == [13], salida
    assert salida["plan"]["modo_seguro_no_vender"] == [13], salida["plan"]


def test_apagado_el_cierre_no_toca_lo_de_la_mejora() -> None:
    """Sin el modo, lo de siempre: B1 es de la mejora (que lo vende ella)."""

    from src.actions import el_cierre_de_la_jornada as cierre

    T = _el_fixture_del_cierre()
    with _Entorno(**{cierre.ENV: "1"}):
        salida, cliente = _el_cierre_en_rojo(T)

    d = salida["decision"]
    assert salida["motivo"] == "FALTA", salida["motivo"]
    assert d["vender"] == [15] and d["falta"] == 2_525_000, d
    assert 13 not in {a["player_id"] for a in d["acciones"]}, d["acciones"]
    assert "modo_seguro_no_vender" not in salida
    assert "modo_seguro_no_vender" not in salida["plan"]


# EL PILOTO: sus tres ventas de caja (la liquidez, la solvencia y el grupo
# de ofertas antes de caducar) llevan la marca, solo con el modo puesto.

GATE_NORMAL = {"phase": "NORMAL", "operations_locked": False,
               "hard_safety_mode": False}

SELECCIONADA = {"offer_id": 42, "player_id": JUGADOR, "player_name": "X",
                "amount": 1_000_000, "protection": "SELLABLE",
                "offer_decision": {"decision": "ACCEPT",
                                   "protection": "SELLABLE"}}

DEL_PILOTO = {
    "LIST_FOR_LIQUIDITY": {
        "action": "LIST_FOR_LIQUIDITY", "executable": True,
        "temporal_gate": GATE_NORMAL,
        "data": {"player": {"id": JUGADOR, "name": "X",
                            "listing_price": 2_000_000}},
    },
    "ACCEPT_RECOVERY_OFFER": {
        "action": "ACCEPT_RECOVERY_OFFER", "executable": True,
        "temporal_gate": GATE_NORMAL,
        "data": {"offer": {"offer_id": 41, "player_id": JUGADOR,
                           "player_name": "X", "amount": 1_000_000,
                           "protection": "SELLABLE"}},
    },
    "ACCEPT_CLUSTER_BEFORE_EXPIRY": {
        "action": "ACCEPT_CLUSTER_BEFORE_EXPIRY", "executable": True,
        "temporal_gate": GATE_NORMAL,
        "data": {"cluster": {"offer_ids": [42, 43]}},
    },
}


class _Escribiria(Exception):
    """El piloto llego a llamar al escritor (sin red ni rastro en data/)."""


class _EscritorDelPiloto:
    """Apunta metodo y argumentos y LANZA antes de la red y del rastro."""

    llamadas: list = []

    def accept_offer(self, **k):
        type(self).llamadas.append(("accept_offer", dict(k)))
        raise _Escribiria()

    def list_player_for_sale(self, **k):
        type(self).llamadas.append(("list_player_for_sale", dict(k)))
        raise _Escribiria()


def _el_piloto(decision, escritor):
    """`execute_autopilot_decision(decision, execute=True)` con la foto
    fresca y el selector de antes de caducar suplantados."""

    from src.actions import autopilot_executor as piloto

    antes = (piloto.BiwengerWriteClient,
             piloto.refresh_snapshot_for_write_revalidation,
             piloto.select_emergency_accept_offer)
    piloto.BiwengerWriteClient = escritor
    piloto.refresh_snapshot_for_write_revalidation = lambda: ("foto.json", {})
    piloto.select_emergency_accept_offer = lambda snapshot, offer_ids: {
        "ready": True, "status": "READY", "selected": dict(SELECCIONADA)}
    try:
        return piloto.execute_autopilot_decision(decision, execute=True)
    finally:
        (piloto.BiwengerWriteClient,
         piloto.refresh_snapshot_for_write_revalidation,
         piloto.select_emergency_accept_offer) = antes


def _llamadas_del_piloto() -> dict:
    llamadas = {}
    for accion, decision in DEL_PILOTO.items():
        _EscritorDelPiloto.llamadas = []
        try:
            _el_piloto(decision, _EscritorDelPiloto)
        except _Escribiria:
            pass
        assert len(_EscritorDelPiloto.llamadas) == 1, (
            accion, _EscritorDelPiloto.llamadas)
        llamadas[accion] = _EscritorDelPiloto.llamadas[0]
    return llamadas


def test_el_piloto_apagado_llama_como_siempre() -> None:

    with _Entorno():
        llamadas = _llamadas_del_piloto()

    assert llamadas["LIST_FOR_LIQUIDITY"] == (
        "list_player_for_sale",
        {"player_id": JUGADOR, "price": 2_000_000, "execute": True},
    ), llamadas
    assert llamadas["ACCEPT_RECOVERY_OFFER"] == (
        "accept_offer", {"offer_id": 41, "execute": True}), llamadas
    assert llamadas["ACCEPT_CLUSTER_BEFORE_EXPIRY"] == (
        "accept_offer", {"offer_id": 42, "execute": True}), llamadas


def test_el_piloto_encendido_marca_sus_tres_ventas_de_caja() -> None:

    with _Entorno(**{ENV: "1"}):
        llamadas = _llamadas_del_piloto()

    for accion, (_, kwargs) in llamadas.items():
        assert kwargs.get("reparacion_de_caja") is True, (accion, kwargs)
        assert kwargs.get("execute") is True, (accion, kwargs)


def test_el_grupo_urgente_no_se_come_la_escritura_de_la_vuelta() -> None:
    """
    ACCEPT_CLUSTER_BEFORE_EXPIRY se propone con 1110 en rojo a menos de 48
    h: gana al once (835-1000). Si el escritor la frenara, volveria con
    `write_performed` False, sin backoff, y se propondria otra vez cada
    vuelta mientras el grupo siga urgente (hasta 6 h): ni el once ni las
    ventas de caja. Con la marca SALE (es la venta de solvencia): la
    escritura se gasta en lo que tocaba y el grupo deja de ser urgente.
    """

    clientes = []

    def de_verdad_sin_red():
        cliente = _escritor()
        clientes.append(cliente)
        return cliente

    with _Entorno(**{ENV: "1"}):
        r = _el_piloto(DEL_PILOTO["ACCEPT_CLUSTER_BEFORE_EXPIRY"],
                       de_verdad_sin_red)

    assert r.get("status") == "EXPIRY_OFFER_ACCEPTED", r
    assert r.get("write_performed") is True and r.get("success") is True, r
    assert r.get("guardia") != "MODO_SEGURO", r
    assert len(clientes) == 1
    base = _ClienteFalso.BASE_URL
    assert clientes[0].client.session.escrituras == [
        ("put", f"{base}/offers/42")], clientes[0].client.session.escrituras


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
    test_la_venta_de_la_mejora_sola_no_pasa,
    test_en_modo_seguro_el_cierre_vende_al_que_sale_por_la_mejora,
    test_apagado_el_cierre_no_toca_lo_de_la_mejora,
    test_el_piloto_apagado_llama_como_siempre,
    test_el_piloto_encendido_marca_sus_tres_ventas_de_caja,
    test_el_grupo_urgente_no_se_come_la_escritura_de_la_vuelta,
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
