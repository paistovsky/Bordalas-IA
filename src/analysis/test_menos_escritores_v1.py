"""
Menos escritores (hito 4, 05/12/2026): el mapa y los dos interruptores.

LO QUE HABIA

    17 o 18 sitios que escriben en Biwenger, cada uno con su foto, y ningun
    sitio que dijera cuales son, desde que paso del YAML corren y con que
    interruptor se apagan. Ni siquiera los que escriben sin ser codigo: los
    turnos de Claude (por la orden), el agente de las 08:22 y el dueño a
    mano.

LO QUE SE HACE

    1. `docs/LOS-ESCRITORES.md`: el mapa, con lo que se pierde al apagar
       cada uno y que hacer con lo que deja abierto.
    2. `BORDALAS_SIN_CARRIL` (la_rendija / v10._correr_el_carril) y
       `BORDALAS_SIN_COMPRA_V10` (v10: BUY en sombra y sin EXIT_LISTING;
       CANCEL_COUNTER sigue). Los dos apagados: todo como hoy.

LO QUE VIGILA ESTE FICHERO

    - Que el mapa no se quede viejo: cada fichero de `src/` que llama a una
      escritura del cliente (o a `ejecutar` de la orden) esta nombrado en
      el mapa. Si mañana alguien arma otro escritor, esto se pone rojo el
      mismo dia.
    - Que no haya escrituras por fuera del cliente (POST, PUT o DELETE
      sueltos), que es lo que hace que el mapa sea completo.
    - Que los dos interruptores lean el patron de la casa y tengan su frase
      en el panel.

    Lo que hacen los interruptores en la vuelta lo miden
    `test_esta_enchufado_v1` (el carril) y `test_v10_full_autonomous_live`
    (V10), con cada interruptor puesto y quitado.

    No lee estado externo ni sale a la red: solo el codigo y el mapa.
"""

from __future__ import annotations

import ast
import os

from pathlib import Path
from unittest.mock import patch


RAIZ = Path(__file__).parents[2]

MAPA = RAIZ / "docs" / "LOS-ESCRITORES.md"

CLIENTE = RAIZ / "src" / "biwenger" / "write_client.py"

ESCRITURAS = {
    "place_bid",
    "cancel_bid",
    "counter_offer",
    "accept_offer",
    "reject_offer",
    "list_player_for_sale",
    "save_lineup",
    "redeem_daily_streak",
}

SIN_CARRIL = "BORDALAS_SIN_CARRIL"
SIN_COMPRA_V10 = "BORDALAS_SIN_COMPRA_V10"


def _lee(ruta: Path) -> str:
    if not ruta.exists():
        raise AssertionError(f"no existe {ruta}")

    return ruta.read_text(encoding="utf-8")


def _ficheros_de_src() -> list:
    return [
        f
        for f in sorted((RAIZ / "src").rglob("*.py"))
        if "__pycache__" not in f.parts
        and not f.name.startswith("test_")
    ]


def _quien_escribe() -> dict:
    """
    {fichero: {escrituras}} de `src/`, del arbol y no de un grep: las
    llamadas `x.place_bid(...)` y la importacion de `ejecutar` de la orden.
    """

    salida = {}

    for f in _ficheros_de_src():

        if f.resolve() == CLIENTE.resolve():
            continue

        try:
            arbol = ast.parse(_lee(f))
        except (SyntaxError, AssertionError):
            continue

        vistas = set()

        for nodo in ast.walk(arbol):

            if (
                isinstance(nodo, ast.Call)
                and isinstance(nodo.func, ast.Attribute)
                and nodo.func.attr in ESCRITURAS
            ):
                vistas.add(nodo.func.attr)

            elif (
                isinstance(nodo, ast.ImportFrom)
                and nodo.module == "src.actions.la_orden_del_gestor"
                and any(a.name == "ejecutar" for a in nodo.names)
            ):
                vistas.add("ejecutar")

        if vistas:
            salida[f] = vistas

    return salida


def _nombrado(fichero: Path, mapa: str) -> bool:
    """Por su nombre de fichero o por su modulo (`src.x.y`)."""

    relativo = fichero.relative_to(RAIZ).with_suffix("")
    modulo = ".".join(relativo.parts)

    return f"{fichero.stem}.py" in mapa or modulo in mapa


# ============================================================
# 1. EL MAPA
# ============================================================


def test_el_buscador_de_escritores_no_miente() -> None:
    """Uno que dice que no hay nadie no comprueba nada."""

    quien = {f.name: v for f, v in _quien_escribe().items()}

    for fichero, escritura in (
        ("carril_executor.py", "place_bid"),
        ("autopilot_executor.py", "save_lineup"),
        ("la_racha.py", "redeem_daily_streak"),
        ("v10_full_autonomous_live.py", "cancel_bid"),
        ("la_mejora_del_once.py", "ejecutar"),
    ):
        assert escritura in quien.get(fichero, set()), (fichero, quien.get(fichero))

    # Regla 24: si la busqueda se vaciara, la guardia pasaria en vacio.
    assert len(quien) >= 20, sorted(quien)


def test_el_mapa_nombra_a_todos_los_que_escriben() -> None:
    """
    Cada fichero de `src/` que escribe en Biwenger sale en el mapa. Si
    alguien arma un escritor nuevo, se apunta en docs/LOS-ESCRITORES.md
    con su paso, su interruptor y si esta encendido.
    """

    mapa = _lee(MAPA)

    fuera = sorted(
        str(f.relative_to(RAIZ))
        for f in _quien_escribe()
        if not _nombrado(f, mapa)
    )

    assert not fuera, (
        "estos ficheros escriben en Biwenger y no estan en "
        "docs/LOS-ESCRITORES.md: " + ", ".join(fuera)
    )


def test_no_hay_escrituras_por_fuera_del_cliente() -> None:
    """
    El mapa es completo porque todo pasa por `write_client`. Un POST, PUT
    o DELETE suelto seria un escritor que el mapa no ve. Se permiten los
    logins (cliente de lectura y dos guiones viejos de inspeccion).
    """

    permitidos = {
        RAIZ / "src" / "biwenger" / "client.py",
        CLIENTE,
        RAIZ / "src" / "inspect_biwenger.py",
        RAIZ / "src" / "inspect_plantilla.py",
    }

    sueltos = []

    for f in _ficheros_de_src():

        if f in permitidos:
            continue

        try:
            arbol = ast.parse(_lee(f))
        except (SyntaxError, AssertionError):
            continue

        for nodo in ast.walk(arbol):
            if (
                isinstance(nodo, ast.Call)
                and isinstance(nodo.func, ast.Attribute)
                and nodo.func.attr in {"post", "put", "delete", "patch"}
                and isinstance(nodo.func.value, (ast.Attribute, ast.Name))
                and (
                    getattr(nodo.func.value, "attr", None) == "session"
                    or getattr(nodo.func.value, "id", None)
                    in {"requests", "session"}
                )
            ):
                sueltos.append(
                    f"{f.relative_to(RAIZ)}:{nodo.lineno}"
                )

    assert not sueltos, (
        "escrituras HTTP por fuera de write_client (el mapa no las ve): "
        + ", ".join(sueltos)
    )


def test_el_mapa_dice_lo_que_hay_que_decir() -> None:
    """Lo que el hito pide que el mapa cuente, que este."""

    mapa = _lee(MAPA)

    for frase in (
        SIN_CARRIL,
        SIN_COMPRA_V10,
        "ESCAPARATE_APAGADO",
        "RENDIJA_APAGADA",
        "CANCEL_COUNTER",
        "BORDALAS_LA_ROTACION",
        "Trent",
        "Remiro",
        "08:22",
        "trig_",
        "a mano",
        "la_orden_del_gestor.json",
    ):
        assert frase in mapa, f"el mapa no habla de «{frase}»"


# ============================================================
# 2. LOS DOS INTERRUPTORES
# ============================================================


def test_los_nombres_son_los_del_mapa() -> None:
    from src.analysis.la_rendija import SIN_CARRIL_ENV

    import src.v10_full_autonomous_live as ciclo

    assert SIN_CARRIL_ENV == SIN_CARRIL
    assert ciclo.SIN_COMPRA_V10_ENV == SIN_COMPRA_V10


def test_los_interruptores_leen_el_patron_de_la_casa() -> None:
    """1/true/si/yes (con espacios y mayusculas) encienden; nada mas."""

    from src.analysis.la_rendija import sin_carril

    import src.v10_full_autonomous_live as ciclo

    limpio = {
        k: v
        for k, v in os.environ.items()
        if k not in (SIN_CARRIL, SIN_COMPRA_V10)
    }

    for nombre, lee in (
        (SIN_CARRIL, sin_carril),
        (SIN_COMPRA_V10, ciclo._sin_compra_v10),
    ):
        with patch.dict(os.environ, limpio, clear=True):
            assert lee() is False, f"{nombre} quitado tiene que ser False"

        for valor in ("1", "true", "si", "yes", " TRUE ", "Si"):
            with patch.dict(os.environ, {**limpio, nombre: valor}, clear=True):
                assert lee() is True, (nombre, valor)

        for valor in ("", "0", "no", "false", "2", "sí"):
            with patch.dict(os.environ, {**limpio, nombre: valor}, clear=True):
                assert lee() is False, (nombre, valor)


def test_los_interruptores_tienen_su_frase_en_el_panel() -> None:
    from src.telemetry.el_tablon import QUE_HACE

    assert len(QUE_HACE.get(SIN_CARRIL) or "") > 40, QUE_HACE.get(SIN_CARRIL)
    # Quien sigue pujando lo dice el interruptor de cada uno, no esta
    # frase: decia «la mejora» con la mejora apagada desde el 05/12.
    assert "siguen pujando" not in QUE_HACE[SIN_CARRIL], QUE_HACE[SIN_CARRIL]

    frase = QUE_HACE.get(SIN_COMPRA_V10) or ""

    assert len(frase) > 40, frase
    assert "CANCEL_COUNTER" in frase, (
        "la frase tiene que decir que la guardia de las contraofertas sigue"
    )


TESTS = [
    test_el_buscador_de_escritores_no_miente,
    test_el_mapa_nombra_a_todos_los_que_escriben,
    test_no_hay_escrituras_por_fuera_del_cliente,
    test_el_mapa_dice_lo_que_hay_que_decir,
    test_los_nombres_son_los_del_mapa,
    test_los_interruptores_leen_el_patron_de_la_casa,
    test_los_interruptores_tienen_su_frase_en_el_panel,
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

    print("=" * 60)
    print(
        f"MENOS ESCRITORES V1: {len(TESTS) - fallos}/{len(TESTS)} OK"
    )
    print("=" * 60)

    if fallos:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
