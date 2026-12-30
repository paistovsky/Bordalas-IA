"""
LAS CAMISETAS DE FF (27/12/2026). El lector de paginas de equipo de
FutbolFantasy con el HTML que FF sirve desde el 22/12/2026.

SINTOMA (27/12/2026)

    El tablero de titularidad (`futbolfantasy_board.json`) seguia con
    `updated_at` del 22/12 a las 13:12, `cache.status` REFRESHED y error
    null. Lago (33474, Celta, comprado el 26/12) y Robbie Ure (41807,
    comprado el 25/12) no estaban en el: el once los veia SIN_PRONOSTICO
    aunque FF daba a Lago un 70 %.

CAUSA

    FF quito las filas `tipo_lista` (y `data-nombre`) de sus paginas de
    equipo el 22/12, entre las 13:12 y las 19:14 UTC. `parse_team_page`
    devolvia 0 jugadores en las 20 paginas sin lanzar nada,
    `refresh_board` caia a `stale_fallback` (misma jornada: devuelve el
    tablero viejo y NO escribe) y el fichero se quedaba como estaba,
    diciendo REFRESHED. Los datos siguen ahi: en el `a.camiseta` de cada
    `div.camiseta-wrapper.jugador_<id>`, que ahora trae la plantilla
    entera (once y banquillo).

LO QUE SE FIJA

    1. Con el HTML nuevo salen los jugadores, cada id una vez, con los
       mismos campos que antes: el slug del `href` (y del
       `a.juggador.pos-0` en el banquillo, nunca de un `pos-1`), el
       nombre de la foto o de la ficha (nunca el "Más info" de la lupa),
       y probabilidad, jerarquia y su etiqueta, estado, sancion, valor
       Biwenger, rival y si juega fuera.
    2. Las camisetas sin datos (el once de FF, duplicado) no son
       jugadores, y una pagina sin nada da 0 filas sin lanzar.
    3. Si la pagina trae filas `tipo_lista`, manda el formato de siempre
       y sale lo de antes, tal cual.
    4. La regresion del 27/12: con el tablero del 22/12 (misma jornada,
       cinco dias) y la pagina nueva, `refresh_board` lo REHACE y lo
       escribe: hora nueva, REFRESHED, y Lago con su 70 %. Sin el lector
       de camisetas, el fallo tal cual: STALE_FALLBACK y el fichero sin
       tocar. Apagados y con los interruptores de produccion puestos
       (LA JORNADA DE CADA PAGINA, EL QUE SE QUEDA SIN DATO).

Todo con datos de mentira copiando el DOM de verdad del 27/12 (el
repositorio no guarda paginas de FF), sin red, con el reloj parado y el
tablero en una carpeta temporal. La prueba pone y quita ella misma los
interruptores que toca (doctrina 104).

USO
    python -m src.analysis.test_las_camisetas_de_ff_v1
"""

from __future__ import annotations

import json
import os
import sys
import tempfile

from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path


RAIZ = Path(__file__).parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

import src.intelligence.futbolfantasy_provider as ff                # noqa: E402


# La vuelta del 27/12 a las 17:07 UTC.
AHORA = datetime(2026, 12, 27, 17, 7, tzinfo=timezone.utc)

LAGO, RUEDA = 33474, 33901

# Los interruptores que cambian lo que hace `refresh_board`.
INTERRUPTORES = (
    ff.ENV_LA_JORNADA_DE_CADA_PAGINA,
    "BORDALAS_EL_QUE_SE_QUEDA_SIN_DATO",
    ff.ENV_EL_CATALOGO,
)

FF = "https://www.futbolfantasy.com"


@contextmanager
def _interruptores(puestos=()):
    """Los de `INTERRUPTORES`: puestos a "1" los de `puestos` y quitados
    los demas, y devueltos como estaban al salir (doctrina 104)."""
    antes = {nombre: os.environ.get(nombre) for nombre in INTERRUPTORES}
    try:
        for nombre in INTERRUPTORES:
            if nombre in puestos:
                os.environ[nombre] = "1"
            else:
                os.environ.pop(nombre, None)
        yield
    finally:
        for nombre, valor in antes.items():
            if valor is None:
                os.environ.pop(nombre, None)
            else:
                os.environ[nombre] = valor


class _Reloj(datetime):
    """El reloj del proveedor, parado en `AHORA`."""

    @classmethod
    def now(cls, tz=None):
        return AHORA if tz is None else AHORA.astimezone(tz)


# ------------------------------------------------------------------
# LA PAGINA DEL 27/12, COPIANDO EL DOM DE VERDAD
# ------------------------------------------------------------------

def _datos(prob, jer, estado=0, sancion=0, valor=None, minutos=None,
           apercibido=0) -> str:
    """Los `data-*` de un `a.camiseta` (los que lee el parser)."""
    partes = [
        f'data-probabilidad="{prob}%"', f'data-jerarquia="{jer}"',
        f'data-estado="{estado}"', f'data-sancionado="{sancion}"',
        f'data-apercibido="{apercibido}"', 'data-situacion="0"',
        'data-forma_value="1.3"', 'data-rival="DEP"',
        'data-rival_dif_index="3"', 'data-locvis="🏠"', 'data-equipo="CEL"',
    ]
    if valor is not None:
        partes += [f'data-valor-biwenger="{valor}"',
                   'data-valor-diff-biwenger="-10000"']
    if minutos is not None:
        partes.append(f'data-totalminutosjugados="{minutos}"')
    return " ".join(partes)


def _juggador(pos, slug, corto, jer, etiqueta) -> str:
    """Un `a.juggador` de la lista de debajo de la camiseta: el `pos-0`
    es el jugador de la camiseta; los demas, alternativas."""
    return (f'<a class="juggador pos-{pos} flex-column" data-lesion="-1" '
            f'href="{FF}/jugadores/{slug}/laliga-26-27">'
            f'<span class="truncate-name mx-auto">{corto}</span>'
            f'<span class="view jerarquias d-none force-block jerarquia-{jer}">'
            f'<strong>{etiqueta}</strong></span></a>')


def _titular(ff_id, slug, nombre, corto, etiqueta, **datos) -> str:
    """Una camiseta del once: `href` a la ficha y foto con el nombre."""
    return (f'<div class="jugador_{ff_id} tipo_campo campo camiseta-wrapper" '
            'data-onceff="titular" style="left: 50%; top: 55%">'
            f'<a class="camiseta" {_datos(**datos)} '
            f'href="{FF}/jugadores/{slug}/laliga-26-27">'
            '<span class="labeler hide"></span>'
            '<span class="forma-bottom-right view jerarquias d-none force-block">'
            '<img class="icon-medium mr-1 my-auto"></span>'
            '<div class="fotocontainer laliga">'
            f'<img alt="{nombre}" class="img lazyload fotozoom laliga" src="x.png">'
            '</div></a>'
            f'<div class="juggadores">{_juggador(0, slug, corto, datos["jer"], etiqueta)}'
            '</div></div>')


def _suplente(ff_id, slug, corto, etiqueta, ficha=None, alternativa=None,
              **datos) -> str:
    """Una camiseta del banquillo: `href="#"`, sin foto, con la lupa
    ("Más info") y la bandera, y la ficha (`data-target`) si se da."""
    destino = (f'data-target="#opcion-jugador-{ficha}" data-toggle="modal" '
               if ficha else "")
    otros = _juggador(1, *alternativa) if alternativa else ""
    return (f'<div class="jugador_{ff_id} tipo_campo campo supl-44 camiseta-wrapper" '
            'data-onceff="suplente" style="left: 50%; top: 44px">'
            f'<a class="camiseta camiseta-previa" {_datos(**datos)} {destino}href="#">'
            '<span class="labeler hide"></span>'
            '<span class="forma view nacionalidad d-none force-block">'
            '<img class="flag" height="10" src="ES.svg" width="13"/></span>'
            '<span class="lupa-icon view force-block forma-left probabilidad">'
            '<img alt="Más info" class="w-auto" src="lupa.png"/></span>'
            '</a>'
            f'<div class="juggadores">{_juggador(0, slug, corto, datos["jer"], etiqueta)}'
            f'{otros}</div></div>')


def _del_once_de_ff(ff_id, slug, nombre) -> str:
    """El segundo dibujo (el once de FF): la misma camiseta SIN datos."""
    return (f'<div class="jugador_{ff_id} campo camiseta-wrapper" '
            'data-onceff="titular" style="left: 50%;  top: 55%">'
            f'<a class="camiseta" data-forma-value="1.3" data-lesion="-1" '
            f'href="{FF}/jugadores/{slug}/laliga-26-27">'
            f'<div class="fotocontainer laliga"><img alt="{nombre}" src="x.png"></div>'
            '</a></div>')


def _ficha(ficha, ff_id, slug, nombre) -> str:
    """La ficha (modal) de un jugador del banquillo."""
    return (f'<div class="modal fade modal-jugador" id="opcion-jugador-{ficha}">'
            f'<div class="modal-header"><h5 class="modal-title">{nombre}</h5></div>'
            f'<div class="modal-body jugador-noticia-related-{ff_id}">'
            f'<a href="{FF}/jugadores/{slug}/laliga-26-27">Ver ficha</a>'
            '</div></div>')


CAMISETAS = "".join([
    _titular(13035, "javi-rueda", "Javi Rueda", "J. Rueda", "Rotación",
             prob=60, jer=30, estado=1, valor=1_140_000, minutos=1170, apercibido=1),
    _titular(13101, "yoel-lago", "Yoel Lago", "Lago", "Importante",
             prob=70, jer=40, valor=1_440_000, minutos=1260),
    _suplente(16873, "angel-arcos", "Arcos", "Sin definir", ficha=8325347,
              alternativa=("hugo-burcio", "Burcio", 30, "Rotación"),
              prob=30, jer=0),
    _suplente(16803, "hugo-burcio", "Burcio", "Rotación",
              prob=30, jer=30, valor=510_000, minutos=395),
    _suplente(5105, "iago-aspas", "Aspas", "Revulsivo",
              prob=0, jer=25, estado=50, sancion=2, valor=840_000),
])

ONCE_DE_FF = "".join([
    _del_once_de_ff(13035, "javi-rueda", "Javi Rueda"),
    _del_once_de_ff(13101, "yoel-lago", "Yoel Lago"),
    # Solo en el once de FF y sin datos: no es una fila.
    _del_once_de_ff(9999, "fantasma", "Fantasma"),
])

FICHAS = _ficha(8325347, 16873, "angel-arcos", "Ángel Arcos")

CABECERAS = ('<div class="tipo_lista_header">Jugador</div>'
             '<div class="tipo_lista_header">Prob.</div>')


def _pagina(cuerpo) -> str:
    """Una pagina de equipo POSIBLE de la J18, con la forma de la del
    27/12: seccion de la alineacion con su cabecera y su selector, el
    campo, las cabeceras de la lista (sin filas) y las fichas."""
    return (
        '<html><body>'
        '<section class="mod alineacion_wrapper block-new-only-header" data-equipo="5">'
        '<h2 class="col-12 main title lineup-title">'
        '<span class="ml-auto posible mt-auto">Posible alineación</span>'
        '<span class="jornada_label my-auto ml-1">J</span>'
        '<span class="jornada my-auto">18</span></h2>'
        '<select class="past-alineaciones">'
        '<option data-jornada="18" data-confirmed="0" selected>J18</option>'
        '<option data-jornada="17" data-confirmed="1">J17</option></select>'
        f'<div class="relative campo-wrapper multi-views liga with-tabs">{cuerpo}</div>'
        f'{ONCE_DE_FF}</section>{CABECERAS}{FICHAS}'
        '</body></html>'
    )


CELTA_27_12 = _pagina(CAMISETAS)


# ------------------------------------------------------------------
# 1. EL HTML NUEVO SE LEE
# ------------------------------------------------------------------

def test_lee_las_camisetas():
    pagina = ff.parse_team_page(CELTA_27_12, con_la_jornada=True)
    filas = pagina["players"]

    # Cada id una vez, en el orden del campo; ni el once de FF ni el
    # fantasma sin datos.
    assert [f["ff_id"] for f in filas] == [13035, 13101, 16873, 16803, 5105], filas
    por_slug = {f["ff_slug"]: f for f in filas}
    assert list(por_slug) == ["javi-rueda", "yoel-lago", "angel-arcos",
                              "hugo-burcio", "iago-aspas"]

    lago = por_slug["yoel-lago"]
    assert lago == {
        "ff_id": 13101,
        "ff_slug": "yoel-lago",
        "ff_name": "Yoel Lago",
        "probability": 70.0,
        "hierarchy_value": 40,
        "hierarchy_label": "Importante",
        "availability_code": 0,
        "sanctioned": False,
        "booked": False,
        "situation": 0,
        "minutes": 1260,
        "form": "1.3",
        "ff_biwenger_value": 1_440_000,
        "ff_biwenger_diff": -10000,
        "next_rival": "DEP",
        "next_difficulty": 3,
        "next_away": False,
    }, lago

    # Las mismas claves que una fila del formato de siempre.
    viejo = ff.parse_team_page(_pagina_vieja())["players"][0]
    assert all(list(f) == list(viejo) for f in filas)

    rueda = por_slug["javi-rueda"]
    assert (rueda["ff_name"], rueda["probability"], rueda["availability_code"],
            rueda["booked"], rueda["hierarchy_label"]) == \
        ("Javi Rueda", 60.0, 1, True, "Rotación"), rueda

    # Banquillo: el slug del `pos-0` (no del `pos-1`, que es otro), y
    # el nombre de la ficha, no el "Más info" de la lupa.
    arcos = por_slug["angel-arcos"]
    assert (arcos["ff_id"], arcos["ff_name"], arcos["probability"],
            arcos["hierarchy_value"], arcos["ff_biwenger_value"]) == \
        (16873, "Ángel Arcos", 30.0, 0, None), arcos

    # Banquillo sin ficha: el nombre corto de la camiseta.
    burcio = por_slug["hugo-burcio"]
    assert (burcio["ff_id"], burcio["ff_name"], burcio["minutes"]) == \
        (16803, "Burcio", 395), burcio

    # La sancion "2" es sancion, y el 0 % es 0 %, no None.
    aspas = por_slug["iago-aspas"]
    assert (aspas["probability"], aspas["availability_code"], aspas["sanctioned"]) == \
        (0.0, 50, True), aspas

    # Lo del equipo y la jornada, como siempre.
    assert pagina["page"]["matchday"] == 18
    assert pagina["page"]["lineup"] == "POSIBLE"


def test_lo_que_no_es_jugador():
    # El once de FF sin datos, solo: ni una fila.
    assert ff.parse_team_page(_pagina(""))["players"] == []
    # Una pagina sin nada, tampoco; y no lanza.
    assert ff.parse_team_page("<html><body></body></html>")["players"] == []
    assert ff.parse_team_page("")["players"] == []
    # Un id repetido con datos sale una vez: la primera.
    doble = _pagina(CAMISETAS + _titular(
        13101, "yoel-lago", "Yoel Lago", "Lago", "Importante",
        prob=10, jer=40, valor=1_440_000))
    filas = [f for f in ff.parse_team_page(doble)["players"] if f["ff_id"] == 13101]
    assert len(filas) == 1 and filas[0]["probability"] == 70.0, filas


# ------------------------------------------------------------------
# 2. EL FORMATO DE SIEMPRE MANDA
# ------------------------------------------------------------------

def _pagina_vieja() -> str:
    """Una pagina con una fila `tipo_lista` (el formato de antes del
    22/12) y, al lado, las camisetas del dibujo del campo."""
    return (
        '<html><body>'
        f'<div class="relative campo-wrapper">{CAMISETAS}</div>'
        '<div class="jugador_13101 jugador tipo_lista d-none block-new" '
        'data-nombre="yoel-lago" data-probabilidad="70%" data-jerarquia="40" '
        'data-estado="0" data-sancionado="0" data-apercibido="0" '
        'data-situacion="0" data-totalminutosjugados="1260" '
        'data-forma_value="1.3" data-valor-biwenger="1500000" '
        'data-valor-diff-biwenger="0" data-rival="DEP" data-rival_dif_index="3" '
        "data-locvis=\"<img class='icon-small' alt='Fuera'>\">"
        '<span class="nombre">Yoel Lago</span>'
        '<span class="text-truncate ml-2">Importante</span></div>'
        '</body></html>'
    )


def test_el_formato_de_siempre_manda():
    filas = ff.parse_team_page(_pagina_vieja())["players"]
    # Solo la fila `tipo_lista`: las camisetas no se mezclan.
    assert filas == [{
        "ff_id": 13101,
        "ff_slug": "yoel-lago",
        "ff_name": "Yoel Lago",
        "probability": 70.0,
        "hierarchy_value": 40,
        "hierarchy_label": "Importante",
        "availability_code": 0,
        "sanctioned": False,
        "booked": False,
        "situation": 0,
        "minutes": 1260,
        "form": "1.3",
        "ff_biwenger_value": 1_500_000,
        "ff_biwenger_diff": 0,
        "next_rival": "DEP",
        "next_difficulty": 3,
        "next_away": True,
    }], filas


# ------------------------------------------------------------------
# 3. LA REGRESION DEL 27/12: EL TABLERO SE REHACE
# ------------------------------------------------------------------

def _snapshot() -> dict:
    """Nuestra plantilla con Javi Rueda y Lago (los dos del Celta)."""
    jugadores = {
        RUEDA: ("Javi Rueda", 1_140_000),
        LAGO: ("Lago", 1_440_000),
    }
    return {
        "my_team": [{"id": p, "name": n, "teamID": 5, "price": v}
                    for p, (n, v) in jugadores.items()],
        "catalog": {"data": {
            "players": {str(p): {"id": p, "name": n, "teamID": 5, "price": v,
                                 "status": "ok"}
                        for p, (n, v) in jugadores.items()},
            "teams": {"5": {"id": 5, "name": "Celta"}},
        }},
    }


def _tablero_del_22_12() -> dict:
    """El tablero congelado: J18, del 22/12 a las 13:12, REFRESHED, con
    Javi Rueda y sin Lago (no era nuestro)."""
    return {
        "version": "V12.0",
        "updated_at": "2026-12-22T13:12:59.688860+00:00",
        "matchday": 18,
        "metadata": {"targets": 1, "errors": []},
        "teams": {"Celta": {"coach": "Claudio Giráldez"}},
        "players": [{
            "player_id": RUEDA, "player_name": "Javi Rueda", "team": "Celta",
            "scope": "ROSTER", "starter_probability": 60.0,
            "ff": {"id": 13035, "slug": "javi-rueda"},
        }],
        "plantillas": {"Celta": {"at": "2026-12-22T13:12:59+00:00", "players": []}},
        "cache": {"status": "REFRESHED", "age_seconds": 0.0,
                  "ttl_seconds": 21600, "error": None},
    }


def _refresca(sin_camisetas=False):
    """`refresh_board` sin red, con el reloj parado, el tablero del 22/12
    en una carpeta temporal y la pagina del Celta del 27/12. Devuelve
    (lo que devolvio, lo que quedo en el disco, las paginas pedidas)."""
    original = (ff.BOARD_FILE, ff.fetch, ff.load_absences, ff.datetime)
    lector = getattr(ff, "_filas_de_las_camisetas", None)
    pedidas = []

    def fetch(session, url):
        pedidas.append(url.rsplit("/", 1)[-1])
        return CELTA_27_12 if url.endswith("/celta") else "<html></html>"

    with tempfile.TemporaryDirectory() as carpeta:
        ff.BOARD_FILE = Path(carpeta) / "board.json"
        ff.BOARD_FILE.write_text(json.dumps(_tablero_del_22_12()), encoding="utf-8")
        ff.fetch = fetch
        ff.load_absences = lambda session, matchday: ({}, {})
        ff.datetime = _Reloj
        if sin_camisetas:
            ff._filas_de_las_camisetas = lambda soup: []
        try:
            tablero = ff.refresh_board(_snapshot(), 18, ttl_seconds=7200,
                                       session=object())
            en_disco = json.loads(ff.BOARD_FILE.read_text(encoding="utf-8"))
            return tablero, en_disco, pedidas
        finally:
            ff.BOARD_FILE, ff.fetch, ff.load_absences, ff.datetime = original
            if lector is not None:
                ff._filas_de_las_camisetas = lector


def test_el_tablero_se_rehace_con_las_camisetas():
    for puestos in ((), INTERRUPTORES[:2]):
        with _interruptores(puestos):
            tablero, en_disco, pedidas = _refresca()

        assert pedidas == ["celta"], (puestos, pedidas)
        assert tablero["cache"]["status"] == "REFRESHED", (puestos, tablero["cache"])
        assert tablero["cache"]["error"] is None, tablero["cache"]

        # ESCRITO: el fichero es el de ahora, no el del 22/12.
        assert en_disco["updated_at"] == AHORA.isoformat(), en_disco["updated_at"]
        assert en_disco["cache"]["status"] == "REFRESHED"
        assert en_disco["metadata"]["errors"] == []
        assert en_disco["metadata"]["matched_roster"] == 2, en_disco["metadata"]

        por_id = {p["player_id"]: p for p in en_disco["players"]}
        assert set(por_id) == {RUEDA, LAGO}, (puestos, sorted(por_id))
        lago = por_id[LAGO]
        assert (lago["team"], lago["starter_probability"],
                lago["hierarchy"]["label"], lago["ff"]["slug"],
                lago["availability"]["can_play"]) == \
            ("Celta", 70.0, "Importante", "yoel-lago", True), lago
        assert por_id[RUEDA]["starter_probability"] == 60.0

        # La plantilla entera del Celta, con la hora de ahora.
        celta = en_disco["plantillas"]["Celta"]
        assert celta["at"] == AHORA.isoformat()
        assert [f["ff_slug"] for f in celta["players"]] == [
            "javi-rueda", "yoel-lago", "angel-arcos", "hugo-burcio", "iago-aspas"]


def test_sin_las_camisetas_es_el_fallo_del_22_12():
    """Lo que pasaba: 0 filas, `stale_fallback` y el disco sin tocar,
    diciendo REFRESHED. Si esto deja de pasar sin el lector, la prueba
    de arriba ya no prueba el arreglo."""
    # QUE SE VEA SI FF FALLA (30/12/2026, V7): el aviso va siempre en lo
    # que devuelve el refresco (`aviso_del_refresco`); en el fichero, solo
    # con BORDALAS_FF_SE_VE_SI_FALLA. Apagado, el disco sin tocar, como en
    # main; encendido, lleva el aviso y todo lo demas, jugadores y hora
    # incluidos, sigue siendo el del 22/12.
    ENV_FF = "BORDALAS_FF_SE_VE_SI_FALLA"
    antes = os.environ.get(ENV_FF)
    try:
        for valor in (None, "1"):
            if valor is None:
                os.environ.pop(ENV_FF, None)
            else:
                os.environ[ENV_FF] = valor
            with _interruptores():
                tablero, en_disco, _ = _refresca(sin_camisetas=True)

            assert tablero["cache"]["status"] == "STALE_FALLBACK", tablero["cache"]
            assert "ni un jugador" in tablero["cache"]["error"]
            assert tablero["aviso_del_refresco"]["estado"] == "STALE_FALLBACK", tablero
            aviso = en_disco.pop("aviso_del_refresco", None)
            assert en_disco == _tablero_del_22_12()
            if valor is None:
                assert aviso is None, aviso
            else:
                assert aviso and aviso["estado"] == "STALE_FALLBACK", aviso
                assert aviso["tablero_de"] == _tablero_del_22_12()["updated_at"], aviso
            assert LAGO not in {p["player_id"] for p in tablero["players"]}
    finally:
        if antes is None:
            os.environ.pop(ENV_FF, None)
        else:
            os.environ[ENV_FF] = antes


TESTS = [
    test_lee_las_camisetas,
    test_lo_que_no_es_jugador,
    test_el_formato_de_siempre_manda,
    test_el_tablero_se_rehace_con_las_camisetas,
    test_sin_las_camisetas_es_el_fallo_del_22_12,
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
