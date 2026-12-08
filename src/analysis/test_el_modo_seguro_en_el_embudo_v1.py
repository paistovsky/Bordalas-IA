"""
El modo seguro y el embudo, juntos (05/12/2026, integracion del sprint 1).

POR QUE EXISTE

    El hito 3 (`BORDALAS_MODO_SEGURO`, que frena DENTRO de cada escritura
    de `BiwengerWriteClient`) y el hito 6 (el embudo de
    `BORDALAS_LA_VUELTA_CON_TURNO`, que envuelve POR FUERA cinco de ellas y
    apunta en la caja de la vuelta) se escribieron por separado sobre el
    mismo main. Cada uno con sus guardias en verde; juntos nadie los habia
    corrido. El embudo reservaba la puja ANTES de entrar al escritor, y el
    modo seguro la frenaba despues: una puja que no sale dejaba RESERVA en
    la caja (soltada al volver, pero colgada si el proceso caia en medio, y
    una reserva sin resultado cuenta).

QUE SE COMPRUEBA

    1. Con los dos puestos y la caja de ESTA vuelta abierta: una puja
       frenada por el modo seguro no sale (ni una peticion), queda en
       `escrituras.jsonl` como NO hecha (`BLOQUEADA: MODO_SEGURO`, `exito`
       False, sombra `MODO_SEGURO`) y no deja reserva: ni un apunte
       RESERVA ni un euro menos en `caja_peor`. Tampoco a mitad (el
       proceso que cae entre el antes y la escritura). Con el modo
       quitado, la misma puja si reserva (lo del hito 6, sin tocar).
    2. Lo que el modo deja pasar (el once de 11, la cancelacion, la venta
       marcada de reparacion de caja) sale y se apunta como siempre; la
       venta sin marca, frenada, no cobra.
    3. Si una puja saliera con el modo puesto (no debe: el modo frena todas),
       su reserva cuenta igual.
    4. La pregunta del embudo es la del escritor: para las cinco, con y sin
       marca, en vivo y en seco, lo que el embudo cree que frena es lo que
       el escritor frena.
    5. Con TODO apagado, el escritor es el de main: las ocho escrituras, en
       vivo y en seco, dan la misma huella (respuestas y peticiones) que el
       `write_client.py` de main, y no se escribe ningun fichero. Con el
       modo puesto y el embudo quitado, tampoco.

COMO SE MIDIO LA HUELLA DE MAIN

    git show 7c922f70:src/biwenger/write_client.py > /tmp/wc_main.py
    python -m src.analysis.test_el_modo_seguro_en_el_embudo_v1 --medir /tmp/wc_main.py

    (main no ha tocado `write_client.py` desde c1f16f0f.) Quien cambie el
    escritor a proposito, con todo apagado, la vuelve a medir en el mismo
    commit y dice por que.

Sin red, sin login, sin reloj (el del embudo y el de la caja, fijos), sin
leer `data/` ni `config/` y sin escribir mas que en temporales. Quita todo
`BORDALAS_*` y pone solo lo suyo (doctrina 104).
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import tempfile

from pathlib import Path


RAIZ = Path(__file__).resolve().parents[2]

if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))


import src.biwenger.el_embudo as embudo                     # noqa: E402
import src.biwenger.write_client as escritura               # noqa: E402

from src.analysis import la_caja_de_la_vuelta as L          # noqa: E402


MODO = escritura.MODO_SEGURO_ENV
TURNO = embudo.ENV
CAJA = L.ENV

# El vigilante de `data/` es de la verja, no del bot: no se toca.
DE_LA_VERJA = frozenset({"BORDALAS_VIGILA_DATA"})

# Medida con `--medir` sobre el `write_client.py` de main (7c922f70, igual
# que c1f16f0f): las ocho escrituras, en vivo y en seco, todo apagado.
HUELLA_DE_MAIN = "438022af7e8668dd3d25e7207bfac77cf958b923163a8f4a9296e72d17eaac74"

YO = 14175949
TARREGA = 26592
CABRERA = 11800
LORENZO = 41418
JUGADOR = 9_990_001

MARTES = "2026-12-08T10:00:00+00:00"


# ============================================================
# AYUDAS
# ============================================================

class _Entorno:
    """Quita todo `BORDALAS_*` (y la vuelta de Actions) y pone solo lo
    pedido; al salir, lo de antes."""

    DE_LA_VUELTA = ("GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT")

    def __init__(self, vuelta=None, **puestos):
        self.puestos = {k: str(v) for k, v in puestos.items()}
        self.vuelta = vuelta

    def _mios(self, k) -> bool:
        return (k.startswith("BORDALAS_") and k not in DE_LA_VERJA) or k in self.DE_LA_VUELTA

    def __enter__(self):
        self.antes = {k: v for k, v in os.environ.items() if self._mios(k)}
        for k in self.antes:
            os.environ.pop(k, None)
        os.environ.update(self.puestos)
        if self.vuelta is not None:
            os.environ["GITHUB_RUN_ID"] = self.vuelta
        return self

    def __exit__(self, *_):
        for k in list(os.environ):
            if self._mios(k):
                os.environ.pop(k, None)
        os.environ.update(self.antes)


class _Reloj:
    """La hora del embudo y la de la caja, fijas (doctrina 50)."""

    def __init__(self, instante=MARTES):
        self.instante = L._hora(instante)

    def __enter__(self):
        self.antes = (embudo._ahora, L._ahora)
        hora, fija = L._hora, self.instante
        embudo._ahora = lambda: fija
        L._ahora = lambda ahora=None: hora(ahora) or fija
        return self

    def __exit__(self, *_):
        embudo._ahora, L._ahora = self.antes


class _Rutas:
    """El embudo y la caja a una carpeta temporal."""

    def __init__(self, carpeta):
        self.carpeta = Path(carpeta)

    def __enter__(self):
        self.antes = (embudo.ESCRITURAS, embudo.CAJA)
        embudo.ESCRITURAS = self.escrituras
        embudo.CAJA = self.caja
        return self

    def __exit__(self, *_):
        embudo.ESCRITURAS, embudo.CAJA = self.antes

    @property
    def caja(self):
        return self.carpeta / "la_caja_de_la_vuelta.json"

    @property
    def escrituras(self):
        return self.carpeta / "escrituras.jsonl"

    def filas(self):
        if not self.escrituras.exists():
            return []
        return [json.loads(x) for x in self.escrituras.read_text(encoding="utf-8").splitlines()]

    def apuntes(self):
        return list((L.leer(self.caja) or {}).get("apuntes") or [])


class _Respuesta:
    status_code = 200
    text = '{"status": 200}'

    def json(self):
        return {"status": 200}


class _Sesion:
    """Apunta cada escritura que le llega. No sale a la red."""

    def __init__(self):
        self.escrituras = []
        self.headers = {}

    def _apunta(self, metodo):
        def llamada(url, *args, **kwargs):
            self.escrituras.append({"metodo": metodo, "url": url,
                                    "json": kwargs.get("json"),
                                    "params": kwargs.get("params")})
            return _Respuesta()
        return llamada

    def __getattr__(self, nombre):
        if nombre in {"post", "put", "delete", "patch"}:
            return self._apunta(nombre)
        raise AttributeError(nombre)


class _Cliente:
    BASE_URL = "https://biwenger.invalid/api/v2"

    def __init__(self):
        self.session = _Sesion()


def _escritor(clase=None):
    """Un escritor sin login ni red (de `clase`, por defecto el de hoy)."""
    cliente = object.__new__(clase or escritura.BiwengerWriteClient)
    cliente.client = _Cliente()
    cliente.version = "0"
    cliente.league_id = 2165477
    cliente.user_id = YO
    cliente.league = {}
    return cliente


# La J15 y la J16, con sus horas: el proximo plazo del martes 08/12 es la
# J16 (viernes 11/12).
def _p(j, cuando, n=1):
    return [{"matchday": j, "home": f"Casa {j}-{i}", "away": f"Fuera {j}-{i}",
             "kickoff": cuando} for i in range(n)]


CAL = {"matches": (
    _p(15, "2026-12-04T21:00:00+01:00", 3) + _p(15, "2026-12-06T18:30:00+01:00", 4)
    + _p(15, "2026-12-07T21:00:00+01:00", 3)
    + _p(16, "2026-12-11T21:00:00+01:00", 3) + _p(16, "2026-12-13T18:30:00+01:00", 4)
    + _p(16, "2026-12-14T21:00:00+01:00", 3)
)}

SALDO = 5_908_249
PUJA_DE_TARREGA = 2_209_543


def _snapshot():
    """Saldo 5,9 M, una puja nuestra viva (Tarrega) y una oferta del
    Computer por Lorenzo (cobro probable)."""
    offers = [
        {"id": 2252009567, "status": "waiting", "amount": PUJA_DE_TARREGA,
         "from": {"id": YO}, "requestedPlayers": [{"id": TARREGA}]},
        {"id": 3002, "status": "waiting", "amount": 1_531_000, "from": None,
         "requestedPlayers": [{"id": LORENZO}]},
    ]
    return {"league": {"user": {"id": YO}},
            "my_team": [{"id": CABRERA, "price": 4_900_000}],
            "market": {"status": {"balance": SALDO, "maximumBid": 20_191_206},
                       "offers": offers, "sales": []}}


def _abre_la_caja(rutas, vuelta="V1"):
    """La caja de ESTA vuelta, de verdad, en la carpeta temporal."""
    caja = L.abrir(L.la_foto(_snapshot()), L.las_rondas(CAL), vuelta=vuelta,
                   ahora=MARTES, ruta=rutas.caja,
                   libro=rutas.carpeta / "libro_de_la_caja.jsonl",
                   escrituras=rutas.escrituras)
    assert caja is not None and L.caja_peor(caja) == SALDO - PUJA_DE_TARREGA, caja
    return caja


def _reservas(rutas):
    return [a for a in rutas.apuntes() if a.get("tipo") == L.RESERVA]


def _las_ocho(cliente, execute):
    """Las ocho escrituras del escritor, en orden fijo."""
    return {
        "BID": cliente.place_bid(player_id=JUGADOR, amount=1_000_000, execute=execute),
        "COUNTER_OFFER": cliente.counter_offer(offer_id=20, amount=900_000, execute=execute),
        "CANCEL_BID": cliente.cancel_bid(offer_id=30, execute=execute),
        "ACCEPT_OFFER": cliente.accept_offer(offer_id=40, execute=execute),
        "REJECT_OFFER": cliente.reject_offer(offer_id=50, execute=execute),
        "LIST_FOR_SALE": cliente.list_player_for_sale(player_id=JUGADOR, price=2_000_000,
                                                      execute=execute),
        "LINEUP": cliente.save_lineup(player_ids=list(range(100, 111)), formation="4-4-2",
                                      execute=execute),
        "REDEEM_DAILY_STREAK": cliente.redeem_daily_streak(league_id=1, execute=execute),
    }


def _bateria(clase) -> dict:
    """Lo que hace el escritor de `clase` con las ocho, en vivo y en seco:
    sus respuestas y las peticiones que llegan a la sesion."""
    salida = {}
    for execute in (True, False):
        cliente = _escritor(clase)
        salida["vivo" if execute else "seco"] = {
            "respuestas": _las_ocho(cliente, execute),
            "peticiones": cliente.client.session.escrituras,
        }
    return salida


def _huella(bateria) -> str:
    texto = json.dumps(bateria, sort_keys=True, ensure_ascii=True, default=repr)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


# ============================================================
# 1. LA PUJA FRENADA NO RESERVA Y SE APUNTA NO HECHA
# ============================================================

def test_la_puja_frenada_no_reserva_y_queda_no_hecha() -> None:

    with tempfile.TemporaryDirectory() as d, _Reloj(), _Rutas(d) as r, \
            _Entorno(vuelta="V1", **{MODO: "1", TURNO: "1", CAJA: "1"}):
        _abre_la_caja(r)
        cliente = _escritor()
        salida = cliente.place_bid(player_id=JUGADOR, amount=4_000_000, execute=True,
                                   origen="la_mejora")

        # El escritor la frena como en el hito 3.
        assert salida["sent"] is False and salida["success"] is False, salida
        assert salida["blocked"] == escritura.MOTIVO_MODO_SEGURO, salida
        assert cliente.client.session.escrituras == [], cliente.client.session.escrituras

        # El embudo la apunta como NO hecha.
        filas = r.filas()
        assert len(filas) == 1, filas
        fila = filas[0]
        assert fila["metodo"] == "place_bid" and fila["origen"] == "la_mejora", fila
        assert (fila["jugador"], fila["importe"]) == (JUGADOR, 4_000_000), fila
        assert fila["resultado"] == "BLOQUEADA: MODO_SEGURO", fila
        assert fila["exito"] is False, fila
        assert fila["caja"] == "DE_ESTA_VUELTA", fila
        assert fila["sombra"] == {"bloquearia": None, "motivo": "MODO_SEGURO"}, fila

        # Y no deja reserva: ni el apunte ni un euro menos.
        assert _reservas(r) == [], r.apuntes()
        caja = L.leer(r.caja)
        assert L.caja_peor(caja) == SALDO - PUJA_DE_TARREGA, L.el_desglose(caja)
        assert L.el_resumen(caja)["reservas_sin_resultado"] == 0, L.el_resumen(caja)
        # Lo que queda en la caja es el intento, fallido y sin enviar.
        intentos = [a for a in r.apuntes() if a.get("tipo") == L.RESULTADO]
        assert len(intentos) == 1, r.apuntes()
        assert intentos[0]["exito"] is False and intentos[0]["enviada"] is False, intentos
        assert intentos[0]["reserva"] is None, intentos


def test_ni_a_mitad_deja_reserva() -> None:
    """El proceso que cae entre el antes del embudo y la escritura: con el
    modo puesto no queda nada colgado; con el modo quitado, la reserva
    queda pendiente y cuenta (lo del hito 6: es su peor caso)."""

    argumentos = {"self": None, "player_id": JUGADOR, "amount": 4_000_000,
                  "seller_user_id": None, "execute": True}

    for modo, reservas, caja_peor in (("1", 0, SALDO - PUJA_DE_TARREGA),
                                      (None, 1, SALDO - PUJA_DE_TARREGA - 4_000_000)):
        puestos = {TURNO: "1", CAJA: "1", **({MODO: modo} if modo else {})}
        with tempfile.TemporaryDirectory() as d, _Reloj(), _Rutas(d) as r, \
                _Entorno(vuelta="V1", **puestos):
            _abre_la_caja(r)
            turno = embudo._antes(_escritor(), "place_bid", argumentos, "la_mejora")
            assert turno is not None, modo
            # ... y aqui cae el proceso: no hay `_despues`.
            assert len(_reservas(r)) == reservas, (modo, r.apuntes())
            assert L.caja_peor(L.leer(r.caja)) == caja_peor, (modo, L.el_desglose(L.leer(r.caja)))


def test_sin_el_modo_la_misma_puja_reserva_y_sale() -> None:

    with tempfile.TemporaryDirectory() as d, _Reloj(), _Rutas(d) as r, \
            _Entorno(vuelta="V1", **{TURNO: "1", CAJA: "1"}):
        _abre_la_caja(r)
        cliente = _escritor()
        salida = cliente.place_bid(player_id=JUGADOR, amount=4_000_000, execute=True)
        assert salida["sent"] is True and salida["success"] is True, salida
        assert len(cliente.client.session.escrituras) == 1
        fila = r.filas()[-1]
        assert fila["resultado"] == "OK" and fila["exito"] is True, fila
        assert fila["sombra"].get("motivo") != "MODO_SEGURO", fila
        assert len(_reservas(r)) == 1, r.apuntes()
        assert L.caja_peor(L.leer(r.caja)) == SALDO - PUJA_DE_TARREGA - 4_000_000


# ============================================================
# 2. LO QUE EL MODO DEJA PASAR, COMO SIEMPRE
# ============================================================

def test_lo_que_pasa_se_apunta_como_siempre() -> None:

    with tempfile.TemporaryDirectory() as d, _Reloj(), _Rutas(d) as r, \
            _Entorno(vuelta="V1", **{MODO: "1", TURNO: "1", CAJA: "1"}):
        _abre_la_caja(r)
        cliente = _escritor()

        once = cliente.save_lineup(player_ids=list(range(100, 111)), formation="4-4-2",
                                   execute=True)
        quita = cliente.cancel_bid(offer_id=2252009567, execute=True)
        sin_marca = cliente.accept_offer(offer_id=3002, execute=True)
        assert once["sent"] and quita["sent"], (once, quita)
        assert sin_marca["blocked"] == escritura.MOTIVO_MODO_SEGURO, sin_marca
        # La venta sin marca no cobra: la caja, sin Tarrega (cancelada).
        assert L.caja_peor(L.leer(r.caja)) == SALDO, L.el_desglose(L.leer(r.caja))

        marcada = cliente.accept_offer(offer_id=3002, execute=True,
                                       **escritura.de_reparacion_de_caja(cliente.accept_offer))
        assert marcada["sent"] is True and marcada["success"] is True, marcada
        assert len(cliente.client.session.escrituras) == 3, cliente.client.session.escrituras

        f_once, f_quita, f_sin, f_con = r.filas()
        assert f_once["nunca_se_bloquea"] == "ONCE" and f_once["resultado"] == "OK", f_once
        assert f_quita["nunca_se_bloquea"] == "CANCELACION" and f_quita["exito"] is True
        assert (f_sin["resultado"], f_sin["exito"]) == ("BLOQUEADA: MODO_SEGURO", False), f_sin
        assert (f_con["resultado"], f_con["exito"], f_con["importe"]) == ("OK", True, 1_531_000)
        # Cobrado lo de la reparacion de caja, una vez.
        assert L.caja_peor(L.leer(r.caja)) == SALDO + 1_531_000, L.el_desglose(L.leer(r.caja))
        assert _reservas(r) == [], r.apuntes()


# ============================================================
# 3. SI SALIERA, CUENTA
# ============================================================

def test_si_una_puja_saliera_con_el_modo_su_reserva_cuenta() -> None:
    """No debe pasar (el modo frena toda puja). Se simula un escritor que
    la deja salir: el antes del embudo, con la regla de verdad, no reserva;
    el despues recibe una respuesta enviada y con exito. La caja no puede
    quedarse sin ella."""

    with tempfile.TemporaryDirectory() as d, _Reloj(), _Rutas(d) as r, \
            _Entorno(vuelta="V1", **{MODO: "1", TURNO: "1", CAJA: "1"}):
        _abre_la_caja(r)
        argumentos = {"execute": True, "player_id": JUGADOR, "amount": 3_000_000}
        assert embudo._lo_frena_el_modo_seguro("place_bid", argumentos) is True
        turno = embudo._antes(_escritor(), "place_bid", argumentos, "x")
        assert _reservas(r) == [] and turno.get("sin_reserva_por_el_modo_seguro"), turno
        embudo._despues(turno, {"sent": True, "success": True, "http_status": 200}, None)
        fila = r.filas()[-1]
        assert fila["resultado"] == "OK" and fila["exito"] is True, fila
        assert len(_reservas(r)) == 1, r.apuntes()
        caja = L.leer(r.caja)
        assert L.caja_peor(caja) == SALDO - PUJA_DE_TARREGA - 3_000_000, L.el_desglose(caja)
        assert L.el_resumen(caja)["reservas_sin_resultado"] == 0


# ============================================================
# 4. LA PREGUNTA DEL EMBUDO ES LA DEL ESCRITOR
# ============================================================

def test_el_embudo_pregunta_lo_mismo_que_frena_el_escritor() -> None:

    def llamadas(cliente, execute, marca):
        caja = escritura.de_reparacion_de_caja(cliente.accept_offer) if marca else {}
        return {
            "place_bid": ({"player_id": JUGADOR, "amount": 10, "execute": execute},
                          lambda: cliente.place_bid(player_id=JUGADOR, amount=10,
                                                    execute=execute)),
            "cancel_bid": ({"offer_id": 30, "execute": execute},
                           lambda: cliente.cancel_bid(offer_id=30, execute=execute)),
            "accept_offer": ({"offer_id": 40, "execute": execute, **caja},
                             lambda: cliente.accept_offer(offer_id=40, execute=execute,
                                                          **caja)),
            "list_player_for_sale": ({"player_id": JUGADOR, "price": 5, "execute": execute,
                                      **caja},
                                     lambda: cliente.list_player_for_sale(
                                         player_id=JUGADOR, price=5, execute=execute,
                                         **caja)),
            "save_lineup": ({"player_ids": list(range(100, 111)), "execute": execute},
                            lambda: cliente.save_lineup(player_ids=list(range(100, 111)),
                                                        formation="4-4-2",
                                                        execute=execute)),
        }

    vistos = set()
    for modo in ("1", None):
        with _Entorno(**({MODO: modo} if modo else {})):
            for execute in (True, False):
                for marca in (False, True):
                    for metodo, (argumentos, llamada) in llamadas(
                            _escritor(), execute, marca).items():
                        cree = embudo._lo_frena_el_modo_seguro(metodo, argumentos)
                        frena = escritura.frenado_por_el_modo_seguro(llamada())
                        assert cree is frena, (modo, execute, marca, metodo, cree, frena)
                        vistos.add((metodo, frena))
    # Se han visto las dos respuestas: no pasa de vacio.
    assert ("place_bid", True) in vistos and ("save_lineup", False) in vistos, vistos
    assert ("accept_offer", True) in vistos and ("accept_offer", False) in vistos, vistos
    # Basura: no lanza y no frena.
    with _Entorno(**{MODO: "1"}):
        for basura in (None, "x", 3, {"execute": True}):
            assert embudo._lo_frena_el_modo_seguro("no_existe", basura) is False
        assert embudo._lo_frena_el_modo_seguro("place_bid", None) is False


# ============================================================
# 5. TODO APAGADO: EL ESCRITOR DE MAIN
# ============================================================

def test_todo_apagado_el_escritor_es_el_de_main() -> None:

    with tempfile.TemporaryDirectory() as d, _Rutas(d), _Entorno():
        bateria = _bateria(escritura.BiwengerWriteClient)
        assert _huella(bateria) == HUELLA_DE_MAIN, (
            "con todo apagado el escritor ya no es el de main: "
            f"{_huella(bateria)}")
        vivo = bateria["vivo"]
        assert len(vivo["peticiones"]) == 8, vivo["peticiones"]
        assert all(s.get("sent") is True and "blocked" not in s
                   for s in vivo["respuestas"].values()), vivo["respuestas"]
        assert bateria["seco"]["peticiones"] == [], bateria["seco"]["peticiones"]
        # Ni el embudo ni la caja escriben nada.
        assert list(Path(d).iterdir()) == [], list(Path(d).iterdir())


def test_el_modo_puesto_sin_embudo_no_escribe_ficheros() -> None:

    with tempfile.TemporaryDirectory() as d, _Rutas(d), _Entorno(**{MODO: "1"}):
        cliente = _escritor()
        salidas = _las_ocho(cliente, True)
        assert salidas["BID"]["blocked"] == escritura.MOTIVO_MODO_SEGURO, salidas["BID"]
        assert salidas["LINEUP"]["sent"] is True, salidas["LINEUP"]
        assert list(Path(d).iterdir()) == [], list(Path(d).iterdir())


TESTS = [
    test_la_puja_frenada_no_reserva_y_queda_no_hecha,
    test_ni_a_mitad_deja_reserva,
    test_sin_el_modo_la_misma_puja_reserva_y_sale,
    test_lo_que_pasa_se_apunta_como_siempre,
    test_si_una_puja_saliera_con_el_modo_su_reserva_cuenta,
    test_el_embudo_pregunta_lo_mismo_que_frena_el_escritor,
    test_todo_apagado_el_escritor_es_el_de_main,
    test_el_modo_puesto_sin_embudo_no_escribe_ficheros,
]


def medir(ruta) -> str:
    """La huella de las ocho, todo apagado, con el `write_client.py` de
    `ruta` (el de main, sacado con `git show`)."""
    especificacion = importlib.util.spec_from_file_location("write_client_a_medir", ruta)
    modulo = importlib.util.module_from_spec(especificacion)
    especificacion.loader.exec_module(modulo)
    with tempfile.TemporaryDirectory() as d, _Rutas(d), _Entorno():
        return _huella(_bateria(modulo.BiwengerWriteClient))


def main() -> None:
    if len(sys.argv) > 2 and sys.argv[1] == "--medir":
        print(medir(sys.argv[2]))
        return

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
