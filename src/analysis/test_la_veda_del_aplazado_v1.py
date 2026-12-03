"""
LA VEDA DEL APLAZADO (03/12/2026). Guardias de
`BORDALAS_LA_VEDA_DEL_APLAZADO` (`src/analysis/el_once_no_se_toca_en_juego.py`:
`en_veda`, `por_que_no_se_guarda`).

QUE SE COMPRUEBA

    1. Nace apagada, se lee en un sitio, tiene frase en el tablon.
    2. `en_veda` con un calendario de mentira: del final de la J9 (entera)
       al aplazado de la J6, veda; con el aplazado jugandose, no (eso es
       «en juego»); despues, no. Un ADELANTADO (jornada mayor que la ultima
       jugada) no veda. Sin calendario, no veda.
    3. `por_que_no_se_guarda`: apagada, como siempre; encendida y en veda,
       el motivo LA_VEDA_DEL_APLAZADO; con la ronda en juego manda el motivo
       de siempre.
    4. Con basura no lanza.
"""

import os
import sys
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).parents[2]
sys.path.insert(0, str(RAIZ))

from src.analysis import el_once_no_se_toca_en_juego as M   # noqa: E402

ENV_VEDA = "BORDALAS_LA_VEDA_DEL_APLAZADO"
ENV_JUEGO = "BORDALAS_EL_ONCE_NO_SE_TOCA_EN_JUEGO"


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


def _p(j, casa, fuera, cuando):
    return {"matchday": j, "home": f"Equipo {casa}", "away": f"Equipo {fuera}", "kickoff": cuando}


# La J9 entera (vie 16/10 - lun 19/10), el aplazado de la J6 (mie 21/10
# 20:00), la J10 entera (23/10 - 26/10) y un ADELANTADO de la J12 (dos
# partidos, mie 28/10 19:00 y 21:30).
CAL = {"matchdays": [
    {"matchday": 9, "matches": [
        _p(9, 7, 1, "2026-10-16T21:00:00+02:00"), _p(9, 8, 9, "2026-10-17T16:00:00+02:00"),
        _p(9, 2, 10, "2026-10-17T18:30:00+02:00"), _p(9, 3, 4, "2026-10-18T14:00:00+02:00"),
        _p(9, 5, 6, "2026-10-19T21:00:00+02:00"),
    ]},
    {"matchday": 6, "matches": [_p(6, 11, 12, "2026-10-21T20:00:00+02:00")]},
    {"matchday": 10, "matches": [
        _p(10, 7, 8, "2026-10-23T21:00:00+02:00"), _p(10, 9, 10, "2026-10-24T16:00:00+02:00"),
        _p(10, 1, 2, "2026-10-24T18:30:00+02:00"), _p(10, 3, 4, "2026-10-25T14:00:00+01:00"),
        _p(10, 5, 6, "2026-10-26T21:00:00+01:00"),
    ]},
    {"matchday": 12, "matches": [
        _p(12, 1, 3, "2026-10-28T19:00:00+01:00"), _p(12, 2, 4, "2026-10-28T21:30:00+01:00"),
    ]},
]}


def _utc(*a):
    return datetime(*a, tzinfo=timezone.utc)


def test_nace_apagada_un_lector_y_su_frase():
    assert M.ENV_VEDA == ENV_VEDA
    with _Entorno(**{ENV_VEDA: None}):
        assert M.la_veda_activa() is False
    for v in ("", "0", "off", "no", "2"):
        with _Entorno(**{ENV_VEDA: v}):
            assert M.la_veda_activa() is False, v
    from src.analysis.el_paso_0 import ENCENDIDO
    for v in ENCENDIDO:
        with _Entorno(**{ENV_VEDA: v}):
            assert M.la_veda_activa() is True, v
    lectores = []
    for camino in (RAIZ / "src").rglob("*.py"):
        if camino.name.startswith("test_") or "PRE_" in camino.name or "BACKUP" in camino.name:
            continue
        if ENV_VEDA in camino.read_text(errors="ignore") and camino.name != "el_tablon.py":
            lectores.append(camino.name)
    assert lectores == ["el_once_no_se_toca_en_juego.py"], lectores
    from src.telemetry.el_tablon import QUE_HACE
    assert ENV_VEDA in QUE_HACE and len(QUE_HACE[ENV_VEDA]) > 40


def test_en_veda():
    # Martes 20/10 (la J9 entera acabo el lunes; la proxima es el aplazado
    # de la J6, jornada menor): veda.
    assert M.en_veda(_utc(2026, 10, 20, 8, 0), CAL) == "J6 aplazada (21/10 20:00)"
    # Lunes 19/10 por la noche, a 1 h del final de la J9 (+3 h): en juego, no veda.
    assert M.en_veda(_utc(2026, 10, 19, 20, 0), CAL) is None
    # Miercoles 21/10 a las 19:00 de Madrid: aun veda.
    assert M.en_veda(_utc(2026, 10, 21, 17, 0), CAL) == "J6 aplazada (21/10 20:00)"
    # Con el aplazado jugandose: en juego, no veda.
    assert M.en_veda(_utc(2026, 10, 21, 18, 30), CAL) is None
    assert M.en_juego(_utc(2026, 10, 21, 18, 30), CAL)
    # Jueves 22/10: la proxima es la J10 entera: no veda.
    assert M.en_veda(_utc(2026, 10, 22, 8, 0), CAL) is None
    # Martes 27/10: la proxima es el ADELANTADO de la J12 (12 > 10): no veda.
    assert M.en_veda(_utc(2026, 10, 27, 10, 0), CAL) is None
    # Antes de jugar ninguna ronda entera: no veda.
    assert M.en_veda(_utc(2026, 10, 10, 10, 0), CAL) is None
    # Sin calendario: no veda.
    assert M.en_veda(_utc(2026, 10, 20, 8, 0), {}) is None


def test_por_que_no_se_guarda():
    martes = _utc(2026, 10, 20, 8, 0)
    sabado = _utc(2026, 10, 17, 10, 0)
    with _Entorno(**{ENV_VEDA: None, ENV_JUEGO: None}):
        assert M.por_que_no_se_guarda(martes, CAL) is None
        assert M.por_que_no_se_guarda(sabado, CAL) is None
    with _Entorno(**{ENV_VEDA: None, ENV_JUEGO: "1"}):
        assert M.por_que_no_se_guarda(martes, CAL) is None
        assert M.por_que_no_se_guarda(sabado, CAL).startswith("EL_ONCE_NO_SE_TOCA_EN_JUEGO")
    with _Entorno(**{ENV_VEDA: "1", ENV_JUEGO: None}):
        assert M.por_que_no_se_guarda(martes, CAL).startswith("LA_VEDA_DEL_APLAZADO")
        assert M.por_que_no_se_guarda(sabado, CAL) is None
        assert M.por_que_no_se_guarda(_utc(2026, 10, 22, 8, 0), CAL) is None
    with _Entorno(**{ENV_VEDA: "1", ENV_JUEGO: "1"}):
        assert M.por_que_no_se_guarda(martes, CAL).startswith("LA_VEDA_DEL_APLAZADO")
        assert M.por_que_no_se_guarda(sabado, CAL).startswith("EL_ONCE_NO_SE_TOCA_EN_JUEGO")
        assert M.por_que_no_se_guarda(_utc(2026, 10, 27, 10, 0), CAL) is None


def test_con_basura_no_lanza():
    with _Entorno(**{ENV_VEDA: "1"}):
        for cal in (None, "x", {"matchdays": "x"}, {"matchdays": [{"matchday": None}]}):
            M.en_veda(_utc(2026, 10, 20, 8, 0), cal)
            M.por_que_no_se_guarda(_utc(2026, 10, 20, 8, 0), cal)
        assert M.en_veda("x", CAL) is None


if __name__ == "__main__":
    pruebas = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for prueba in pruebas:
        prueba()
        print(f"ok  {prueba.__name__}")
    print(f"{len(pruebas)} pruebas en verde")
