"""
EL PANEL DEL GESTOR (04/12/2026, «todo al panel web»).

QUE SE COMPRUEBA

    1. `apuntar` pone lo nuevo arriba, guarda como mucho 40 y rechaza un
       tipo que no existe.
    2. `el_parte_del_gestor` lee lo apuntado, lo mas reciente primero, y
       con un fichero roto o que no existe devuelve ok False sin lanzar.
    3. El fichero del repo se lee.
"""

import json
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).parents[2]
sys.path.insert(0, str(RAIZ))

from scripts.apuntar_en_el_panel import apuntar, MAXIMO          # noqa: E402
from src.telemetry.el_tablon import el_parte_del_gestor, PANEL_DEL_GESTOR  # noqa: E402

MADRID = timezone(timedelta(hours=1))


def test_apuntar_y_leer():
    with tempfile.TemporaryDirectory() as d:
        ruta = Path(d) / "panel.json"
        for i in range(MAXIMO + 5):
            apuntar("parte", f"t{i}", "x", ruta=ruta, ahora=datetime(2026, 12, 1, 8, 0, tzinfo=MADRID) + timedelta(minutes=i))
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        assert len(datos["entradas"]) == MAXIMO
        assert datos["entradas"][0]["titulo"] == f"t{MAXIMO + 4}"
        r = el_parte_del_gestor(ruta, n=3)
        assert r["ok"] and r["n"] == 3
        assert [e["titulo"] for e in r["entradas"]] == [f"t{MAXIMO + 4}", f"t{MAXIMO + 3}", f"t{MAXIMO + 2}"]
        try:
            apuntar("inventado", "a", "b", ruta=ruta)
            raise AssertionError("tipo inventado aceptado")
        except ValueError:
            pass


def test_roto_no_lanza():
    with tempfile.TemporaryDirectory() as d:
        roto = Path(d) / "roto.json"
        roto.write_text("{no es json", encoding="utf-8")
        assert el_parte_del_gestor(roto)["ok"] is False
        assert el_parte_del_gestor(Path(d) / "no_existe.json")["ok"] is False


def test_el_del_repo_se_lee():
    r = el_parte_del_gestor(PANEL_DEL_GESTOR)
    assert r["ok"] and r["n"] >= 1


if __name__ == "__main__":
    pruebas = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for prueba in pruebas:
        prueba()
        print(f"ok  {prueba.__name__}")
    print(f"{len(pruebas)} pruebas en verde")
