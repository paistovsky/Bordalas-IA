"""
FutbolFantasy: la fuente de titularidad y jerarquia. La unica.

POR QUE ESTE MODULO SUSTITUYE AL MULTIFUENTE

    El sistema de tres fuentes no funcionaba. Con cobertura 1 el
    consenso topaba todo en 74/26 y las etiquetas dejaban de
    significar nada: un 92 % de Jornada Perfecta y un 25 % de
    Analitica salian como "UNCERTAIN 58 %", que no es un acuerdo,
    es un promedio de dos cosas que no se pueden promediar.

    Se decide una sola fuente, sin consenso y sin topes.

POR QUE EL SCRAPER ANTERIOR VEIA TAN POCO

    Leia por la ventana lo que esta escrito en la puerta. Buscaba
    ventanas de texto alrededor de un "%" y sacaba 9 registros de
    12 paginas.

    Cada jugador de FF es un <div> con ~150 atributos data-*. El
    dato viene etiquetado en origen. Verificado contra el HTML
    real de tres equipos (78 jugadores): ver docs/ff-dom-contrato.md.

QUE HACE ESTE MODULO Y QUE NO

    Cubre PLANTILLA Y MERCADO. El anterior agrupaba por `roster`,
    asi que solo bajaba las paginas de los equipos donde tenemos
    jugadores y ningun candidato del mercado tenia pronostico. Esa
    es la causa directa del "0/20 CON PRONOSTICO DE TITULAR".

    No inventa. Un jugador que no empareja no sale en el tablero;
    no sale con un 50 % de relleno. Una jerarquia sin definir es
    None, no "Descarte".
"""

from __future__ import annotations

import json
import re
import unicodedata

from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path

import requests
from bs4 import BeautifulSoup


FF_BASE = "https://www.futbolfantasy.com"

BOARD_FILE = Path(
    "data/intelligence/futbolfantasy_board.json"
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "es-ES,es;q=0.9,en;q=0.7",
    "Cache-Control": "no-cache",
}

TIMEOUT = 25

DEFAULT_TTL_SECONDS = 7200


# ----------------------------------------------------------------
# EQUIPOS
#
# `Atletico` es el fallo que dejaba un equipo de veinte invisible:
# el diccionario tenia "atletico madrid" y el catalogo de Biwenger
# lo llama "Atletico" a secas. Las claves van normalizadas (sin
# tildes, minusculas), asi que basta con cubrir las dos formas.
# ----------------------------------------------------------------

FF_TEAM_SLUGS = {
    "alaves": "alaves",
    "athletic": "athletic",
    "athletic bilbao": "athletic",
    "athletic club": "athletic",
    "atletico": "atletico",
    "atletico madrid": "atletico",
    "atletico de madrid": "atletico",
    "barcelona": "barcelona",
    "fc barcelona": "barcelona",
    "betis": "betis",
    "real betis": "betis",
    "celta": "celta",
    "celta vigo": "celta",
    "celta de vigo": "celta",
    "deportivo": "deportivo",
    "deportivo la coruna": "deportivo",
    "elche": "elche",
    "espanyol": "espanyol",
    "getafe": "getafe",
    "levante": "levante",
    "malaga": "malaga",
    "osasuna": "osasuna",
    "racing": "racing",
    "racing santander": "racing",
    # `rayo` a secas devuelve 404. La pagina buena es
    # rayo-vallecano, comprobado.
    "rayo": "rayo-vallecano",
    "rayo vallecano": "rayo-vallecano",
    "real madrid": "real-madrid",
    "real sociedad": "real-sociedad",
    "sevilla": "sevilla",
    "valencia": "valencia",
    "villarreal": "villarreal",
}


# ----------------------------------------------------------------
# JERARQUIA
#
# Ordinal y ya numerica en origen (`data-jerarquia`). No se
# normaliza a 0-100 aqui a proposito: que decida la escala quien
# la use para valorar. Lo que se publica es el dato de FF.
#
# El salto no es lineal -Revulsivo 25 y Rotacion 30 estan a cinco
# puntos, Rotacion e Importante a diez-, asi que tratarlo como una
# recta seria inventarse la distancia.
#
# El 0 NO es Descarte: es "sin definir", y en FF no lleva etiqueta.
# Se devuelve None. Ausencia de dato, no el escalon mas bajo.
# ----------------------------------------------------------------

HIERARCHY_LABELS = {
    60: "DIOS",
    50: "CLAVE",
    40: "IMPORTANTE",
    30: "ROTACION",
    25: "REVULSIVO",
    20: "RESERVA",
    10: "DESCARTE",
}

# En el vocabulario de esta casa, el escalon de arriba es el
# fichaje franquicia: el jugador por el que se rompe la caja.
# `franchise_funding_engine` ya razona sobre eso; que la jerarquia
# hable su idioma evita tener dos nombres para lo mismo.
FRANCHISE_TIER = 60


# ----------------------------------------------------------------
# ESTADO FISICO
#
# `data-estado` es compuesto, no una escala. Mapeo contado sobre
# los 464 jugadores de las 18 paginas:
#
#     0    sin icono                  disponible
#     30   disponible_box_min.png     tocado / vuelve de lesion
#     40   duda_box_min.png           duda
#     50   lesionado_box_min.png      lesionado
#     100  sin icono, sancionado=1    sancionado
#     130  lesionado_box_min.png      lesionado
#     150  lesionado_box_min.png      lesionado y sancionado=3
#     90   icono_big_nodisponible     no disponible
#
# Un codigo que no este aqui NO se traduce a la fuerza: se
# devuelve SIN_CLASIFICAR con el numero crudo al lado y se apunta
# en la metadata. Si FF añade un estado manana, queremos verlo,
# no que se disfrace de "disponible".
# ----------------------------------------------------------------

AVAILABILITY_LABELS = {
    0: "DISPONIBLE",
    30: "TOCADO",
    40: "DUDA",
    50: "LESIONADO",
    90: "NO_DISPONIBLE",
    100: "SANCIONADO",
    130: "LESIONADO",
    150: "LESIONADO",
}

# Con estos dos puede alinear. El resto, no.
AVAILABLE_CODES = (0, 30)


# Cuanto tiene que ganar el mejor candidato al segundo de su
# MISMO EQUIPO para dar la identidad por firme.
IDENTITY_MARGIN = 0.15

# Desde que desvio el valor que publica FF deja de parecer
# retraso de la fuente. No pone en duda la identidad: pone en
# duda el dato.
PRICE_GAP_ALERT = 15.0


# Los mismos cortes que usa el resto del sistema para votar.
# Repetidos aqui a proposito: si la pantalla o el guardarrail
# usasen otros, un jugador podria salir verde y contar como
# suplente en la decision.
STARTER_VOTE = 67.0
BENCH_VOTE = 40.0


# ----------------------------------------------------------------
# TEXTO
# ----------------------------------------------------------------


def normalize(value) -> str:

    value = str(value or "").strip().lower()

    value = unicodedata.normalize("NFKD", value)

    value = "".join(
        char
        for char in value
        if not unicodedata.combining(char)
    )

    value = re.sub(r"[^a-z0-9]+", " ", value)

    return " ".join(value.split())


def team_slug(team_name: str) -> str | None:
    return FF_TEAM_SLUGS.get(normalize(team_name))


def vote_label(probability: float | None) -> str | None:

    if probability is None:
        return None

    if probability >= STARTER_VOTE:
        return "STARTER"

    if probability <= BENCH_VOTE:
        return "BENCH"

    return "UNCERTAIN"


def _int(value) -> int | None:

    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def _percent(value) -> float | None:

    match = re.search(r"(\d{1,3})", str(value or ""))

    if not match:
        return None

    number = float(match.group(1))

    return number if 0 <= number <= 100 else None


# ----------------------------------------------------------------
# LOS JUGADORES DE BIWENGER QUE HAY QUE CUBRIR
# ----------------------------------------------------------------
#
# LA LISTA DE OBJETIVOS, Y POR QUE ESTABA ACOTADA (20/09/2026)
#
#     EL MOTIVO ESCRITO ESTA DOS VECES EN ESTE MODULO, y no es
#     un descuido:
#
#         · el docstring de `build_targets` -"plantilla Y
#           mercado"-, que es el arreglo del 1.2: antes solo
#           llegaba `roster` y ningun candidato del mercado tenia
#           pronostico;
#
#         · el comentario del bloque RIVAL (20/08): "cero
#           decisiones cambiadas -nadie valora a un jugador que
#           no esta en venta-".
#
#     Esa frase es el motivo entero: la lista se hizo con "a
#     quien puedo comprar hoy", no con "quien hay". Es una
#     decision, no un olvido, y por eso se amplia detras de un
#     interruptor.
#
#     PERO EL LIMITE YA NO ES EL QUE SE CONTABA. El tablero de
#     `data/intelligence/futbolfantasy_board.json` dice 64
#     objetivos y 13 paginas porque es del 17/08, TRES DIAS ANTES
#     del bloque RIVAL. Medido contra la foto del 19/09, esta
#     funcion ya devuelve 145 objetivos y pide las 20 paginas.
#
#     Doctrina 84: comprueba que no existe antes de construirlo.
#     La mitad del arreglo ya estaba hecha.
#
# QUE AÑADE EL INTERRUPTOR
#
#     Los que no son nuestros, ni estan en venta, ni los tiene
#     un rival: los libres del catalogo. Son los unicos que
#     quedan fuera, y son la mayoria.
#
#     No cuesta una pagina mas -las 20 ya se piden-, cuesta
#     emparejar. Por eso el coste va medido en
#     `scripts/de_64_a_513.py` y no estimado aqui.
#
#     APAGADO el comportamiento es exactamente el de ayer: los
#     mismos objetivos, en el mismo orden, con el mismo scope.
ENV_EL_CATALOGO = "BORDALAS_OBJETIVOS_EL_CATALOGO"


def objetivos_el_catalogo() -> bool:
    """Si la lista de objetivos cubre el catalogo. Nunca lanza."""

    import os

    return str(
        os.environ.get(ENV_EL_CATALOGO, "")
    ).strip().lower() in {"1", "true", "si", "yes"}


def _catalog(snapshot: dict) -> dict:

    return (
        (snapshot or {})
        .get("catalog", {})
        .get("data", {})
        .get("players", {})
        or {}
    )


def _team_name(snapshot: dict, team_id) -> str | None:

    if team_id is None:
        return None

    teams = (
        (snapshot or {})
        .get("catalog", {})
        .get("data", {})
        .get("teams", {})
        or {}
    )

    return (teams.get(str(team_id)) or {}).get("name")


def _price(record: dict):

    for key in ("price", "value", "marketValue"):

        value = record.get(key)

        if value is not None:
            try:
                return int(value)
            except (TypeError, ValueError):
                continue

    return None


def build_targets(snapshot: dict) -> list[dict]:
    """
    Todo el que necesita pronostico: plantilla Y mercado.

    Aqui esta el arreglo del 1.2. El proveedor anterior recibia
    solo `roster`, asi que bajaba doce paginas -las de los equipos
    donde tenemos gente- y ningun candidato del mercado quedaba
    cubierto. La regla del once los bloqueaba a todos por falta de
    dato y el dashboard lo contaba como "no hay chollos".
    """

    catalogo = _catalog(snapshot)

    objetivos: dict[int, dict] = {}

    def anota(player_id, nombre, team_id, precio, scope):

        if player_id is None:
            return

        player_id = int(player_id)

        # La plantilla manda sobre el mercado: si un jugador
        # nuestro esta ademas listado, sigue siendo nuestro.
        if player_id in objetivos and objetivos[player_id]["scope"] == "ROSTER":
            return

        ficha = catalogo.get(str(player_id)) or {}

        nombre = nombre or ficha.get("name")

        if not nombre:
            return

        equipo = _team_name(snapshot, team_id or ficha.get("teamID"))

        # EL PRECIO QUE VALE AQUI ES EL DEL CATALOGO.
        #
        # `data-valor-biwenger` de FF es el valor del jugador. El
        # precio que pide un vendedor en el mercado es otra cosa
        # y casi nunca coincide. Emparejar con el precio de venta
        # tiraba la llave del valor a la basura para justo los
        # jugadores que mas falta hacen: los del mercado.
        objetivos[player_id] = {
            "id": player_id,
            "name": nombre,
            "slug": ficha.get("slug"),
            "team": equipo,
            "price": _price(ficha) if _price(ficha) is not None else precio,
            "asking_price": precio,
            "scope": scope,
        }

    for player in ((snapshot or {}).get("my_team") or []):

        if isinstance(player, dict):
            anota(
                player.get("id"),
                player.get("name"),
                player.get("teamID"),
                _price(player),
                "ROSTER",
            )

    ventas = (
        ((snapshot or {}).get("market") or {}).get("sales")
        or []
    )

    for venta in ventas:

        if not isinstance(venta, dict):
            continue

        jugador = venta.get("player") or {}

        anota(
            jugador.get("id"),
            jugador.get("name"),
            jugador.get("teamID"),
            _price(venta) if venta.get("price") is not None else None,
            "MARKET",
        )

    # ------------------------------------------------------
    # LAS PLANTILLAS DE LOS RIVALES (20/08/2026)
    #
    # "Sabes lo que no veo? La plantilla del rival."
    #
    # Las paginas de equipo de FutbolFantasy ya se bajan ENTERAS
    # -las 19, con 26 a 29 jugadores cada una- y traen la
    # jerarquia y el pronostico de todo el mundo. Lo unico que
    # limitaba la cobertura era a quien se le buscaba pareja: la
    # plantilla propia y el mercado.
    #
    # Los rivales salen del propio snapshot: `lineup.players` es
    # su once y `lineup.discarded` su banquillo, o sea la
    # plantilla completa. Cero descargas nuevas, cero decisiones
    # cambiadas -nadie valora a un jugador que no esta en venta-;
    # solo se deja de tirar a la basura lo que ya estaba en el
    # disco.
    # ------------------------------------------------------

    clasificacion = (
        ((snapshot or {}).get("rounds") or {})
        .get("data", {})
        .get("league", {})
        .get("standings")
        or []
    )

    for fila in clasificacion:

        if not isinstance(fila, dict):
            continue

        alineacion = fila.get("lineup") or {}

        plantilla_rival = list(
            alineacion.get("players") or []
        ) + list(
            alineacion.get("discarded") or []
        )

        for player_id in plantilla_rival:

            if player_id is None:
                continue

            try:
                player_id = int(player_id)
            except (TypeError, ValueError):
                continue

            # Un jugador nuestro o del mercado ya tiene su sitio
            # y su scope. El rival no lo degrada.
            if player_id in objetivos:
                continue

            anota(
                player_id,
                None,
                None,
                None,
                "RIVAL",
            )

    # ------------------------------------------------------
    # EL RESTO DEL CATALOGO (20/09/2026) - APAGADO
    #
    # Lo que queda fuera despues de plantilla, mercado y
    # rivales son los LIBRES: los que no tiene nadie y hoy no
    # estan en venta. Son la mayoria del catalogo.
    #
    # Ninguno se puede comprar hoy -no estan listados-, asi
    # que esto NO mete un candidato nuevo en el tablero de
    # fichajes. Lo que hace es que el dia que salgan al
    # mercado ya tengan pronostico, y que "no lo sabemos"
    # deje de confundirse con "no lo hemos preguntado"
    # (doctrina 103).
    #
    # No pide ni una pagina mas: los objetivos de arriba ya
    # cubren los 20 equipos. Lo que cuesta es emparejar.
    # ------------------------------------------------------

    if objetivos_el_catalogo():

        for player_id, ficha in catalogo.items():

            if not isinstance(ficha, dict):
                continue

            try:
                player_id = int(player_id)
            except (TypeError, ValueError):
                continue

            if player_id in objetivos:
                continue

            anota(
                player_id,
                ficha.get("name"),
                ficha.get("teamID"),
                _price(ficha),
                "CATALOGO",
            )

    return list(objetivos.values())


# ----------------------------------------------------------------
# EL PARSER
# ----------------------------------------------------------------


def _is_player_row(tag) -> bool:

    clases = tag.get("class") or []

    if "tipo_lista" not in clases:
        return False

    return any(re.fullmatch(r"jugador_\d+", c) for c in clases)


def _ff_id(tag) -> int | None:
    """El id de FF de la clase `jugador_<id>`."""

    for clase in (tag.get("class") or []):
        if re.fullmatch(r"jugador_\d+", clase):
            return _int(clase.split("_", 1)[1])

    return None


def _fila(ff_id, datos, slug, nombre, etiqueta) -> dict:
    """
    Una fila del parser. `datos` es la etiqueta que lleva los
    atributos `data-*`: la fila `tipo_lista` en el formato de
    siempre, su `a.camiseta` en el del 22/12/2026.
    """

    jerarquia = _int(datos.get("data-jerarquia"))

    estado = _int(datos.get("data-estado")) or 0

    return {
        "ff_id": ff_id,
        "ff_slug": slug,
        "ff_name": nombre,
        "probability": _percent(datos.get("data-probabilidad")),
        "hierarchy_value": jerarquia,
        "hierarchy_label": (
            etiqueta
            if etiqueta is not None
            else HIERARCHY_LABELS.get(jerarquia)
        ),
        "availability_code": estado,

        # `data-sancionado` no es un booleano: se han visto
        # 0, 1 y 3. Cualquier cosa distinta de 0 es una
        # sancion.
        "sanctioned": bool(_int(datos.get("data-sancionado")) or 0),

        "booked": bool(_int(datos.get("data-apercibido")) or 0),
        "situation": _int(datos.get("data-situacion")) or 0,
        "minutes": _int(datos.get("data-totalminutosjugados")),
        "form": datos.get("data-forma_value"),
        "ff_biwenger_value": _int(datos.get("data-valor-biwenger")),
        "ff_biwenger_diff": _int(datos.get("data-valor-diff-biwenger")),
        "next_rival": datos.get("data-rival"),
        "next_difficulty": _int(datos.get("data-rival_dif_index")),
        "next_away": "Fuera" in str(datos.get("data-locvis") or ""),
    }


# ----------------------------------------------------------------
# LAS CAMISETAS (27/12/2026)
#
# EL FALLO
#
#     FF cambio sus paginas de equipo el 22/12/2026, entre las 13:12
#     y las 19:14 UTC: desaparecieron las filas `tipo_lista` (solo
#     quedan sus dos cabeceras `tipo_lista_header`) y con ellas
#     `data-nombre`. `parse_team_page` devolvia 0 jugadores en las 20
#     paginas sin lanzar nada, `refresh_board` caia a `stale_fallback`
#     (misma jornada, no escribe) y el tablero se quedo congelado en
#     el del 22/12 a las 13:12, con `cache.status` REFRESHED. Lago y
#     Ure, fichados despues, no tenian pronostico.
#
# DONDE ESTA AHORA EL DATO
#
#     Los mismos atributos `data-*` (probabilidad, jerarquia, estado,
#     sancionado, apercibido, situacion, valor Biwenger, rival, locvis,
#     minutos, forma) van en el `a.camiseta` de cada
#     `div.camiseta-wrapper.jugador_<id>` del dibujo del campo, que
#     ahora trae la PLANTILLA ENTERA: once y banquillo (`supl-*`).
#     Medido el 27/12 en las 20 paginas: 524 jugadores contra 523 del
#     tablero del 22/12, los mismos slugs salvo tres altas y bajas de
#     verdad, y el mismo id de FF para el mismo slug (163 de 163).
#
#     Hay un segundo dibujo (el once de FF, `data-onceff`) con las
#     mismas camisetas SIN atributos: no cuenta. Y cada id sale una
#     vez: el primero con datos.
#
#         slug      el `href` `/jugadores/<slug>/` del `a.camiseta`; en
#                   el banquillo es "#" y se lee del `a.juggador.pos-0`
#                   del mismo wrapper (los `pos-1`, `pos-2`... son
#                   alternativas: otros jugadores).
#         nombre    el `alt` de la foto; en el banquillo no hay foto y
#                   sale del titulo de su ficha (`data-target` ->
#                   `div.modal-jugador .modal-title`); si no, el nombre
#                   corto de la camiseta (`.truncate-name`).
#         etiqueta  `.jerarquias.jerarquia-<n> strong` ("Rotación") del
#                   mismo `a.juggador.pos-0`.
#
#     El formato de siempre se sigue leyendo PRIMERO y tal cual: si
#     una pagina trae filas `tipo_lista`, sale lo de antes byte a
#     byte. Las camisetas solo se leen cuando no hay ni una.
# ----------------------------------------------------------------

_ENLACE_DE_JUGADOR = re.compile(r"/jugadores/([^/?#\s]+)")


def _is_player_shirt(tag) -> bool:

    if tag.name != "div":
        return False

    clases = tag.get("class") or []

    if "camiseta-wrapper" not in clases:
        return False

    if not any(re.fullmatch(r"jugador_\d+", c) for c in clases):
        return False

    camiseta = tag.find("a", class_="camiseta")

    return (
        camiseta is not None
        and camiseta.get("data-probabilidad") is not None
    )


def _slug_del_enlace(href) -> str | None:

    encontrado = _ENLACE_DE_JUGADOR.search(str(href or ""))

    return encontrado.group(1) if encontrado else None


def _filas_de_las_camisetas(soup) -> list[dict]:
    """Las filas del formato del 22/12/2026. Ver LAS CAMISETAS."""

    titulos = {}

    for ficha in soup.select("div.modal-jugador[id]"):

        titulo = ficha.select_one(".modal-title")

        if titulo is not None:
            titulos[ficha.get("id")] = titulo.get_text(strip=True)

    filas = []
    vistos = set()

    for wrapper in soup.find_all(_is_player_shirt):

        ff_id = _ff_id(wrapper)

        if ff_id in vistos:
            continue

        vistos.add(ff_id)

        camiseta = wrapper.find("a", class_="camiseta")

        primero = wrapper.select_one("a.juggador.pos-0")

        slug = _slug_del_enlace(camiseta.get("href"))

        if slug is None and primero is not None:
            slug = _slug_del_enlace(primero.get("href"))

        foto = camiseta.select_one(".fotocontainer img[alt]")

        nombre = (foto.get("alt") or "").strip() if foto else ""

        if not nombre:
            nombre = titulos.get(
                str(camiseta.get("data-target") or "").lstrip("#"),
                "",
            )

        if not nombre and primero is not None:
            corto = primero.select_one(".truncate-name")
            nombre = corto.get_text(strip=True) if corto else ""

        etiqueta_el = (
            primero.select_one(".jerarquias[class*='jerarquia-'] strong")
            if primero is not None
            else None
        )

        etiqueta = (
            etiqueta_el.get_text(strip=True) if etiqueta_el else ""
        )

        filas.append(
            _fila(
                ff_id,
                camiseta,
                slug,
                nombre or None,
                etiqueta or None,
            )
        )

    return filas


def parse_team_page(html: str, con_la_jornada: bool = False) -> dict:
    """
    Una pagina de equipo -> jugadores y datos del equipo.

    Las filas `tipo_lista` traen la PLANTILLA ENTERA, titulares y
    suplentes: 26 en el Alaves, 29 en el Athletic, 23 en el Barca.
    Las filas `tipo_campo` / `camiseta-wrapper` son el dibujo del
    campo, solo cubren el once y duplican jugadores. No se usan.

    Desde el 22/12/2026 FF ya no sirve filas `tipo_lista`, y el dibujo
    del campo trae a toda la plantilla con los datos en su
    `a.camiseta`. Sin ni una fila `tipo_lista`, se leen las camisetas
    (`_filas_de_las_camisetas`, ver LAS CAMISETAS). Con alguna, lo de
    siempre, tal cual.

    `con_la_jornada` (25/10/2026, LA JORNADA DE CADA PAGINA): ademas,
    `page` = de que jornada es la alineacion que muestra la pagina
    (`la_jornada_de_la_pagina`), de la misma sopa. Sin pasarlo, lo de
    siempre: `players` y `team`, ni una clave mas.
    """

    soup = BeautifulSoup(html, "html.parser")

    jugadores = []

    for fila in soup.find_all(_is_player_row):

        nombre_el = fila.select_one(".nombre")

        etiqueta_el = fila.select_one(".text-truncate.ml-2")

        jugadores.append(
            _fila(
                _ff_id(fila),
                fila,
                fila.get("data-nombre"),
                (
                    nombre_el.get_text(strip=True)
                    if nombre_el
                    else None
                ),
                (
                    etiqueta_el.get_text(strip=True)
                    if etiqueta_el
                    else None
                ),
            )
        )

    if not jugadores:
        jugadores = _filas_de_las_camisetas(soup)

    salida = {
        "players": jugadores,
        "team": parse_team_meta(soup),
    }

    if con_la_jornada:
        salida["page"] = la_jornada_de_la_pagina(soup)

    return salida


def parse_team_meta(soup) -> dict:
    """
    Previsibilidad y rotaciones del equipo.

    Es la calibracion de confianza que hoy esta escrita a mano: un
    pronostico de un equipo "muy previsible" y otro de uno
    "imprevisible" no valen lo mismo, y hasta ahora valian igual.

    La barra da el numero; el texto, la etiqueta. Se guardan los
    dos porque el numero sirve para multiplicar y la etiqueta para
    enseñar.
    """

    entrenador = soup.select_one("strong.nombre-entrenador")

    resultado = {
        "coach": (
            entrenador.get_text(strip=True)
            if entrenador
            else None
        ),
        "rotation_percent": None,
        "rotation_label": None,

        # La previsibilidad de ESTA jornada: como de fiable es el
        # pronostico de hoy.
        "predictability_percent": None,
        "predictability_label": None,

        # La de la temporada: como de fiable ha sido este equipo
        # hasta ahora. Es la que sirve de multiplicador estable.
        "season_predictability_percent": None,
        "season_predictability_label": None,
    }

    for wrapper in soup.select("div.prevision-wrapper"):

        barra = wrapper.select_one("div.prevision")
        texto = wrapper.select_one("div.porcentaje")

        ancho = None

        if barra is not None:

            medida = re.search(
                r"width\s*:\s*([\d.]+)%",
                str(barra.get("style") or ""),
            )

            if medida:
                try:
                    ancho = round(float(medida.group(1)), 1)
                except ValueError:
                    ancho = None

        etiqueta = texto.get_text(strip=True) if texto else None

        # Cual de las dos barras es se lee del rotulo de su fila
        # ("Rotaciones" / "Previsib. J2"), no de la clase del
        # contenedor: el Barca sirve la de rotaciones sin
        # `one-container` y la heuristica de clases las cambiaba
        # de sitio en silencio.
        fila = wrapper.find_parent(
            lambda tag: tag.name == "div"
            and "row" in (tag.get("class") or [])
        )

        rotulo = ""

        if fila is not None:

            celda = fila.select_one("div[class*=col-5]")

            if celda is not None:
                rotulo = normalize(celda.get_text(strip=True))

        if rotulo.startswith("rotacion"):
            resultado["rotation_percent"] = ancho
            resultado["rotation_label"] = etiqueta

        elif rotulo.startswith("previsib temp"):
            resultado["season_predictability_percent"] = ancho
            resultado["season_predictability_label"] = etiqueta

        elif rotulo.startswith("previsib"):
            resultado["predictability_percent"] = ancho
            resultado["predictability_label"] = etiqueta

    return resultado


# ----------------------------------------------------------------
# LA JORNADA DE CADA PAGINA (25/10/2026)
#
# EL FALLO (24/10/2026)
#
#     El tablero ENTERO comprueba su jornada -la via HIT,
#     `_misma_jornada`, `stale_fallback`-, pero cada PAGINA de
#     equipo no. Y una pagina de FF no cambia de jornada cuando
#     cambia el tablero:
#
#         · un equipo que ya ha jugado (o esta jugando) sigue
#           mostrando la "Alineacion confirmada" de esa jornada
#           -11 al 100 % y el resto al 0 %- hasta que FF publica
#           el pronostico de la siguiente: de 1 a 13 horas despues
#           del final, la noche entera si juega tarde;
#
#         · un equipo que juega el lunes sigue con el pronostico
#           de la jornada anterior hasta una hora antes de su
#           partido.
#
#     El tablero pasa a la J(N+1) dos horas despues del primer
#     partido de la J(N) (el viernes a las 23:00), y desde ahi
#     todo lo que siga en J(N) se sirve como J(N+1). El panel del
#     24/10 a las 18:10 tenia a Sergi Cardona al 0 % y a Chust y
#     Unai Lopez al 100 % (confirmadas de la J10) al lado de Jonny
#     al 50 % (pronostico de la J11). La mejora del once lee un
#     0 % como un hueco (`TITULARIDAD_HUECO`): se salta SOLO SI
#     SUBE y puja por cualquier defensa sano con un 60 % o mas.
#
#     Medido: unas 700 de las 3.360 horas-equipo de la semana
#     (~21 %) son de una pagina de otra jornada, todas entre el
#     viernes a las 23:00 y el martes. Un aplazado (el
#     Levante-Athletic de la J6, jugado el 21/10) hace lo mismo
#     fuera del fin de semana.
#
# COMO SE SABE DE QUE JORNADA ES UNA PAGINA
#
#     Sobre 201 paginas de equipo guardadas (29/09-25/10, los 20
#     equipos), leidas como datos. Tres marcas, y las tres
#     coinciden en las 201:
#
#         1. CABECERA. Dentro de `section.alineacion_wrapper` con
#            `data-equipo`: `h2.lineup-title` > `span.jornada`
#            (la "J" va aparte, en `.jornada_label`). En todas las
#            de octubre; no esta en las 19 del 29-30/09, que
#            tenian otro DOM.
#
#         2. SELECTOR. La primera `option` del
#            `select.past-alineaciones` de esa misma seccion, su
#            `data-jornada`. En las 201. `data-confirmed` (1/0)
#            solo desde octubre.
#
#         3. PREVISIBILIDAD. El rotulo "Previsib. J<N>" /
#            "Rotaciones J<N>" de las filas del entrenador. Solo en
#            las POSIBLES: una confirmada no las trae, y por eso su
#            `team_context.predictability` sale None.
#
#     Confirmada = la seccion lleva la clase `past` (201/201 con
#     `div.campo-wrapper.confirmed`). Toda confirmada son 11 filas
#     al 100 % y el resto al 0 %; ningun pronostico pasa del 95 %.
#
# LAS TRAMPAS, QUE NO SE MIRAN NUNCA
#
#     1. `div.tab.checked[data-jornada]` del calendario de
#        pestanas: en las 201 su data-jornada (1, 6...) no es la
#        de su propio rotulo "J10". Por eso todo se busca DENTRO
#        de la seccion de la alineacion y nunca se toma el primer
#        data-jornada del documento.
#     2. El "Equipo J<N>" de la navegacion es la PROXIMA jornada
#        del equipo: el Espanyol del 17/10 decia J10 con la
#        "Alineacion confirmada J9". Es el unico desacuerdo del
#        corpus y falla justo en el caso que hace dano.
#     3. El pie "Posibles alineaciones Jornada N" es de toda la
#        web: el 24/10 decia 11 en todas, con todas en la J10.
#     4. La variable `tipo` dice "previa" en confirmadas antes del
#        partido (Rayo y Elche el 24/10): no es un estado.
#     5. `data-rival` es el rival de la alineacion que se muestra.
#        Cuadra con el calendario, pero no hay tabla de sus tres
#        letras: como mucho, un cruce para otro dia.
#
# QUE HACE, Y QUE NO
#
#     Con el interruptor, cada ficha del tablero apunta de que
#     jornada era la pagina de la que salio (`ff_page_matchday`,
#     `ff_page_lineup`) y si no es la del tablero
#     (`ff_de_otra_jornada`); cada equipo, la de su pagina; y la
#     metadata, quien esta en otra jornada y quien no se pudo leer.
#
#     NO TOCA NI UN NUMERO. La titularidad, el consenso y las
#     plantillas salen igual, asi que el lookup, el once, el xP,
#     el cierre, las valoraciones y el panel ven lo mismo que
#     ayer. Ni encoger hacia la jerarquia (con un pronostico de la
#     jornada anterior el dato viejo es lo mejor que hay: error
#     medio 11,0 contra 16,7) ni dejarlo en None (cada lector lee
#     None distinto: el once lo sienta, el cierre lo vende
#     primero). Quien decide con la marca es la mejora del once,
#     con el mismo interruptor, y solo con las CONFIRMADAS: una
#     posible de la jornada anterior es un pronostico (revision del
#     25/10/2026).
#
#     Una pagina cuya jornada no se puede leer NO se marca: sin
#     saberla no se rechaza nada. Sale en
#     `metadata.pages_without_matchday`, para verlo. (La mejora, eso
#     si, no decide con una CONFIRMADA sin jornada legible: la ficha
#     lleva `ff_page_lineup` y `ff_page_matchday` None, y mientras se
#     puede comprar una confirmada solo es de un partido ya jugado.)
#
#     SIN SILENCIOS (revision del 25/10/2026). Dos fallos que no
#     rompen nada y no se verian: la jornada del tablero sale de
#     `int(target_matchday or 1)` en el autopiloto (sin calendario,
#     la 1, y TODAS las paginas quedan en otra jornada), y si FF
#     cambia su pagina, NINGUNA dice la suya (y no se marca nada).
#     `las_alarmas_de_la_jornada` los mira con las paginas bajadas en
#     la vuelta y los deja en `metadata.matchday_alarms`, que la
#     mejora imprime. No van a `metadata.errors`: ahi van las
#     paginas que fallaron, y el archivo diario las apunta como tales
#     (`ff_errores`).
#
#     Nace APAGADO. Apagado, el tablero es byte a byte el de antes.
# ----------------------------------------------------------------

ENV_LA_JORNADA_DE_CADA_PAGINA = "BORDALAS_LA_JORNADA_DE_CADA_PAGINA"   # nace APAGADO

# Con menos paginas bajadas en la vuelta (al completar suelen ser dos
# o tres) no se da ninguna alarma: una pagina suelta sin jornada no
# dice nada de las demas.
PAGINAS_PARA_LA_ALARMA = 3


def _el_que_se_queda_sin_dato() -> bool:
    """EL QUE SE QUEDA SIN DATO (04/12/2026), leido al llamarse en
    `src/analysis/el_que_se_queda_sin_dato.py` (el unico lector). Nunca
    lanza: si no se puede saber, apagado."""

    try:
        from src.analysis.el_que_se_queda_sin_dato import activa

        return bool(activa())

    except Exception:                               # noqa: BLE001
        return False


def la_jornada_de_cada_pagina() -> bool:
    """`BORDALAS_LA_JORNADA_DE_CADA_PAGINA`, leido al llamarse. Nunca
    lanza."""

    try:
        import os

        return str(
            os.environ.get(ENV_LA_JORNADA_DE_CADA_PAGINA, "")
        ).strip().lower() in {"1", "true", "si", "yes"}

    except Exception:                               # noqa: BLE001
        return False


# "Previsib. J10" y "Rotaciones J10", ya normalizados. "Previsib.
# Temp." (la de la temporada) no lleva jornada y no casa.
_ROTULO_CON_JORNADA = re.compile(r"(?:previsib|rotaciones) j ?(\d{1,2})")


def la_jornada_de_la_pagina(soup) -> dict:
    """
    De que jornada es la alineacion que muestra una pagina de
    equipo de FF, y si es confirmada o posible. Pura, nunca lanza.

        matchday  la jornada, o None si no se lee o las marcas no
                  coinciden
        lineup    "CONFIRMADA" (la seccion lleva `past`), "POSIBLE"
                  (hay seccion sin `past`) o None (no hay seccion)
        source    "CABECERA", "SELECTOR" o "PREVISIBILIDAD": la
                  primera marca leida, cuando hay jornada
        agree     las marcas leidas coinciden (y hay al menos una)

    LAS TRES MARCAS, POR ORDEN

        CABECERA        `h2.lineup-title span.jornada` dentro de la
                        seccion de la alineacion
        SELECTOR        `data-jornada` de la primera `option` del
                        `select.past-alineaciones` de esa seccion
        PREVISIBILIDAD  el rotulo "Previsib. J<N>" o "Rotaciones
                        J<N>" (solo en las posibles)

        Se cuentan las que se leen (un 0 no es una jornada). Si
        no coinciden, la jornada es None y `agree` es False: dos
        marcas que dicen cosas distintas no son una jornada.

    EL CASO DEL 24/10/2026

        Villarreal, 16:40 y 17:21 UTC: "Alineacion confirmada J10",
        Sergi Cardona al 0 %. Con el tablero ya en la J11, ese 0 %
        se servia como el pronostico de la J11, y la mejora del
        once lo leia como un hueco. El 25/10 por la manana su
        pagina de la J11 le daba un 50 %.

    LA EVIDENCIA (25/10/2026)

        201 paginas guardadas del 29/09 al 25/10: las tres marcas
        coinciden en las 201; la cabecera falta en las 19 de
        septiembre (el selector y el rotulo, no).

    LO QUE NO MIRA NUNCA

        El `div.tab.checked[data-jornada]` del calendario (no es
        la suya en ninguna de las 201), el "Equipo J<N>" de la
        navegacion (es la proxima del equipo: el Espanyol del
        17/10 decia J10 con la confirmada de la J9), el pie
        "Posibles alineaciones Jornada N" (es de toda la web), la
        variable `tipo` y `data-rival`. Ver el bloque de arriba.

    Acepta el HTML o la sopa ya hecha. Con basura, todo None.
    """

    vacio = {
        "matchday": None,
        "lineup": None,
        "source": None,
        "agree": False,
    }

    try:

        if isinstance(soup, (str, bytes)):
            soup = BeautifulSoup(soup, "html.parser")

        if soup is None or not hasattr(soup, "select"):
            return dict(vacio)

        seccion = next(
            (
                candidata
                for candidata in soup.select("section.alineacion_wrapper")
                if candidata.get("data-equipo")
            ),
            None,
        )

        cabecera = None
        selector = None
        previsib = None
        lineup = None

        if seccion is not None:

            marca = seccion.select_one("h2.lineup-title span.jornada")

            if marca is not None:
                cabecera = _int(marca.get_text(strip=True))

            # LA OPCION ELEGIDA, NO LA PRIMERA (revision del
            # 26/10/2026). En semana de Copa o de Europa FF pone
            # primero el partido de esa competicion, numerado por
            # ella (la Copa R1 es `data-jornada="1"`): el 26/10, 9
            # de 20 paginas. La que FF ensena es la `selected` (la
            # misma que `data-prox`). Sin `selected`, la primera,
            # como antes.
            opcion = (
                seccion.select_one("select.past-alineaciones option[selected]")
                or seccion.select_one("select.past-alineaciones option")
            )

            if opcion is not None:
                selector = _int(opcion.get("data-jornada"))

            lineup = (
                "CONFIRMADA"
                if "past" in (seccion.get("class") or [])
                else "POSIBLE"
            )

        for celda in soup.select("div[class*=col-5]"):

            rotulo = _ROTULO_CON_JORNADA.fullmatch(
                normalize(celda.get_text(strip=True))
            )

            if rotulo:
                previsib = _int(rotulo.group(1))
                break

        leidas = [
            (valor, fuente)
            for valor, fuente in (
                (cabecera, "CABECERA"),
                (selector, "SELECTOR"),
                (previsib, "PREVISIBILIDAD"),
            )
            if valor
        ]

        coinciden = bool(leidas) and len({valor for valor, _ in leidas}) == 1

        return {
            "matchday": leidas[0][0] if coinciden else None,
            "lineup": lineup,
            "source": leidas[0][1] if coinciden else None,
            "agree": coinciden,
        }

    except Exception:                               # noqa: BLE001
        return dict(vacio)


def las_alarmas_de_la_jornada(equipos, jornada) -> list:
    """
    SIN SILENCIOS (25/10/2026). Lo que, con las paginas de equipo
    bajadas en ESTA vuelta (`equipos`: {equipo: {"page_matchday",
    ...}}, lo que `refresh_board` deja en `teams` con el interruptor)
    y la jornada del tablero, hay que ver aunque no rompa nada. Pura,
    nunca lanza; con menos de `PAGINAS_PARA_LA_ALARMA` paginas, nada.

        NINGUNA DICE SU JORNADA. Todas sin jornada legible: FF ha
            cambiado su pagina. No se marca nada y la mejora vuelve a
            leer el 0 % de una confirmada vieja como un hueco (el fallo
            del 24/10).

        LA DEL TABLERO NO ES LA DE NADIE. Ninguna pagina legible esta
            a una jornada o menos de la del tablero: la jornada del
            tablero esta mal (sin calendario, el autopiloto pone la 1).
            Un viernes por la noche, con el tablero ya en la J(N+1) y
            todas las paginas aun en la J(N), NO es una alarma: estan a
            una. Un aplazado suelto (la J6 en la semana de la J10)
            tampoco, mientras haya otras a una o menos.

    Una lista de textos, vacia si no hay nada.
    """

    try:

        paginas = [
            equipo
            for equipo in (equipos or {}).values()
            if isinstance(equipo, dict)
        ]

        if len(paginas) < PAGINAS_PARA_LA_ALARMA:
            return []

        leidas = [
            _int(equipo.get("page_matchday"))
            for equipo in paginas
            if _int(equipo.get("page_matchday")) is not None
        ]

        if not leidas:
            return [
                f"ninguna de las {len(paginas)} paginas de equipo "
                "bajadas dice de que jornada es: FF ha cambiado su "
                "pagina? Sin jornada no se marca nada."
            ]

        del_tablero = _int(jornada)

        if (
            del_tablero is not None
            and len(leidas) >= PAGINAS_PARA_LA_ALARMA
            and all(abs(j - del_tablero) >= 2 for j in leidas)
        ):
            return [
                f"la jornada del tablero (J{del_tablero}) no esta a "
                f"una o menos de ninguna de las {len(leidas)} paginas "
                f"(J{min(leidas)}-J{max(leidas)}): el calendario? Sin "
                "el, el autopiloto pone la 1."
            ]

        return []

    except Exception:                               # noqa: BLE001
        return []


# ----------------------------------------------------------------
# IDENTIDAD
# ----------------------------------------------------------------


def _primary_aliases(target: dict) -> list[str]:
    """
    El nombre entero, tal cual lo escribe Biwenger. Nada de
    trozos: es el unico que sirve para decir "este nombre esta
    contenido en aquel".
    """

    aliases = []

    for value in (
        target.get("name"),
        str(target.get("slug") or "").replace("-", " "),
    ):

        texto = normalize(value)

        if texto and texto not in aliases:
            aliases.append(texto)

    return aliases


def _aliases(target: dict) -> list[str]:

    aliases = list(_primary_aliases(target))

    # "Jonny Castro" empareja con "castro" y con "jonny". Los
    # apellidos sueltos son la forma en que FF nombra a la mitad
    # de la liga.
    for alias in list(aliases):

        partes = alias.split()

        if len(partes) > 1:
            for parte in partes:
                if len(parte) >= 4 and parte not in aliases:
                    aliases.append(parte)

    return aliases


# Un token de menos de esto no identifica a nadie el solo.
MIN_TOKEN_LEN = 4

# Por debajo de esto no hay nombre, hay una inicial.
ABSOLUTE_MIN_TOKEN_LEN = 3

# Cuanto vale que el nombre de Biwenger este contenido, entero,
# en el de FutbolFantasy.
FULL_NAME_CONTAINMENT = 0.95

# Y cuanto vale cuando ese nombre entero son tres letras.
#
# Pasa el 0,45 que pide la via del VALOR -donde el euro ya ha
# dicho quien es- y NO llega al 0,82 que pide la via del NOMBRE
# a secas. Tres letras no identifican solas; lo que no pueden es
# tumbar una identidad ya confirmada por el precio.
SHORT_NAME_CONTAINMENT = 0.60


def _contains_name(
    largo: str,
    corto: str,
    permitir_corto: bool = False,
) -> bool:
    """
    ¿Esta el nombre corto dentro del largo, entero y en orden?

    FF escribe el nombre completo -"Kylian Mbappe", "Giovani Lo
    Celso"- y Biwenger el de camiseta -"Mbappe", "Lo Celso". El
    parecido de cadenas los da por distintos: "kylian mbappe"
    contra "mbappe" saca 0.63 y se queda muy por debajo de
    cualquier corte razonable.

    Por eso Mbappe, Lo Celso, Aleña, Xavi Grande, Urko Gonzalez y
    Brian Fariñas salian sin pronostico teniendo su ficha bajada.

    Se exige la secuencia COMPLETA y CONTIGUA de palabras, no un
    apellido suelto compartido: asi "Lo Celso" entra y dos
    "Garcia" distintos no se confunden.

    EL CASO OSO (25/08/2026)

        FF:        "Joaquín Oso"
        Biwenger:  "Oso"
        parecido:   0,4286

        La guarda de longitud de aqui abajo se escribio contra
        los apellidos sueltos compartidos, y hace bien. Pero
        tambien tumbaba un nombre de Biwenger ENTERO por tener
        tres letras, y ahi ya no protege de nada: no es un trozo
        que alguien haya partido, es como se llama el jugador.

        Con la contencion cerrada, la unica via era el parecido
        de cadenas. 0,4286 contra el 0,45 que pide la via del
        valor: fuera por catorce milesimas, teniendo el precio
        cuadrado al euro.

        Costo el noveno maximo puntuador de la liga -16 puntos,
        95 la temporada pasada, libre en el Computer- saliendo
        "sin dato" en la pantalla.

    `permitir_corto` no relaja la comparacion: sigue siendo por
    palabras enteras -"cardoso" nunca contiene "oso"-. Solo deja
    de descartar de entrada. Quien llama decide cuanto vale ese
    acierto.
    """

    if not largo or not corto:
        return False

    palabras_largo = largo.split()
    palabras_corto = corto.split()

    if not palabras_corto or len(palabras_corto) > len(palabras_largo):
        return False

    # Un solo token muy corto no basta para identificar a nadie.
    if len(palabras_corto) == 1:

        minimo = (
            ABSOLUTE_MIN_TOKEN_LEN
            if permitir_corto
            else MIN_TOKEN_LEN
        )

        if len(palabras_corto[0]) < minimo:
            return False

    for inicio in range(len(palabras_largo) - len(palabras_corto) + 1):

        if (
            palabras_largo[inicio: inicio + len(palabras_corto)]
            == palabras_corto
        ):
            return True

    return False


def _name_score(record: dict, target: dict) -> float:

    candidatos = [
        normalize(record.get("ff_name")),
        normalize(str(record.get("ff_slug") or "").replace("-", " ")),
    ]

    principales = _primary_aliases(target)

    mejor = 0.0

    for candidato in candidatos:

        if not candidato:
            continue

        for alias in _aliases(target):

            if candidato == alias:
                return 1.0

            # La contencion solo se prueba con el nombre ENTERO de
            # Biwenger, nunca con los trozos. Con trozos, el
            # "Andres" de Andres Castrin emparejaria con cualquier
            # Andres de la pagina: seria adivinar, no identificar.
            if alias in principales and (
                _contains_name(
                    candidato,
                    alias,
                    permitir_corto=True,
                )
                or _contains_name(
                    alias,
                    candidato,
                    permitir_corto=True,
                )
            ):
                # Un nombre de tres letras acierta menos que uno
                # de ocho, aunque los dos esten contenidos. Se
                # puntua distinto para que el umbral de cada via
                # decida: el valor lo acepta, el nombre solo no.
                es_corto = (
                    len(alias.split()) == 1
                    and len(alias) < MIN_TOKEN_LEN
                )

                mejor = max(
                    mejor,
                    SHORT_NAME_CONTAINMENT
                    if es_corto
                    else FULL_NAME_CONTAINMENT,
                )
                continue

            mejor = max(
                mejor,
                SequenceMatcher(None, candidato, alias).ratio(),
            )

    return mejor


def match_team(records: list[dict], targets: list[dict]) -> list[dict]:
    """
    Empareja los jugadores de una pagina con los de Biwenger.

    DOS LLAVES, NO UNA

        Hasta ahora la identidad se jugaba a parecido de nombre y
        punto: Jutgla entro con 0.86 y cualquiera por debajo del
        corte se perdia.

        FF publica el valor Biwenger de cada jugador
        (`data-valor-biwenger`). Con eso hay una segunda llave
        independiente: si el valor cuadra al euro, el nombre solo
        tiene que ser plausible. Y cuando dos jugadores del mismo
        equipo se parecen de nombre, el valor desempata.

    Se resuelve de mas seguro a menos, y cada jugador se asigna una
    sola vez.
    """

    libres = {target["id"]: target for target in targets}

    resultado = []

    def cerrar(record, target, metodo, score, margen):

        libres.pop(target["id"], None)

        resultado.append(
            {
                "record": record,
                "target": target,
                "method": metodo,
                "score": round(score, 3),

                # Distancia al segundo mejor candidato DEL MISMO
                # EQUIPO. Es lo que de verdad dice si la identidad
                # es solida: dentro de una plantilla de 25, un
                # nombre que gana por mucho no tiene con quien
                # confundirse.
                "margin": round(margen, 3),
            }
        )

    pendientes = list(records)

    # 1. Valor Biwenger exacto y nombre plausible.
    resto = []

    for record in pendientes:

        valor = record.get("ff_biwenger_value")

        elegido = None

        if valor:

            iguales = [
                target
                for target in libres.values()
                if target.get("price") == valor
            ]

            if len(iguales) == 1 and _name_score(record, iguales[0]) >= 0.45:
                elegido = iguales[0]

            elif len(iguales) > 1:

                puntuados = sorted(
                    (
                        (_name_score(record, target), target)
                        for target in iguales
                    ),
                    key=lambda par: par[0],
                    reverse=True,
                )

                if puntuados and puntuados[0][0] >= 0.7:
                    elegido = puntuados[0][1]

        if elegido is not None:
            cerrar(
                record,
                elegido,
                "VALUE_AND_NAME",
                _name_score(record, elegido),
                1.0,
            )
        else:
            resto.append(record)

    # 2. Nombre solo, y exigiendo mas.
    for record in resto:

        puntuados = sorted(
            (
                (_name_score(record, target), target)
                for target in libres.values()
            ),
            key=lambda par: par[0],
            reverse=True,
        )

        if not puntuados:
            continue

        score, target = puntuados[0]

        segundo = puntuados[1][0] if len(puntuados) > 1 else 0.0

        # Un empate entre dos nombres parecidos no se resuelve
        # tirando una moneda: se deja sin emparejar.
        if score >= 0.82 and score - segundo >= 0.04:
            cerrar(record, target, "NAME", score, score - segundo)

    return resultado


# ----------------------------------------------------------------
# EL TABLERO
# ----------------------------------------------------------------


def build_player_entry(
    match: dict,
    team_meta: dict,
    team_name: str,
    pagina: dict | None = None,
    jornada=None,
) -> dict:
    """
    La ficha del tablero de un jugador emparejado.

    LA JORNADA DE CADA PAGINA (25/10/2026). Solo si se pasa `pagina`
    (lo de `la_jornada_de_la_pagina`; `refresh_board` lo pasa con el
    interruptor) y `jornada` (la del tablero), la ficha apunta ademas:

        ff_page_matchday    de que jornada era la pagina (o None)
        ff_page_lineup      "CONFIRMADA", "POSIBLE" o None
        ff_de_otra_jornada  la de la pagina se sabe, la del tablero
                            tambien, y NO son la misma

    Distinta, no solo anterior: un aplazado (el Levante-Athletic de la
    J6, jugado el 21/10 en la semana de la J10) o un adelantado
    tambien muestran otra jornada. Sin saber la de la pagina NO se
    marca: sin saberla no se rechaza nada (como en
    `candidate_starter_lookup`). `starter_probability` no se toca
    nunca. Sin `pagina`, la ficha de siempre, ni una clave mas.
    """

    record = match["record"]
    target = match["target"]

    probabilidad = record.get("probability")

    jerarquia = record.get("hierarchy_value")

    # 0 en FF es "sin definir", no Descarte.
    tiene_jerarquia = bool(jerarquia)

    estado = record.get("availability_code") or 0

    # ------------------------------------------------------
    # DOS DUDAS DISTINTAS, QUE NO HAY QUE MEZCLAR
    #
    # 1. ¿ES ESTE JUGADOR? Lo decide el EQUIPO y la distancia al
    #    segundo. El emparejamiento se hace dentro de una sola
    #    plantilla, asi que la pregunta no es "¿hay otro Javi
    #    Hernandez en la liga?" sino "¿hay otro en el Espanyol?".
    #    Si el mejor gana por mucho al segundo de su propio
    #    equipo, no tiene con quien confundirse.
    #
    # 2. ¿CUADRA EL VALOR? Es otra cosa. El valor Biwenger que
    #    publica FF va un dia por detras -desviacion mediana del
    #    0,65 %, percentil 90 del 3,7 % sobre 59 casos reales-,
    #    asi que un desvio grande dice que el DATO esta raro, no
    #    que el jugador este mal.
    #
    # Mezclarlas fue el error de la primera version: marcaba como
    # identidad dudosa a un jugador que era unico en su equipo,
    # solo porque su valor no cuadraba.
    # ------------------------------------------------------

    precio_biwenger = target.get("price")
    valor_ff = record.get("ff_biwenger_value")

    desvio = None

    if precio_biwenger and valor_ff:
        desvio = round(
            (valor_ff - precio_biwenger) / precio_biwenger * 100,
            1,
        )

    margen = match.get("margin")

    if (
        match["method"] == "VALUE_AND_NAME"
        or match["score"] >= 1.0
        or (margen is not None and margen >= IDENTITY_MARGIN)
    ):
        confianza = "ALTA"

    elif margen is not None and margen >= 0.04:
        confianza = "MEDIA"

    else:
        confianza = "BAJA"

    entrada = {
        "player_id": target["id"],
        "player_name": target["name"],
        "team": team_name,
        "scope": target["scope"],

        "starter_probability": probabilidad,
        "consensus": vote_label(probabilidad),
        "source": "FUTBOLFANTASY",
        "source_coverage": 1,

        "hierarchy": (
            {
                "value": jerarquia,
                "label": (
                    record.get("hierarchy_label")
                    or HIERARCHY_LABELS.get(jerarquia)
                ),
                "franchise": jerarquia >= FRANCHISE_TIER,
            }
            if tiene_jerarquia
            else None
        ),

        # QUE SE VEA SI FF FALLA (V7): con su interruptor, los estados 1, 31,
        # 41 y 51 (con apercibido) salen clasificados
        # (`ff_se_ve_si_falla.la_disponibilidad`). Apagado, tal cual.
        "availability": _la_disponibilidad({
            "code": estado,
            "label": AVAILABILITY_LABELS.get(estado, "SIN_CLASIFICAR"),
            "can_play": estado in AVAILABLE_CODES,
            "sanctioned": record.get("sanctioned"),
            "booked": record.get("booked"),
        }),

        "market_flags": {
            "transferible": record.get("situation") in (2, 3),
            "cedible": record.get("situation") == 3,
        },

        "minutes": record.get("minutes"),
        "form": record.get("form"),

        "next_match": {
            "rival": record.get("next_rival"),
            "difficulty": record.get("next_difficulty"),
            "away": record.get("next_away"),
        },

        "team_context": {
            "coach": team_meta.get("coach"),
            "predictability": team_meta.get("predictability_percent"),
            "predictability_label": team_meta.get("predictability_label"),
            "season_predictability": team_meta.get(
                "season_predictability_percent"
            ),
            "rotation": team_meta.get("rotation_percent"),
            "rotation_label": team_meta.get("rotation_label"),
        },

        "ff": {
            "id": record.get("ff_id"),
            "slug": record.get("ff_slug"),
            "biwenger_value": record.get("ff_biwenger_value"),
            "biwenger_diff": record.get("ff_biwenger_diff"),
        },

        "match": {
            "method": match["method"],
            "score": match["score"],
            "margin": margen,
            "price_gap_percent": desvio,
            "confidence": confianza,
        },
    }

    if pagina is not None:

        pagina = pagina if isinstance(pagina, dict) else {}

        de_la_pagina = pagina.get("matchday")

        entrada["ff_page_matchday"] = de_la_pagina
        entrada["ff_page_lineup"] = pagina.get("lineup")
        entrada["ff_de_otra_jornada"] = bool(
            _int(de_la_pagina) is not None
            and _int(jornada) is not None
            and not _misma_jornada(de_la_pagina, jornada)
        )

    return entrada


# ----------------------------------------------------------------
# QUE SE VEA SI FF FALLA (30/12/2026, V7)
#
# Ver `src/intelligence/ff_se_ve_si_falla.py`. Sin interruptor, solo el
# aviso en lo devuelto cuando se cae al tablero de antes (`_con_el_aviso`);
# el fichero, como en main. Con su interruptor (`ff_se_ve_si_falla.ENV`): el
# aviso tambien en el fichero, la pagina sin filas es un error, el tablero de
# 0 jugadores no sale REFRESHED y los estados con apercibido se clasifican.
# Nada de esto lanza.
# ----------------------------------------------------------------


def _ff_se_ve_si_falla() -> bool:
    try:
        from src.intelligence.ff_se_ve_si_falla import activa

        return activa()
    except Exception:                               # noqa: BLE001
        return False


def _la_disponibilidad(disponibilidad: dict) -> dict:
    try:
        from src.intelligence.ff_se_ve_si_falla import la_disponibilidad

        return la_disponibilidad(disponibilidad)
    except Exception:                               # noqa: BLE001
        return disponibilidad


def _con_el_aviso(
    salida: dict,
    cache: dict | None,
    motivo: str,
    matchday: int,
    *,
    errores=None,
    paginas=None,
    objetivos=None,
    completando: bool = False,
    pendientes=None,
    paginas_sin_filas=None,
) -> dict:
    """
    SOLO INFORMA. Cuando `refresh_board` cae al tablero de antes, lo
    devuelto lleva `aviso_del_refresco` (estado, motivo, hora, los errores
    de ESTA vuelta y las paginas que llegaron sin filas): sin interruptor,
    para el parte de la vuelta (log, registro, estado de V10 y status.json).
    SOLO CON SU INTERRUPTOR el fichero del tablero apunta tambien el mismo
    aviso, sin tocar los jugadores, ni `updated_at`, ni `cache`. Apagado el
    fichero es el de main byte a byte (arreglo de la revision del 30/12:
    era la unica escritura del lado apagado).

    COMPLETAR SIN NUEVOS NO ES UN AVISO. Si la vuelta solo completaba un
    tablero fresco (dentro de su TTL y de esta jornada) con objetivos nuevos
    que FF no lista (un canterano en el mercado), sin un error ni una pagina
    sin filas, no ha fallado nada: el fichero no se toca y lo devuelto lleva
    el aviso con estado `COMPLETAR_SIN_NUEVOS`, que el parte y el panel no
    cuentan como AVISO. Si algo falla, `salida` tal cual. Nunca lanza.
    """
    try:
        from src.intelligence.ff_se_ve_si_falla import (
            CLAVE_DEL_AVISO,
            ESTADO_COMPLETAR_SIN_NUEVOS,
            apuntar_el_aviso,
            el_aviso,
        )

        sin_fallo = bool(
            completando and not errores and not paginas_sin_filas
        )

        aviso = el_aviso(
            (
                ESTADO_COMPLETAR_SIN_NUEVOS
                if sin_fallo
                else ((salida or {}).get("cache") or {}).get("status")
            ),
            motivo,
            ahora=datetime.now(timezone.utc),
            jornada=matchday,
            tablero=cache,
            errores=errores,
            paginas=paginas,
            objetivos=objetivos,
            paginas_sin_filas=paginas_sin_filas,
            pendientes=pendientes if completando else None,
        )

        if not sin_fallo and _ff_se_ve_si_falla():
            apuntar_el_aviso(BOARD_FILE, aviso)

        salida = dict(salida)
        salida[CLAVE_DEL_AVISO] = aviso

        return salida

    except Exception:                               # noqa: BLE001
        return salida


def fetch(session, url: str) -> str:

    response = session.get(url, headers=HEADERS, timeout=TIMEOUT)

    response.raise_for_status()

    return response.text


def load_absences(session, matchday: int) -> tuple[dict, dict]:
    """
    Lesionados y sancionados de toda la liga, en dos peticiones.

    Blindado: si estas paginas fallan, el tablero se construye
    igual y se dice que no hay partes. Es informacion que mejora
    la valoracion, no un requisito para valorar.
    """

    from src.intelligence import futbolfantasy_absences as bajas

    meta = {
        "injuries": 0,
        "suspensions": 0,
        "errors": [],
    }

    try:
        calendario = json.loads(
            bajas.CALENDAR_FILE.read_text(encoding="utf-8")
        )
    except Exception as error:
        meta["errors"].append(f"calendario: {error}")
        calendario = {}

    fechas = bajas.matchday_dates(calendario)

    ahora = datetime.now(timezone.utc)

    lesionados = {}
    sancionados = {}

    try:
        lesionados = bajas.parse_injuries(
            fetch(session, bajas.INJURIES_URL),
            current_matchday=matchday,
            fechas=fechas,
            today=ahora,
        )
        meta["injuries"] = len(lesionados)

    except Exception as error:
        meta["errors"].append(
            f"lesionados: {type(error).__name__}: {error}"
        )

    try:
        sancionados = bajas.parse_suspensions(
            fetch(session, bajas.SUSPENSIONS_URL)
        )
        meta["suspensions"] = len(sancionados)

    except Exception as error:
        meta["errors"].append(
            f"sancionados: {type(error).__name__}: {error}"
        )

    return (
        bajas.merge_absences(lesionados, sancionados),
        meta,
    )


def load_board(path: Path | None = None) -> dict | None:

    path = path or BOARD_FILE

    if not path.exists():
        return None

    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return None

    return value if isinstance(value, dict) else None


def board_age_seconds(board: dict, now: datetime | None = None) -> float | None:

    updated = (board or {}).get("updated_at")

    if not updated:
        return None

    try:
        stamp = datetime.fromisoformat(str(updated).replace("Z", "+00:00"))
    except ValueError:
        return None

    return (
        (now or datetime.now(timezone.utc)) - stamp
    ).total_seconds()


def _misma_jornada(una, otra) -> bool:
    """
    Compara jornadas sin fiarse del tipo.

    Un `"3"` y un `3` son la misma jornada, y un `None` no es
    ninguna: un tablero sin jornada NO se da por bueno.
    """

    if una is None or otra is None:
        return False

    try:
        return int(una) == int(otra)
    except (TypeError, ValueError):
        return False


def stale_fallback(
    cache: dict,
    matchday: int,
    ttl_seconds: int,
    motivo: str,
) -> dict:
    """
    Servir el tablero anterior cuando el de ahora no se pudo
    construir. Con una condicion: que sea de ESTA jornada.

    EL FALLO DEL 16/08/2026, POR LA OTRA PUERTA (04/09/2026)

        La via HIT comprueba `matchday` desde el principio. Las
        dos vias de respaldo -snapshot sin objetivos, y scrapeo
        sin un solo emparejamiento- devolvian el tablero anterior
        SIN comprobarla.

        O sea: el tablero de la jornada 3 podia alimentar la 4, y
        salir en verde. Es exactamente el fallo que costo alinear
        a gente que no jugaba, entrando por la puerta de al lado.

        Un tablero de otra jornada no es un dato viejo: es un dato
        de otra pregunta. Asi que no se sirven sus jugadores. Se
        devuelve vacio, con la jornada real que tenia y el estado
        que lo explica, para que quien lo lea vea que no hay
        pronostico en vez de creerse el de la semana pasada.
    """

    edad = board_age_seconds(cache)

    if _misma_jornada(cache.get("matchday"), matchday):

        salida = dict(cache)
        salida["cache"] = {
            "status": "STALE_FALLBACK",
            "age_seconds": edad,
            "ttl_seconds": ttl_seconds,
            "error": motivo,
        }
        return salida

    return {
        "version": cache.get("version") or "V12.0",
        "updated_at": cache.get("updated_at"),

        # La del tablero, no la que se pidio. Si aqui se
        # escribiera la jornada de hoy, el tablero de la 3
        # pasaria por tablero de la 4 con solo mirarlo.
        "matchday": cache.get("matchday"),
        "requested_matchday": matchday,

        "metadata": {},
        "teams": {},
        "players": [],

        "cache": {
            "status": "STALE_WRONG_MATCHDAY",
            "age_seconds": edad,
            "ttl_seconds": ttl_seconds,
            "error": (
                f"{motivo} El tablero anterior es de la jornada "
                f"{cache.get('matchday')} y estamos en la "
                f"{matchday}: no se sirve. Un pronostico de otra "
                "jornada no es un dato viejo, es la respuesta a "
                "otra pregunta."
            ),
        },
    }


# ----------------------------------------------------------------
# LAS PLANTILLAS ENTERAS (19/10/2026)
#
# Cada pagina de equipo trae a TODA la plantilla -26 a 29 filas-,
# pero el tablero solo guardaba a los objetivos emparejados: 141 de
# 551 el 19/10. Las otras 400 filas se leian y se tiraban, y con
# ellas la titularidad de FF de casi toda la liga: el laboratorio
# del 19/10 no pudo validar el xP de J8 y J9 por eso.
#
# Ahora el tablero guarda tambien, por equipo, las filas de su
# pagina tal cual las leyo (`plantillas`), sin emparejar con nadie:
# emparejar es cosa de quien las lea (`archivo_diario`, una vez al
# dia). No cambia ni una peticion ni un objetivo, y NADIE DECIDE CON
# ESTO: el lookup de titularidad sigue leyendo `players`.
#
# Al completar, las de los equipos que no se vuelven a bajar se
# conservan de la cache, cada una con su hora (`at`).
# ----------------------------------------------------------------

CAMPOS_DE_LA_PLANTILLA = (
    "ff_slug",
    "ff_name",
    "probability",
    "hierarchy_value",
    "availability_code",
    "sanctioned",
    "ff_biwenger_value",
)


def refresh_board(
    snapshot: dict,
    matchday: int,
    *,
    ttl_seconds: int = DEFAULT_TTL_SECONDS,
    force: bool = False,
    session=None,
) -> dict:
    """
    Baja FF para todos los equipos que hacen falta y escribe el
    tablero.

    SIN OBJETIVOS NO SE ESCRIBE NADA

        Un snapshot sin plantilla ni mercado es un snapshot roto,
        no una liga vacia. Se dice, se conserva el tablero anterior
        y no se pisa el disco. El fallo contrario -guardar un
        tablero de cero jugadores con error: null y servirlo
        despues como cache valida- ya paso una vez.

    LA JORNADA DE CADA PAGINA (25/10/2026, con su interruptor)

        Cada ficha bajada en ESTA vuelta apunta de que jornada era
        su pagina (`build_player_entry`), cada equipo bajado la de
        la suya, y la metadata dice que equipos tienen fichas de
        otra jornada (`pages_other_matchday`, sacado de las FICHAS:
        al completar, las de la cache conservan la marca de su
        propia bajada y sus equipos ya no estan en `teams`), cuales
        no se pudieron leer (`pages_without_matchday`), cuantas
        fichas hay marcadas (`players_other_matchday`) y lo que hay
        que ver aunque no rompa nada (`matchday_alarms`, de
        `las_alarmas_de_la_jornada`: un calendario caido o una FF que
        ya no dice la jornada). HIT, STALE_FALLBACK y TOPPED_UP dejan
        las marcas como estaban. Ni un numero cambia. Apagado, ni una
        clave mas.

    EL QUE SE QUEDA SIN DATO (04/12/2026, con su interruptor)

        Al objetivo que se queda sin ficha en esta vuelta:
        FUERA_DE_LA_CONFIRMADA (0 % explicito) si la pagina de su
        equipo es la confirmada de la jornada con once al 100 % y el no
        esta en ella; EL_ULTIMO_DATO_DEL_DIA si es nuestro, del once
        guardado y `ok`, y su pagina NO es esa confirmada. Lo dice
        `metadata.sin_dato`. Si no le toca a nadie, el tablero es el de
        siempre. Ver `src/analysis/el_que_se_queda_sin_dato.py`.
    """

    # Una vez por tablero: todas las paginas de esta vuelta, con la
    # misma regla.
    cada_pagina = la_jornada_de_cada_pagina()

    # EL QUE SE QUEDA SIN DATO, una vez por tablero tambien.
    sin_dato = _el_que_se_queda_sin_dato()

    # QUE SE VEA SI FF FALLA (30/12/2026, V7), una vez por tablero. Apagado,
    # el tablero de siempre (el aviso del respaldo va sin interruptor solo en
    # lo devuelto; en el fichero, solo con el).
    se_ve = _ff_se_ve_si_falla()

    cache = load_board()

    objetivos = build_targets(snapshot)

    # ------------------------------------------------------
    # LA CACHE TIENE QUE COMPROBAR A QUIEN CUBRE
    #
    # El primer ciclo real -17/08/2026, 20:25- lo destapo: el
    # tablero de las 17:06 tenia hora y media, la jornada correcta
    # y 59 jugadores, asi que se sirvio como valido. Pero EL
    # MERCADO DE BIWENGER ROTA: de los 48 candidatos de ese
    # momento, 19 no estaban en el tablero. Lunin, Tenaglia,
    # Mendy... ninguno tenia pronostico, y la cabecera cayo de
    # 18/20 a 8/20 sin que nada fallase.
    #
    # Mirar la edad y la jornada no basta. Hay que mirar si cubre
    # a los jugadores de HOY.
    #
    # Y cuando no los cubre no se tira todo: se completa solo con
    # los equipos de los que faltan. Refrescar entero cada media
    # hora serian 22 paginas cada vez; asi suelen ser dos o tres.
    # ------------------------------------------------------

    cacheados: dict[int, dict] = {}

    completando = False

    if not force and cache:

        edad = board_age_seconds(cache)

        if (
            edad is not None
            and edad < ttl_seconds
            and cache.get("matchday") == matchday
            and (cache.get("players") or [])
        ):

            cacheados = {
                p["player_id"]: p
                for p in cache["players"]
                if p.get("player_id") is not None
            }

            pendientes = [
                objetivo
                for objetivo in objetivos
                if objetivo["id"] not in cacheados
            ]

            if not pendientes and objetivos:

                salida = dict(cache)
                salida["cache"] = {
                    "status": "HIT",
                    "age_seconds": round(edad, 1),
                    "ttl_seconds": ttl_seconds,
                    "error": None,
                }
                return salida

            if pendientes:
                completando = True
                objetivos_a_bajar = pendientes

    if not completando:
        cacheados = {}
        objetivos_a_bajar = objetivos

    if not objetivos:

        motivo = (
            "El snapshot llego sin plantilla ni mercado: no se "
            "construye tablero de titularidad y no se sobrescribe "
            "el anterior."
        )

        if cache and (cache.get("players") or []):
            return _con_el_aviso(
                stale_fallback(
                    cache,
                    matchday,
                    ttl_seconds,
                    motivo,
                ),
                cache,
                motivo,
                matchday,
                objetivos=0,
            )

        return {
            "version": "V12.0",
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "matchday": matchday,
            "metadata": {},
            "players": [],
            "cache": {
                "status": "NO_TARGETS",
                "age_seconds": None,
                "ttl_seconds": ttl_seconds,
                "error": motivo,
            },
        }

    por_equipo: dict[str, list[dict]] = {}

    sin_equipo = []

    for objetivo in objetivos_a_bajar:

        if not objetivo.get("team"):
            sin_equipo.append(objetivo["name"])
            continue

        por_equipo.setdefault(objetivo["team"], []).append(objetivo)

    session = session or requests.Session()

    # Los partes de baja, una vez para toda la liga. Se cruzan por
    # slug de FF, que es exacto: misma fuente, misma clave.
    ausencias, ausencias_meta = load_absences(
        session,
        matchday,
    )

    jugadores = []
    equipos_meta = {}
    plantillas = {}
    errores = []
    sin_slug = []
    paginas = 0
    metodos: dict[str, int] = {}

    # Los equipos bajados en esta vuelta cuya pagina no dice de que
    # jornada es (solo con LA JORNADA DE CADA PAGINA).
    sin_jornada = []

    # De que jornada es cada pagina bajada en esta vuelta y sus filas
    # (solo con EL QUE SE QUEDA SIN DATO).
    paginas_sin_dato = {}

    # QUE SE VEA SI FF FALLA (V7, solo informa): los equipos cuya pagina
    # llego sin ni una fila. Solo va en el aviso del respaldo; no cambia
    # nada del tablero.
    paginas_sin_filas = []

    for team_name, targets in sorted(por_equipo.items()):

        slug = team_slug(team_name)

        if not slug:
            sin_slug.append(team_name)
            continue

        url = f"{FF_BASE}/laliga/equipos/{slug}"

        try:
            html = fetch(session, url)
        except Exception as error:
            errores.append(
                f"{team_name}: {type(error).__name__}: {error}"
            )
            continue

        paginas += 1

        try:
            # Apagado, la llamada de siempre, tal cual.
            pagina = (
                parse_team_page(html, con_la_jornada=True)
                if cada_pagina
                else parse_team_page(html)
            )
        except Exception as error:
            errores.append(
                f"{team_name}: parser: {type(error).__name__}: {error}"
            )
            continue

        if not (pagina.get("players") or []):
            paginas_sin_filas.append(team_name)

        # QUE SE VEA SI FF FALLA (V7): con su interruptor, una pagina bajada
        # sin ni una fila es un error, no una plantilla vacia. El 22/12 FF
        # cambio su HTML y fueron 20 paginas asi sin que nadie lo dijera. No
        # cuenta en `team_pages` y no deja ni equipo ni plantilla (al
        # completar, la de la cache se queda).
        #
        # PERO EL QUE SE QUEDA SIN DATO LA SIGUE VIENDO. Su regla «nunca el
        # ultimo dato con la confirmada de esta jornada» necesita saber de
        # que jornada es la pagina aunque no traiga filas: si FF sirve la
        # CONFIRMADA vacia y aqui se la quitara, al jugador de nuestro once
        # se le copiaria la ficha de la manana (el fallo de Cabrera del
        # 04/12). Asi que se apunta igual que apagado, con sus filas (cero).
        if se_ve and not (pagina.get("players") or []):
            paginas -= 1
            try:
                from src.intelligence.ff_se_ve_si_falla import la_pagina_vacia

                errores.append(la_pagina_vacia(team_name))
            except Exception:                       # noqa: BLE001
                errores.append(f"{team_name}: pagina sin filas")
            if sin_dato:
                paginas_sin_dato[team_name] = {
                    "page": (
                        pagina.get("page")
                        if cada_pagina
                        else la_jornada_de_la_pagina(html)
                    ) or {},
                    "filas": pagina.get("players") or [],
                }
            continue

        if cada_pagina:

            de_la_pagina = pagina.get("page") or {}

            equipos_meta[team_name] = {
                **pagina["team"],
                "page_matchday": de_la_pagina.get("matchday"),
                "page_lineup": de_la_pagina.get("lineup"),
                "page_matchday_source": de_la_pagina.get("source"),
            }

            if de_la_pagina.get("matchday") is None:
                sin_jornada.append(team_name)

        else:
            equipos_meta[team_name] = pagina["team"]

        # EL QUE SE QUEDA SIN DATO: la jornada de la pagina hace falta
        # aunque LA JORNADA DE CADA PAGINA este apagada. Entonces se lee
        # aparte, y `parse_team_page` se sigue llamando como siempre.
        if sin_dato:
            paginas_sin_dato[team_name] = {
                "page": (
                    pagina.get("page")
                    if cada_pagina
                    else la_jornada_de_la_pagina(html)
                ) or {},
                "filas": pagina["players"],
            }

        plantillas[team_name] = {
            "at": datetime.now(timezone.utc).isoformat(),
            "players": [
                {campo: fila.get(campo) for campo in CAMPOS_DE_LA_PLANTILLA}
                for fila in pagina["players"]
                if isinstance(fila, dict)
            ],
        }

        for match in match_team(pagina["players"], targets):

            metodos[match["method"]] = metodos.get(match["method"], 0) + 1

            if cada_pagina:
                entrada = build_player_entry(
                    match,
                    pagina["team"],
                    team_name,
                    pagina=pagina.get("page") or {},
                    jornada=matchday,
                )

            else:
                entrada = build_player_entry(
                    match,
                    pagina["team"],
                    team_name,
                )

            parte = ausencias.get(
                (entrada.get("ff") or {}).get("slug")
            )

            if parte:
                entrada["absence"] = parte

            jugadores.append(entrada)

    # Si el scrapeo entero se fue al garete, no se pisa lo que
    # habia: un tablero vacio recien escrito es peor que uno viejo,
    # porque parece dato.
    #
    # Y SE APUNTA (30/12/2026, V7): lo devuelto lleva `aviso_del_refresco`
    # con los errores de ESTA vuelta (sin interruptor, para el parte) y, con
    # su interruptor, tambien el fichero, sin tocar sus jugadores
    # (`_con_el_aviso`). El 22/12 no lo decia nadie.
    if not jugadores and cache and (cache.get("players") or []):

        motivo = "FutbolFantasy no devolvio ni un jugador emparejado."

        return _con_el_aviso(
            stale_fallback(
                cache,
                matchday,
                ttl_seconds,
                motivo,
            ),
            cache,
            motivo,
            matchday,
            errores=errores,
            paginas=paginas,
            objetivos=len(objetivos),
            completando=completando,
            pendientes=len(objetivos_a_bajar),
            paginas_sin_filas=paginas_sin_filas,
        )

    # Al completar, lo bajado ahora se suma a lo que ya habia. Se
    # conserva solo a quien sigue siendo objetivo: un jugador que
    # ya no esta en el mercado no tiene por que seguir ocupando
    # sitio en el tablero.
    if completando:

        vigentes = {objetivo["id"] for objetivo in objetivos}

        nuevos = {entry["player_id"] for entry in jugadores}

        jugadores = [
            entry
            for player_id, entry in cacheados.items()
            if player_id in vigentes and player_id not in nuevos
        ] + jugadores

    # EL QUE SE QUEDA SIN DATO (04/12/2026): el objetivo que se queda
    # sin ficha en esta vuelta, resuelto con el tablero anterior. Si
    # falla, nada: el tablero de siempre.
    resumen_sin_dato = None

    if sin_dato:

        try:
            from src.analysis.el_que_se_queda_sin_dato import resolver

            nuevas, resumen_sin_dato = resolver(
                objetivos=objetivos,
                cubiertos={entry["player_id"] for entry in jugadores},
                anterior=cache,
                jornada=matchday,
                paginas=paginas_sin_dato,
                foto=snapshot,
                ahora=datetime.now(timezone.utc),
            )

            for entrada in nuevas:

                parte = ausencias.get(
                    (entrada.get("ff") or {}).get("slug")
                )

                if parte:
                    entrada["absence"] = parte

                metodo = (entrada.get("match") or {}).get("method")
                metodos[metodo] = metodos.get(metodo, 0) + 1

                jugadores.append(entrada)

        except Exception:                           # noqa: BLE001
            resumen_sin_dato = None

    cubiertos = {entry["player_id"] for entry in jugadores}

    # Las plantillas de los equipos que no se han vuelto a bajar, de
    # la cache (misma jornada: si no, no se completa).
    if completando:

        for equipo, plantilla in (
            (cache or {}).get("plantillas") or {}
        ).items():

            plantillas.setdefault(equipo, plantilla)

    salida = {
        "version": "V12.0",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "matchday": matchday,

        "metadata": {
            "targets": len(objetivos),
            "targets_roster": sum(
                1 for o in objetivos if o["scope"] == "ROSTER"
            ),
            "targets_market": sum(
                1 for o in objetivos if o["scope"] == "MARKET"
            ),
            "matched": len(jugadores),
            "matched_roster": sum(
                1 for p in jugadores if p["scope"] == "ROSTER"
            ),
            "matched_market": sum(
                1 for p in jugadores if p["scope"] == "MARKET"
            ),
            "team_pages": paginas,
            "teams_requested": len(por_equipo),

            "absences": {
                **ausencias_meta,
                "matched": sum(
                    1 for p in jugadores if p.get("absence")
                ),
                "long_term": sum(
                    1
                    for p in jugadores
                    if (p.get("absence") or {}).get("matchdays_out")
                    and p["absence"]["matchdays_out"] >= 4
                ),
            },

            "methods": metodos,

            # DUDA DE IDENTIDAD: el nombre no gana con claridad a
            # otro del mismo equipo.
            "low_confidence": [
                {
                    "player": entry["player_name"],
                    "team": entry["team"],
                    "ff_slug": (entry.get("ff") or {}).get("slug"),
                    "score": (entry.get("match") or {}).get("score"),
                    "margin": (entry.get("match") or {}).get("margin"),
                }
                for entry in jugadores
                if (entry.get("match") or {}).get("confidence", "ALTA")
                != "ALTA"
            ],

            # DUDA DEL DATO: la identidad esta clara pero el valor
            # que publica FF no cuadra con el catalogo. Util para
            # no fiarse de `biwenger_value` en ese jugador; la
            # titularidad y la jerarquia siguen valiendo.
            "price_gaps": [
                {
                    "player": entry["player_name"],
                    "team": entry["team"],
                    "price_gap_percent": (
                        (entry.get("match") or {}).get(
                            "price_gap_percent"
                        )
                    ),
                }
                for entry in jugadores
                if (entry.get("match") or {}).get("price_gap_percent")
                is not None
                and abs(entry["match"]["price_gap_percent"])
                > PRICE_GAP_ALERT
            ],

            "no_slug": sorted(set(sin_slug)),
            "no_team": sorted(set(sin_equipo)),
            "unmatched": sorted(
                objetivo["name"]
                for objetivo in objetivos
                if objetivo["id"] not in cubiertos
            ),

            # Estados que FF ha servido y este modulo no sabe
            # traducir. Vacio es lo normal; si aparece algo, FF ha
            # cambiado y hay que mirarlo.
            "unknown_availability_codes": sorted(
                {
                    entry["availability"]["code"]
                    for entry in jugadores
                    if entry["availability"]["label"] == "SIN_CLASIFICAR"
                }
            ),

            "errors": errores,
        },

        "teams": equipos_meta,
        "players": jugadores,

        # Todas las filas de cada pagina leida, sin emparejar. Ver
        # `CAMPOS_DE_LA_PLANTILLA`.
        "plantillas": plantillas,

        "cache": {
            "status": "TOPPED_UP" if completando else "REFRESHED",
            "age_seconds": 0.0,
            "ttl_seconds": ttl_seconds,
            "error": None,
        },
    }

    # EL QUE SE QUEDA SIN DATO: a quien se le puso ficha y como, y quien
    # del once guardado se quedo sin dato igualmente. Solo si hay
    # alguien: si no, ni la clave.
    if resumen_sin_dato and any(resumen_sin_dato.values()):
        salida["metadata"]["sin_dato"] = resumen_sin_dato

    # LA JORNADA DE CADA PAGINA (25/10/2026): lo que hay que ver de
    # un vistazo. De las FICHAS, no de `teams`: al completar, una ficha
    # de la cache trae la marca de su propia bajada y su equipo ya no
    # esta en `teams`. Con ~20 equipos aqui, la jornada del tablero
    # esta mal (un calendario viejo), no las paginas.
    if cada_pagina:

        de_otra = [
            entry
            for entry in jugadores
            if entry.get("ff_de_otra_jornada") is True
        ]

        salida["metadata"]["pages_other_matchday"] = sorted(
            {entry.get("team") for entry in de_otra if entry.get("team")}
        )
        salida["metadata"]["pages_without_matchday"] = sorted(
            set(sin_jornada)
        )
        salida["metadata"]["players_other_matchday"] = len(de_otra)

        # SIN SILENCIOS: la jornada del tablero que no cuadra con
        # ninguna pagina, o paginas que no dicen la suya. Con las
        # bajadas en ESTA vuelta (`teams`).
        salida["metadata"]["matchday_alarms"] = las_alarmas_de_la_jornada(
            equipos_meta,
            matchday,
        )

    # QUE SE VEA SI FF FALLA (30/12/2026, V7): con su interruptor, un tablero
    # de 0 jugadores no se escribe como REFRESHED (borrar la cache el 22/12
    # habria escrito uno asi). Sale VACIO y con el motivo; los jugadores son
    # los mismos (ninguno). Apagado, lo de siempre.
    if se_ve and not jugadores:
        try:
            from src.intelligence.ff_se_ve_si_falla import (
                ESTADO_VACIO,
                el_motivo_del_vacio,
            )

            salida["cache"]["status"] = ESTADO_VACIO
            salida["cache"]["error"] = el_motivo_del_vacio(errores, paginas)
        except Exception:                           # noqa: BLE001
            salida["cache"]["status"] = "VACIO"

    BOARD_FILE.parent.mkdir(parents=True, exist_ok=True)

    BOARD_FILE.write_text(
        json.dumps(salida, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    return salida
