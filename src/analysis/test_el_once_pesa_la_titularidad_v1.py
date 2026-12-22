"""
EL ONCE PESA LA TITULARIDAD (16/12/2026). Guardias de
`BORDALAS_EL_ONCE_PESA_LA_TITULARIDAD` (`src/analysis/el_once_pesa_la_titularidad.py`,
cableado en `lineup_engine.weekly_expected_value` / `prepare_players` /
`build_lineup` y `lineup_monitor.build_lineup_monitor_state`), y de las
piezas de `scripts/la_prueba_de_la_titularidad.py`.

QUE SE COMPRUEBA

    1. Nace apagado, se lee en un sitio al llamarse, nunca lanza, tiene
       frase en el tablon, esta en la verja y NO en el YAML.
    2. Sin el argumento nuevo, la vara es la de siempre (la cuenta de main,
       escrita aqui a mano), en toda la rejilla.
    3. Los limites: con el argumento y calidad >= 0 la vara nunca sube
       (con calidad negativa se acerca a 0), es la misma al 100 %, el 0 %
       sin la marca del cero va a 0 (sin el suelo; con el, por raiz de
       0,05, prueba 11) y con ella sigue con el 0,05, el orden por P se
       mantiene desde el 0 % y es exactamente la de siempre por raiz de
       P.
    4. El caso del 15/12 (J17): apagado, el 3-5-2 de la vuelta de las
       17:37 con Cabrera (FF 40 %, vara 0,459) y Javi (80 %, 0,434) en el
       banquillo; con el, Javi dentro y Cabrera fuera.
    5. Apagado, la huella del once es la de main (sha256 del once entero,
       calculada con el codigo de main), a cualquier hora (sin las
       correcciones de jerarquia de `config/`), y quien valora
       (`build_lineup` sin el argumento) la ve igual aunque el interruptor
       este puesto.
    6. El monitor pide el argumento solo con el interruptor.
    7. La prueba hacia atras usa la vara de verdad y elige a Javi.
    8. Con basura no lanza.
    9. El 0 % sin la marca del cero (pagina de otra jornada) no adelanta a
       nadie de su escalon con P > 0 (revision del 16/12/2026).
   10. EL SUELO DEL PESO (segunda revision, 17/12/2026): con el cero en
       juego y la misma calidad (>= 0), el 0 % CON la marca no adelanta a
       nadie de su escalon con P > 0 que apagado vaya por delante, ni,
       hasta el 5 %, a nadie de otro; y en el once del 15/12 con Javi
       lesionado y Cabrera al 0 % de esta jornada, Marc Santos (Reserva,
       1-20 %) juega como apagado.
   11. LOS DOS CEROS CON EL SUELO (tercera mirada, 18/12/2026): con el
       suelo, la vara es la de apagado por max(P; 0,05)^k para todos los
       que tienen P, el 0 % sin la marca tambien. Hasta el 5 % (los dos 0 %
       incluidos) el orden es el de apagado con cualquier escalon y
       calidad; con calidad > 0 nadie adelanta a quien apagado va delante
       con una P mayor o igual; con calidad negativa el de menos P si
       puede, con el cero o sin el. Y en el once del 15/12 con Marc
       lesionado, Kike Salas (0 % de la J16) juega por delante de Cabrera
       (0 % de esta jornada), como apagado.

Sin red, sin `data/`, sin `config/correcciones_jerarquia.json`, con el
tablero en una carpeta temporal. Cada prueba
pone y quita sus interruptores (doctrina 104).
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import tempfile

from pathlib import Path


RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

import src.analysis.candidate_starter_lookup as lookup              # noqa: E402
import src.analysis.lineup_engine as motor                          # noqa: E402
import src.analysis.lineup_monitor as monitor                       # noqa: E402
import src.intelligence.correcciones_jerarquia as correcciones      # noqa: E402
import src.intelligence.futbolfantasy_provider as ff                # noqa: E402

from datetime import date                                           # noqa: E402

from src.analysis.position_factor import factor_for                 # noqa: E402


ENV = "BORDALAS_EL_ONCE_PESA_LA_TITULARIDAD"

# Los del once que podrian cambiar lo que se mide aqui y no son de esta
# guardia: se quitan mientras corre (doctrina 104).
AJENOS = {
    "BORDALAS_EL_CALENDARIO_EN_EL_ONCE": None,
    "BORDALAS_EL_ONCE_SIN_LOS_QUE_SE_VAN": None,
    "BORDALAS_EL_ONCE_QUE_SE_PUEDE_ESCRIBIR": None,
    "BORDALAS_EL_QUE_SE_QUEDA_SIN_DATO": None,
    "BORDALAS_LA_VEDA_DEL_APLAZADO": None,
    "BORDALAS_EL_ONCE_NO_SE_TOCA_EN_JUEGO": None,
    "BORDALAS_CALIDAD_ETIQUETA": None,
    "BORDALAS_VARA_PLANA": None,
    "BORDALAS_EL_CERO_DE_FF": None,
    "BORDALAS_EL_ONCE_SIN_FACTOR_DE_LINEA": None,
    "BORDALAS_LA_JORNADA_DE_CADA_PAGINA": None,
    ENV: None,
}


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


class _EntornoRoto:
    def get(self, *a, **k):
        raise RuntimeError("entorno roto")


class _SinCorrecciones:
    """Las correcciones de jerarquia, a un fichero que no existe dentro de
    `carpeta` (`load_corrections` y la firma de la cache del lookup leen
    `correcciones_jerarquia.ARCHIVO` al llamarse). Se restaura al salir."""

    def __init__(self, carpeta):
        self.ruta = Path(carpeta) / "sin_correcciones.json"

    def __enter__(self):
        self.antes = correcciones.ARCHIVO
        correcciones.ARCHIVO = self.ruta

    def __exit__(self, *a):
        correcciones.ARCHIVO = self.antes


class _Reloj:
    """`date.today()` del modulo de correcciones, movido a `dia`. Solo para
    comprobar que la huella no depende de la fecha."""

    def __init__(self, dia):
        self.dia = dia

    def __enter__(self):
        dia = self.dia

        class _Fecha(date):
            @classmethod
            def today(cls):
                return dia

        self.antes = correcciones.date
        correcciones.date = _Fecha

    def __exit__(self, *a):
        correcciones.date = self.antes


# La tabla de banquillo y la escalera de main, tal cual (16/12/2026).
TABLA_DE_MAIN = {60: 0.70, 50: 0.50, 40: 0.35, 30: 0.20, 25: 0.45, 20: 0.08, 10: 0.03}
CALIDAD_DE_MAIN = {60: 1.00, 50: 0.92, 40: 0.80, 30: 0.62, 25: 0.50, 20: 0.38, 10: 0.25}


def _vara_de_main(jer, prob, posicion=None, calidad=None, al_cero=None):
    """La cuenta de `weekly_expected_value` de main, escrita a mano."""
    if prob is None:
        return 0.0
    escalon = int(jer) if jer else 30
    if escalon not in CALIDAD_DE_MAIN:
        escalon = 30
    titular = max(0.0, min(1.0, float(prob) / 100.0))
    participacion = titular + (1.0 - titular) * TABLA_DE_MAIN[escalon]
    if al_cero is not None and float(prob) == 0.0:
        participacion = al_cero
    vara = participacion * (calidad if calidad is not None else CALIDAD_DE_MAIN[escalon])
    return vara if posicion is None else vara * factor_for(posicion)


# ------------------------------------------------------------------
# LA PLANTILLA DE LA VUELTA DE LAS 17:37 DEL 15/12 (J17)
# ------------------------------------------------------------------
#
#     Del status.json de esa vuelta (roster.players): FF, escalon, puntos,
#     partidos (casa + fuera), puntos de la temporada pasada, estado,
#     precio y equipo. Con ellos la calidad medida da la vara que vio el
#     once: Cabrera 0,459 y Javi 0,434 (lineup.players / lineup.bench).

SORIA, KIKE, CABRERA, IGLESIAS, FOFANA = 11, 28115, 11800, 23840, 43272
OLASAGASTI, CISS, GUIDO, IVAN, ROBERTO = 29661, 24326, 163, 12403, 35678
ISI, HERRERA, JAVI, MARC, RAMON, YAMAL, ABDE = 5069, 18251, 33839, 42277, 41411, 26271, 30510

# id: (nombre, equipo, precio, posicion, FF %, escalon, puntos, casa, fuera, pasada, estado)
PLANTILLA = {
    SORIA: ("David Soria", 16, 4_260_000, 1, 95.0, 50, 88, 8, 8, 196, "ok"),
    KIKE: ("Kike Salas", 17, 6_660_000, 2, 95.0, 50, 85, 7, 7, 135, "ok"),
    CABRERA: ("Cabrera", 7, 5_030_000, 2, 40.0, 50, 62, 6, 6, 174, "ok"),
    IGLESIAS: ("Juan Iglesias", 17, 4_710_000, 2, 95.0, 50, 86, 8, 8, 154, "warned"),
    FOFANA: ("Fofana", 17, 6_400_000, 3, 95.0, 50, 82, 6, 7, 0, "ok"),
    OLASAGASTI: ("Olasagasti", 10, 3_390_000, 3, 90.0, 50, 80, 8, 8, 121, "ok"),
    CISS: ("Pathé Ciss", 14, 2_870_000, 3, 90.0, 50, 60, 7, 8, 142, "ok"),
    GUIDO: ("Guido Rodríguez", 18, 2_810_000, 3, 80.0, 50, 51, 7, 5, 96, "ok"),
    IVAN: ("Iván Martín", 812, 2_200_000, 3, 50.0, 50, 60, 7, 7, 139, "ok"),
    ROBERTO: ("Roberto Fernández", 7, 7_480_000, 4, 90.0, 50, 104, 8, 8, 157, "ok"),
    ISI: ("Isi Palazón", 14, 2_880_000, 4, 70.0, 30, 41, 6, 5, 130, "ok"),
    HERRERA: ("Sergio Herrera", 16, 1_660_000, 1, 95.0, 40, 41, 5, 5, 159, "ok"),
    JAVI: ("Javi Rodríguez", 5, 1_680_000, 2, 80.0, 40, 45, 5, 6, 120, "ok"),
    MARC: ("Marc Santos", 10, 800_000, 2, 80.0, 20, 24, 4, 3, 0, "ok"),
    RAMON: ("Ramón Enríquez", 65, 430_000, 3, 50.0, 25, 32, 6, 8, 0, "ok"),
    YAMAL: ("Yamal", 3, 23_290_000, 4, 0.0, 60, 177, 8, 7, 266, "injured"),
    ABDE: ("Abde Rebbach", 10, 1_210_000, 4, 60.0, 40, 54, 8, 8, 109, "warned"),
}

# El once que escribio la vuelta de las 17:37 (status.json, lineup.players).
ONCE_DEL_15 = [SORIA, KIKE, IGLESIAS, CABRERA, FOFANA, OLASAGASTI, CISS, GUIDO,
               IVAN, ROBERTO, ISI]

JORNADA = 17


def _foto():
    catalogo = {"data": {
        "players": {str(p): {"id": p, "name": v[0], "teamID": v[1], "price": v[2], "position": v[3]}
                    for p, v in PLANTILLA.items()},
        "teams": {},
    }}
    return {
        "my_team": [{"id": p, "name": v[0], "teamID": v[1], "price": v[2], "position": v[3],
                     "status": v[10], "points": v[6], "played_home": v[7], "played_away": v[8],
                     "pointsLastSeason": v[9]}
                    for p, v in PLANTILLA.items()],
        "market": {"sales": []},
        "catalog": catalogo,
    }


def _entrada(pid):
    nombre, _, _, _, prob, jer = PLANTILLA[pid][:6]
    return {
        "player_id": pid, "player_name": nombre, "team": "x", "scope": "ROSTER",
        "starter_probability": prob, "consensus": ff.vote_label(prob),
        "source": "FUTBOLFANTASY", "source_coverage": 1,
        "hierarchy": {"value": jer, "label": ff.HIERARCHY_LABELS.get(jer),
                      "franchise": jer >= ff.FRANCHISE_TIER},
        "availability": {"code": 0, "label": "DISPONIBLE", "can_play": True,
                         "sanctioned": False, "booked": False},
        "match": {"method": "VALUE_AND_NAME", "confidence": "ALTA"},
        "ff_page_matchday": JORNADA, "ff_page_lineup": "POSIBLE", "ff_de_otra_jornada": False,
    }


def _tablero():
    return {"version": "V12.0", "updated_at": "2026-12-15T16:37:00+00:00", "matchday": JORNADA,
            "metadata": {}, "players": [_entrada(p) for p in PLANTILLA]}


def _once(entorno=None, tablero=None, **argumentos):
    """`build_lineup` con el tablero del 15/12 (sin red ni `data/`).
    Devuelve (ids, formacion, once).

    SIN LAS CORRECCIONES DE JERARQUIA (revision del 16/12/2026): el lookup
    lee `config/correcciones_jerarquia.json` con la fecha de hoy, y la de
    Ramon (REVULSIVO, caduca el 19/12) cambiaba su ficha del once al
    caducar: la huella de la prueba 5 se ponia en rojo el 20/12 sin tocar
    una linea. Aqui apunta a un fichero que no existe, en la carpeta
    temporal: sin correcciones, a cualquier hora y con cualquier fichero."""
    original = lookup.BOARD_FILE
    antes = lookup.expected_matchday()
    with tempfile.TemporaryDirectory() as carpeta, _Entorno(**{**AJENOS, **(entorno or {})}), \
            _SinCorrecciones(carpeta):
        lookup.BOARD_FILE = Path(carpeta) / "board.json"
        lookup.BOARD_FILE.write_text(json.dumps(tablero or _tablero()), encoding="utf-8")
        lookup.set_expected_matchday(JORNADA)
        motor._MULTISOURCE_STARTER_CACHE.clear()
        try:
            once = motor.build_lineup(_foto(), {"lookup": {}}, **argumentos)
        finally:
            lookup.BOARD_FILE = original
            lookup.set_expected_matchday(antes)
            motor._MULTISOURCE_STARTER_CACHE.clear()
    return sorted(p["id"] for p in once["selected"]), once["formation_name"], once


def _vara(once, pid):
    for clave in ("selected", "bench", "players"):
        for p in once.get(clave) or []:
            if p.get("id") == pid and "weekly_expected_value" in p:
                return p["weekly_expected_value"]
    return None


def _canonico(valor):
    """Los reales a 6 decimales: Python 3.12 suma con compensacion
    (`sum`) y la ultima cifra de un score cambia entre 3.11 y 3.13."""
    if isinstance(valor, bool) or valor is None:
        return valor
    if isinstance(valor, float):
        return round(valor, 6)
    if isinstance(valor, dict):
        return {str(k): _canonico(v) for k, v in valor.items()}
    if isinstance(valor, (list, tuple)):
        return [_canonico(v) for v in valor]
    return valor


def _huella(once) -> str:
    return hashlib.sha256(
        json.dumps(_canonico(once), sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    ).hexdigest()


# La huella del once del 15/12 con el interruptor apagado, calculada con el
# codigo de main (origin/main 23b7142e, 16/12/2026) en Python 3.11 y 3.13,
# con los ajenos quitados y SIN las correcciones de jerarquia (`_SinCorrecciones`),
# con el reloj del 01/12/2026, del 16/12/2026, del 22/12/2026 y del 01/03/2027:
# `python -m src.analysis.test_el_once_pesa_la_titularidad_v1 --huella`.
HUELLA_DEL_ONCE_APAGADO = "9dd3debdf54b6f0dcc71a5b0c9c68d84dba24914b3a6aa0e50f9287f948d03d9"


# ------------------------------------------------------------------
# 1. APAGADO, UN LECTOR, SU FRASE, LA VERJA Y NO EL YAML
# ------------------------------------------------------------------

def test_nace_apagado_un_lector_y_su_frase():
    from src.analysis import el_once_pesa_la_titularidad as M

    assert M.ENV == ENV
    with _Entorno(**AJENOS):
        assert M.activa() is False and M.argumentos_del_once() == {}
        assert monitor._la_titularidad_del_once() == {}
    for valor in ("", "0", "off", "no", "2", "  ", "false", "on"):
        with _Entorno(**{**AJENOS, ENV: valor}):
            assert M.argumentos_del_once() == {}, valor
            assert monitor._la_titularidad_del_once() == {}, valor
    for valor in ("1", "true", "si", "yes", " TRUE ", "Si"):
        with _Entorno(**{**AJENOS, ENV: valor}):
            assert M.argumentos_del_once() == {"pesa_la_titularidad": True}, valor
            assert monitor._la_titularidad_del_once() == {"pesa_la_titularidad": True}, valor
            # Al llamarse, no al importarse.
            os.environ.pop(ENV, None)
            assert M.argumentos_del_once() == {}
    # Nunca lanza.
    real = os.environ
    os.environ = _EntornoRoto()
    try:
        assert M.activa() is False and M.argumentos_del_once() == {}
        assert monitor._la_titularidad_del_once() == {}
    finally:
        os.environ = real
    # Un solo lector.
    lectores = []
    for camino in (RAIZ / "src").rglob("*.py"):
        if camino.name.startswith("test_") or "PRE_" in camino.name or "BACKUP" in camino.name:
            continue
        if ENV in camino.read_text(errors="ignore") and camino.name != "el_tablon.py":
            lectores.append(camino.name)
    assert lectores == ["el_once_pesa_la_titularidad.py"], lectores
    from src.telemetry.el_tablon import QUE_HACE
    assert ENV in QUE_HACE and len(QUE_HACE[ENV]) > 40
    # Nace apagado: no esta en el YAML.
    yml = (RAIZ / ".github" / "workflows" / "bordalas-live.yml").read_text(encoding="utf-8")
    assert ENV not in yml
    from scripts.run_validation_gate import TESTS
    assert "src.analysis.test_el_once_pesa_la_titularidad_v1" in TESTS
    # El exponente: medido, entre 0 y 1 (con 1 la vara cae como P^2).
    assert M.EXPONENTE == 0.5 and motor._el_exponente_de_la_titularidad() == 0.5


# ------------------------------------------------------------------
# 2-3. LA VARA Y SUS LIMITES
# ------------------------------------------------------------------

JERARQUIAS = (None, 0, 10, 20, 25, 30, 40, 50, 60, 99)
PROBABILIDADES = (None, 0, 0.0, 0.5, 1, 20, 40, 50, 80, 99.5, 100, 130, -5)


def test_la_vara_de_siempre_sin_el_argumento():
    assert motor.HIERARCHY_BENCH_APPEARANCE == TABLA_DE_MAIN
    assert motor.HIERARCHY_MATCH_QUALITY == CALIDAD_DE_MAIN
    with _Entorno(**AJENOS):
        for jer in JERARQUIAS:
            for prob in PROBABILIDADES:
                for pos in (None, 1, 2, 3, 4):
                    for calidad in (None, 0.0, 0.5, 1.4):
                        esperado = _vara_de_main(jer, prob, pos, calidad)
                        assert motor.weekly_expected_value(jer, prob, pos, calidad) == esperado
                        assert motor.weekly_expected_value(
                            jer, prob, pos, calidad, peso_de_la_titularidad=None,
                        ) == esperado


def test_los_limites():
    k = 0.5
    with _Entorno(**AJENOS):
        for jer in JERARQUIAS:
            for pos in (None, 1, 2, 3, 4):
                # Con calidad negativa (la hay: puntos por partido < 0) la
                # vara se acerca a 0 en vez de bajar (revision del 16/12/2026).
                for calidad in (None, 0.0, 0.5, 1.4, -0.3):
                    for prob in PROBABILIDADES:
                        hoy = _vara_de_main(jer, prob, pos, calidad)
                        nueva = motor.weekly_expected_value(
                            jer, prob, pos, calidad, peso_de_la_titularidad=k)
                        if calidad is None or calidad >= 0.0:
                            # Nunca sube y nunca es negativa.
                            assert 0.0 <= nueva <= hoy + 1e-15, (jer, prob, pos, calidad, nueva, hoy)
                        else:
                            # Se acerca a 0 y no cambia de signo.
                            assert hoy - 1e-15 <= nueva <= 0.0, (jer, prob, pos, calidad, nueva, hoy)
                        if prob is None:
                            assert nueva == 0.0
                            continue
                        titular = max(0.0, min(1.0, float(prob) / 100.0))
                        if titular <= 0.0:
                            # Un 0 % (o menos) sin la marca del cero va con la
                            # vara en su P: 0 (revision del 16/12/2026)...
                            assert nueva == 0.0, (jer, prob, nueva)
                            # ...y con la marca, el 0,05 del cero, como hoy
                            # (la marca solo vale al 0 exacto: un -5 no la
                            # lleva y va a 0).
                            con_marca = motor.weekly_expected_value(
                                jer, prob, pos, calidad, participacion_al_cero=0.05,
                                peso_de_la_titularidad=k,
                            )
                            if float(prob) == 0.0:
                                assert con_marca == _vara_de_main(
                                    jer, prob, pos, calidad, al_cero=0.05), (jer, prob)
                            else:
                                assert con_marca == 0.0, (jer, prob, con_marca)
                        elif titular >= 1.0:
                            # Al 100 % (o mas), la misma.
                            assert nueva == hoy, (jer, prob)
                        else:
                            # Exactamente la de siempre por raiz de P.
                            assert abs(nueva - hoy * math.sqrt(titular)) < 1e-12, (jer, prob, nueva, hoy)
                    # Sigue el orden por P DESDE EL 0 % (sin la marca) hasta el
                    # 100 %: sube con calidad >= 0 y baja con calidad negativa,
                    # como apagado.
                    for baja, alta in ((0, 0.5), (0.5, 1), (1, 20), (20, 40), (40, 50), (50, 80),
                                       (80, 99.5), (99.5, 100)):
                        a = motor.weekly_expected_value(jer, baja, pos, calidad, peso_de_la_titularidad=k)
                        b = motor.weekly_expected_value(jer, alta, pos, calidad, peso_de_la_titularidad=k)
                        if calidad is None or calidad >= 0.0:
                            assert a <= b + 1e-15, (jer, baja, alta, a, b)
                        else:
                            assert a >= b - 1e-15, (jer, baja, alta, a, b)
                            assert _vara_de_main(jer, baja, pos, calidad) >= \
                                _vara_de_main(jer, alta, pos, calidad) - 1e-15
        # EL SUELO DEL PESO (segunda revision, 17/12/2026): con el suelo,
        # nunca sube, al 100 % la misma, los dos 0 % (con la marca su 0,05,
        # sin ella su tabla: tercera mirada, 18/12/2026) por raiz de 0,05 y,
        # con P > 0, por raiz de max(P; 0,05).
        suelo = motor.PARTICIPACION_AL_CERO_DE_FF
        for jer in JERARQUIAS:
            for pos in (None, 1, 2, 3, 4):
                for calidad in (None, 0.0, 0.5, 1.4, -0.3):
                    for prob in PROBABILIDADES:
                        for marca in (None, 0.05):
                            hoy = _vara_de_main(jer, prob, pos, calidad, al_cero=marca)
                            nueva = motor.weekly_expected_value(
                                jer, prob, pos, calidad, participacion_al_cero=marca,
                                peso_de_la_titularidad=k, suelo_de_la_titularidad=suelo)
                            if calidad is None or calidad >= 0.0:
                                assert 0.0 <= nueva <= hoy + 1e-15, (jer, prob, calidad, marca)
                            else:
                                assert hoy - 1e-15 <= nueva <= 0.0, (jer, prob, calidad, marca)
                            if prob is None:
                                assert nueva == 0.0
                                continue
                            titular = max(0.0, min(1.0, float(prob) / 100.0))
                            if titular <= 0.0:
                                # Con la marca o sin ella (antes, sin ella a 0).
                                assert abs(nueva - hoy * math.sqrt(suelo)) < 1e-12, \
                                    (jer, prob, marca, nueva, hoy)
                            elif titular >= 1.0:
                                assert nueva == hoy, (jer, prob)
                            else:
                                assert abs(nueva - hoy * math.sqrt(max(titular, suelo))) < 1e-12, \
                                    (jer, prob, nueva, hoy)
        # Un exponente negativo no hace subir la vara: cuenta como 0.
        assert motor.weekly_expected_value(50, 40, 2, 0.8, peso_de_la_titularidad=-1) == \
            _vara_de_main(50, 40, 2, 0.8)
        # Con el cero y el sin factor a la vez, cada uno lo suyo.
        assert abs(motor.weekly_expected_value(
            50, 40, 3, 0.7, participacion_al_cero=0.05, sin_factor_de_linea=True,
            peso_de_la_titularidad=k,
        ) - (0.4 + 0.6 * 0.5) * math.sqrt(0.4) * 0.7) < 1e-12


# ------------------------------------------------------------------
# 4. EL CASO DEL 15/12 (J17): CABRERA AL 40 %, JAVI AL 80 %
# ------------------------------------------------------------------

def test_el_caso_cabrera_y_javi():
    # Apagado: el once que escribio la vuelta de las 17:37, con sus varas.
    ids, dibujo, once = _once()
    assert (ids, dibujo) == (sorted(ONCE_DEL_15), "3-5-2"), (dibujo, ids)
    assert round(_vara(once, CABRERA), 3) == 0.459 and round(_vara(once, JAVI), 3) == 0.434
    assert JAVI not in ids and MARC not in ids

    # Con el argumento: Javi dentro, Cabrera fuera, el mismo dibujo.
    ids_con, dibujo_con, con = _once(pesa_la_titularidad=True)
    assert dibujo_con == "3-5-2", dibujo_con
    assert ids_con == sorted([JAVI if p == CABRERA else p for p in ONCE_DEL_15]), ids_con
    assert round(_vara(con, CABRERA), 3) == 0.290 and round(_vara(con, JAVI), 3) == 0.388
    # Ivan (Clave al 50 %) sigue: con raiz de P no le quita el sitio Marc.
    assert IVAN in ids_con and MARC not in ids_con
    # Cada vara del once es la de siempre por raiz de P (los del 100 % no
    # hay; Yamal, lesionado, no tiene vara).
    vistos = 0
    with _Entorno(**AJENOS):
        for pid, v in PLANTILLA.items():
            a, b = _vara(once, pid), _vara(con, pid)
            if pid == YAMAL:
                continue
            assert abs(b - a * math.sqrt(v[4] / 100.0)) < 1e-12, (v[0], a, b)
            vistos += 1
    assert vistos == len(PLANTILLA) - 1


# ------------------------------------------------------------------
# 5. APAGADO, LA HUELLA DE MAIN; QUIEN VALORA VE LO DE SIEMPRE
# ------------------------------------------------------------------

def test_apagado_la_huella_es_la_de_main():
    assert _huella(_once()[2]) == HUELLA_DEL_ONCE_APAGADO
    # El interruptor puesto no cambia a quien llama sin el argumento.
    assert _huella(_once(entorno={ENV: "1"})[2]) == HUELLA_DEL_ONCE_APAGADO
    # Y con el argumento si cambia (la prueba no es ciega).
    assert _huella(_once(pesa_la_titularidad=True)[2]) != HUELLA_DEL_ONCE_APAGADO
    # A cualquier hora (revision del 16/12/2026): con la correccion de Ramon
    # viva (01/12, 19/12), caducada (20/12, 22/12) y dentro de medio año, la
    # misma huella. Sin `_SinCorrecciones`, con la de Ramon viva saldria otra.
    for dia in (date(2026, 12, 1), date(2026, 12, 19), date(2026, 12, 20),
                date(2026, 12, 22), date(2027, 6, 30)):
        with _Reloj(dia):
            assert _huella(_once()[2]) == HUELLA_DEL_ONCE_APAGADO, dia
    # Y la ruta de siempre vuelve a su sitio.
    assert correcciones.ARCHIVO == Path("config") / "correcciones_jerarquia.json"


# ------------------------------------------------------------------
# 6. EL MONITOR
# ------------------------------------------------------------------

def _monitor(entorno):
    pedidos = []
    original = (monitor.build_lineup, monitor.load_lineup_monitor_state, lookup.BOARD_FILE)
    antes = lookup.expected_matchday()

    def espia(snapshot, *args, **kwargs):
        pedidos.append(dict(kwargs))
        return motor.build_lineup(snapshot, {"lookup": {}}, *args, **kwargs)

    with tempfile.TemporaryDirectory() as carpeta, _Entorno(**{**AJENOS, **entorno}), \
            _SinCorrecciones(carpeta):
        lookup.BOARD_FILE = Path(carpeta) / "board.json"
        lookup.BOARD_FILE.write_text(json.dumps(_tablero()), encoding="utf-8")
        lookup.set_expected_matchday(JORNADA)
        motor._MULTISOURCE_STARTER_CACHE.clear()
        monitor.build_lineup = espia
        monitor.load_lineup_monitor_state = lambda: None
        try:
            foto = _foto()
            foto["user_lineup"] = {"lineup": {"type": "3-5-2",
                                              "players": [{"id": p} for p in ONCE_DEL_15]}}
            estado = monitor.build_lineup_monitor_state(foto, persist=False)
        finally:
            monitor.build_lineup, monitor.load_lineup_monitor_state, lookup.BOARD_FILE = original
            lookup.set_expected_matchday(antes)
            motor._MULTISOURCE_STARTER_CACHE.clear()
    return estado, pedidos


def test_el_monitor_pide_solo_con_el_interruptor():
    apagado, pedidos = _monitor({})
    assert len(pedidos) == 1 and "pesa_la_titularidad" not in pedidos[0], pedidos
    assert apagado["action"] == "KEEP_LINEUP", apagado["action"]
    assert CABRERA in [p["id"] for p in apagado["lineup"]["selected"]]

    puesto, pedidos = _monitor({ENV: "1"})
    assert len(pedidos) == 1 and pedidos[0].get("pesa_la_titularidad") is True, pedidos
    elegidos = [p["id"] for p in puesto["lineup"]["selected"]]
    assert JAVI in elegidos and CABRERA not in elegidos, elegidos
    assert puesto["action"] == "UPDATE_LINEUP", puesto["action"]


# ------------------------------------------------------------------
# 7. LA PRUEBA HACIA ATRAS
# ------------------------------------------------------------------

def test_la_prueba_usa_la_vara_de_verdad():
    from scripts import la_prueba_de_la_titularidad as P

    assert P.VARIANTES == ("hoy", "titularidad")
    with _Entorno(**AJENOS):
        for jer in (20, 40, 50, 60):
            for prob in (0.0, 40, 80, 95):
                for cero in (False, True):
                    hoy = P.la_vara(jer, prob, 2, 0.7, "hoy", cero)
                    nueva = P.la_vara(jer, prob, 2, 0.7, "titularidad", cero)
                    argumentos = {"participacion_al_cero": 0.05} if cero else {}
                    assert hoy == motor.weekly_expected_value(jer, prob, 2, 0.7, **argumentos)
                    assert nueva == motor.weekly_expected_value(
                        jer, prob, 2, 0.7, peso_de_la_titularidad=0.5,
                        suelo_de_la_titularidad=motor.PARTICIPACION_AL_CERO_DE_FF, **argumentos)
        # Con las fichas del 15/12, el selector de la prueba hace lo mismo
        # que `build_lineup`: Cabrera con hoy, Javi con la titularidad.
        from src.analysis.calidad_medida import calidad_para_la_vara
        fotos = {j["id"]: j for j in _foto()["my_team"]}
        for variante, esta, fuera in (("hoy", CABRERA, JAVI), ("titularidad", JAVI, CABRERA)):
            fichas = []
            for pid, v in PLANTILLA.items():
                calidad = calidad_para_la_vara({**fotos[pid], "hierarchy_value": v[5]})
                fichas.append(P.ficha(pid, v[3], [v[4], v[5], 0], v[10], calidad, variante, False))
            dibujo, elegidos = P.elegir_el_once(fichas)
            assert dibujo == "3-5-2" and esta in elegidos and fuera not in elegidos, (variante, elegidos)
        assert P.bootstrap([0, 0, 0]) == (0, 0)
        assert P.bootstrap([]) == (None, None)
        lo, hi = P.bootstrap([1, 0, 0, 0, 0, 0, 0])
        assert 0 <= lo <= hi <= 7


# ------------------------------------------------------------------
# 8. CON BASURA NO LANZA
# ------------------------------------------------------------------

def test_con_basura_no_lanza():
    from src.analysis import el_once_pesa_la_titularidad as M

    original = M.argumentos_del_once
    try:
        M.argumentos_del_once = lambda: "basura"
        assert monitor._la_titularidad_del_once() == {}

        def revienta():
            raise RuntimeError("x")

        M.argumentos_del_once = revienta
        assert monitor._la_titularidad_del_once() == {}
    finally:
        M.argumentos_del_once = original
    exponente = M.EXPONENTE
    try:
        M.EXPONENTE = "basura"
        assert motor._el_exponente_de_la_titularidad() is None
        # Sin exponente legible, la vara de siempre aunque se pida.
        with _Entorno(**AJENOS):
            ids, dibujo, _ = _once(pesa_la_titularidad=True)
        assert (ids, dibujo) == (sorted(ONCE_DEL_15), "3-5-2")
    finally:
        M.EXPONENTE = exponente


# ------------------------------------------------------------------
# 9. EL 0 % SIN LA MARCA NO ADELANTA A NADIE (revision del 16/12/2026)
# ------------------------------------------------------------------
#
#     Con el 0 % sin la marca del cero (pagina de otra jornada o sin
#     jornada) en la tabla de banquillo y los demas por raiz de P, un Clave
#     al 0 % viejo (0,50) adelantaba a uno al 40 % de esta (0,44). Paso en
#     tableros de verdad (Cabrera el 04/12, Ramon el 07/12 y el 12/12, Abde
#     el 12/12).

def _tablero_con(cambios):
    tablero = _tablero()
    for entrada in tablero["players"]:
        entrada.update(cambios.get(entrada["player_id"]) or {})
    return tablero


def test_el_cero_sin_marca_no_adelanta_a_nadie():
    k = 0.5
    finas = (0.1, 0.5, 1, 5, 10, 20, 30, 40, 45, 50, 80, 99.5, 100)
    with _Entorno(**AJENOS):
        # En la rejilla: mismo escalon, calidad (>= 0) y linea.
        for jer in JERARQUIAS:
            for pos in (None, 1, 2, 3, 4):
                for calidad in (None, 0.0, 0.5, 0.8, 1.4):
                    cero = motor.weekly_expected_value(jer, 0, pos, calidad, peso_de_la_titularidad=k)
                    assert cero == 0.0, (jer, pos, calidad, cero)
                    for prob in finas:
                        assert cero <= motor.weekly_expected_value(
                            jer, prob, pos, calidad, peso_de_la_titularidad=k), (jer, prob)
        # Los numeros de la revision (escalon, linea 2, calidad 0,8).
        for jer, prob in ((50, 40), (50, 45), (40, 30), (25, 40)):
            assert motor.weekly_expected_value(jer, 0, 2, 0.8, peso_de_la_titularidad=k) < \
                motor.weekly_expected_value(jer, prob, 2, 0.8, peso_de_la_titularidad=k)
            # Apagado ya iba detras.
            assert _vara_de_main(jer, 0, 2, 0.8) < _vara_de_main(jer, prob, 2, 0.8)
        # Ni a un Importante al 50 % de la misma calidad.
        assert motor.weekly_expected_value(50, 0, 2, 0.8, peso_de_la_titularidad=k) < \
            motor.weekly_expected_value(40, 50, 2, 0.8, peso_de_la_titularidad=k)
        # Con el suelo (el cero en juego, tercera mirada): no va a 0, pero
        # sigue detras de cualquiera de su escalon con P > 0 (calidad > 0).
        suelo = motor.PARTICIPACION_AL_CERO_DE_FF
        for jer in JERARQUIAS:
            for pos in (None, 1, 2, 3, 4):
                for calidad in (None, 0.5, 0.8, 1.4):
                    cero = motor.weekly_expected_value(jer, 0, pos, calidad, peso_de_la_titularidad=k,
                                                       suelo_de_la_titularidad=suelo)
                    assert cero > 0.0, (jer, pos, calidad)
                    for prob in finas:
                        assert cero < motor.weekly_expected_value(
                            jer, prob, pos, calidad, peso_de_la_titularidad=k,
                            suelo_de_la_titularidad=suelo), (jer, prob)
        for jer, prob in ((50, 1), (50, 40), (50, 45), (40, 30), (25, 40)):
            assert motor.weekly_expected_value(jer, 0, 2, 0.8, peso_de_la_titularidad=k,
                                               suelo_de_la_titularidad=suelo) < \
                motor.weekly_expected_value(jer, prob, 2, 0.8, peso_de_la_titularidad=k,
                                            suelo_de_la_titularidad=suelo), (jer, prob)

    # En el once del 15/12: Kike Salas (Clave, defensa) al 0 % de una
    # pagina de la J16 en el tablero de la J17.
    viejo = {KIKE: {"starter_probability": 0.0, "consensus": ff.vote_label(0.0),
                    "ff_page_matchday": JORNADA - 1, "ff_de_otra_jornada": True}}
    _, _, apagado = _once(tablero=_tablero_con(viejo))
    ids_con, dibujo_con, con = _once(tablero=_tablero_con(viejo), pesa_la_titularidad=True)
    # Apagado, Marc (Reserva al 80 %) va por delante de Kike (tabla, 0,35).
    assert _vara(apagado, MARC) > _vara(apagado, KIKE) > 0.0
    # Con la regla de antes Kike se quedaba con 0,35 y le ganaba el sitio a
    # Marc (0,33 por raiz de P): un 0 % viejo en el once por uno al 80 %.
    assert _vara(apagado, KIKE) > _vara(con, MARC)
    # Ahora va a 0: detras de Marc, como apagado, y fuera del once.
    assert _vara(con, KIKE) == 0.0 and _vara(con, MARC) > 0.0
    assert dibujo_con == "3-5-2" and KIKE not in ids_con and MARC in ids_con, ids_con
    # Con EL CERO DE FF (como en produccion) el suelo esta en juego: sin la
    # marca, la tabla de apagado pesada como un 5 % (tercera mirada,
    # 18/12/2026: antes, a 0; prueba 11), y sigue detras de Marc y fuera.
    cero = {"BORDALAS_EL_CERO_DE_FF": "1"}
    _, _, viejo_cero_apagado = _once(entorno=cero, tablero=_tablero_con(viejo),
                                     el_cero_de_ff=True)
    ids_cc, dibujo_cc, con_cero = _once(entorno=cero, tablero=_tablero_con(viejo),
                                        el_cero_de_ff=True, pesa_la_titularidad=True)
    assert _vara(viejo_cero_apagado, KIKE) == _vara(apagado, KIKE) > 0.0
    assert abs(_vara(con_cero, KIKE) - _vara(viejo_cero_apagado, KIKE) * math.sqrt(0.05)) < 1e-12
    assert 0.0 < _vara(con_cero, KIKE) < _vara(con_cero, MARC)
    assert dibujo_cc == "3-5-2" and KIKE not in ids_cc and MARC in ids_cc, ids_cc
    # ...y con la marca (pagina de esta jornada), el 0,05 del cero de
    # apagado, pesado como un 5 % (segunda revision, 17/12/2026: EL SUELO
    # DEL PESO, prueba 10).
    de_esta = {KIKE: {"starter_probability": 0.0, "consensus": ff.vote_label(0.0)}}
    _, _, cero_apagado = _once(entorno=cero, tablero=_tablero_con(de_esta), el_cero_de_ff=True)
    _, _, cero_con = _once(entorno=cero, tablero=_tablero_con(de_esta),
                           el_cero_de_ff=True, pesa_la_titularidad=True)
    assert _vara(cero_apagado, KIKE) > 0.0
    assert abs(_vara(cero_con, KIKE) - _vara(cero_apagado, KIKE) * math.sqrt(0.05)) < 1e-12
    assert _vara(cero_con, KIKE) < _vara(apagado, KIKE)


# ------------------------------------------------------------------
# 10. EL SUELO DEL PESO: EL 0 % CON LA MARCA NO ADELANTA A QUIEN APAGADO
#     VA DELANTE (segunda revision, 17/12/2026)
# ------------------------------------------------------------------
#
#     Con la marca del cero el 0 % se quedaba con su 0,05 entero y a los
#     demas se les multiplicaba por raiz de P: un Reserva al 5 % (0,126 x
#     0,224 = 0,028) iba DETRAS de un 0 % de su escalon (0,05); apagado,
#     delante. En el once del 15/12 con Javi lesionado y Cabrera (Clave) al 0
#     % de esta jornada, Cabrera le quitaba el sitio a Marc Santos (Reserva,
#     5 %): 0,0328 contra 0,0127.

def test_el_cero_con_marca_no_adelanta_a_nadie():
    k = 0.5
    suelo = motor.PARTICIPACION_AL_CERO_DE_FF
    finas = (0.1, 0.5, 1, 2, 4.9, 5, 5.1, 10, 20, 40, 50, 80, 99.5, 100)

    def con(jer, prob, pos, calidad):
        return motor.weekly_expected_value(
            jer, prob, pos, calidad,
            participacion_al_cero=0.05 if prob == 0 else None,
            peso_de_la_titularidad=k, suelo_de_la_titularidad=suelo)

    def signo(x):
        return (x > 1e-15) - (x < -1e-15)

    with _Entorno(**AJENOS):
        # En la rejilla, mismo escalon, calidad (>= 0) y linea: el 0 % con la
        # marca contra cada P > 0, con el orden de apagado. (Con calidades
        # distintas, o negativas, el orden puede cambiar: prueba 11.)
        for jer in JERARQUIAS:
            for pos in (None, 1, 2, 3, 4):
                for calidad in (None, 0.0, 0.5, 0.8, 1.4):
                    cero_con = con(jer, 0, pos, calidad)
                    cero_hoy = _vara_de_main(jer, 0, pos, calidad, al_cero=0.05)
                    for prob in finas:
                        hoy = _vara_de_main(jer, prob, pos, calidad)
                        nueva = con(jer, prob, pos, calidad)
                        assert signo(nueva - cero_con) == signo(hoy - cero_hoy), \
                            (jer, pos, calidad, prob, nueva, cero_con, hoy, cero_hoy)
        # Entre escalones distintos, hasta el 5 % el peso es el mismo para
        # todos: el orden de apagado, tambien contra el 0 % con la marca.
        bajas = (0, 0.5, 1, 2, 5)
        for jer_a in (10, 20, 25, 30, 40, 50, 60):
            for jer_b in (10, 20, 25, 30, 40, 50, 60):
                for prob_a in bajas:
                    for prob_b in bajas:
                        for cal_a, cal_b in ((0.5, 0.5), (0.4, 0.9), (0.9, 0.3)):
                            hoy = (_vara_de_main(jer_a, prob_a, 2, cal_a, al_cero=0.05)
                                   - _vara_de_main(jer_b, prob_b, 2, cal_b, al_cero=0.05))
                            nueva = con(jer_a, prob_a, 2, cal_a) - con(jer_b, prob_b, 2, cal_b)
                            assert signo(nueva) == signo(hoy), (jer_a, prob_a, jer_b, prob_b)
        # Los numeros de la revision (escalon, defensa, calidad 0,5): el 0 %
        # con la marca detras de un Reserva al 1, 5 y 10 % y de un Descarte
        # al 5 y 10 %, como apagado; delante de un Descarte al 1 %, como
        # apagado (0,0397 < 0,05).
        for jer, prob in ((20, 1), (20, 5), (20, 10), (10, 5), (10, 10)):
            assert con(jer, 0, 2, 0.5) < con(jer, prob, 2, 0.5), (jer, prob)
            assert _vara_de_main(jer, 0, 2, 0.5, al_cero=0.05) < _vara_de_main(jer, prob, 2, 0.5)
        assert con(10, 0, 2, 0.5) > con(10, 1, 2, 0.5)
        assert _vara_de_main(10, 0, 2, 0.5, al_cero=0.05) > _vara_de_main(10, 1, 2, 0.5)
        # Sin el suelo (sin el cero en juego), lo de antes.
        assert motor.weekly_expected_value(
            20, 0, 2, 0.5, participacion_al_cero=0.05, peso_de_la_titularidad=k) == \
            _vara_de_main(20, 0, 2, 0.5, al_cero=0.05)
        assert abs(motor.weekly_expected_value(20, 1, 2, 0.5, peso_de_la_titularidad=k)
                   - _vara_de_main(20, 1, 2, 0.5) * 0.1) < 1e-12

    # En el once del 15/12: Javi lesionado, Cabrera (Clave, defensa) al 0 %
    # de una pagina de esta jornada (lleva la marca) y Marc Santos (Reserva,
    # defensa) a 1, 5, 10 y 20 %. El tercer central es uno de los dos.
    lesionado = {"code": 1, "label": "LESIONADO", "can_play": False,
                 "sanctioned": False, "booked": False}
    cero = {"BORDALAS_EL_CERO_DE_FF": "1"}
    original = _foto

    def foto_sin_javi():
        f = original()
        for j in f["my_team"]:
            if j["id"] == JAVI:
                j["status"] = "injured"
        return f

    globals()["_foto"] = foto_sin_javi
    try:
        for prob in (1.0, 5.0, 10.0, 20.0):
            tablero = _tablero_con({
                CABRERA: {"starter_probability": 0.0, "consensus": ff.vote_label(0.0)},
                MARC: {"starter_probability": prob, "consensus": ff.vote_label(prob)},
                JAVI: {"availability": lesionado},
            })
            ids_off, dibujo_off, off = _once(entorno=cero, tablero=tablero, el_cero_de_ff=True)
            ids_on, dibujo_on, on = _once(entorno=cero, tablero=tablero, el_cero_de_ff=True,
                                          pesa_la_titularidad=True)
            # Apagado juega Marc...
            assert MARC in ids_off and CABRERA not in ids_off, (prob, ids_off)
            # ...y con el interruptor tambien (antes, Cabrera).
            assert MARC in ids_on and CABRERA not in ids_on, (prob, ids_on)
            assert dibujo_on == dibujo_off, (prob, dibujo_off, dibujo_on)
            assert _vara(on, MARC) > _vara(on, CABRERA) > 0.0, prob
            # Cabrera: el 0,05 de apagado pesado como un 5 %.
            assert abs(_vara(on, CABRERA) - _vara(off, CABRERA) * math.sqrt(0.05)) < 1e-12
    finally:
        globals()["_foto"] = original


# ------------------------------------------------------------------
# 11. LOS DOS CEROS CON EL SUELO (tercera mirada, 18/12/2026)
# ------------------------------------------------------------------
#
#     Con el suelo (el cero en juego, como en produccion), el 0 % sin la
#     marca (pagina de otra jornada) iba a 0 y el 0 % con la marca a 0,05 x
#     raiz de 0,05: un Clave al 0 % viejo (apagado 0,50) quedaba DETRAS de
#     uno al 0 % de esta jornada (apagado 0,05). En el once del 15/12 con
#     Marc Santos lesionado, Kike Salas (Clave, 0 % de la J16) y Cabrera
#     (Clave, 0 % de la J17): apagado Kike dentro (0,3547 contra 0,0328),
#     con el interruptor Cabrera (0,0073 contra 0). Ahora, con el suelo, la
#     vara de apagado por max(P; 0,05)^k para todos los que tienen P.

def test_los_dos_ceros_con_el_suelo():
    k = 0.5
    suelo = motor.PARTICIPACION_AL_CERO_DE_FF

    def con(jer, prob, pos, calidad, marca=False):
        return motor.weekly_expected_value(
            jer, prob, pos, calidad, participacion_al_cero=0.05 if marca else None,
            peso_de_la_titularidad=k, suelo_de_la_titularidad=suelo)

    def hoy(jer, prob, pos, calidad, marca=False):
        return _vara_de_main(jer, prob, pos, calidad, al_cero=0.05 if marca else None)

    def signo(x):
        return (x > 1e-15) - (x < -1e-15)

    with _Entorno(**AJENOS):
        # La regla entera: la de apagado por max(P; 0,05)^k, a todos.
        for jer in JERARQUIAS:
            for pos in (None, 1, 2, 3, 4):
                for calidad in (None, 0.0, 0.5, 1.4, -0.3):
                    for prob in PROBABILIDADES:
                        if prob is None:
                            continue
                        titular = max(0.0, min(1.0, float(prob) / 100.0))
                        for marca in (False, True):
                            assert abs(con(jer, prob, pos, calidad, marca)
                                       - hoy(jer, prob, pos, calidad, marca)
                                       * max(titular, suelo) ** k) < 1e-12, (jer, prob, marca)

        # Por parejas, de cualquier escalon y linea: los dos 0 % y P de 0,5 a
        # 100.
        jugadores = []
        for jer in (10, 20, 25, 30, 40, 50, 60):
            for pos in (2, 3):
                for calidad in (0.3, 0.8, 1.4, -0.4, -0.1):
                    for prob, marca in ((0, False), (0, True), (0.5, False), (1, False),
                                        (5, False), (10, False), (20, False), (40, False),
                                        (80, False), (100, False)):
                        jugadores.append((prob / 100.0, calidad,
                                          hoy(jer, prob, pos, calidad, marca),
                                          con(jer, prob, pos, calidad, marca),
                                          (jer, prob, marca, pos, calidad)))
        for p_a, c_a, hoy_a, con_a, a in jugadores:
            for p_b, c_b, hoy_b, con_b, b in jugadores:
                # Hasta el 5 % (los dos 0 % incluidos), con cualquier calidad:
                # el orden de apagado.
                if p_a <= suelo and p_b <= suelo:
                    assert signo(con_a - con_b) == signo(hoy_a - hoy_b), (a, b)
                # Con calidad > 0, nadie adelanta a quien apagado va delante
                # con una P mayor o igual que la suya.
                if c_a > 0 and c_b > 0 and p_a >= p_b and hoy_a > hoy_b + 1e-15:
                    assert con_a > con_b, (a, b, con_a, con_b)

        # Los numeros (defensa, calidad 0,8): el Clave al 0 % viejo (0,50 x
        # 0,224) delante del Clave al 0 % de esta jornada (0,05 x 0,224), como
        # apagado, y detras de uno de su escalon al 1 % y al 40 %.
        for jer in (60, 50, 40, 25, 30, 20):
            assert con(jer, 0, 2, 0.8) > con(jer, 0, 2, 0.8, marca=True), jer
            assert hoy(jer, 0, 2, 0.8) > hoy(jer, 0, 2, 0.8, marca=True), jer
        assert con(10, 0, 2, 0.8) < con(10, 0, 2, 0.8, marca=True)      # Descarte: 0,03 < 0,05
        assert hoy(10, 0, 2, 0.8) < hoy(10, 0, 2, 0.8, marca=True)
        assert con(50, 0, 2, 0.8) < con(50, 1, 2, 0.8) < con(50, 40, 2, 0.8)
        assert abs(con(50, 0, 2, 0.8) / (0.8 * factor_for(2)) - 0.5 * math.sqrt(0.05)) < 1e-12
        # Sin el suelo (sin el cero en juego), el 0 % sin la marca a 0, como antes.
        assert motor.weekly_expected_value(50, 0, 2, 0.8, peso_de_la_titularidad=k) == 0.0

        # Con calidad negativa (puntos por partido < 0) acercar a 0 favorece
        # al de menos P, con el cero o sin el: lo dice el docstring de
        # `weekly_expected_value`, no es del suelo. Descarte, defensa: el 0 %
        # con la marca (-0,5) adelanta al 20 % (-0,1), y sin el cero tambien
        # el 5 % (-0,5) al 20 % (-0,1); apagado, al reves.
        assert hoy(10, 0, 2, -0.5, marca=True) < hoy(10, 20, 2, -0.1)
        assert con(10, 0, 2, -0.5, marca=True) > con(10, 20, 2, -0.1)
        assert hoy(10, 5, 2, -0.5) < hoy(10, 20, 2, -0.1)
        assert motor.weekly_expected_value(10, 5, 2, -0.5, peso_de_la_titularidad=k) > \
            motor.weekly_expected_value(10, 20, 2, -0.1, peso_de_la_titularidad=k)

    # En el once del 15/12: Marc Santos lesionado, Kike Salas (0 % de una
    # pagina de la J16, sin la marca) y Cabrera (0 % de esta jornada, con
    # ella). El tercer central es uno de los dos.
    lesionado = {"code": 1, "label": "LESIONADO", "can_play": False,
                 "sanctioned": False, "booked": False}
    cero = {"BORDALAS_EL_CERO_DE_FF": "1"}
    original = _foto

    def foto_sin_marc():
        f = original()
        for j in f["my_team"]:
            if j["id"] == MARC:
                j["status"] = "injured"
        return f

    globals()["_foto"] = foto_sin_marc
    try:
        tablero = _tablero_con({
            KIKE: {"starter_probability": 0.0, "consensus": ff.vote_label(0.0),
                   "ff_page_matchday": JORNADA - 1, "ff_de_otra_jornada": True},
            CABRERA: {"starter_probability": 0.0, "consensus": ff.vote_label(0.0)},
            MARC: {"availability": lesionado},
        })
        ids_off, dibujo_off, off = _once(entorno=cero, tablero=tablero, el_cero_de_ff=True)
        ids_on, dibujo_on, on = _once(entorno=cero, tablero=tablero, el_cero_de_ff=True,
                                      pesa_la_titularidad=True)
        # Apagado juega Kike...
        assert KIKE in ids_off and CABRERA not in ids_off, ids_off
        # ...y con el interruptor tambien (antes, Cabrera).
        assert KIKE in ids_on and CABRERA not in ids_on, ids_on
        assert dibujo_on == dibujo_off == "3-5-2", (dibujo_off, dibujo_on)
        assert _vara(on, KIKE) > _vara(on, CABRERA) > 0.0
        # Los dos, la vara de apagado pesada como un 5 %.
        for pid in (KIKE, CABRERA):
            assert abs(_vara(on, pid) - _vara(off, pid) * math.sqrt(0.05)) < 1e-12, pid
    finally:
        globals()["_foto"] = original


TESTS = [
    test_nace_apagado_un_lector_y_su_frase,
    test_la_vara_de_siempre_sin_el_argumento,
    test_los_limites,
    test_el_caso_cabrera_y_javi,
    test_apagado_la_huella_es_la_de_main,
    test_el_monitor_pide_solo_con_el_interruptor,
    test_la_prueba_usa_la_vara_de_verdad,
    test_con_basura_no_lanza,
    test_el_cero_sin_marca_no_adelanta_a_nadie,
    test_el_cero_con_marca_no_adelanta_a_nadie,
    test_los_dos_ceros_con_el_suelo,
]


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--huella":
        print(_huella(_once()[2]))
        raise SystemExit(0)
    for prueba in TESTS:
        prueba()
        print(f"ok  {prueba.__name__}")
    print(f"{len(TESTS)} pruebas en verde")
