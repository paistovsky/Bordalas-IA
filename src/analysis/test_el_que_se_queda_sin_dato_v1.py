"""
EL QUE SE QUEDA SIN DATO (04/12/2026). Guardias de
`BORDALAS_EL_QUE_SE_QUEDA_SIN_DATO` (`src/analysis/el_que_se_queda_sin_dato.py`,
cableado en `futbolfantasy_provider.refresh_board`,
`candidate_starter_lookup.build_starter_lookup`,
`lineup_engine.board_from_single_source` / `prepare_players` /
`build_lineup` y `lineup_monitor.build_lineup_monitor_state`).

EL CASO, CON DATOS MINIMOS

    Vie 04/12, J15, Alaves-Espanyol a las 21:00 de Madrid. A las 17:12 UTC
    la pagina de FF del Espanyol es la POSIBLE (Cabrera, Clave, 90 %). A
    las 19:12 es la CONFIRMADA J15 y solo trae las once filas de los
    titulares (todos al 100 %): Cabrera y Pol Lozano, suplentes, no tienen
    fila y se quedan sin dato. A las 20:12 ya trae el banquillo y los da
    al 0 %. Los ids de FF del Espanyol son los de la pagina de verdad
    (Cabrera 582); los del Sevilla (Kike Salas, Juan Iglesias) son
    inventados, para la red: a las 19:12 la fila de Kike, titular, no
    llega en una POSIBLE.

QUE SE COMPRUEBA

    1. Nace apagado, se lee en un sitio al llamarse, nunca lanza, tiene
       frase en el tablon y esta en la verja.
    2. Apagado, los tableros del caso son byte a byte los de main (huella
       sacada con el codigo de main de antes de este cambio, b9f596e8), y
       `parse_team_page` se llama como siempre aunque este puesto.
    3. Encendido, la vuelta de las 19:12: Cabrera y Pol Lozano con ficha
       al 0 % FUERA_DE_LA_CONFIRMADA (la jerarquia y la disponibilidad de
       antes), con y sin LA JORNADA DE CADA PAGINA; Kike Salas con su 95 %
       de las 17:12 (EL_ULTIMO_DATO_DEL_DIA).
    4. La red NO salva al suplente confirmado: con la confirmada de esta
       jornada nunca se copia el dato viejo (ni con menos de once al 100 %
       ni sin ficha anterior: entonces, sin dato como hoy).
    5. El ultimo dato es solo del dia, de la misma jornada, de los nuestros
       del once guardado y con estado `ok`; copiado otra vez, conserva la
       hora del dato de verdad.
    6. Encendido y sin nadie a quien le toque, el tablero es el de siempre.
    7. El lookup marca `suplente_en_la_confirmada` solo al 0 % de la
       confirmada de la jornada del tablero; apagado, ni una clave.
    8. El once de la J15: apagado se reproduce lo que paso (20:07 sin
       Cabrera por falta de dato; 21:07 el 5-3-2 con Cabrera suplente);
       encendido, el 4-4-2 con Ramon las dos veces, por el motivo bueno,
       y Kike no se cae. Un Clave confirmado al 0 % no le gana a un
       Revulsivo al 40 %. Quien valora (sin `con_la_confirmada`) ve la
       vara de siempre.
    9. El monitor pide `con_la_confirmada` solo con el interruptor, y
       a las 21:07 deja el once (KEEP) en vez de pedir el suplente.

Todo sin red, con el reloj parado y el tablero en carpetas temporales.
Cada prueba pone y quita sus interruptores (doctrina 104).
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import sys
import tempfile

from datetime import datetime, timezone
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

import src.analysis.candidate_starter_lookup as lookup              # noqa: E402
import src.analysis.lineup_engine as motor                          # noqa: E402
import src.analysis.lineup_monitor as monitor                       # noqa: E402
import src.intelligence.futbolfantasy_provider as ff                # noqa: E402

from src.analysis import el_que_se_queda_sin_dato as M              # noqa: E402


ENV = "BORDALAS_EL_QUE_SE_QUEDA_SIN_DATO"
ENV_PAGINA = "BORDALAS_LA_JORNADA_DE_CADA_PAGINA"

# Los del once que podrian cambiar lo que se mide aqui y no son de esta
# guardia: se quitan mientras corre (doctrina 104).
AJENOS_DEL_ONCE = {
    "BORDALAS_EL_CALENDARIO_EN_EL_ONCE": None,
    "BORDALAS_EL_ONCE_SIN_LOS_QUE_SE_VAN": None,
    "BORDALAS_CALIDAD_ETIQUETA": None,
    # 05/12: con el paso 0 (todos puestos) la vara plana cambia las
    # cifras exactas de la J15 (0,340 / 0,315) y la guardia caia.
    "BORDALAS_VARA_PLANA": None,
    # El once calibrado (05/12/2026): con el 0 % de FF a 0,05 el monitor ya
    # no pide a Cabrera aunque esto este apagado (`--con`).
    "BORDALAS_EL_CERO_DE_FF": None,
    "BORDALAS_EL_ONCE_SIN_FACTOR_DE_LINEA": None,
    # El once pesa la titularidad (16/12/2026): cambia la vara del once
    # (`--con BORDALAS_EL_ONCE_PESA_LA_TITULARIDAD`).
    "BORDALAS_EL_ONCE_PESA_LA_TITULARIDAD": None,
}

CABRERA, ROBERTO, KIKE, IGLESIAS, POL = 11800, 35678, 28115, 23840, 17148
REMIRO, JAVI, MARC, OLASAGASTI, IVAN, DANI, RAMON, BOYE, YAMAL = (
    7003, 33839, 42277, 29661, 12403, 41418, 41411, 12494, 26271)

A_LAS_17 = datetime(2026, 12, 4, 17, 12, 53, tzinfo=timezone.utc)
A_LAS_19 = datetime(2026, 12, 4, 19, 12, 48, tzinfo=timezone.utc)
A_LAS_20 = datetime(2026, 12, 4, 20, 12, 49, tzinfo=timezone.utc)
AYER = datetime(2026, 12, 3, 21, 12, 0, tzinfo=timezone.utc)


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


def _reloj(ahora):
    class _Reloj(datetime):
        @classmethod
        def now(cls, tz=None):
            return ahora if tz is None else ahora.astimezone(tz)
    return _Reloj


# ------------------------------------------------------------------
# LAS PAGINAS DE FF (el DOM que lee el parser, con los ids de FF)
# ------------------------------------------------------------------

def _pagina(jornada, confirmada, filas) -> str:
    """Una pagina de equipo: la seccion de la alineacion (con `past` si es
    confirmada), su cabecera y su selector con la jornada, y una fila
    `tipo_lista jugador_<id de FF>` por jugador."""
    clases = "mod alineacion_wrapper" + (" past" if confirmada else "")
    partes = [
        f'<html><body><section class="{clases}" data-equipo="22">',
        f'<h2 class="lineup-title"><span class="jornada">{jornada}</span></h2>',
        '<select class="past-alineaciones">'
        f'<option data-jornada="{jornada}" selected>J{jornada}</option></select>',
    ]
    for ff_id, slug, nombre, prob, jer, valor in filas:
        partes.append(
            f'<div class="jugador_{ff_id} jugador tipo_lista" data-nombre="{slug}" '
            f'data-probabilidad="{prob}%" data-jerarquia="{jer}" data-estado="0" '
            f'data-sancionado="0" data-valor-biwenger="{valor}">'
            f'<span class="nombre">{nombre}</span></div>')
    partes.append("</section></body></html>")
    return "".join(partes)


ONCE_DEL_ESPANYOL = [
    (9987, "roberto-fernandez", "Roberto Fernández", 100, 50, 6_800_000),
    (1927, "pere-milla", "Pere Milla", 100, 30, 790_000),
    (14024, "javier-hernandez", "Javier Hernández", 100, 40, 2_300_000),
    (3738, "edu-exposito", "Edu Expósito", 100, 50, 4_810_000),
    (15957, "gabriel-moscardo", "Gabriel Moscardo", 100, 25, 320_000),
    (10220, "omar-el-hilali", "Omar El Hilali", 100, 50, 4_230_000),
    (16308, "clemens-riedel", "Clemens Riedel", 100, 20, 480_000),
    (13119, "vanja-drkusic", "Vanja Drkusic", 100, 20, 660_000),
    (19056, "alejandro-santiago", "Alejandro Santiago", 100, 0, 2_780_000),
    (16202, "tyrhys-dolan", "Tyrhys Dolan", 100, 30, 1_340_000),
    (10219, "angel-fortuno", "Ángel Fortuño", 100, 40, 5_320_000),
]


def _cabrera(prob):
    return (582, "leandro-cabrera", "Leandro Cabrera", prob, 50, 4_880_000)


def _pol(prob):
    return (3879, "pol-lozano", "Pol Lozano", prob, 30, 690_000)


def posible_espanyol():
    roberto = (9987, "roberto-fernandez", "Roberto Fernández", 80, 50, 6_800_000)
    return _pagina(15, False, [roberto, _cabrera(90), _pol(70)] + ONCE_DEL_ESPANYOL[1:])


def confirmada_sin_banquillo(titulares=ONCE_DEL_ESPANYOL):
    """La de las 19:12: CONFIRMADA J15 y solo las filas al 100 %."""
    return _pagina(15, True, titulares)


def confirmada_sin_marcas(cabecera=None, selector=None):
    """La de las 19:12 (solo los once al 100 %) con la jornada ilegible: sin
    cabecera ni selector, o con marcas que no coinciden."""
    html = confirmada_sin_banquillo()
    if cabecera is None:
        html = html.replace('<h2 class="lineup-title"><span class="jornada">15</span></h2>', "")
    else:
        html = html.replace('<span class="jornada">15</span>', f'<span class="jornada">{cabecera}</span>')
    if selector is None:
        html = html.replace('<select class="past-alineaciones"><option data-jornada="15" selected>J15</option></select>', "")
    else:
        html = html.replace('data-jornada="15" selected>J15', f'data-jornada="{selector}" selected>J{selector}')
    return html


def confirmada_con_banquillo():
    """La de las 20:12: CONFIRMADA J15 con los suplentes al 0 %."""
    return _pagina(15, True, ONCE_DEL_ESPANYOL + [_cabrera(0), _pol(0)])


def posible_sevilla(sin_kike=False):
    filas = [(70001, "kike-salas", "Kike Salas", 95, 50, 5_950_000),
             (70002, "juan-iglesias", "Juan Iglesias", 95, 50, 4_380_000)]
    return _pagina(15, False, filas[1:] if sin_kike else filas)


# ------------------------------------------------------------------
# LA FOTO Y EL TABLERO
# ------------------------------------------------------------------

# id: (nombre, equipo, valor, posicion, % a las 21:07, jerarquia)
SQUAD = {
    REMIRO: ("Remiro", 13, 2_650_000, 1, 90.0, 50),
    KIKE: ("Kike Salas", 17, 5_950_000, 2, 95.0, 50),
    IGLESIAS: ("Juan Iglesias", 17, 4_380_000, 2, 95.0, 50),
    JAVI: ("Javi Rodríguez", 5, 2_030_000, 2, 80.0, 40),
    MARC: ("Marc Santos", 10, 510_000, 2, 90.0, 20),
    CABRERA: ("Cabrera", 7, 4_880_000, 2, 0.0, 50),
    OLASAGASTI: ("Olasagasti", 10, 3_180_000, 3, 90.0, 50),
    IVAN: ("Iván Martín", 812, 2_200_000, 3, 80.0, 50),
    DANI: ("Dani Lorenzo", 65, 1_530_000, 3, 50.0, 40),
    RAMON: ("Ramón Enríquez", 65, 520_000, 3, 40.0, 25),
    ROBERTO: ("Roberto Fernández", 7, 6_800_000, 4, 100.0, 50),
    BOYE: ("Boyé", 91, 4_820_000, 4, 100.0, 50),
    YAMAL: ("Yamal", 3, 26_520_000, 4, 0.0, 60),
}

# Puntos y partidos de los tres que se juegan el hueco, para que la vara
# sea la de la vuelta de las 21:07 (calidad medida, no la etiqueta):
# Cabrera al 0 % 0,340, Ramon al 40 % 0,315, Marc Santos al 90 % 0,429.
# Los demas, con su etiqueta: no deciden nada aqui.
MEDIDOS = {CABRERA: (57, 11), RAMON: (32, 13), MARC: (36, 10)}

ONCE_532 = [REMIRO, KIKE, IGLESIAS, JAVI, MARC, CABRERA, OLASAGASTI, IVAN, DANI,
            ROBERTO, BOYE]
ONCE_442 = [REMIRO, KIKE, IGLESIAS, JAVI, MARC, OLASAGASTI, IVAN, DANI, RAMON,
            ROBERTO, BOYE]


def _foto(plantilla=(CABRERA, ROBERTO, KIKE, IGLESIAS), once=ONCE_532, estados=None,
          formacion="5-3-2", mercado=(POL,)):
    """La foto: `plantilla` nuestra, `mercado` en venta, el once guardado
    en Biwenger (`once`, None para no traerlo) y los estados."""
    estados = estados or {}
    nombres = {**{p: v[0] for p, v in SQUAD.items()}, POL: "Pol Lozano"}
    equipos = {**{p: v[1] for p, v in SQUAD.items()}, POL: 7}
    precios = {**{p: v[2] for p, v in SQUAD.items()}, POL: 690_000}
    posiciones = {**{p: v[3] for p, v in SQUAD.items()}, POL: 3}
    catalogo = {"data": {
        "players": {str(p): {"id": p, "name": nombres[p], "teamID": equipos[p],
                             "price": precios[p], "position": posiciones[p]}
                    for p in nombres},
        "teams": {"7": {"id": 7, "name": "Espanyol"}, "17": {"id": 17, "name": "Sevilla"}},
    }}
    foto = {
        "my_team": [{"id": p, "name": nombres[p], "teamID": equipos[p], "price": precios[p],
                     "position": posiciones[p],
                     "status": estados.get(p, "injured" if p == YAMAL else "ok"),
                     **({"points": MEDIDOS[p][0], "played_home": MEDIDOS[p][1] // 2,
                         "played_away": MEDIDOS[p][1] - MEDIDOS[p][1] // 2}
                        if p in MEDIDOS else {})}
                    for p in plantilla],
        "market": {"sales": [{"player": {"id": p, "name": nombres[p], "teamID": equipos[p]},
                              "price": precios[p]} for p in mercado]},
        "catalog": catalogo,
    }
    if once is not None:
        foto["user_lineup"] = {"lineup": {"type": formacion,
                                          "players": [{"id": p} for p in once]}}
    return foto


def _refrescar(foto, paginas, ahora, previo=None, encendido=False, cada_pagina=True,
               jornada=15):
    """`refresh_board` sin red, con el reloj en `ahora` y el tablero en una
    carpeta temporal. Devuelve lo que devolvio (que es lo escrito)."""
    original = (ff.BOARD_FILE, ff.fetch, ff.load_absences, ff.datetime)
    entorno = {ENV: "1" if encendido else None,
               ENV_PAGINA: "1" if cada_pagina else None,
               ff.ENV_EL_CATALOGO: None}
    with tempfile.TemporaryDirectory() as carpeta, _Entorno(**entorno):
        ff.BOARD_FILE = Path(carpeta) / "board.json"
        if previo is not None:
            ff.BOARD_FILE.write_text(json.dumps(previo), encoding="utf-8")
        ff.fetch = lambda session, url: paginas.get(url.rsplit("/", 1)[-1], "<html></html>")
        ff.load_absences = lambda session, matchday: ({}, {})
        ff.datetime = _reloj(ahora)
        try:
            tablero = ff.refresh_board(foto, jornada, force=True, session=object())
            assert json.loads(ff.BOARD_FILE.read_text(encoding="utf-8")) == \
                json.loads(json.dumps(tablero))
            return tablero
        finally:
            ff.BOARD_FILE, ff.fetch, ff.load_absences, ff.datetime = original


def _copia(tablero):
    return json.loads(json.dumps(tablero))


def las_17(encendido=False, cada_pagina=True, ahora=A_LAS_17, foto=None):
    return _refrescar(foto or _foto(), {"espanyol": posible_espanyol(),
                                        "sevilla": posible_sevilla()},
                      ahora, encendido=encendido, cada_pagina=cada_pagina)


def las_19(previo, encendido=False, cada_pagina=True, foto=None, espanyol=None,
           sevilla=None, ahora=A_LAS_19, jornada=15):
    paginas = {"espanyol": espanyol or confirmada_sin_banquillo(),
               "sevilla": sevilla or posible_sevilla(sin_kike=True)}
    return _refrescar(foto or _foto(), paginas, ahora, previo=_copia(previo),
                      encendido=encendido, cada_pagina=cada_pagina, jornada=jornada)


def _ficha(tablero, pid):
    return next((p for p in tablero["players"] if p["player_id"] == pid), None)


# ------------------------------------------------------------------
# 1. NACE APAGADO
# ------------------------------------------------------------------

class _EntornoRoto:
    def get(self, *a, **k):
        raise RuntimeError("el entorno no se puede leer")


def test_nace_apagado_un_lector_y_su_frase():
    assert M.ENV == ENV
    with _Entorno(**{ENV: None}):
        assert M.activa() is False
    for valor in ("", "0", "off", "no", "2", "  "):
        with _Entorno(**{ENV: valor}):
            assert M.activa() is False, valor
    from src.analysis.el_paso_0 import ENCENDIDO
    for valor in ENCENDIDO:
        with _Entorno(**{ENV: valor}):
            assert M.activa() is True, valor
    # Al llamarse, no al importarse.
    with _Entorno(**{ENV: "1"}):
        assert M.activa()
        os.environ.pop(ENV, None)
        assert not M.activa()
    # Nunca lanza.
    real = os.environ
    os.environ = _EntornoRoto()
    try:
        assert M.activa() is False
    finally:
        os.environ = real
    # Un solo lector.
    lectores = []
    for camino in (RAIZ / "src").rglob("*.py"):
        if camino.name.startswith("test_") or "PRE_" in camino.name or "BACKUP" in camino.name:
            continue
        if ENV in camino.read_text(errors="ignore") and camino.name != "el_tablon.py":
            lectores.append(camino.name)
    assert lectores == ["el_que_se_queda_sin_dato.py"], lectores
    from src.telemetry.el_tablon import QUE_HACE
    assert ENV in QUE_HACE and len(QUE_HACE[ENV]) > 40
    from scripts.run_validation_gate import TESTS
    assert "src.analysis.test_el_que_se_queda_sin_dato_v1" in TESTS


# ------------------------------------------------------------------
# 2. APAGADO, EL DE MAIN
# ------------------------------------------------------------------

# La huella de `_los_tableros_apagados`, sacada el 04/12/2026 con el
# codigo de main de ANTES de este cambio (b9f596e8) y con el de esta rama:
# la misma. Si cambia un byte del tablero apagado, rojo.
HUELLA_DEL_TABLERO_APAGADO = "7a1b8d50b1212ae1a882122c43004d6be9d028bc2a20c95bd31bc8493e97fde5"


def _los_tableros_apagados() -> list:
    """Los del caso con el interruptor QUITADO: 17:12, 19:12 (con y sin LA
    JORNADA DE CADA PAGINA), 20:12 con el banquillo, y una confirmada a
    medias (diez filas al 100 %)."""
    t17 = las_17()
    t19 = las_19(t17)
    t17b = las_17(cada_pagina=False)
    t19b = las_19(t17b, cada_pagina=False)
    t20 = las_19(t19, espanyol=confirmada_con_banquillo(), sevilla=posible_sevilla(),
                 ahora=A_LAS_20)
    t19c = las_19(t17, espanyol=confirmada_sin_banquillo(ONCE_DEL_ESPANYOL[:10]))
    return [t17, t19, t17b, t19b, t20, t19c]


def _huella(tableros) -> str:
    texto = json.dumps(tableros, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def test_apagado_el_tablero_es_el_de_main():
    tableros = _los_tableros_apagados()
    assert [t["cache"]["status"] for t in tableros] == ["REFRESHED"] * 6
    # Lo que paso: a las 19:12 Cabrera y Pol Lozano sin ficha.
    assert tableros[1]["metadata"]["unmatched"] == ["Cabrera", "Kike Salas", "Pol Lozano"]
    assert _ficha(tableros[1], CABRERA) is None
    assert "sin_dato" not in tableros[1]["metadata"]
    assert _huella(tableros) == HUELLA_DEL_TABLERO_APAGADO, _huella(tableros)


def test_parse_team_page_se_llama_como_siempre():
    """Puesto y con LA JORNADA DE CADA PAGINA quitada, `parse_team_page`
    se llama con el HTML y nada mas (la jornada se lee aparte)."""
    original = ff.parse_team_page
    llamadas = []

    def espia(*args, **kwargs):
        llamadas.append((len(args), dict(kwargs)))
        return original(*args, **kwargs)

    ff.parse_team_page = espia
    try:
        t17 = las_17(encendido=True, cada_pagina=False)
        llamadas[:] = []
        las_19(t17, encendido=True, cada_pagina=False)
    finally:
        ff.parse_team_page = original
    assert llamadas == [(1, {}), (1, {})], llamadas


# ------------------------------------------------------------------
# 3. LA VUELTA DE LAS 19:12, ENCENDIDA
# ------------------------------------------------------------------

def test_la_vuelta_de_las_19_12():
    for cada_pagina in (True, False):
        t17 = las_17(encendido=True, cada_pagina=cada_pagina)
        antes = _ficha(t17, CABRERA)
        t19 = las_19(t17, encendido=True, cada_pagina=cada_pagina)

        cabrera = _ficha(t19, CABRERA)
        assert cabrera is not None, cada_pagina
        assert (cabrera["starter_probability"], cabrera["consensus"]) == (0.0, "BENCH")
        assert cabrera["match"]["method"] == "FUERA_DE_LA_CONFIRMADA"
        assert (cabrera["ff_page_lineup"], cabrera["ff_page_matchday"],
                cabrera["ff_de_otra_jornada"]) == ("CONFIRMADA", 15, False)
        assert cabrera["hierarchy"] == antes["hierarchy"] and cabrera["hierarchy"]["value"] == 50
        assert cabrera["availability"] == antes["availability"]
        assert cabrera["ff"]["id"] == 582 and cabrera["scope"] == "ROSTER"

        # Pol Lozano (en venta: el 0 % no mira de quien es).
        pol = _ficha(t19, POL)
        assert pol["starter_probability"] == 0.0 and pol["scope"] == "MARKET"
        assert pol["match"]["method"] == "FUERA_DE_LA_CONFIRMADA"

        # Kike Salas: nuestro, del once, `ok`, POSIBLE sin su fila.
        kike = _ficha(t19, KIKE)
        assert kike["starter_probability"] == 95.0
        assert kike["match"]["method"] == "EL_ULTIMO_DATO_DEL_DIA"
        assert kike["ultimo_dato_bueno"] == {"at": A_LAS_17.isoformat(),
                                             "method": "VALUE_AND_NAME"}

        # Los demas, los de siempre.
        assert _ficha(t19, ROBERTO)["starter_probability"] == 100.0
        assert _ficha(t19, IGLESIAS)["match"]["method"] == "VALUE_AND_NAME"

        meta = t19["metadata"]
        assert meta["unmatched"] == [], meta["unmatched"]
        assert meta["sin_dato"] == {
            "fuera_de_la_confirmada": ["Cabrera", "Pol Lozano"],
            "el_ultimo_dato_del_dia": ["Kike Salas"],
            "sin_resolver": [],
        }, meta["sin_dato"]
        assert meta["methods"]["FUERA_DE_LA_CONFIRMADA"] == 2
        assert meta["methods"]["EL_ULTIMO_DATO_DEL_DIA"] == 1


# ------------------------------------------------------------------
# 4. LA RED NO SALVA AL SUPLENTE CONFIRMADO
# ------------------------------------------------------------------

def test_la_red_no_salva_al_suplente_confirmado():
    t17 = las_17(encendido=True)

    # Una confirmada a medias (diez al 100 %): no se deduce nada, y el
    # 90 % de las 17:12 NO se copia aunque este en el once y `ok`.
    medias = las_19(t17, encendido=True,
                    espanyol=confirmada_sin_banquillo(ONCE_DEL_ESPANYOL[:10]))
    assert _ficha(medias, CABRERA) is None and _ficha(medias, POL) is None
    assert medias["metadata"]["sin_dato"]["sin_resolver"] == ["Cabrera"]
    assert "Cabrera" in medias["metadata"]["unmatched"]

    # Sin ficha anterior de esta jornada (la de las 17:12 era de la J14):
    # sin dato, como hoy. Un fallo de nombre no se vuelve un 0 %.
    j14 = _copia(t17)
    j14["matchday"] = 14
    sin_previa = las_19(j14, encendido=True)
    assert _ficha(sin_previa, CABRERA) is None and _ficha(sin_previa, KIKE) is None
    assert sin_previa["metadata"]["sin_dato"]["sin_resolver"] == ["Cabrera", "Kike Salas"]

    # Una confirmada a medias cuya jornada no se lee (esceptico del 04/12):
    # tampoco se copia el 90 % de las 17:12; Cabrera queda sin resolver.
    for pagina in (confirmada_sin_marcas(), confirmada_sin_marcas(cabecera=15, selector=14)):
        ilegible = las_19(t17, encendido=True, espanyol=pagina)
        assert _ficha(ilegible, CABRERA) is None, _ficha(ilegible, CABRERA)
        assert "Cabrera" in ilegible["metadata"]["sin_dato"]["sin_resolver"]

    # Con el banquillo servido, Cabrera casa al 0 % y no se toca nada.
    t20 = las_19(las_19(t17, encendido=True), encendido=True,
                 espanyol=confirmada_con_banquillo(), sevilla=posible_sevilla(), ahora=A_LAS_20)
    assert _ficha(t20, CABRERA)["match"]["method"] == "VALUE_AND_NAME"
    assert _ficha(t20, CABRERA)["starter_probability"] == 0.0
    assert "sin_dato" not in t20["metadata"]


# ------------------------------------------------------------------
# 5. EL ULTIMO DATO: DEL DIA, DE LOS NUESTROS DEL ONCE Y SANOS
# ------------------------------------------------------------------

def test_el_ultimo_dato_solo_del_dia_de_los_nuestros_del_once_y_sanos():
    t17 = las_17(encendido=True)

    # De ayer: no.
    ayer = las_17(encendido=True, ahora=AYER)
    t = las_19(ayer, encendido=True)
    assert _ficha(t, KIKE) is None and t["metadata"]["sin_dato"]["sin_resolver"] == ["Kike Salas"]

    # No esta en el once guardado: no (y no se cuenta).
    fuera = [p for p in ONCE_532 if p != KIKE]
    t = las_19(t17, encendido=True, foto=_foto(once=fuera))
    assert _ficha(t, KIKE) is None and "Kike Salas" not in t["metadata"]["sin_dato"]["sin_resolver"]

    # Sin el once en la foto: no.
    t = las_19(t17, encendido=True, foto=_foto(once=None))
    assert _ficha(t, KIKE) is None

    # En duda: no.
    t = las_19(t17, encendido=True, foto=_foto(estados={KIKE: "doubt"}))
    assert _ficha(t, KIKE) is None and t["metadata"]["sin_dato"]["sin_resolver"] == ["Kike Salas"]

    # Apercibido (warned) si: sigue siendo sano (Juan Iglesias en la J16).
    t = las_19(t17, encendido=True, foto=_foto(estados={KIKE: "warned"}))
    assert _ficha(t, KIKE)["match"]["method"] == "EL_ULTIMO_DATO_DEL_DIA"

    # Del mercado: nunca (Juan Iglesias en venta y sin fila).
    foto = _foto(plantilla=(CABRERA, ROBERTO, KIKE), mercado=(POL, IGLESIAS))
    t17m = las_17(encendido=True, foto=foto)
    t = las_19(t17m, encendido=True, foto=foto, sevilla=_pagina(15, False, []))
    assert _ficha(t, IGLESIAS) is None and _ficha(t, KIKE)["starter_probability"] == 95.0

    # Copiado otra vez a las 20:12, conserva la hora de las 17:12; al dia
    # siguiente ya no vale.
    t19 = las_19(t17, encendido=True)
    t20 = las_19(t19, encendido=True, ahora=A_LAS_20)
    assert _ficha(t20, KIKE)["ultimo_dato_bueno"]["at"] == A_LAS_17.isoformat()
    manana = datetime(2026, 12, 5, 9, 0, tzinfo=timezone.utc)
    t = las_19(t20, encendido=True, ahora=manana)
    assert _ficha(t, KIKE) is None


# ------------------------------------------------------------------
# 6. ENCENDIDO Y SIN NADIE A QUIEN LE TOQUE: EL DE SIEMPRE
# ------------------------------------------------------------------

def test_encendido_sin_nadie_el_tablero_es_el_de_siempre():
    assert las_17(encendido=True) == las_17()
    t19 = las_19(las_17())
    puesto = las_19(t19, encendido=True, espanyol=confirmada_con_banquillo(),
                    sevilla=posible_sevilla(), ahora=A_LAS_20)
    quitado = las_19(t19, espanyol=confirmada_con_banquillo(),
                     sevilla=posible_sevilla(), ahora=A_LAS_20)
    assert puesto == quitado


# ------------------------------------------------------------------
# 7. EL LOOKUP
# ------------------------------------------------------------------

def _lookup(tablero, encendido):
    antes = lookup.expected_matchday()
    lookup.set_expected_matchday(15)
    try:
        with _Entorno(**{ENV: "1" if encendido else None}):
            return lookup.build_starter_lookup(_copia(tablero))
    finally:
        lookup.set_expected_matchday(antes)


def test_el_lookup_lleva_la_marca():
    t17 = las_17(encendido=True)
    t19 = las_19(t17, encendido=True)

    puesto = _lookup(t19, True)
    assert puesto[CABRERA]["suplente_en_la_confirmada"] is True
    assert puesto[CABRERA]["probability"] == 0.0
    assert puesto[CABRERA]["parser_role"] == "FUERA_DE_LA_CONFIRMADA"
    assert puesto[KIKE]["ultimo_dato_bueno"]["at"] == A_LAS_17.isoformat()
    assert "suplente_en_la_confirmada" not in puesto[ROBERTO]
    assert "suplente_en_la_confirmada" not in puesto[KIKE]

    # Apagado, ni una clave nueva.
    quitado = _lookup(t19, False)
    for senal in quitado.values():
        assert not set(senal) & set(M.CLAVES_DEL_LOOKUP), sorted(senal)

    # El isSuplente al 0 % que FF si sirve (20:12, con LA JORNADA DE
    # CADA PAGINA): marcado. Sin ella, la ficha no dice su pagina: no.
    t20 = las_19(t19, encendido=True, espanyol=confirmada_con_banquillo(),
                 sevilla=posible_sevilla(), ahora=A_LAS_20)
    assert _lookup(t20, True)[CABRERA]["suplente_en_la_confirmada"] is True
    t20b = las_19(las_17(cada_pagina=False), encendido=True, cada_pagina=False,
                  espanyol=confirmada_con_banquillo(), sevilla=posible_sevilla(),
                  ahora=A_LAS_20)
    assert "suplente_en_la_confirmada" not in _lookup(t20b, True)[CABRERA]

    # Un 0 % de una POSIBLE, o de la confirmada de OTRA jornada: no.
    ficha = _copia(_ficha(t20, CABRERA))
    assert M.las_marcas(ficha, 15) == {"suplente_en_la_confirmada": True}
    assert M.las_marcas({**ficha, "ff_page_lineup": "POSIBLE"}, 15) == {}
    assert M.las_marcas({**ficha, "ff_page_matchday": 14, "ff_de_otra_jornada": True}, 15) == {}
    assert M.las_marcas({**ficha, "starter_probability": 100.0}, 15) == {}
    assert M.las_marcas({**ficha, "ff_page_matchday": None}, 15) == {}


# ------------------------------------------------------------------
# 8. EL ONCE DE LA J15
# ------------------------------------------------------------------

def _entrada(pid, pagina="POSIBLE", prob=None):
    """La ficha del tablero de uno de la plantilla, con su % de las 21:07."""
    nombre, _, _, _, de_las_21, jer = SQUAD[pid]
    prob = de_las_21 if prob is None else prob
    return {
        "player_id": pid, "player_name": nombre, "team": "x", "scope": "ROSTER",
        "starter_probability": prob, "consensus": ff.vote_label(prob),
        "source": "FUTBOLFANTASY", "source_coverage": 1,
        "hierarchy": {"value": jer, "label": ff.HIERARCHY_LABELS.get(jer),
                      "franchise": jer >= ff.FRANCHISE_TIER},
        "availability": {"code": 0, "label": "DISPONIBLE", "can_play": True,
                         "sanctioned": False, "booked": False},
        "match": {"method": "VALUE_AND_NAME", "confidence": "ALTA"},
        "ff_page_matchday": 15, "ff_page_lineup": pagina, "ff_de_otra_jornada": False,
    }


def _tablero_del_once(cabrera, kike=None, quitar=()):
    """El tablero de la plantilla: los de las 21:07, Cabrera como se le pase
    (None: sin ficha) y Kike como se le pase (None: la de las 21:07;
    False: sin ficha)."""
    jugadores = [_entrada(pid) for pid in SQUAD
                 if pid not in (CABRERA, KIKE) and pid not in quitar]
    if kike is not False:
        jugadores.append(_entrada(KIKE) if kike is None else kike)
    if cabrera is not None:
        jugadores.append(cabrera)
    return {"version": "V12.0", "updated_at": A_LAS_19.isoformat(), "matchday": 15,
            "metadata": {}, "players": [j for j in jugadores if j is not None]}


def _once(tablero, encendido, con_la_confirmada=None):
    """`build_lineup` con ese tablero (sin red ni `data/`). Devuelve
    (ids del once, formacion, fichas por id)."""
    if con_la_confirmada is None:
        con_la_confirmada = encendido
    original = lookup.BOARD_FILE
    antes = lookup.expected_matchday()
    with tempfile.TemporaryDirectory() as carpeta, \
            _Entorno(**{ENV: "1" if encendido else None}, **AJENOS_DEL_ONCE):
        lookup.BOARD_FILE = Path(carpeta) / "board.json"
        lookup.BOARD_FILE.write_text(json.dumps(tablero), encoding="utf-8")
        lookup.set_expected_matchday(15)
        motor._MULTISOURCE_STARTER_CACHE.clear()
        try:
            foto = _foto(plantilla=list(SQUAD), once=None, mercado=())
            once = motor.build_lineup(
                foto, {"lookup": {}},
                **({"con_la_confirmada": True} if con_la_confirmada else {}))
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


def test_el_once_de_la_j15():
    t19 = las_19(las_17(encendido=True), encendido=True)
    t19_apagado = las_19(las_17())

    # 20:07, apagado: lo que paso. Cabrera sin dato, 4-4-2 con Ramon.
    assert _ficha(t19_apagado, CABRERA) is None
    ids, dibujo, once = _once(_tablero_del_once(None), False)
    assert (ids, dibujo) == (sorted(ONCE_442), "4-4-2"), (ids, dibujo)
    assert _vara(once, CABRERA) is None

    # 20:07, encendido: el mismo 4-4-2 con Ramon, ahora por el 0 % de la
    # confirmada (la ficha que sale del tablero de las 19:12), no por
    # falta de dato.
    ids, dibujo, once = _once(_tablero_del_once(_ficha(t19, CABRERA)), True)
    assert (ids, dibujo) == (sorted(ONCE_442), "4-4-2"), (ids, dibujo)
    assert _vara(once, CABRERA) == 0.0

    # 21:07, apagado: Cabrera al 0 % de la confirmada le gana a Ramon y el
    # once vuelve al 5-3-2 con un suplente (lo que pidio el monitor).
    al_cero = _entrada(CABRERA, pagina="CONFIRMADA", prob=0.0)
    ids, dibujo, once = _once(_tablero_del_once(al_cero), False)
    assert (ids, dibujo) == (sorted(ONCE_532), "5-3-2"), (ids, dibujo)
    assert round(_vara(once, CABRERA), 3) == 0.340 and round(_vara(once, RAMON), 3) == 0.315

    # 21:07, encendido: un Clave suplente confirmado no le gana a un
    # Revulsivo al 40 %. El 4-4-2 con Ramon.
    ids, dibujo, once = _once(_tablero_del_once(al_cero), True)
    assert (ids, dibujo) == (sorted(ONCE_442), "4-4-2"), (ids, dibujo)
    assert _vara(once, CABRERA) == 0.0 < _vara(once, RAMON)

    # Quien valora no pide `con_la_confirmada`: con la marca en el lookup,
    # la vara de siempre (una jornada en el banco no lo hace vendible).
    ids, dibujo, once = _once(_tablero_del_once(al_cero), True, con_la_confirmada=False)
    assert (ids, dibujo) == (sorted(ONCE_532), "5-3-2"), (ids, dibujo)
    assert _vara(once, CABRERA) > _vara(once, RAMON)

    # Un 0 % de una POSIBLE es un pronostico: se queda como siempre.
    posible = _entrada(CABRERA, pagina="POSIBLE", prob=0.0)
    assert _once(_tablero_del_once(posible), True)[:2] == \
        _once(_tablero_del_once(posible), False)[:2] == (sorted(ONCE_532), "5-3-2")


def test_el_titular_sin_dato_no_se_cae():
    """La red: Kike Salas, titular de una POSIBLE cuya fila no llega a las
    19:12. Cabrera, como a las 18:07 (90 %): el once es el 5-3-2."""
    t19 = las_19(las_17(encendido=True), encendido=True)
    t19_apagado = las_19(las_17())
    cabrera = _entrada(CABRERA, prob=90.0)

    # Apagado: sin dato, Kike se cae del once.
    assert _ficha(t19_apagado, KIKE) is None
    ids, _, _ = _once(_tablero_del_once(cabrera, quitar=(KIKE,), kike=False), False)
    assert KIKE not in ids

    # Encendido: con su 95 % de las 17:12 sigue dentro.
    ids, dibujo, _ = _once(_tablero_del_once(cabrera, kike=_ficha(t19, KIKE)), True)
    assert (ids, dibujo) == (sorted(ONCE_532), "5-3-2"), (ids, dibujo)


# ------------------------------------------------------------------
# 9. EL MONITOR
# ------------------------------------------------------------------

def _monitor(tablero, encendido, once_puesto, formacion):
    pedidos = []
    original = (monitor.build_lineup, monitor.load_lineup_monitor_state, lookup.BOARD_FILE)
    antes = lookup.expected_matchday()

    def espia(snapshot, *args, **kwargs):
        pedidos.append(kwargs.get("con_la_confirmada"))
        return motor.build_lineup(snapshot, {"lookup": {}}, *args, **kwargs)

    with tempfile.TemporaryDirectory() as carpeta, \
            _Entorno(**{ENV: "1" if encendido else None}, **AJENOS_DEL_ONCE):
        lookup.BOARD_FILE = Path(carpeta) / "board.json"
        lookup.BOARD_FILE.write_text(json.dumps(tablero), encoding="utf-8")
        lookup.set_expected_matchday(15)
        motor._MULTISOURCE_STARTER_CACHE.clear()
        monitor.build_lineup = espia
        monitor.load_lineup_monitor_state = lambda: None
        try:
            foto = _foto(plantilla=list(SQUAD), once=once_puesto, formacion=formacion)
            estado = monitor.build_lineup_monitor_state(foto, persist=False)
        finally:
            monitor.build_lineup, monitor.load_lineup_monitor_state, lookup.BOARD_FILE = original
            lookup.set_expected_matchday(antes)
            motor._MULTISOURCE_STARTER_CACHE.clear()
    return estado, pedidos


def test_el_monitor_de_las_21_07():
    al_cero = _entrada(CABRERA, pagina="CONFIRMADA", prob=0.0)
    tablero = _tablero_del_once(al_cero)

    # En Biwenger, el 4-4-2 con Ramon que se guardo a las 20:13.
    apagado, pedidos_apagado = _monitor(tablero, False, ONCE_442, "4-4-2")
    puesto, pedidos_puesto = _monitor(tablero, True, ONCE_442, "4-4-2")

    assert pedidos_apagado == [None] and pedidos_puesto == [True], \
        (pedidos_apagado, pedidos_puesto)
    # Apagado: pide meter al suplente confirmado.
    assert apagado["action"] == "UPDATE_LINEUP" and apagado["should_save"] is True
    assert CABRERA in [p["id"] for p in apagado["lineup"]["selected"]]
    # Encendido: lo que hay puesto ya es lo bueno.
    assert puesto["action"] == "KEEP_LINEUP" and puesto["should_save"] is False, puesto["action"]


def test_el_monitor_no_tira_a_kike_por_falta_de_dato():
    t19 = las_19(las_17(encendido=True), encendido=True)
    cabrera = _entrada(CABRERA, prob=90.0)

    # En Biwenger, el 5-3-2 de las 18:07 con Kike y Cabrera.
    apagado, _ = _monitor(_tablero_del_once(cabrera, kike=False), False, ONCE_532, "5-3-2")
    puesto, _ = _monitor(_tablero_del_once(cabrera, kike=_ficha(t19, KIKE)),
                         True, ONCE_532, "5-3-2")
    assert apagado["action"] == "UPDATE_LINEUP"
    assert KIKE not in [p["id"] for p in apagado["lineup"]["selected"]]
    assert puesto["action"] == "KEEP_LINEUP", puesto["action"]


# ------------------------------------------------------------------
# 10. CON BASURA NO LANZA
# ------------------------------------------------------------------

def test_con_basura_no_lanza():
    for basura in (None, "x", {"players": "x"}, {"matchday": 15, "players": [None, 3]}):
        nuevas, resumen = M.resolver(objetivos=[{"id": 1, "name": "x", "team": "y",
                                                 "scope": "ROSTER"}, None, "x"],
                                     cubiertos=None, anterior=basura, jornada=15,
                                     paginas={"y": {"page": "x", "filas": "x"}},
                                     foto=basura, ahora="x")
        assert nuevas == [] and isinstance(resumen, dict)
    assert M.las_marcas(None, 15) == {} and M.las_marcas({"starter_probability": "x"}, 15) == {}
    assert M.sin_banquillo(None, 0.0) is False and M.sin_banquillo({M.CLAVE: True}, "x") is False
    assert M.del_mismo_dia("x", A_LAS_19) is False and M.del_mismo_dia(A_LAS_17.isoformat(), "x") is False
    assert M.confirmada_entera(None, None, 15) is False
    assert M.el_once_guardado("x") == set()


TESTS = [
    test_nace_apagado_un_lector_y_su_frase,
    test_apagado_el_tablero_es_el_de_main,
    test_parse_team_page_se_llama_como_siempre,
    test_la_vuelta_de_las_19_12,
    test_la_red_no_salva_al_suplente_confirmado,
    test_el_ultimo_dato_solo_del_dia_de_los_nuestros_del_once_y_sanos,
    test_encendido_sin_nadie_el_tablero_es_el_de_siempre,
    test_el_lookup_lleva_la_marca,
    test_el_once_de_la_j15,
    test_el_titular_sin_dato_no_se_cae,
    test_el_monitor_de_las_21_07,
    test_el_monitor_no_tira_a_kike_por_falta_de_dato,
    test_con_basura_no_lanza,
]


if __name__ == "__main__":
    for prueba in TESTS:
        prueba()
        print(f"ok  {prueba.__name__}")
    print(f"{len(TESTS)} pruebas en verde")
