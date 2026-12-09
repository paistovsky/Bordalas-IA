"""
LA MEJORA NUEVA EN SOMBRA (05/12/2026, hito 7). Guardias de
`src/gestor/mejora_sombra.py` (`BORDALAS_LA_MEJORA_NUEVA_EN_SOMBRA`).

QUE SE COMPRUEBA

    1. Nace apagada, se lee en un solo sitio, tiene frase en el tablon y
       el workflow no la enciende. Apagada: `correr` no lee ni escribe
       nada, `en_la_vuelta` no imprime nada y NI SE IMPORTA el xP (la
       mejora de siempre queda como estaba).
    2. NUNCA ESCRIBE EN BIWENGER: ningun fichero del gestor nombra al
       escritor ni a la red; corriendo entera (encendida) en un proceso
       limpio no importa `src.biwenger.write_client`; y con un espia en el
       escritor, nadie lo llama.
    3. El criterio unico del hito 2, caso a caso.
    4. La caja del plan: la puja que se resuelve con la ronda en juego,
       el plazo (1 M), el partido suelto (0), la venta del sustituido solo
       despues de cobrarla, sin calendario y `maximumBid`.
    5. La propuesta de punta a punta con un mundo de mentira: el portero y
       el medio que cumplen entran, sale el peor titular NO protegido, el
       vetado y el caro no, la caja corta el segundo cambio, y las
       violaciones son 0.
    6. `correr` encendida apunta UNA linea por vuelta (y la base sale de
       la caja de la vuelta si es de esta vuelta; si no, del panel).
    7. El libro esta en la lista de los libros y la mejora de siempre lo
       llama al final, dentro de un try.
    8. Con basura, nada lanza.

No lee el estado, ni la red, ni el reloj: el mundo se escribe aqui y en
carpetas temporales.
"""

from __future__ import annotations

import contextlib
import inspect
import io
import json
import os
import subprocess
import sys
import tempfile

from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.gestor import mejora_sombra as M   # noqa: E402
from src.gestor import puja as P            # noqa: E402
from src.gestor import xp as X              # noqa: E402

ENV = "BORDALAS_LA_MEJORA_NUEVA_EN_SOMBRA"
AHORA = datetime(2026, 12, 8, 10, 0, tzinfo=timezone.utc)      # martes, sin ronda en juego


class _Entorno:
    def __init__(self, **valores):
        self.valores = valores

    def __enter__(self):
        self.antes = {k: os.environ.get(k) for k in self.valores}
        for k, v in self.valores.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def __exit__(self, *a):
        for k, v in self.antes.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v


def _entorno_limpio(**extra):
    """El entorno de un proceso hijo: sin ningun BORDALAS_* (la verja los
    pone todos en una de sus corridas) y con la raiz en el camino."""
    entorno = {k: v for k, v in os.environ.items() if not k.startswith("BORDALAS_")}
    entorno["PYTHONPATH"] = os.pathsep.join(
        x for x in (str(RAIZ), entorno.get("PYTHONPATH") or "") if x)
    entorno.update(extra)
    return entorno


# ============================================================
# EL MUNDO DE MENTIRA
# ============================================================

EQUIPOS = (("Equipo A", 1), ("Equipo B", 2), ("Equipo C", 3), ("Equipo D", 4))


def _calendario():
    partidos = []
    for j, dia in ((15, "2026-12-05"), (16, "2026-12-12"), (17, "2026-12-19"), (18, "2027-01-03")):
        partidos.append({"matchday": j, "home": "Equipo A", "away": "Equipo B",
                         "kickoff": f"{dia}T18:00:00+01:00"})
        partidos.append({"matchday": j, "home": "Equipo C", "away": "Equipo D",
                         "kickoff": f"{dia}T21:00:00+01:00"})
    return {"matches": partidos}


def _jugador(pid, pos, equipo, puntos, jugados, precio, ff=90, sube=10_000, estado="ok",
             nombre=None):
    return {"id": pid, "name": nombre or f"J{pid}", "position": pos, "team_id": equipo,
            "points": puntos, "played": jugados, "price": precio, "price_increment": sube,
            "status": estado, "starter_probability": ff}


# (id, posicion, equipo, puntos ahora, jugados ahora, puntos hace 4, precio, ff)
NUESTROS = [
    (101, 1, 1, 40, 14, 36, 2_600_000, 90),     # portero: forma 1,00
    (201, 2, 1, 50, 14, 34, 3_000_000, 90),
    (202, 2, 2, 50, 14, 34, 3_000_000, 90),
    (203, 2, 3, 50, 14, 34, 3_000_000, 90),
    (204, 2, 4, 50, 14, 34, 3_000_000, 90),
    (301, 3, 1, 20, 12, 18, 900_000, 90),       # el peor medio: PROTEGIDO
    (302, 3, 2, 30, 12, 22, 1_200_000, 90),     # forma 2,00: el que sale
    (303, 3, 3, 70, 14, 50, 4_000_000, 90),
    (304, 3, 4, 66, 14, 48, 4_000_000, 90),
    (401, 4, 1, 80, 14, 60, 8_000_000, 90),
    (402, 4, 2, 80, 14, 60, 8_000_000, 90),
]
# Los del Computer de hoy.
MERCADO = [
    (901, 1, 3, 80, 14, 56, 4_000_000, 90),     # portero que cumple (forma 6)
    (902, 3, 4, 60, 12, 40, 2_500_000, 85),     # medio que cumple (forma 5)
    (903, 3, 1, 70, 12, 46, 2_000_000, 95),     # medio vetado por la orden
    (904, 2, 2, 60, 12, 40, 2_000_000, 60),     # defensa con poco FF
    (905, 1, 4, 90, 14, 66, 6_000_000, 95),     # portero que cumple, pero caro
]


def _mundo():
    liga = {}
    for pid, pos, eq, pts, jug, _, precio, ff in NUESTROS + MERCADO:
        liga[pid] = _jugador(pid, pos, eq, pts, jug, precio, ff)
    once = [dict(liga[p[0]]) for p in NUESTROS]
    mercado = [dict(liga[p[0]]) for p in MERCADO]
    cierres = [{str(p[0]): [p[5], p[4] - 4, p[6]] for p in NUESTROS + MERCADO}]
    return liga, once, mercado, cierres


def _status(saldo=12_000_000):
    liga, once, mercado, _ = _mundo()
    return {
        "summary": {"balance": saldo, "maximum_bid": 30_000_000},
        "todaLaLiga": {"players": list(liga.values())},
        "lineup": {"players": once},
        "roster": {"players": once},
        "libro_del_escaparate": {"players": mercado},
        "league_center": {"laliga": {"standings": [
            {"team": n, "biwenger_team_id": i} for n, i in EQUIPOS]}},
        "offers": [{"player_ids": [101], "amount": 2_500_000, "counterparty": "COMPUTER",
                    "expired": False, "hours_to_expiry": 45.0}],
        "pujas_del_dueno": {"committed": 0},
    }


def _orden():
    return {"caduca": "2026-12-21T23:59:00+01:00", "proteger": [{"player_id": 301}],
            "no_pujar": [{"player_id": 903}]}


def _rondas():
    """Rondas a la `la_caja_de_la_vuelta.las_rondas`: la J15 en juego el
    sab 05 - lun 07, el aplazado suelto del mie 09 y los plazos."""
    return [
        {"jornada": 15, "inicio": "2026-12-04T21:00:00+01:00", "fin": "2026-12-07T21:00:00+01:00",
         "es_plazo": True, "suelto_sin_plazo": False},
        {"jornada": 8, "inicio": "2026-12-09T20:00:00+01:00", "fin": "2026-12-09T20:00:00+01:00",
         "es_plazo": False, "suelto_sin_plazo": True},
        {"jornada": 16, "inicio": "2026-12-11T21:00:00+01:00", "fin": "2026-12-14T21:00:00+01:00",
         "es_plazo": True, "suelto_sin_plazo": False},
        {"jornada": 17, "inicio": "2026-12-18T21:00:00+01:00", "fin": "2026-12-21T21:00:00+01:00",
         "es_plazo": True, "suelto_sin_plazo": False},
    ]


def _modelo_sin_rivales():
    return P.entrenar([{"dia": "2026-11-01", "pid": i, "posicion": 3, "precio": 2_000_000,
                        "sube": True, "puntos": True, "tramo": "1-3M", "pujas": []}
                       for i in range(20)])


def _proponer(base=20_000_000, ahora=AHORA, rondas=None, maximo=30_000_000):
    liga, once, mercado, cierres = _mundo()
    ctx = X.contexto(list(liga.values()), _calendario(),
                     [{"team": n, "biwenger_team_id": i} for n, i in EQUIPOS], ahora)
    caja = M.la_caja_del_plan(base, _rondas() if rondas is None else rondas, ahora,
                              fuente="PRUEBA", maximo_de_puja=maximo)
    return M.proponer(once=once, mercado=mercado, liga=liga, ctx=ctx,
                      modelo=_modelo_sin_rivales(), caja=caja,
                      objetivos=M.los_objetivos(json.loads(
                          (RAIZ / "config" / "los_objetivos.json").read_text(encoding="utf-8"))),
                      cierres=cierres, protegidos=M.los_protegidos({}, _orden(), ahora),
                      vetados=M.los_vetados(_orden(), ahora), plantilla={p[0] for p in NUESTROS},
                      ofertas=_ofertas()), caja


def _ofertas():
    """La oferta viva del Computer por nuestro portero. Desde la V3 lleva
    su caducidad: sin ella no se cuenta despues del reset (el Computer solo
    compra a las 07:00; `test_la_caja_de_la_casa_v3`). Esta caduca el jue
    10/12 a las 07:00: se puede aceptar tras el reset del mie 09/12."""
    return {101: {"importe": 2_500_000, "caduca": "2026-12-10T07:00:00+01:00"}}


# ============================================================
# 1. APAGADA, UN LECTOR, SU FRASE
# ============================================================

def test_nace_apagada_un_lector_y_su_frase():
    assert M.ENV == ENV
    with _Entorno(**{ENV: None}):
        assert M.activa() is False
    for valor in ("", "0", "no", "off", "2"):
        with _Entorno(**{ENV: valor}):
            assert M.activa() is False, valor
    for valor in ("1", "true", "si", "yes", " TRUE ", "Si"):
        with _Entorno(**{ENV: valor}):
            assert M.activa() is True, valor

    from src.telemetry.el_tablon import QUE_HACE
    assert ENV in QUE_HACE and len(QUE_HACE[ENV]) > 40

    nombran = []
    for camino in list((RAIZ / "src").rglob("*.py")) + list((RAIZ / "scripts").rglob("*.py")):
        if camino.name.startswith("test_"):
            continue
        if ENV in camino.read_text(encoding="utf-8", errors="ignore"):
            nombran.append(camino.name)
    # Lo NOMBRAN el paquete (su cabecera), el tablon, la lista de los
    # libros y el modulo; lo LEE solo el modulo.
    assert sorted(nombran) == ["__init__.py", "el_tablon.py", "los_libros.py",
                               "mejora_sombra.py"], nombran
    assert inspect.getsource(M).count("os.environ.get(ENV") == 1

    for flujo in (RAIZ / ".github" / "workflows").glob("*.yml"):
        assert ENV not in flujo.read_text(encoding="utf-8", errors="ignore"), flujo.name


def test_apagada_no_lee_ni_escribe():
    with tempfile.TemporaryDirectory() as tmp:
        destino = Path(tmp) / "plan.jsonl"
        with _Entorno(**{ENV: None}):
            r = M.correr(ahora=AHORA, rutas={"status": Path(tmp) / "no_existe.json"},
                         apuntar_en=destino)
            salida = io.StringIO()
            with contextlib.redirect_stdout(salida):
                assert M.en_la_vuelta() is None
        assert r == {"activa": False, "motivo": "APAGADA", "apuntada": False, "fila": None}
        assert not destino.exists()
        assert salida.getvalue() == ""


def test_apagada_ni_se_importa_el_xp():
    """La mejora de siempre llama a `en_la_vuelta` al final: apagada, ni
    el xP del gestor ni el calibrado se cargan."""
    codigo = (
        "import sys\n"
        "from src.gestor.mejora_sombra import en_la_vuelta\n"
        "assert en_la_vuelta() is None\n"
        "print(sorted(m for m in ('src.gestor.xp', 'src.gestor.puja', "
        "'src.analysis.el_xp_calibrado', 'src.biwenger.write_client') if m in sys.modules))\n"
    )
    hecho = subprocess.run([sys.executable, "-c", codigo], capture_output=True, text=True,
                           cwd=str(RAIZ), env=_entorno_limpio(), timeout=120)
    assert hecho.returncode == 0, hecho.stderr
    assert hecho.stdout.strip().splitlines()[-1] == "[]", hecho.stdout


# ============================================================
# 2. NUNCA ESCRIBE EN BIWENGER
# ============================================================

def test_ningun_fichero_del_gestor_nombra_al_escritor_ni_a_la_red():
    for camino in sorted((RAIZ / "src" / "gestor").glob("*.py")):
        fuente = camino.read_text(encoding="utf-8")
        for prohibido in ("write_client", "BiwengerWriteClient", "import requests",
                          "urllib", "http.client", "import socket", "biwenger_client"):
            assert prohibido not in fuente, (camino.name, prohibido)


def _escribe_el_mundo(carpeta: Path, saldo=12_000_000) -> dict:
    """Los ficheros que lee `correr`, en una carpeta temporal."""
    _, _, _, cierres = _mundo()
    (carpeta / "fotos").mkdir()
    rutas = {
        "status": carpeta / "status.json", "calendario": carpeta / "calendario.json",
        "cierres": carpeta / "cierres.jsonl", "escaparate": carpeta / "escaparate.jsonl",
        "tablon": carpeta / "tablon.json", "precios": carpeta / "precios.json",
        "pujas": carpeta / "pujas.json", "caja": carpeta / "no_hay_caja.json",
        "fotos": carpeta / "fotos", "orden": carpeta / "orden.json",
        "objetivos": RAIZ / "config" / "los_objetivos.json",
    }
    rutas["status"].write_text(json.dumps(_status(saldo)), encoding="utf-8")
    rutas["calendario"].write_text(json.dumps(_calendario()), encoding="utf-8")
    rutas["cierres"].write_text(json.dumps({
        "jornada": 14, "cerrada_en": "2026-11-30T23:00:00+01:00", "players": cierres[0]}) + "\n",
        encoding="utf-8")
    rutas["escaparate"].write_text(json.dumps({
        "dia_de_mercado": "2026-12-01", "players": [
            {"id": 950 + i, "position": 3, "price": 2_000_000, "points": 20, "played": 5,
             "starter_probability": 90} for i in range(5)]}) + "\n", encoding="utf-8")
    rutas["tablon"].write_text("[]", encoding="utf-8")
    rutas["precios"].write_text(json.dumps({"players": {}}), encoding="utf-8")
    rutas["pujas"].write_text(json.dumps({"bids": {}}), encoding="utf-8")
    rutas["orden"].write_text(json.dumps(_orden()), encoding="utf-8")
    return {k: str(v) for k, v in rutas.items()}


def test_corriendo_entera_no_importa_el_escritor():
    with tempfile.TemporaryDirectory() as tmp:
        rutas = _escribe_el_mundo(Path(tmp))
        destino = str(Path(tmp) / "plan.jsonl")
        codigo = (
            "import json, sys\n"
            "from datetime import datetime, timezone\n"
            "from src.gestor import mejora_sombra as M\n"
            f"r = M.correr(ahora=datetime(2026, 12, 8, 10, 0, tzinfo=timezone.utc), "
            f"rutas=json.loads({json.dumps(json.dumps(rutas))}), apuntar_en={destino!r})\n"
            "print(r['motivo'], r['apuntada'])\n"
            "print('src.biwenger.write_client' in sys.modules, 'src.biwenger_client' in sys.modules)\n"
        )
        hecho = subprocess.run([sys.executable, "-c", codigo], capture_output=True, text=True,
                               cwd=tmp, env=_entorno_limpio(**{ENV: "1"}), timeout=120)
        assert hecho.returncode == 0, hecho.stderr
        lineas = hecho.stdout.strip().splitlines()
        assert lineas[-2] == "PROPONE True", hecho.stdout
        assert lineas[-1] == "False False", hecho.stdout


def test_con_un_espia_en_el_escritor_nadie_lo_llama():
    from src.biwenger import write_client as W

    llamadas = []
    antes = W.BiwengerWriteClient.__init__

    def espia(self, *a, **k):                       # noqa: ANN001
        llamadas.append((a, k))
        raise AssertionError("la mejora en sombra ha creado un escritor")

    W.BiwengerWriteClient.__init__ = espia
    try:
        with tempfile.TemporaryDirectory() as tmp, _Entorno(**{ENV: "1"}):
            rutas = _escribe_el_mundo(Path(tmp))
            r = M.correr(ahora=AHORA, rutas=rutas, apuntar_en=Path(tmp) / "plan.jsonl")
        assert r["motivo"] == "PROPONE", r["motivo"]
    finally:
        W.BiwengerWriteClient.__init__ = antes
    assert llamadas == []


# ============================================================
# 3. EL CRITERIO UNICO
# ============================================================

def test_el_criterio_unico():
    c = M.los_objetivos(json.loads((RAIZ / "config" / "los_objetivos.json").read_text(
        encoding="utf-8")))["criterio"]
    sale = {"forma": 1.0}

    def por(**k):
        return {"posicion": 1, "ff": 90, "estado": "ok", "forma": 5.3, "temporada": 4.0,
                "precio": 4_000_000, **k}

    assert M.cumple_el_criterio(por(), sale, c) == (True, None)
    # >= 5,2 de temporada con >= 4 en los ultimos 4 tambien vale...
    assert M.cumple_el_criterio(por(forma=4.0, temporada=5.2), sale, c) == (True, None)
    # ... pero no con 3,9 en los ultimos 4.
    assert M.cumple_el_criterio(por(forma=3.9, temporada=5.5), sale, c)[1] == "PORTERO_FLOJO"
    assert M.cumple_el_criterio(por(forma=5.2, temporada=5.1), sale, c)[1] == "PORTERO_FLOJO"
    assert M.cumple_el_criterio(por(precio=4_600_000), sale, c)[1] == "PORTERO_CARO"
    assert M.cumple_el_criterio(por(ff=79), sale, c)[1] == "FF_BAJO"
    assert M.cumple_el_criterio(por(estado="injured"), sale, c)[1] == "PARTE_MEDICO"
    assert M.cumple_el_criterio(por(estado="warned"), sale, c) == (True, None)
    # Mejorar al sustituido en >= 1,5 en los ultimos 4.
    assert M.cumple_el_criterio(por(forma=5.3), {"forma": 3.9}, c)[1] == "NO_MEJORA_1_5"
    assert M.cumple_el_criterio(por(forma=5.4), {"forma": 3.9}, c) == (True, None)

    def med(**k):
        return {"posicion": 3, "ff": 80, "estado": "ok", "forma": 4.0, "precio": 9_000_000, **k}

    assert M.cumple_el_criterio(med(), {"forma": 2.5}, c) == (True, None)
    assert M.cumple_el_criterio(med(forma=3.9), {"forma": 0.0}, c)[1] == "MEDIO_FLOJO"
    assert M.cumple_el_criterio(med(forma=None), {"forma": 0.0}, c)[1] == "SIN_FORMA"


# ============================================================
# 4. LA CAJA DEL PLAN
# ============================================================

def test_la_caja_con_la_ronda_en_juego():
    ahora = datetime(2026, 12, 5, 8, 13, tzinfo=timezone.utc)      # sab, la J15 en juego
    caja = M.la_caja_del_plan(3_000_000, _rondas(), ahora, maximo_de_puja=20_000_000)
    assert caja["resuelve"] == "2026-12-06T06:00:00+00:00"
    assert caja["en_juego"]["jornada"] == 15
    # Al sustituido se le cobra al acabar la J15 (+3 h), no en el reset.
    assert caja["cobra_desde"] == "2026-12-08T00:00:00+01:00"
    assert [(p["que"], p["jornada"], p["umbral"]) for p in caja["puntos"]] == [
        ("SUELTO", 8, 0), ("PLAZO", 16, M.KAPPA)]
    assert M.comprobar_la_caja(caja, 2_000_000, 0) == []
    malas = M.comprobar_la_caja(caja, 2_500_000, 5_000_000)
    assert len(malas) == 1 and malas[0].startswith("EN_JUEGO_AL_RESOLVER"), malas


def test_la_caja_fuera_de_juego_cuenta_la_venta_despues_del_reset():
    caja = M.la_caja_del_plan(500_000, _rondas(), AHORA, maximo_de_puja=20_000_000)
    assert caja["en_juego"] is None
    assert caja["resuelve"] == "2026-12-09T06:00:00+00:00"
    # Se resuelve el mie a las 07:00 y el suelto es a las 20:00: la venta
    # ya esta cobrada en el suelto y en el plazo.
    assert M.comprobar_la_caja(caja, 1_000_000, 2_000_000) == []
    malas = M.comprobar_la_caja(caja, 1_000_000, 0)
    assert [m.split(" ")[0] for m in malas] == ["SUELTO", "PLAZO"], malas
    # Si el suelto llegara antes del reset, la venta no cuenta en el.
    ahora = datetime(2026, 12, 9, 10, 0, tzinfo=timezone.utc)
    caja = M.la_caja_del_plan(500_000, _rondas(), ahora)
    assert [p["que"] for p in caja["puntos"]] == ["SUELTO", "PLAZO"]
    assert M.comprobar_la_caja(caja, 1_000_000, 2_000_000)[0].startswith("SUELTO")


def test_la_caja_sin_calendario_y_el_maximo():
    caja = M.la_caja_del_plan(3_000_000, [], AHORA, maximo_de_puja=1_500_000)
    assert caja["con_calendario"] is False and caja["puntos"] == []
    assert M.comprobar_la_caja(caja, 1_500_000, 10_000_000) == []
    assert M.comprobar_la_caja(caja, 2_500_000, 10_000_000)[0].startswith("MAXIMO_DE_PUJA")
    assert M.comprobar_la_caja(caja, 2_100_000)[-1].startswith("SIN_CALENDARIO")
    assert M.comprobar_la_caja({}, 1) == ["SIN_CAJA"]


# ============================================================
# 5. LA PROPUESTA
# ============================================================

def test_la_propuesta_de_punta_a_punta():
    plan, caja = _proponer()
    assert plan["motivo"] == "PROPONE", plan
    assert plan["violaciones"] == []
    cambios = {(c["entra"], c["sale"]) for c in plan["cambios"]}
    # El portero que cumple por el nuestro; el medio que cumple por el
    # peor medio NO protegido (el 301 esta protegido por la orden).
    assert cambios == {(901, 101), (902, 302)}, plan["cambios"]
    assert len(plan["cambios"]) <= M.MAXIMO_POR_VUELTA
    gana = [c["ganancia_por_ronda"] for c in plan["cambios"]]
    assert gana == sorted(gana, reverse=True)
    for c in plan["cambios"]:
        assert c["puja"] % 10_000 == 9_900 and c["puja"] >= c["precio"]
        assert c["prima"] <= P.TOPE
        assert c["ganancia_por_ronda"] >= 0.3
        assert c["forma_entra"] - c["forma_sale"] >= 1.5
    portero = [c for c in plan["cambios"] if c["entra"] == 901][0]
    assert portero["venta"] == 2_500_000 and portero["venta_de"] == "OFERTA_DEL_COMPUTER"
    medio = [c for c in plan["cambios"] if c["entra"] == 902][0]
    assert medio["venta"] == int(1_200_000 * M.VENTA)
    motivos = {d["id"]: d["motivo"] for d in plan["descartados"]}
    assert motivos[903] == "VETADO_POR_LA_ORDEN"
    assert motivos[904] == "FF_BAJO"
    assert motivos[905] == "PORTERO_CARO"


def test_la_caja_corta_el_segundo_cambio():
    completo, _ = _proponer()
    primero = completo["cambios"][0]
    # Justo para el primero en el plazo (con su venta) y no para los dos.
    base = primero["puja"] - primero["venta"] + M.KAPPA
    plan, caja = _proponer(base=base)
    assert [c["entra"] for c in plan["cambios"]] == [primero["entra"]], plan["cambios"]
    assert plan["violaciones"] == []
    assert any(d["motivo"] == "NO_CABE_EN_LA_CAJA" for d in plan["descartados"])
    # Y sin caja, nada.
    plan, _ = _proponer(base=-2_600_000)
    assert plan["motivo"] == "NADA_QUE_PROPONER" and plan["violaciones"] == []


def test_los_protegidos_y_los_vetados():
    orden = _orden()
    assert M.los_protegidos({"proteger": [{"player_id": 7, "hasta": "2026-12-15T23:59:00+01:00"}]},
                            orden, AHORA) == {7, 301}
    # Pasado su `hasta`, el de los objetivos ya no; caducada la orden, sus
    # protegidos y vetados tampoco.
    despues = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)
    assert M.los_protegidos({"proteger": [{"player_id": 7, "hasta": "2026-12-15T23:59:00+01:00"},
                                          {"player_id": 8}]}, orden, despues) == {8}
    assert M.los_vetados(orden, AHORA) == {903}
    assert M.los_vetados(orden, despues) == set()


# ============================================================
# 6. CORRER APUNTA UNA LINEA POR VUELTA
# ============================================================

def test_correr_apunta_una_linea_por_vuelta():
    with tempfile.TemporaryDirectory() as tmp, _Entorno(**{ENV: "1"}):
        rutas = _escribe_el_mundo(Path(tmp))
        destino = Path(tmp) / "plan.jsonl"
        r = M.correr(ahora=AHORA, rutas=rutas, apuntar_en=destino)
        assert r["apuntada"] is True and r["motivo"] == "PROPONE"
        M.correr(ahora=AHORA + timedelta(hours=1), rutas=rutas, apuntar_en=destino)
        filas = [json.loads(x) for x in destino.read_text(encoding="utf-8").splitlines()]
    assert len(filas) == 2
    f = filas[0]
    for clave in ("version", "at", "vuelta", "motivo", "caja", "cambios", "descartados",
                  "candidatos", "violaciones", "xp", "modelo_de_puja"):
        assert clave in f, clave
    assert f["caja"]["fuente"] == "EL_PANEL" and f["caja"]["base"] == 12_000_000
    assert f["violaciones"] == [] and f["candidatos"] == 5
    assert f["xp"]["con_calendario"] is True


def test_la_base_prefiere_la_caja_de_esta_vuelta():
    from src.analysis import la_caja_de_la_vuelta as C

    foto = {"saldo": 5_000_000, "maximo_de_puja": 9_000_000,
            "pujas_vivas": {"77": {"offer_id": 1, "amount": 1_500_000}},
            "cobros_seguros": [], "cobros_probables": []}
    with tempfile.TemporaryDirectory() as tmp, _Entorno(GITHUB_RUN_ID=None,
                                                         GITHUB_RUN_ATTEMPT=None):
        ruta = Path(tmp) / "caja.json"
        ruta.write_text(json.dumps(C.nueva_caja(foto, [], ahora=AHORA - timedelta(minutes=10))),
                        encoding="utf-8")
        b = M.la_base(_status(), AHORA, caja_ruta=ruta, carpeta_fotos=tmp, calendario={})
        assert b["fuente"] == "LA_CAJA_DE_LA_VUELTA"
        assert b["base"] == 3_500_000 and b["ya_pujados"] == {77}
        # Una caja de hace dos horas es de otra vuelta: el panel.
        ruta.write_text(json.dumps(C.nueva_caja(foto, [], ahora=AHORA - timedelta(hours=2))),
                        encoding="utf-8")
        b = M.la_base(_status(saldo=7_000_000), AHORA, caja_ruta=ruta, carpeta_fotos=tmp,
                      calendario={})
        assert b["fuente"] == "EL_PANEL" and b["base"] == 7_000_000


# ============================================================
# 7. EL LIBRO Y EL CABLEADO
# ============================================================

def test_el_libro_esta_en_la_lista():
    from src.estado.los_libros import LIBROS

    ruta = M.PLAN.as_posix()
    assert ruta.endswith("gestor/plan_sombra.jsonl") and not M.PLAN.is_absolute()
    assert ruta in {libro["ruta"] for libro in LIBROS}
    assert f"!/{ruta}" in (RAIZ / ".gitignore").read_text(encoding="utf-8")


def test_la_mejora_de_siempre_la_llama_al_final_y_en_un_try():
    from src.actions import la_mejora_del_once as L

    fuente = inspect.getsource(L.main)
    assert fuente.count("en_la_vuelta()") == 1
    cola = fuente[fuente.index("en_la_vuelta()"):]
    assert "except Exception" in cola and cola.rstrip().endswith("return 0")
    trozo = fuente[:fuente.index("en_la_vuelta()")]
    assert "try:" in [x.strip() for x in trozo.rstrip().splitlines()[-3:]]
    # `correr` (lo que prueban las guardias de la mejora) no la llama.
    assert "en_la_vuelta" not in inspect.getsource(L.correr)


# ============================================================
# 8. CON BASURA, NADA LANZA
# ============================================================

def test_con_basura_nada_lanza():
    basura = (None, "x", [], {}, -1, float("nan"), object(), True)
    for b in basura:
        M.los_objetivos(b)
        M.la_orden_vive(b, b)
        M.los_protegidos(b, b, b)
        M.los_vetados(b, b)
        M.cumple_el_criterio({"posicion": b, "ff": b, "forma": b} if b is not None else {},
                             {"forma": b}, b)
        M.el_proximo_reset(b)
        M.la_caja_del_plan(b, b, b, maximo_de_puja=b, resuelve=b)
        M.comprobar_la_caja(b, b, b)
        M.violaciones(b, b)
        M.los_cierres_de_antes(b, b)
        M.las_ofertas(b)
        r = M.proponer(once=b, mercado=b, liga=b, ctx=b, modelo=b, caja=b, objetivos=b,
                       cierres=b if isinstance(b, (list, tuple)) else (),
                       protegidos=frozenset(), vetados=frozenset(), ya_pujados=frozenset(),
                       plantilla=frozenset(), ofertas=b, probabilidades=b)
        assert set(r) == {"cambios", "descartados", "candidatos", "violaciones", "motivo"}
    with tempfile.TemporaryDirectory() as tmp, _Entorno(**{ENV: "1"}):
        r = M.correr(ahora=AHORA, rutas={k: str(Path(tmp) / k) for k in (
            "status", "calendario", "cierres", "escaparate", "tablon", "precios", "pujas",
            "caja", "fotos", "objetivos", "orden")}, apuntar_en=Path(tmp) / "plan.jsonl")
        assert r["motivo"].startswith("SIN_DATOS"), r["motivo"]
        assert r["apuntada"] is True


if __name__ == "__main__":
    pruebas = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for prueba in pruebas:
        prueba()
        print(f"ok  {prueba.__name__}")
    print(f"{len(pruebas)} pruebas en verde")
