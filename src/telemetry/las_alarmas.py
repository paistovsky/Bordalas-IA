"""
LAS ALARMAS (05/12/2026, V2): Pepe marca lo que pide criterio.

POR QUE

    La pizarra (docs/EL-PLAN-DEL-GESTOR.md, V2): «Pepe marca en status.json
    lo que pide criterio (un titular nuestro lesionado o en duda, puja viva
    por un lesionado, caja justa a menos de 64 h, candidato del criterio en
    el mercado) y los agentes trabajan sobre esas alarmas en vez de mirarlo
    todo a ciegas». El vigia de noticias nacio por Boye y Roberto, tocados
    el vie 04/12 a las 23:00: hoy eso hay que ir a buscarlo en un JSON de
    1,5 MB.

QUE MARCA (cada una: tipo, gravedad, jugador_id, nombre, texto, desde)

    hueco_en_el_once        URGENTE. Uno del once guardado que no va a
                            jugar: lesionado o sancionado, FutbolFantasy
                            le da un 10 % o menos de ser titular, o ya no
                            es nuestro (vendido: en el once resta). Y un
                            once guardado de menos de 11.
    jugador_tocado          Uno de nuestra plantilla en duda, lesionado o
                            sancionado (estado de Biwenger), o uno del
                            once guardado con menos de un 50 % de ser
                            titular en la proxima ronda. URGENTE si esta en
                            el once; AVISO si no. La probabilidad solo se
                            mira en los del once: un suplente al 40 % es
                            lo normal, no una alarma.
    puja_por_un_tocado      URGENTE. Puja viva nuestra por uno que no esta
                            ok (en duda, lesionado, sancionado o un estado
                            que no se conoce; «warned», apercibido, juega).
    caja_justa              URGENTE. La caja peor (saldo menos todas las
                            pujas vivas, contando que se ganan) por debajo
                            de 1 M con el proximo plazo a menos de 64 h.
                            Plazos: el primer partido de cada ronda y,
                            como la liga juega con `rollingLockout` desde
                            el 01/12, cada fase de una ronda partida (el
                            Rayo-Athletic de la J8, mie 09/12 20:00; la J23
                            parte 2). Sin calendario, el primer partido de
                            `solvency_clock`.
    candidato_del_criterio  URGENTE (el mercado cambia a las 07:00). Uno del
                            mercado del Computer de hoy que cumple el
                            criterio del hito 2, sin parte medico:
                              PORTERO   >= 5,3 pts/partido en sus ultimos 4
                                        jugados, o >= 5,2 de media en la
                                        temporada con >= 4 en los ultimos
                                        4; FF >= 80 %; <= 4,5 M.
                              MEDIO     >= 4 en los ultimos 4; FF >= 80 %.
                              DEFENSA o DELANTERO, lo del medio, solo si
                                        esa linea se queda sin recambio
                                        sano (ver abajo).
                            «Ultimos 4 jugados» sale del array `fitness`
                            de Biwenger (sus ultimos partidos, el mas
                            reciente primero; `null` = no jugo): sin 4
                            jugados en ese array, no cumple. AVISO si ya
                            hay puja viva nuestra por el.
    plantilla_corta         AVISO. Menos de 14 sanos (sano = ni en duda, ni
                            lesionado, ni sancionado). URGENTE si con los
                            sanos no sale un once de 11 en ningun dibujo.
    linea_sin_recambio      AVISO. Una linea en la que, si cae uno de sus
                            sanos, no sale un once de 11 en ningun dibujo
                            permitido (los siete de `lineup_engine`). Hoy,
                            con un solo portero, la porteria.

    `desde`: el dia del parte (`absence.since`, o `statusChange` del
    catalogo) si lo hay; si no, el de la misma alarma en la foto anterior
    (`previas`); si no, la hora de esta foto.

QUE NO HACE

    No decide, no puja, no escribe, no lee el disco ni la red. Todo entra
    por la puerta: status (o sus piezas), el catalogo publico (para
    `fitness`), el calendario de LaLiga, la hora y las alarmas anteriores.
    Nunca lanza: si una comprobacion no se puede hacer, va a `sin_mirar`
    con el motivo, y las demas siguen. (Las funciones del libro del
    `desde`, al final, y `la_lectura_de_jp`, que lee la cache de JP sin
    salir a la red, son las unicas que tocan el disco; ver la V3.)

EL INTERRUPTOR

    `BORDALAS_LAS_ALARMAS` (nace APAGADO). Lo lee `dashboard_state`: con el
    puesto publica `status["alarmas"]` y el panel (AlarmasPanel, arriba del
    todo en INICIO) las enseña. Apagado, el status.json es identico.
    `scripts/las_alarmas.py` no lo mira: es una herramienta de solo lectura
    para los agentes. (Desde la V3 si: ver abajo.) Desde la V3 se enciende
    junto con `BORDALAS_EL_ADELANTO_JP`: ver (b), «AL ENCENDER».

LOS ARREGLOS DE LA V3 (09/12/2026)

    La revision de la V2 dejo cuatro cosas por arreglar antes de encender
    (docs/EL-PLAN-DEL-GESTOR.md, «Antes de encender lo de la V2»). Van en
    `el_parte(..., arreglos=True)`, que es lo que pide `dashboard_state`
    con el interruptor puesto. Sin `arreglos` (por defecto), `el_parte` da
    lo mismo que en la V2, letra por letra.

    (a) CON LA RONDA EN JUEGO, EL ONCE NO SE TOCA. Lo mismo que mira el
        once antes de guardarse (`el_once_no_se_toca_en_juego`), sobre el
        calendario que se pasa y sin leer sus interruptores: una ronda en
        juego (`en_juego`: del primer partido a 3 h despues del ultimo) o
        la veda del aplazado (`en_veda`: la proxima ronda es un aplazado
        de una jornada ya jugada). Entonces lo que pediria cambiar el once
        (un hueco en el once guardado, uno del once tocado o por debajo del
        50 %, uno del once que JP da tocado) sale como INFO y dice «Ronda
        en juego, la J15 (...): el once no se toca». Al acabar la ronda
        vuelve a ser URGENTE, con el mismo `desde`. Sin calendario no se
        sabe: no se rebaja nada (como el once del monitor) y sale la alarma
        «no se pudo mirar el calendario».

    (b) EL ADELANTO DE JP. Con la lectura de Jornada Perfecta que deja la
        cache de `jornada_perfecta_mercado` (la llena EL ADELANTO DE JP;
        aqui se lee con `refrescar=False`: nunca sale a la red), una alarma
        `jp_lo_da_tocado` cuando JP da en duda, lesionado o sancionado
        (doubt, injured, penalized) a uno nuestro, a uno de `fichar` de
        config/la_orden_del_gestor.json o a uno por el que hay puja viva, y
        Biwenger aun lo da ok (o apercibido). URGENTE si esta en el once
        (salvo ronda en juego: INFO), en `fichar` o con puja viva; AVISO si
        es nuestro y no esta en el once. Una lectura de JP de mas de
        `HORAS_JP_VALIDA` no vale: «no se pudo mirar el adelanto de JP».
        Revision del 09/12: la edad se mide contra la hora de la foto y
        una lectura hasta `MINUTOS_JP_POR_DELANTE` posterior a ella vale
        como de ahora (EL ADELANTO DE JP lee JP despues de fijarse la hora
        del panel, en la misma vuelta; sin el margen no salia ninguna); los
        de `fichar` solo cuentan si el bot cumple la orden a esa hora (no
        caducada: `la_orden_del_gestor.validar`); y quien JP da tocado sin
        ficha o sin estado de Biwenger no se da por «ok»: se dice.

        AL ENCENDER: esto solo tiene datos con `BORDALAS_EL_ADELANTO_JP`
        tambien puesto (es lo unico que llena la cache de JP). Encendidas
        las alarmas solas, sale en cada vuelta el AVISO «No se pudo mirar
        el adelanto de Jornada Perfecta: no hay lectura de JP en la cache
        (la llena EL ADELANTO DE JP)», y su entrada en el libro del
        `desde`. Se encienden las dos a la vez.

    (c) EL PANEL NO SE CALLA. Lo que no se pudo mirar (la foto, su hora, el
        calendario, la plantilla, el once, una comprobacion que fallo, la
        caja, el mercado, los `fitness` que faltan, JP, la orden o el libro
        del `desde`) sale como alarma `no_se_pudo_mirar` («No se pudo mirar
        <que>: <motivo>»), AVISO, o URGENTE si no se pudo mirar nada. Si
        todo falla, el parte trae esa alarma: nunca una lista vacia por un
        fallo. Las notas de `sin_mirar` siguen como estaban.

    (d) EL LIBRO DEL `desde` (data/telemetry/las_alarmas_desde.json): desde
        cuando esta activa cada alarma, de vuelta en vuelta. La foto
        anterior del panel (dashboard/data/status.json) no esta en git ni
        en la cache de la vuelta: en el runner cada vuelta empezaba sin
        ella y el `desde` era siempre la hora de la vuelta. Lo lee y lo
        escribe `dashboard_state` SOLO con el interruptor puesto, y solo si
        cambia (una alarma nueva, una que se va), asi que no deja un commit
        por vuelta. Una alarma de una comprobacion que no se pudo hacer no
        se borra del libro: lo que no se mira no se olvida. Esta en
        `src/estado/los_libros.py`, asi que el guardado de la vuelta lo
        sube a git sin tocar el YAML.

    `scripts/las_alarmas.py` da los arreglos con `--arreglos` o con el
    interruptor puesto en su entorno; sin ninguno de los dos, lo de la V2.
    Lee el libro del `desde`, pero no lo escribe nunca.

    LA REVISION DEL 12/12 (V3.1; todo con el mismo interruptor):
        - el libro del `desde` ya no guarda TODAS las `jp_lo_da_tocado`
          viejas cuando uno de JP no tiene ficha o estado de Biwenger: solo
          las de esos ids (`datos["jugadores"]`). Antes, mientras durara
          uno asi, un jugador que se curaba y volvia a tocarse salia con el
          `desde` de dias antes;
        - el panel lee su `generado_en` (sin zona) en la zona local del
          proceso (`la_hora_local`), no en Madrid fija: con TZ=UTC la
          lectura de JP de la misma vuelta salia «posterior a la foto»;
        - «No se pudo mirar en Biwenger a quien JP da tocado» de uno del
          once con la ronda en juego sale como INFO con «el once no se
          toca» delante y sin «hay que mirarlo a mano» (si hay otros,
          AVISO y lo dice).

    QUE NO HACE LA V3: no pide nada a JP ni a Biwenger, no toca el once ni
    puja, no lee los interruptores del once, y no cuenta como «tocado» a
    uno que JP solo anota (un «Golpe en la rodilla» con estado
    disponible): eso lo apunta EL ADELANTO DE JP, no las alarmas.
"""

from __future__ import annotations

import json
import os

from datetime import date, datetime, timedelta, timezone
from pathlib import Path


ENV = "BORDALAS_LAS_ALARMAS"

VERSION = 1

# El parte con los arreglos de la V3 (`arreglos=True`).
VERSION_CON_ARREGLOS = 2

# (d) El libro del `desde`. Ruta relativa, como todos los libros: el
# job corre en la raiz del repo y las guardias del panel, en una copia.
LIBRO_DEL_DESDE = Path("data") / "telemetry" / "las_alarmas_desde.json"

# (b) La orden del gestor (= `la_orden_del_gestor.RUTA`; la prueba lo
# comprueba) y cuanto vale una lectura de JP (= `el_adelanto_jp.HORAS_JP_VALIDA`).
ORDEN_DEL_GESTOR = Path("config") / "la_orden_del_gestor.json"
HORAS_JP_VALIDA = 6.0

# (b) Una lectura de JP hasta esto POSTERIOR a la hora de la foto vale como
# de ahora (revision del 09/12). El panel fija la hora de la foto
# (`generado_en`) al empezar a montarse, y EL ADELANTO DE JP lee JP mas
# tarde EN LA MISMA VUELTA, con su propio reloj: su `leido_en` cae siempre
# unos segundos (o minutos) despues. Sin este margen, con el adelanto
# encendido, cada lectura buena salia «posterior a la foto» y no salia
# nunca ninguna alarma de JP. Mas alla del margen, la lectura es de una
# vuelta posterior (una foto vieja con una cache nueva) y no vale.
MINUTOS_JP_POR_DELANTE = 30

try:
    from zoneinfo import ZoneInfo

    MADRID = ZoneInfo("Europe/Madrid")
except Exception:                                   # noqa: BLE001
    MADRID = timezone(timedelta(hours=1))


URGENTE = "urgente"
AVISO = "aviso"
# (a) V3: lo que no pide nada ahora (el once, con la ronda en juego).
INFO = "info"

HUECO = "hueco_en_el_once"
TOCADO = "jugador_tocado"
PUJA = "puja_por_un_tocado"
CAJA = "caja_justa"
CANDIDATO = "candidato_del_criterio"
CORTA = "plantilla_corta"
LINEA = "linea_sin_recambio"
# V3: (b) y (c).
ADELANTO = "jp_lo_da_tocado"
NO_MIRADO = "no_se_pudo_mirar"
# LA ALARMA DE LA RACHA (31/12/2026, V8): las dos de
# src/telemetry/la_alarma_de_la_racha.py, que las monta ella (aqui solo
# su nombre y su sitio). Sin su interruptor no sale ninguna, y el orden de
# las demas es el de siempre.
RACHA_SIN_ENTRAR = "racha_sin_entrar"
RACHA_SIN_COBRAR = "racha_sin_cobrar"

# El orden en que se enseñan, dentro de cada gravedad. Los dos de la V3
# no cambian el orden relativo de los de la V2. Los de la racha (V8), los
# primeros: sin entrar en Biwenger no se arregla nada de lo demas, y la
# racha se pierde en un dia.
ORDEN = (RACHA_SIN_ENTRAR, RACHA_SIN_COBRAR,
         HUECO, CAJA, PUJA, ADELANTO, CANDIDATO, TOCADO, CORTA, LINEA, NO_MIRADO)

GRAVEDADES = {URGENTE: 0, AVISO: 1, INFO: 2}

# (b) Lo que JP marca y cuenta como «tocado» (= `el_adelanto_jp.JP_VE_ALGO`).
JP_TOCADO = ("doubt", "injured", "penalized")
JP_EN_LLANO = {"doubt": "en duda", "injured": "lesionado", "penalized": "sancionado"}

# (c) Lo que no se pudo mirar, en llano, y que se pierde por ello.
LO_QUE_SE_MIRA = {
    "foto": ("la foto (status.json)", "No sale ninguna otra alarma."),
    "hora": ("la hora de la foto",
             "Sin ella no se mide la caja, ni si hay ronda en juego, ni la edad de la "
             "lectura de JP."),
    "calendario": ("el calendario de LaLiga",
                   "No se sabe si hay una ronda en juego: si la hay, el once no se toca."),
    "plantilla": ("la plantilla", "No salen los tocados, ni la plantilla corta."),
    "once": ("el once", "No salen los huecos del once."),
    "jugadores": ("los jugadores de la plantilla y del once",
                  "No salen los huecos del once ni los tocados."),
    "pujas": ("las pujas vivas", "No salen las pujas por un tocado."),
    "caja": ("la caja", "No sale la caja justa."),
    "mercado": ("el mercado del Computer", "No salen los candidatos del criterio."),
    "fitness": ("los últimos partidos de parte del mercado",
                "De ellos no se sabe si cumplen el criterio del hito 2."),
    "jp": ("el adelanto de Jornada Perfecta",
           "No salen los nuestros, los de «fichar» ni las pujas vivas que JP da tocados "
           "antes que Biwenger."),
    "orden": ("la orden del gestor", "Los de «fichar» no se miran en JP."),
    "jp_biwenger": ("en Biwenger a quien JP da tocado",
                    "De ellos no se sabe si Biwenger aún los da ok: hay que mirarlo a mano."),
    "libro_del_desde": ("el libro del «desde»",
                        "El «desde» de cada alarma puede salir con la hora de esta vuelta."),
    "todo": ("las alarmas", "No sale ninguna otra alarma: hay que mirarlo a mano."),
}

# (d) De que comprobacion sale cada alarma, para no olvidar en el libro
# las de una comprobacion que no se pudo hacer.
SECCION_DE = {HUECO: "jugadores", TOCADO: "jugadores", PUJA: "pujas", CAJA: "caja",
              CANDIDATO: "mercado", CORTA: "plantilla", LINEA: "plantilla", ADELANTO: "jp"}

# Lo que se lleva por delante una entrada que no se pudo mirar.
#
# `jp_biwenger` no arrastra la seccion «jp» entera (revision del 12/12,
# V3.1): con un solo tocado de JP sin ficha o sin estado de Biwenger, el
# libro guardaba TODAS las `jp_lo_da_tocado` viejas, tambien las de
# jugadores que esta vuelta si se miraron y ya no estan tocados, y al
# volver a tocarse salian con un `desde` de dias antes. Ahora esa alarma
# lleva en `datos["jugadores"]` los que no se pudieron mirar, y el libro
# guarda solo las suyas (ver `el_libro_del_desde`).
ARRASTRA = {"plantilla": ("jugadores", "plantilla"), "once": ("jugadores",),
            "hora": ("caja",), "orden": ("jp",)}

# (b) La seccion de los que JP da tocados sin ficha (o sin estado) de
# Biwenger.
JP_SIN_BIWENGER = "jp_biwenger"

# Los estados de Biwenger que no son «sano». `warned` (apercibido) juega.
MALOS = ("doubt", "injured", "sanctioned")
SANOS = ("ok", "warned")
NO_JUEGA = ("injured", "sanctioned")

ESTADO_EN_LLANO = {
    "doubt": "en duda",
    "injured": "lesionado",
    "sanctioned": "sancionado",
    "warned": "apercibido",
    "ok": "ok",
}

# (a) Menos de esto de ser titular, para uno del once guardado.
PROB_DUDOSA = 50.0

# (f) Esto o menos: no va a jugar (FF da 0, 5 o 10 a los suplentes
# confirmados; al 0 % exacto juega el 5 %, hito 5).
PROB_NO_JUEGA = 10.0

# (c) El colchon de la pizarra y la ventana.
COLCHON = 1_000_000
HORAS_DE_CAJA = 64.0

# (e) La plantilla minima sana.
MINIMO_DE_SANOS = 14

# (d) El criterio del hito 2.
PARTIDOS_RECIENTES = 4
FF_MINIMO = 80.0
PORTERO_RECIENTE = 5.3
PORTERO_TEMPORADA = 5.2
PORTERO_RECIENTE_CON_TEMPORADA = 4.0
PORTERO_PRECIO_MAXIMO = 4_500_000
MEDIO_RECIENTE = 4.0

LINEAS = {1: "portero", 2: "defensa", 3: "medio", 4: "delantero"}
LA_LINEA = {1: "la portería", 2: "la defensa", 3: "el medio", 4: "la delantera"}

# Los dibujos que Pepe puede alinear: los de `lineup_engine.FORMATIONS`
# (la prueba comprueba que no se separan).
FORMACIONES = {
    "3-4-3": {1: 1, 2: 3, 3: 4, 4: 3},
    "3-5-2": {1: 1, 2: 3, 3: 5, 4: 2},
    "4-3-3": {1: 1, 2: 4, 3: 3, 4: 3},
    "4-4-2": {1: 1, 2: 4, 3: 4, 4: 2},
    "4-5-1": {1: 1, 2: 4, 3: 5, 4: 1},
    "5-3-2": {1: 1, 2: 5, 3: 3, 4: 2},
    "5-4-1": {1: 1, 2: 5, 3: 4, 4: 1},
}

DIAS = ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")


def activa() -> bool:
    """Si `dashboard_state` publica las alarmas. Nunca lanza."""
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in {"1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


# ============================================================
# AYUDAS (puras, nunca lanzan)
# ============================================================

def _dict(x) -> dict:
    return x if isinstance(x, dict) else {}


def _lista(x) -> list:
    return x if isinstance(x, list) else []


def _int(x, defecto=None):
    try:
        if x is None or isinstance(x, bool):
            return defecto
        return int(x)
    except (TypeError, ValueError):
        return defecto


def _num(x, defecto=None):
    try:
        if x is None or isinstance(x, bool):
            return defecto
        return float(x)
    except (TypeError, ValueError):
        return defecto


def _hora(valor) -> datetime | None:
    """Una hora con zona. Sin zona, de Madrid (el job corre con
    `TZ: Europe/Madrid` y `generated_at` sale de `datetime.now()`). La
    hora que pone el mismo proceso se lee con `la_hora_local` (V3.1)."""
    try:
        if isinstance(valor, datetime):
            t = valor
        elif isinstance(valor, (int, float)) and not isinstance(valor, bool):
            return datetime.fromtimestamp(float(valor), tz=timezone.utc)
        elif isinstance(valor, str) and valor.strip():
            t = datetime.fromisoformat(valor.strip().replace("Z", "+00:00"))
        else:
            return None
        if t.tzinfo is None:
            t = t.replace(tzinfo=MADRID)
        return t
    except Exception:                               # noqa: BLE001
        return None


def la_hora_de_la_foto(status, ahora=None) -> datetime | None:
    """`ahora` si se pasa; si no, `meta.generated_at` de la foto. Nunca el
    reloj del sistema."""
    t = _hora(ahora)
    if t is not None:
        return t
    return _hora(_dict(_dict(status).get("meta")).get("generated_at"))


def la_hora_local(valor, zona=None) -> datetime | None:
    """
    La hora de una foto tomada EN ESTE PROCESO, con zona y en Madrid, o
    None si no se lee. Nunca lanza.

    Revision del 12/12 (V3.1). El panel fija `generado_en` con
    `datetime.now()` SIN zona: es la hora LOCAL del proceso (la del `TZ`
    del job). `_hora` la lee siempre en Madrid, y la lectura de JP de la
    misma vuelta (`leido_en`, un instante de verdad en UTC) solo salia
    «de ahora» con el proceso en Madrid: con TZ=UTC (un `build_dashboard`
    a mano, el sandbox) la foto quedaba una hora antes, la lectura salia
    «posterior a la hora de la foto (en 60 min)» y no habia ninguna
    alarma de JP. Aqui, sin zona, se lee en la zona local del proceso
    (`astimezone()`), como `el_once_que_jugo.la_hora_de_la_foto` desde el
    H5; con zona, se respeta. `zona` la fija a mano (las pruebas).

    Solo para la hora que el mismo proceso acaba de poner (la usa
    `dashboard_state._publicar_las_alarmas`). Un status.json leido de
    disco (el script de los agentes) se sigue leyendo en Madrid, que es
    donde lo escribio el job. Queda la hora repetida del ultimo domingo
    de octubre (02:00-03:00), que sin zona no se distingue.
    """
    try:
        if isinstance(valor, datetime):
            t = valor
        elif isinstance(valor, str) and valor.strip():
            t = datetime.fromisoformat(valor.strip().replace("Z", "+00:00"))
        else:
            return None
        if t.tzinfo is None:
            t = t.replace(tzinfo=zona) if zona is not None else t.astimezone()
        return t.astimezone(MADRID)
    except Exception:                               # noqa: BLE001
        return None


def _iso(t) -> str | None:
    try:
        return t.isoformat(timespec="minutes") if isinstance(t, datetime) else None
    except Exception:                               # noqa: BLE001
        return None


def euros(x) -> str:
    """1234567 -> «1.234.567 €». Nunca lanza."""
    n = _int(x)
    if n is None:
        return "?"
    signo = "-" if n < 0 else ""
    return f"{signo}{abs(n):,} €".replace(",", ".")


def millones(x) -> str:
    """4180000 -> «4,18 M»."""
    n = _num(x)
    if n is None:
        return "?"
    return f"{n / 1_000_000:.2f} M".replace(".", ",")


def _coma(x, decimales=2) -> str:
    n = _num(x)
    if n is None:
        return "?"
    return f"{n:.{decimales}f}".replace(".", ",")


def _pct(x) -> str:
    n = _num(x)
    if n is None:
        return "?"
    return f"{n:.0f} %"


def cuando(t) -> str:
    """Una hora en Madrid, en corto: «mie 09/12 20:00»."""
    try:
        t = _hora(t)
        if t is None:
            return "?"
        m = t.astimezone(MADRID)
        return f"{DIAS[m.weekday()]} {m:%d/%m %H:%M}"
    except Exception:                               # noqa: BLE001
        return "?"


def _el_dia_del_parte(texto, ahora) -> str | None:
    """«02/12» -> «2026-12-02», con el año de la foto (el de antes si
    caeria en el futuro). Nunca lanza."""
    try:
        if not isinstance(texto, str) or "/" not in texto or ahora is None:
            return None
        dia, mes = (int(x) for x in texto.strip().split("/")[:2])
        hoy_ = ahora.astimezone(MADRID).date()
        d = date(hoy_.year, mes, dia)
        if d > hoy_ + timedelta(days=1):
            d = date(hoy_.year - 1, mes, dia)
        return d.isoformat()
    except Exception:                               # noqa: BLE001
        return None


# ============================================================
# LAS PIEZAS DEL STATUS (puras, nunca lanzan)
# ============================================================

def los_nuestros(status) -> dict:
    """{id: ficha} de nuestra plantilla: `roster.players` (o, sin ella,
    `lineup.players` y el banquillo)."""
    try:
        s = _dict(status)
        fichas = _lista(_dict(s.get("roster")).get("players"))
        if not fichas:
            lineup = _dict(s.get("lineup"))
            fichas = _lista(lineup.get("players")) + _lista(lineup.get("bench"))
        salida = {}
        for f in fichas:
            pid = _int(_dict(f).get("id"))
            if pid is not None and pid not in salida:
                salida[pid] = f
        return salida
    except Exception:                               # noqa: BLE001
        return {}


def el_once(status) -> dict:
    """El once de referencia: `{"ids", "formacion", "fuente"}`.

    El GUARDADO en Biwenger (`lineup.live`, si se conoce); si no, el
    recomendado (`lineup.players`, o los titulares de `roster`). `fuente`
    None si no hay ninguno."""
    try:
        s = _dict(status)
        lineup = _dict(s.get("lineup"))
        vivo = _dict(lineup.get("live"))
        ids = [_int(x) for x in _lista(vivo.get("live_player_ids"))]
        ids = [x for x in ids if x is not None]
        if vivo.get("known") and ids:
            return {"ids": ids, "formacion": vivo.get("live_formation"), "fuente": "guardado"}
        ids = [_int(_dict(f).get("id")) for f in _lista(lineup.get("players"))]
        ids = [x for x in ids if x is not None]
        if not ids:
            ids = [_int(_dict(f).get("id")) for f in _lista(_dict(s.get("roster")).get("starters"))]
            ids = [x for x in ids if x is not None]
        if ids:
            return {"ids": ids, "formacion": lineup.get("formation"), "fuente": "recomendado"}
        return {"ids": [], "formacion": None, "fuente": None}
    except Exception:                               # noqa: BLE001
        return {"ids": [], "formacion": None, "fuente": None}


def la_jornada(status) -> int | None:
    """La jornada para la que se da la probabilidad de titular."""
    s = _dict(status)
    return (_int(_dict(s.get("lineup")).get("starter_board_matchday"))
            or _int(_dict(s.get("summary")).get("target_matchday")))


def las_pujas_vivas(status) -> dict:
    """{id: importe} de nuestras pujas vivas: `exposure.operations` y las
    fichas del mercado con `live_bid`."""
    try:
        s = _dict(status)
        pujas = {}
        for op in _lista(_dict(s.get("exposure")).get("operations")):
            ids = [_int(x) for x in _lista(_dict(op).get("player_ids"))]
            ids = [x for x in ids if x is not None]
            # Una oferta por varios lleva el importe de la oferta entera.
            importe = _int(_dict(op).get("amount"), 0) or 0
            for pid in ids:
                pujas[pid] = max(pujas.get(pid, 0), importe)
        for f in _lista(_dict(s.get("acquisition")).get("targets")):
            f = _dict(f)
            pid = _int(f.get("id"))
            importe = _int(f.get("live_bid"), 0) or 0
            if pid is not None and (importe > 0 or f.get("has_live_bid")):
                pujas[pid] = max(pujas.get(pid, 0), importe)
        return pujas
    except Exception:                               # noqa: BLE001
        return {}


def el_mercado_del_computer(status) -> list:
    """Las fichas del mercado del Computer de la foto
    (`acquisition.targets` con vendedor COMPUTER; sin ellas, las del
    escaparate del reset)."""
    try:
        s = _dict(status)
        fichas = [
            _dict(f) for f in _lista(_dict(s.get("acquisition")).get("targets"))
            if _dict(f).get("id") is not None
            and str(_dict(f).get("seller_kind") or "COMPUTER").upper() == "COMPUTER"
            and not _dict(f).get("outside_computer_market")
        ]
        if not fichas:
            fichas = [_dict(f) for f in _lista(_dict(s.get("libro_del_escaparate")).get("players"))
                      if _dict(f).get("id") is not None]
        return fichas
    except Exception:                               # noqa: BLE001
        return []


def la_caja(status) -> dict | None:
    """`{"caja_peor", "saldo", "pujas"}` de `solvency_clock` (o, sin el,
    del saldo y lo comprometido). None si no se sabe."""
    try:
        s = _dict(status)
        reloj = _dict(s.get("solvency_clock"))
        saldo = _int(reloj.get("balance"))
        if saldo is None:
            saldo = _int(_dict(s.get("summary")).get("balance"))
        pujas = _int(reloj.get("committed_bids"))
        if pujas is None:
            pujas = _int(_dict(s.get("pujas_del_dueno")).get("committed"))
        if pujas is None:
            pujas = _int(_dict(s.get("exposure")).get("committed_total"))
        peor = _int(reloj.get("effective_balance"))
        if peor is None and saldo is not None and pujas is not None:
            peor = saldo - pujas
        if peor is None:
            return None
        return {"caja_peor": peor, "saldo": saldo, "pujas": pujas}
    except Exception:                               # noqa: BLE001
        return None


def los_plazos(status, calendario=None, fases_con_control=True) -> list:
    """[{"inicio": datetime, "jornada", "que"}] ordenados.

    Con calendario: el primer partido de cada ronda (`las_rondas` de la
    caja de la vuelta) y, con `fases_con_control` (rollingLockout), cada
    fase suelta de una ronda partida. Sin calendario: el primer partido de
    `solvency_clock`."""
    salida = []
    try:
        if calendario:
            from src.analysis.la_caja_de_la_vuelta import las_rondas

            for r in las_rondas(calendario):
                r = _dict(r)
                inicio = _hora(r.get("inicio"))
                if inicio is None:
                    continue
                if r.get("es_plazo"):
                    que = f"primer partido de la J{r.get('jornada')}"
                    if r.get("clase") in ("ADELANTADA", "APLAZADA"):
                        que = f"primer partido de la fase {str(r.get('clase')).lower()} de la J{r.get('jornada')}"
                elif r.get("suelto_sin_plazo") and fases_con_control:
                    que = f"fase de la J{r.get('jornada')}, con control propio por el rollingLockout"
                else:
                    continue
                salida.append({"inicio": inicio, "jornada": _int(r.get("jornada")), "que": que})
    except Exception:                               # noqa: BLE001
        salida = []
    if not salida:
        try:
            reloj = _dict(_dict(status).get("solvency_clock"))
            inicio = _hora(reloj.get("first_kickoff"))
            if inicio is not None:
                salida.append({"inicio": inicio, "jornada": la_jornada(status),
                               "que": "primer partido de la próxima ronda"})
        except Exception:                               # noqa: BLE001
            pass
    salida.sort(key=lambda p: p["inicio"])
    return salida


def _ficha_del_catalogo(catalogo, pid) -> dict:
    try:
        c = _dict(catalogo)
        if "data" in c and isinstance(_dict(c.get("data")).get("players"), dict):
            c = _dict(c["data"]).get("players")
        return _dict(c.get(str(pid)) or c.get(pid))
    except Exception:                               # noqa: BLE001
        return {}


def los_ultimos_jugados(fitness, n=PARTIDOS_RECIENTES) -> list:
    """Los puntos de los ultimos `n` partidos JUGADOS, el mas reciente
    primero: los numeros del array `fitness` (`null` = no jugo; un texto =
    lesionado, en duda...)."""
    try:
        jugados = [int(x) for x in _lista(fitness)
                   if isinstance(x, (int, float)) and not isinstance(x, bool)]
        return jugados[:n]
    except Exception:                               # noqa: BLE001
        return []


def la_media(puntos) -> float | None:
    p = _lista(puntos)
    return (sum(p) / len(p)) if p else None


def el_estado(ficha, catalogo=None) -> str | None:
    """El estado de Biwenger: el del catalogo si se pasa (es el mas
    reciente) y si no, el de la ficha de la foto."""
    try:
        cat = _ficha_del_catalogo(catalogo, _dict(ficha).get("id")) if catalogo else {}
        estado = cat.get("status") or _dict(ficha).get("status")
        return str(estado).strip().lower() if estado else None
    except Exception:                               # noqa: BLE001
        return None


def es_sano(estado) -> bool:
    return estado not in MALOS


def _prob(ficha) -> float | None:
    return _num(_dict(ficha).get("starter_probability"))


def hay_once(cuantos) -> bool:
    """¿Sale un once de 11 en algun dibujo con estos sanos por linea?"""
    c = _dict(cuantos)
    return any(all((c.get(pos) or 0) >= n for pos, n in dibujo.items())
               for dibujo in FORMACIONES.values())


def las_lineas_sin_recambio(cuantos) -> list:
    """Las lineas en las que, si cae uno de sus sanos, ya no sale un once
    en ningun dibujo. Si hoy no sale ninguno, todas las que estan cortas."""
    c = {pos: (_dict(cuantos).get(pos) or 0) for pos in LINEAS}
    salida = []
    for pos in LINEAS:
        menos_uno = dict(c)
        menos_uno[pos] = max(0, c[pos] - 1)
        if not hay_once(menos_uno):
            salida.append(pos)
    return salida


# ============================================================
# LAS COMPROBACIONES (puras; cada una nunca lanza por su cuenta)
# ============================================================

def _alarma(tipo, gravedad, texto, *, jugador_id=None, nombre=None, desde=None,
            clave=None, datos=None) -> dict:
    return {
        "tipo": tipo,
        "gravedad": gravedad,
        "jugador_id": jugador_id,
        "nombre": nombre,
        "texto": texto,
        "desde": desde,
        "clave": clave or f"{tipo}:{jugador_id if jugador_id is not None else ''}",
        "datos": datos or {},
    }


def _quien(ficha) -> str:
    f = _dict(ficha)
    linea = LINEAS.get(_int(f.get("position")))
    equipo = f.get("team_name") or f.get("team")
    partes = [x for x in (linea, equipo) if x]
    return f"{f.get('name') or '#' + str(f.get('id'))}" + (f" ({', '.join(partes)})" if partes else "")


def _desde_del_parte(ficha, catalogo, ahora) -> str | None:
    cat = _ficha_del_catalogo(catalogo, _dict(ficha).get("id")) if catalogo else {}
    cambio = _hora(cat.get("statusChange")) if cat.get("statusChange") else None
    if cambio is not None:
        return _iso(cambio.astimezone(MADRID))
    ausencia = _dict(_dict(ficha).get("absence"))
    return _el_dia_del_parte(ausencia.get("since"), ahora)


def _el_parte_en_llano(ficha, catalogo=None) -> str:
    """«: Lesion en el biceps femoral». El texto de Biwenger (`statusInfo`
    del catalogo) si lo hay; si no, el del parte de la foto."""
    try:
        cat = _ficha_del_catalogo(catalogo, _dict(ficha).get("id")) if catalogo else {}
        ausencia = _dict(_dict(ficha).get("absence"))
        detalle = str(cat.get("statusInfo") or ausencia.get("detail") or "").strip()
        return f": {detalle.rstrip('.')}" if detalle else ""
    except Exception:                               # noqa: BLE001
        return ""


def _en_juego(ronda) -> str:
    """(a) V3: el principio de lo que no se pide con la ronda en juego
    («Ronda en juego, la J15 (...): el once no se toca. »)."""
    ronda = str(ronda or "ronda en juego")
    return f"{ronda[:1].upper()}{ronda[1:]}: el once no se toca. "


SE_MIRA_AL_ACABAR = "Se mira al acabar la ronda."


def los_jugadores(status, *, catalogo=None, ahora=None, ronda_en_juego=None) -> list:
    """(a) y (f): los de la plantilla y los del once guardado.

    `ronda_en_juego` (V3, arreglo a): lo que da `la_ronda_en_juego` («ronda
    en juego, la J15 (04/12 21:00 - 07/12 21:00)» o la veda del aplazado).
    Con ella, lo que pediria cambiar el once sale como INFO y no pide
    nada. Sin ella (la V2), como siempre."""
    salida = []
    nuestros = los_nuestros(status)
    once = el_once(status)
    jornada = la_jornada(status)
    para = f" para la J{jornada}" if jornada else " para la próxima ronda"
    en_el_once = set(once["ids"])
    nombre_del_once = "el once guardado" if once["fuente"] == "guardado" else "el once recomendado"
    quieto = bool(ronda_en_juego)
    del_once = INFO if quieto else URGENTE
    datos_de_la_ronda = {"ronda_en_juego": ronda_en_juego} if quieto else {}

    # (f) Los del once que no van a jugar, y los que ya no son nuestros.
    if once["fuente"] == "guardado" and 0 < len(once["ids"]) < 11:
        if quieto:
            texto = (f"{_en_juego(ronda_en_juego)}El once guardado tiene {len(once['ids'])} "
                     f"jugadores y no 11. {SE_MIRA_AL_ACABAR}")
        else:
            texto = (f"Hueco en el once: el once guardado tiene {len(once['ids'])} jugadores y no 11. "
                     f"Cada hueco son 0 puntos.")
        salida.append(_alarma(
            HUECO, del_once, texto,
            clave=f"{HUECO}:faltan", datos={"en_el_once": len(once["ids"]), **datos_de_la_ronda}))

    for pid in once["ids"]:
        ficha = nuestros.get(pid)
        if ficha is None:
            if once["fuente"] == "guardado" and nuestros:
                if quieto:
                    texto = (f"{_en_juego(ronda_en_juego)}El jugador #{pid} está en el once "
                             f"guardado y ya no es nuestro (vendido). {SE_MIRA_AL_ACABAR}")
                else:
                    texto = (f"Hueco en el once: el jugador #{pid} está en el once guardado y ya no es "
                             f"nuestro (vendido). En el once resta: hay que quitarlo.")
                salida.append(_alarma(
                    HUECO, del_once, texto,
                    jugador_id=pid, datos={"motivo": "NO_ES_NUESTRO", **datos_de_la_ronda}))
            continue
        estado = el_estado(ficha, catalogo)
        prob = _prob(ficha)
        motivo = None
        if estado in NO_JUEGA:
            motivo = f"está {ESTADO_EN_LLANO[estado]}{_el_parte_en_llano(ficha, catalogo)}"
        elif prob is not None and prob <= PROB_NO_JUEGA:
            motivo = f"FutbolFantasy le da un {_pct(prob)} de ser titular{para}"
        if motivo:
            if quieto:
                texto = (f"{_en_juego(ronda_en_juego)}{_quien(ficha)} está en {nombre_del_once} "
                         f"y no va a jugar: {motivo}. {SE_MIRA_AL_ACABAR}")
            else:
                texto = (f"Hueco en el once: {_quien(ficha)} está en {nombre_del_once} y no va a jugar: "
                         f"{motivo}. Hay que cambiarlo antes de su partido.")
            salida.append(_alarma(
                HUECO, del_once, texto,
                jugador_id=pid, nombre=ficha.get("name"),
                desde=_desde_del_parte(ficha, catalogo, ahora) if estado in NO_JUEGA else None,
                datos={"estado": estado, "probabilidad": prob, "once": once["fuente"],
                       **datos_de_la_ronda}))

    huecos = {a["jugador_id"] for a in salida if a["jugador_id"] is not None}

    # (a) Los tocados: en duda, lesionados o sancionados; y los del once
    # con menos de un 50 %.
    for pid, ficha in nuestros.items():
        if pid in huecos:
            continue
        estado = el_estado(ficha, catalogo)
        prob = _prob(ficha)
        esta = pid in en_el_once
        problemas = []
        if estado in MALOS:
            problemas.append(f"está {ESTADO_EN_LLANO[estado]}{_el_parte_en_llano(ficha, catalogo)}")
        if esta and prob is not None and prob < PROB_DUDOSA:
            problemas.append(f"FutbolFantasy le da un {_pct(prob)} de ser titular{para}")
        if not problemas:
            continue
        if esta and quieto:
            texto = (f"{_en_juego(ronda_en_juego)}{_quien(ficha)} está en {nombre_del_once} y "
                     f"{' y '.join(problemas)}. {SE_MIRA_AL_ACABAR}")
        elif esta:
            texto = (f"{_quien(ficha)} está en {nombre_del_once} y {' y '.join(problemas)}. "
                     f"¿Se mantiene o entra otro?")
        else:
            texto = f"{_quien(ficha)} {' y '.join(problemas)}. No está en el once."
        salida.append(_alarma(
            TOCADO, del_once if esta else AVISO, texto,
            jugador_id=pid, nombre=ficha.get("name"),
            desde=_desde_del_parte(ficha, catalogo, ahora) if estado in MALOS else None,
            datos={"estado": estado, "probabilidad": prob, "en_el_once": esta,
                   "once": once["fuente"], **(datos_de_la_ronda if esta else {})}))
    return salida


def las_pujas(status, *, catalogo=None) -> list:
    """(b) Puja viva nuestra por uno que no esta ok."""
    salida = []
    pujas = las_pujas_vivas(status)
    if not pujas:
        return salida
    fichas = {_int(f.get("id")): f for f in el_mercado_del_computer(status)}
    for f in _lista(_dict(_dict(status).get("acquisition")).get("targets")):
        pid = _int(_dict(f).get("id"))
        if pid is not None:
            fichas.setdefault(pid, _dict(f))
    for pid, importe in pujas.items():
        ficha = fichas.get(pid) or _ficha_del_catalogo(catalogo, pid) or {"id": pid}
        estado = el_estado(ficha, catalogo)
        if estado is None or estado in SANOS:
            continue
        en_llano = ESTADO_EN_LLANO.get(estado, f"«{estado}»")
        salida.append(_alarma(
            PUJA, URGENTE,
            f"Puja viva nuestra de {euros(importe)} por {_quien(ficha)}, que está {en_llano}. "
            f"Si se gana, pagamos por uno que puede no jugar: ¿se retira?",
            jugador_id=pid, nombre=ficha.get("name"),
            datos={"estado": estado, "puja": importe}))
    return salida


def la_caja_justa(status, *, calendario=None, ahora=None) -> tuple:
    """(c) Caja peor del proximo plazo < 1 M a menos de 64 h.
    Devuelve (alarmas, nota o None)."""
    if ahora is None:
        return [], "sin la hora de la foto no se mide la caja"
    caja = la_caja(status)
    if caja is None:
        return [], "sin saldo ni pujas vivas en la foto"
    plazos = [p for p in los_plazos(status, calendario) if p["inicio"] > ahora]
    if not plazos:
        return [], "sin plazo conocido (ni calendario ni primer partido)"
    plazo = plazos[0]
    horas = (plazo["inicio"] - ahora).total_seconds() / 3600.0
    if horas >= HORAS_DE_CAJA or caja["caja_peor"] >= COLCHON:
        return [], None
    falta = COLCHON - caja["caja_peor"]
    texto = (
        f"Caja justa: para el {cuando(plazo['inicio'])} ({plazo['que']}) la caja peor es de "
        f"{euros(caja['caja_peor'])} (saldo {euros(caja['saldo'])} menos {euros(caja['pujas'])} "
        f"en pujas vivas, contando que se ganan todas). Quedan {_coma(horas, 1)} h; para el "
        f"colchón de 1 M faltan {euros(falta)}."
    )
    return [_alarma(CAJA, URGENTE, texto, clave=f"{CAJA}:{_iso(plazo['inicio'])}",
                    datos={"caja_peor": caja["caja_peor"], "saldo": caja["saldo"],
                           "pujas": caja["pujas"], "plazo": _iso(plazo["inicio"]),
                           "que": plazo["que"], "horas": round(horas, 1), "falta": falta})], None


def la_plantilla(status, *, catalogo=None) -> tuple:
    """(e) Menos de 14 sanos, o lineas sin recambio sano.
    Devuelve (alarmas, lineas sin recambio)."""
    salida = []
    nuestros = los_nuestros(status)
    if not nuestros:
        return salida, []
    sanos = {pid: f for pid, f in nuestros.items() if es_sano(el_estado(f, catalogo))}
    fuera = [f for pid, f in nuestros.items() if pid not in sanos]
    cuantos = {pos: 0 for pos in LINEAS}
    for f in sanos.values():
        pos = _int(f.get("position"))
        if pos in cuantos:
            cuantos[pos] += 1
    nombres_fuera = ", ".join(
        f"{f.get('name')} ({ESTADO_EN_LLANO.get(el_estado(f, catalogo), el_estado(f, catalogo))})"
        for f in fuera)
    por_linea = {LINEAS[pos]: n for pos, n in cuantos.items()}

    if not hay_once(cuantos):
        salida.append(_alarma(
            CORTA, URGENTE,
            f"No sale un once sano: con {len(sanos)} sanos (porteros {cuantos[1]}, defensas "
            f"{cuantos[2]}, medios {cuantos[3]}, delanteros {cuantos[4]}) no se llega a 11 en "
            f"ningún dibujo." + (f" Fuera: {nombres_fuera}." if nombres_fuera else ""),
            clave=f"{CORTA}:sin_once", datos={"sanos": len(sanos), "por_linea": por_linea}))
        return salida, list(LINEAS)

    # ONCE JUSTO: con 11 sanos, cualquier baja de cualquier linea deja un
    # hueco. Se dice una vez, no linea por linea.
    sin_recambio = las_lineas_sin_recambio(cuantos)
    justo = len(sanos) <= 11
    if len(sanos) < MINIMO_DE_SANOS:
        salida.append(_alarma(
            CORTA, AVISO,
            f"Plantilla corta: {len(sanos)} sanos de {len(nuestros)} fichas (el mínimo es "
            f"{MINIMO_DE_SANOS})." + (f" Fuera: {nombres_fuera}." if nombres_fuera else "")
            + (" Es un once justo: cualquier baja deja un hueco." if justo else ""),
            datos={"sanos": len(sanos), "fichas": len(nuestros), "por_linea": por_linea,
                   "once_justo": justo}))
    if justo:
        return salida, sin_recambio

    for pos in sin_recambio:
        suyos = [f.get("name") for f in sanos.values() if _int(f.get("position")) == pos]
        quienes = ", ".join(str(x) for x in suyos) if suyos else "nadie"
        salida.append(_alarma(
            LINEA, AVISO,
            f"Sin recambio sano en {LA_LINEA[pos]}: solo {quienes}. Si cae uno, el once de la "
            f"próxima ronda se queda con un hueco.",
            clave=f"{LINEA}:{LINEAS[pos]}",
            datos={"linea": LINEAS[pos], "sanos": len(suyos)}))
    return salida, sin_recambio


def _cumple(ficha, catalogo, lineas_abiertas) -> tuple:
    """¿Cumple el criterio del hito 2? (cumple, por que, datos). Pura."""
    f = _dict(ficha)
    pos = _int(f.get("position"))
    if pos not in (1, 2, 3, 4):
        return False, "sin puesto", {}
    if pos in (2, 4) and pos not in lineas_abiertas:
        return False, "su linea tiene recambio", {}
    estado = el_estado(f, catalogo)
    if estado in MALOS:
        return False, f"esta {ESTADO_EN_LLANO[estado]}", {}
    ff = _prob(f)
    if ff is None or ff < FF_MINIMO:
        return False, "FF por debajo del 80 % o sin dato", {}
    cat = _ficha_del_catalogo(catalogo, f.get("id")) if catalogo else {}
    fitness = cat.get("fitness") if cat.get("fitness") is not None else f.get("fitness")
    if fitness is None:
        return False, "sin fitness", {}
    ultimos = los_ultimos_jugados(fitness)
    if len(ultimos) < PARTIDOS_RECIENTES:
        return False, f"solo {len(ultimos)} jugados en sus ultimos partidos", {}
    reciente = la_media(ultimos)
    precio = _int(f.get("asking_price")) or _int(f.get("market_price")) or _int(f.get("price"))
    jugados = _int(f.get("played"))
    if jugados is None and cat:
        jugados = (_int(cat.get("playedHome"), 0) or 0) + (_int(cat.get("playedAway"), 0) or 0)
    puntos = _int(f.get("points"))
    if puntos is None and cat:
        puntos = _int(cat.get("points"))
    temporada = (puntos / jugados) if (puntos is not None and jugados) else None
    datos = {"posicion": LINEAS[pos], "ff": ff, "ultimos": ultimos, "media_ultimos": round(reciente, 2),
             "media_temporada": round(temporada, 2) if temporada is not None else None,
             "precio": precio}
    if pos == 1:
        if precio is None or precio > PORTERO_PRECIO_MAXIMO:
            return False, "portero de mas de 4,5 M", datos
        if reciente >= PORTERO_RECIENTE:
            return True, f"≥ {_coma(PORTERO_RECIENTE, 1)} en sus últimos 4", datos
        if temporada is not None and temporada >= PORTERO_TEMPORADA and reciente >= PORTERO_RECIENTE_CON_TEMPORADA:
            return True, (f"{_coma(temporada)} de media en la temporada y ≥ 4 en sus últimos 4"), datos
        return False, "portero sin la media", datos
    if reciente >= MEDIO_RECIENTE:
        por_que = "≥ 4 en sus últimos 4"
        if pos in (2, 4):
            por_que += f" y {LA_LINEA[pos]} se queda sin recambio sano"
        return True, por_que, datos
    return False, "sin la media", datos


def los_candidatos(status, *, catalogo=None, lineas_abiertas=()) -> tuple:
    """(d) Candidatos del criterio del hito 2 en el mercado del Computer.
    Devuelve (alarmas, nota o None)."""
    salida, nota, _ = _los_candidatos(status, catalogo=catalogo, lineas_abiertas=lineas_abiertas)
    return salida, nota


def _los_candidatos(status, *, catalogo=None, lineas_abiertas=()) -> tuple:
    """Como `los_candidatos`, y ademas que falto (V3, arreglo c):
    (alarmas, nota o None, {"sin_mercado": bool, "por_mirar": [...]})."""
    mercado = el_mercado_del_computer(status)
    if not mercado:
        return [], "sin el mercado del Computer en la foto", {"sin_mercado": True, "por_mirar": []}
    pujas = las_pujas_vivas(status)
    nuestros = los_nuestros(status)
    salida = []
    por_mirar = []
    for ficha in mercado:
        pid = _int(ficha.get("id"))
        if pid is None or pid in nuestros:
            continue
        cumple, por_que, datos = _cumple(ficha, catalogo, set(lineas_abiertas))
        if por_que == "sin fitness":
            # Pasa el puesto, el parte y el FF: solo falta saber sus
            # ultimos partidos.
            por_mirar.append(_quien(ficha))
        if not cumple:
            continue
        puja = pujas.get(pid)
        texto = (
            f"Candidato del criterio en el mercado del Computer: {_quien(ficha)}, "
            f"{millones(datos.get('precio'))}, {_coma(datos.get('media_ultimos'))} pts/partido en sus "
            f"últimos 4 jugados ({', '.join(str(x) for x in datos.get('ultimos') or [])}), FF "
            f"{_pct(datos.get('ff'))}. Cumple: {por_que}."
        )
        if puja:
            texto += f" Ya hay puja viva nuestra de {euros(puja)}."
        else:
            texto += " El mercado cambia a las 07:00."
        salida.append(_alarma(CANDIDATO, AVISO if puja else URGENTE, texto,
                              jugador_id=pid, nombre=ficha.get("name"),
                              datos={**datos, "puja_viva": puja}))
    nota = None
    if por_mirar:
        nota = ("sin los últimos partidos (`fitness`, del catálogo público) no se sabe si cumplen "
                "el criterio del hito 2: " + "; ".join(por_mirar))
    elif not catalogo and not any(f.get("fitness") is not None for f in mercado):
        nota = ("sin `fitness` (del catálogo público) en la foto; de todos modos, ninguno del "
                "mercado pasa el puesto, el parte y el FF del criterio")
    return salida, nota, {"sin_mercado": False, "por_mirar": list(por_mirar)}


# ============================================================
# LOS ARREGLOS DE LA V3 (puros; nunca lanzan por su cuenta)
# ============================================================

def no_mirado(seccion, motivo, gravedad=AVISO, *, antes="", despues="", datos=None,
              consecuencia=None) -> dict:
    """(c) La alarma «No se pudo mirar <que>: <motivo>.» de una comprobacion
    o una entrada que fallo. `seccion` es una clave de `LO_QUE_SE_MIRA`.

    `antes` y `despues` (V3.1): texto que va delante y detras (el «el
    once no se toca» de la ronda en juego). `datos`: lo que se añade a
    `{"seccion", "motivo"}` (los jugadores que no se pudieron mirar, para
    el libro del `desde`). `consecuencia`: la que va en lugar de la de
    `LO_QUE_SE_MIRA` (la del once en juego no dice «hay que mirarlo a
    mano»). Sin ellos, la alarma de siempre."""
    que, de_siempre = LO_QUE_SE_MIRA.get(seccion, (str(seccion), ""))
    consecuencia = de_siempre if consecuencia is None else consecuencia
    motivo = " ".join(str(motivo or "sin motivo").split())[:240].rstrip(".")
    texto = (f"{antes}No se pudo mirar {que}: {motivo}." + (f" {consecuencia}" if consecuencia else "")
             + (f" {despues}" if despues else ""))
    return _alarma(NO_MIRADO, gravedad, texto, clave=f"{NO_MIRADO}:{seccion}",
                   datos={"seccion": seccion, "motivo": motivo, **_dict(datos)})


def la_ronda_en_juego(calendario, ahora) -> tuple:
    """(a) `(por que el once no se toca o None, motivo o None)`.

    Lo mismo que mira el once antes de guardarse
    (`el_once_no_se_toca_en_juego.por_que_no_se_guarda`), sin leer sus
    interruptores: la regla de la casa vale para quien lo cambie a mano.

        «ronda en juego, la J15 (04/12 21:00 - 07/12 21:00)»
            `en_juego`: del primer partido de una ronda a 3 h despues
            del ultimo.
        «veda del aplazado, la próxima ronda es la J8 aplazada (09/12 20:00)»
            `en_veda`: sin ronda en juego, la proxima es un aplazado de
            una jornada ya jugada; un once cambiado ahora cambiaria sus
            huecos.

    Solo con un calendario YA LEIDO (un dict): con None no se lee el de
    produccion. `motivo` dice por que no se sabe (sin calendario, sin
    rondas, sin hora); entonces no se rebaja nada. Nunca lanza."""
    try:
        if ahora is None:
            return None, "sin la hora de la foto"
        if not isinstance(calendario, dict):
            return None, "no hay calendario"
        from src.analysis.la_proxima_jornada import las_rondas
        from src.analysis.el_once_no_se_toca_en_juego import en_juego, en_veda

        if not las_rondas(calendario):
            return None, "el calendario no trae ninguna ronda"
        ronda = en_juego(ahora, calendario)
        if ronda:
            return f"ronda en juego, la {ronda}", None
        aplazado = en_veda(ahora, calendario)
        if aplazado:
            return f"veda del aplazado, la próxima ronda es la {aplazado}", None
        return None, None
    except Exception as error:                      # noqa: BLE001
        return None, f"{type(error).__name__}"


def la_orden_no_vale(orden, ahora) -> str | None:
    """(b) Por que el bot no cumple la orden del gestor a la hora de la
    foto, o None si la cumple. Es lo mismo que mira el bot antes de hacer
    nada con ella (`la_orden_del_gestor.validar`): sin `caduca`,
    CADUCADA, un `fichar` mal escrito (sin `player_id` o sin `puja`) o un
    `vender_si_ficha` que nombra a un intocable (`validar` mira los
    intocables en `vender_si_ficha`, no en `fichar`). Una
    orden que el bot ya no cumple no pide nada, asi que sus `fichar` no se
    miran en JP (revision del 09/12: la de hoy caduca el 21/12, y despues
    seguia saliendo «¿se quita?»). No lee el interruptor de la orden.
    Sin la hora de la foto no se sabe si caduco. Nunca lanza."""
    try:
        if not isinstance(orden, dict):
            return "no se pudo leer la orden"
        momento = _hora(ahora)
        if momento is None:
            return "sin la hora de la foto no se sabe si caducó"
        from src.actions.la_orden_del_gestor import validar

        return validar(orden, momento)
    except Exception as error:                      # noqa: BLE001
        return f"{type(error).__name__}"


def los_de_fichar(orden) -> dict:
    """(b) {id: {"nombre", "puja"}} de `fichar` de la orden del gestor,
    sin mirar si la orden vale (eso es `la_orden_no_vale`). Nunca lanza."""
    salida = {}
    try:
        for f in _lista(_dict(orden).get("fichar")):
            f = _dict(f)
            pid = _int(f.get("player_id")) or _int(f.get("jugador_id")) or _int(f.get("id"))
            if pid is not None and pid not in salida:
                salida[pid] = {"nombre": f.get("nombre"), "puja": _int(f.get("puja"))}
    except Exception:                               # noqa: BLE001
        pass
    return salida


def la_lectura_de_jp(ahora=None, ruta=None) -> tuple:
    """(b) `(lectura o None, motivo o None)`: la ultima lectura de JP que
    dejo EL ADELANTO DE JP en la cache de `jornada_perfecta_mercado`
    (`ruta`; por defecto la suya). Con `refrescar=False`: NUNCA sale a la
    red ni escribe la cache. Es la unica puerta de las alarmas a JP (la
    usan el panel y el script). Sin `ahora`, el lector mide su
    `edad_horas` con el reloj del sistema; las alarmas no la usan sin la
    hora de la foto (ver `_la_edad_de_jp`). Nunca lanza."""
    try:
        from src.intelligence import jornada_perfecta_mercado as _jp

        return _jp.leer_el_mercado(ahora=ahora, ruta=ruta, refrescar=False), None
    except Exception as error:                      # noqa: BLE001
        return None, f"{type(error).__name__}: {error}"[:200]


def _la_edad_de_jp(jp, ahora) -> float | None:
    """Horas desde la lectura buena de JP hasta la hora de la foto
    (negativa si la lectura es posterior), o None. Con `leido_en`; sin el,
    la `edad_horas` del lector (que la midio con la misma `ahora`). Sin la
    hora de la foto, None: nunca contra el reloj del sistema."""
    if ahora is None:
        return None
    leido = _hora(_dict(jp).get("leido_en"))
    if leido is not None:
        return (ahora - leido).total_seconds() / 3600.0
    return _num(_dict(jp).get("edad_horas"))


def el_adelanto_de_jp(status, *, jp=None, orden=None, catalogo=None, ahora=None,
                      ronda_en_juego=None) -> tuple:
    """
    (b) Los nuestros, los de `fichar` y las pujas vivas que JP da en duda,
    lesionados o sancionados mientras Biwenger aun los da ok (o
    apercibidos).

    `jp`: lo que devuelve `jornada_perfecta_mercado.leer_el_mercado`
    (`ok`, `leido_en`, `edad_horas`, `error`, `jugadores` {id: fila}).
    `orden`: la orden del gestor ya leida (None si no se pudo). Sus
    `fichar` solo cuentan si el bot la cumple a esta hora
    (`la_orden_no_vale`).

    LA EDAD DE LA LECTURA. Se mide contra la hora de la foto (`ahora`),
    nunca contra el reloj del sistema: sin ella no se mira JP. Vale de 0 a
    `HORAS_JP_VALIDA`; una lectura hasta `MINUTOS_JP_POR_DELANTE`
    posterior a la foto cuenta como de ahora (EL ADELANTO DE JP lee JP
    despues de fijarse la hora del panel, en la misma vuelta); mas
    posterior, no vale.

    Uno que JP da tocado y del que no hay ficha de Biwenger (ni nuestro, ni
    del mercado, ni del catalogo) o cuya ficha no trae estado no se da por
    «ok»: sale en una alarma «No se pudo mirar en Biwenger a quien JP da
    tocado». Revision del 12/12 (V3.1): esa alarma lleva sus ids en
    `datos["jugadores"]` (el libro del `desde` guarda solo las suyas), y
    uno del once con la ronda en juego no pide nada: si todos los de la
    alarma son del once, sale como INFO con «el once no se toca» delante,
    como las demas del once; si hay otros, sigue en AVISO y dice que los
    del once se miran al acabar la ronda.

    Devuelve `(alarmas, motivo_jp o None, motivo_orden o None)`: un motivo
    es lo que no se pudo mirar. Pura; nunca lanza por su cuenta (el parte
    la envuelve).
    """
    motivo_orden = None if isinstance(orden, dict) else "no se pudo leer la orden"
    ahora = _hora(ahora)
    fichar = {} if la_orden_no_vale(orden, ahora) else los_de_fichar(orden)

    jp = _dict(jp)
    if not jp.get("ok"):
        error = str(jp.get("error") or "").strip()
        return [], ("no hay lectura de JP en la cache (la llena EL ADELANTO DE JP)"
                    + (f"; el ultimo intento: {error}" if error else "")), motivo_orden
    if ahora is None:
        return [], "sin la hora de la foto no se mide la edad de la lectura de JP", motivo_orden
    edad = _la_edad_de_jp(jp, ahora)
    if edad is None:
        return [], "la lectura de JP no dice su hora", motivo_orden
    if edad < -MINUTOS_JP_POR_DELANTE / 60.0:
        return [], (f"la lectura de JP es posterior a la hora de la foto (en "
                    f"{_coma(-edad * 60.0, 0)} min; se admiten {MINUTOS_JP_POR_DELANTE}, "
                    f"lo que tarda en montarse el panel)"), motivo_orden
    edad = max(edad, 0.0)
    if edad > HORAS_JP_VALIDA:
        return [], (f"la ultima lectura de JP es de hace {_coma(edad, 1)} h (tope "
                    f"{_coma(HORAS_JP_VALIDA, 0)} h)"), motivo_orden

    filas = _dict(jp.get("jugadores"))
    nuestros = los_nuestros(status)
    once = el_once(status)
    en_el_once = set(once["ids"]) if once["fuente"] else set()
    nombre_del_once = "el once guardado" if once["fuente"] == "guardado" else "el once recomendado"
    pujas = las_pujas_vivas(status)
    del_mercado = {}
    for f in _lista(_dict(_dict(status).get("acquisition")).get("targets")):
        pid = _int(_dict(f).get("id"))
        if pid is not None:
            del_mercado.setdefault(pid, _dict(f))

    salida = []
    sin_biwenger = []
    for pid in sorted(set(nuestros) | set(pujas) | set(fichar)):
        fila = _dict(filas.get(pid) or filas.get(str(pid)))
        estado_jp = str(fila.get("estado") or "").strip().lower()
        if estado_jp not in JP_TOCADO:
            continue
        ficha = nuestros.get(pid) or del_mercado.get(pid) or _ficha_del_catalogo(catalogo, pid)
        quien = fila.get("nombre") or _dict(fichar.get(pid)).get("nombre") or f"#{pid}"
        por_que = ("puja viva" if pid in pujas else "«fichar»" if pid in fichar else "nuestro")
        esta = pid in en_el_once
        quieto = esta and bool(ronda_en_juego)
        # (a) Del once, con la ronda en juego, y sin puja ni `fichar` (que
        # piden algo que no es el once): no pide nada hasta acabar la ronda.
        del_once_quieto = quieto and pid not in pujas and pid not in fichar
        en_el_once_ = ", en el once" if del_once_quieto else ""
        if not ficha:
            # Sin ninguna ficha de Biwenger no se puede decir «Biwenger aun
            # lo da ok»: se dice que no se pudo mirar (revision del 09/12;
            # antes se callaba).
            sin_biwenger.append((pid, f"{quien} ({por_que}{en_el_once_}, sin ficha)",
                                 del_once_quieto))
            continue
        ficha = {"id": pid, "name": fila.get("nombre") or _dict(fichar.get(pid)).get("nombre"),
                 **_dict(ficha)}
        estado_biw = el_estado(ficha, catalogo)
        if estado_biw is None:
            # Una ficha sin estado no es «ok» (antes se daba por ok y el
            # texto decia «Biwenger aun lo tiene ok» sin saberlo).
            sin_biwenger.append((pid, f"{quien} ({por_que}{en_el_once_}, sin estado)",
                                 del_once_quieto))
            continue
        if estado_biw not in SANOS:
            continue

        piden = []
        gravedad = AVISO
        if pid in pujas:
            piden.append(f"hay puja viva nuestra de {euros(pujas[pid])}: ¿se retira?")
            gravedad = URGENTE
        if pid in fichar:
            puja = fichar[pid].get("puja")
            piden.append("está en «fichar» de la orden del gestor"
                         + (f" (puja {euros(puja)})" if puja else "") + ": ¿se quita?")
            gravedad = URGENTE
        if esta and quieto:
            if gravedad == URGENTE:
                # Urgente por la puja o por `fichar`, no por el once.
                piden.append(f"está en {nombre_del_once}, pero el once no se toca "
                             f"({ronda_en_juego})")
            else:
                piden.append(f"está en {nombre_del_once}; se mira al acabar la ronda")
                gravedad = INFO
        elif esta:
            piden.append(f"está en {nombre_del_once}: ¿se mantiene o entra otro?")
            gravedad = URGENTE
        elif pid in nuestros:
            piden.append("no está en el once")

        desc = " ".join(str(fila.get("desc") or "").split())[:80]
        nota = f" («{desc}»)" if desc and desc.lower() not in ("disponible", "apercibido") else ""
        biw_en_llano = ESTADO_EN_LLANO.get(estado_biw, estado_biw)
        pide = "; ".join(piden)
        texto = ((_en_juego(ronda_en_juego) if quieto and gravedad == INFO else "")
                 + f"Jornada Perfecta da a {_quien(ficha)} {JP_EN_LLANO[estado_jp]}{nota} y "
                 f"Biwenger aún lo tiene {biw_en_llano}: {pide}" + ("" if pide.endswith("?") else "."))
        ambitos = ([x for x, si in (("once", esta), ("plantilla", pid in nuestros),
                                    ("puja viva", pid in pujas), ("fichar", pid in fichar)) if si])
        salida.append(_alarma(
            ADELANTO, gravedad, texto, jugador_id=pid, nombre=ficha.get("name"),
            datos={"estado_jp": estado_jp, "desc_jp": desc or None, "estado_biwenger": estado_biw,
                   "ambitos": ambitos, "en_el_once": esta, "jp_leido_en": jp.get("leido_en"),
                   "puja_viva": pujas.get(pid), "fichar_puja": _dict(fichar.get(pid)).get("puja"),
                   **({"ronda_en_juego": ronda_en_juego} if quieto else {})}))
    if sin_biwenger:
        salida.append(_los_que_no_se_miraron_en_biwenger(sin_biwenger, ronda_en_juego))
    return salida, None, motivo_orden


# La consecuencia de «No se pudo mirar en Biwenger a quien JP da tocado»
# cuando todos son del once y la ronda esta en juego: la de siempre sin
# «hay que mirarlo a mano», que con «el once no se toca» delante se
# contradice (V3.1).
SIN_BIWENGER_EN_JUEGO = "De ellos no se sabe si Biwenger aún los da ok."


def _los_que_no_se_miraron_en_biwenger(sin_biwenger, ronda_en_juego) -> dict:
    """(b) La alarma «No se pudo mirar en Biwenger a quien JP da tocado»
    de `sin_biwenger` ([(id, en llano, del once con la ronda en juego)]).

    Revision del 12/12 (V3.1):
        - `datos["jugadores"]`: los ids, para que el libro del `desde`
          guarde solo sus `jp_lo_da_tocado` y no las de toda la seccion;
        - (a) si TODOS son del once y la ronda esta en juego (o la veda),
          INFO con «el once no se toca» delante y sin «hay que mirarlo a
          mano» (no se puede hacer nada hasta acabar la ronda: «Se mira al
          acabar la ronda.»). Si hay alguno mas (una puja viva, uno de
          `fichar`, uno fuera del once), AVISO como siempre, y dice que
          los del once se miran al acabar la ronda.
    Sin ronda en juego, la alarma de siempre con los ids en `datos`."""
    ids = [pid for pid, _, _ in sin_biwenger]
    quietos = [pid for pid, _, del_once_quieto in sin_biwenger if del_once_quieto]
    motivo = "; ".join(texto for _, texto, _ in sin_biwenger)
    datos = {"jugadores": ids}
    if not quietos:
        return no_mirado(JP_SIN_BIWENGER, motivo, datos=datos)
    datos.update({"en_el_once": quietos, "ronda_en_juego": ronda_en_juego})
    if len(quietos) == len(ids):
        return no_mirado(JP_SIN_BIWENGER, motivo, INFO, antes=_en_juego(ronda_en_juego),
                         consecuencia=SIN_BIWENGER_EN_JUEGO, despues=SE_MIRA_AL_ACABAR,
                         datos=datos)
    return no_mirado(JP_SIN_BIWENGER, motivo, datos=datos,
                     despues=f"Los del once no se tocan ({ronda_en_juego}): se miran al acabar "
                             f"la ronda.")


def _ordenar(alarmas) -> list:
    alarmas.sort(key=lambda a: (GRAVEDADES.get(a.get("gravedad"), 3),
                                ORDEN.index(a["tipo"]) if a.get("tipo") in ORDEN else 99,
                                str(a.get("nombre") or "")))
    return alarmas


def _el_resumen(alarmas, sin_mirar, momento, ronda, ok=True) -> dict:
    alarmas = _ordenar(alarmas)
    return {"ok": ok, "version": VERSION_CON_ARREGLOS, "at": _iso(momento),
            "n": len(alarmas),
            "urgentes": sum(1 for a in alarmas if a.get("gravedad") == URGENTE),
            "avisos": sum(1 for a in alarmas if a.get("gravedad") == AVISO),
            "infos": sum(1 for a in alarmas if a.get("gravedad") == INFO),
            "ronda_en_juego": ronda,
            "alarmas": alarmas, "sin_mirar": sin_mirar}


def el_parte_que_no_se_pudo_mirar(motivo, que="todo") -> dict:
    """(c) El parte de cuando no se pudo hacer nada: una alarma URGENTE
    «No se pudo mirar las alarmas», nunca una lista vacia. Nunca lanza."""
    try:
        a = no_mirado(que, motivo, URGENTE)
        return {**_el_resumen([a], [str(motivo)[:300]], None, None, ok=False)}
    except Exception:                               # noqa: BLE001
        return {"ok": False, "version": VERSION_CON_ARREGLOS, "at": None, "n": 1, "urgentes": 1,
                "avisos": 0, "infos": 0, "ronda_en_juego": None,
                "alarmas": [{"tipo": NO_MIRADO, "gravedad": URGENTE, "jugador_id": None,
                             "nombre": None, "texto": "No se pudo mirar las alarmas.",
                             "desde": None, "clave": f"{NO_MIRADO}:todo",
                             "datos": {"seccion": "todo"}}],
                "sin_mirar": ["no se pudo mirar las alarmas"]}


def con_una_alarma_mas(parte, alarma) -> dict:
    """El parte con una alarma mas (p. ej. el libro del `desde` que no se
    pudo guardar), recontado y ordenado. Nunca lanza."""
    try:
        p = dict(_dict(parte))
        alarmas = [a for a in _lista(p.get("alarmas")) if isinstance(a, dict)]
        alarma = dict(alarma)
        if not alarma.get("desde"):
            alarma["desde"] = p.get("at")
        alarmas = _ordenar(alarmas + [alarma])
        p.update({"alarmas": alarmas, "n": len(alarmas),
                  "urgentes": sum(1 for a in alarmas if a.get("gravedad") == URGENTE),
                  "avisos": sum(1 for a in alarmas if a.get("gravedad") == AVISO),
                  "infos": sum(1 for a in alarmas if a.get("gravedad") == INFO)})
        return p
    except Exception:                               # noqa: BLE001
        return parte


def _el_parte_con_arreglos(status, *, catalogo, calendario, ahora, previas, jp, orden,
                           motivos) -> dict:
    """`el_parte` con los arreglos de la V3 (ver la cabecera). Nunca lanza."""
    sin_mirar = []
    alarmas = []
    momento = None
    motivos = {str(k): v for k, v in motivos.items()} if isinstance(motivos, dict) else {}
    try:
        if not isinstance(status, dict):
            return {**_el_resumen([no_mirado("foto", "no llega o no es un JSON con piezas", URGENTE)],
                                  ["sin status"], None, None, ok=False)}
        momento = la_hora_de_la_foto(status, ahora)
        if momento is None:
            sin_mirar.append("sin la hora de la foto: `desde` y la caja no se miden")
            alarmas.append(no_mirado("hora", "la foto no trae `meta.generated_at` y no se pasó otra"))

        # (a) La ronda en juego.
        ronda, motivo = la_ronda_en_juego(calendario, momento)
        if motivo and momento is not None:
            alarmas.append(no_mirado("calendario", motivos.pop("calendario", None) or motivo))
        motivos.pop("calendario", None)

        # (c) Lo que la foto no trae.
        if not los_nuestros(status):
            alarmas.append(no_mirado("plantilla", "la foto no trae `roster.players` ni el once"))
        elif el_once(status)["fuente"] is None:
            alarmas.append(no_mirado("once", "la foto no trae ni el once guardado ni el recomendado"))

        try:
            alarmas += los_jugadores(status, catalogo=catalogo, ahora=momento, ronda_en_juego=ronda)
        except Exception as error:                  # noqa: BLE001
            sin_mirar.append(f"jugadores: {type(error).__name__}")
            alarmas.append(no_mirado("jugadores", f"falló la comprobación ({type(error).__name__})"))
        try:
            alarmas += las_pujas(status, catalogo=catalogo)
        except Exception as error:                  # noqa: BLE001
            sin_mirar.append(f"pujas: {type(error).__name__}")
            alarmas.append(no_mirado("pujas", f"falló la comprobación ({type(error).__name__})"))
        try:
            de_caja, nota = la_caja_justa(status, calendario=calendario, ahora=momento)
            alarmas += de_caja
            if nota:
                sin_mirar.append(f"caja: {nota}")
                if momento is not None:
                    alarmas.append(no_mirado("caja", nota))
        except Exception as error:                  # noqa: BLE001
            sin_mirar.append(f"caja: {type(error).__name__}")
            alarmas.append(no_mirado("caja", f"falló la comprobación ({type(error).__name__})"))
        abiertas = []
        try:
            de_plantilla, abiertas = la_plantilla(status, catalogo=catalogo)
            alarmas += de_plantilla
        except Exception as error:                  # noqa: BLE001
            sin_mirar.append(f"plantilla: {type(error).__name__}")
            alarmas.append(no_mirado("plantilla", f"falló la comprobación ({type(error).__name__})"))
        try:
            de_mercado, nota, falta = _los_candidatos(status, catalogo=catalogo,
                                                      lineas_abiertas=abiertas)
            alarmas += de_mercado
            if nota:
                sin_mirar.append(f"mercado: {nota}")
            if falta.get("sin_mercado"):
                alarmas.append(no_mirado("mercado", "la foto no lo trae"))
            elif falta.get("por_mirar"):
                alarmas.append(no_mirado("fitness", "falta su `fitness` (del catálogo público): "
                                         + "; ".join(falta["por_mirar"])))
        except Exception as error:                  # noqa: BLE001
            sin_mirar.append(f"mercado: {type(error).__name__}")
            alarmas.append(no_mirado("mercado", f"falló la comprobación ({type(error).__name__})"))

        # (b) El adelanto de JP.
        try:
            de_jp, motivo_jp, motivo_orden = el_adelanto_de_jp(
                status, jp=jp, orden=orden, catalogo=catalogo, ahora=momento,
                ronda_en_juego=ronda)
            alarmas += de_jp
            # Una orden que el bot ya no cumple (caducada...): sus `fichar`
            # no se miran. No es un fallo: va en las notas, no en alarmas,
            # y solo si tiene alguno.
            no_vale = (la_orden_no_vale(orden, momento)
                       if isinstance(orden, dict) and los_de_fichar(orden) else None)
            if no_vale and momento is not None:
                sin_mirar.append(f"orden: el bot no la cumple ({no_vale}): sus «fichar» "
                                 "no se miran en JP")
            if motivo_jp or motivos.get("jp"):
                alarmas.append(no_mirado("jp", motivos.get("jp") or motivo_jp))
            if motivo_orden or motivos.get("orden"):
                alarmas.append(no_mirado("orden", motivos.get("orden") or motivo_orden))
        except Exception as error:                  # noqa: BLE001
            sin_mirar.append(f"jp: {type(error).__name__}")
            alarmas.append(no_mirado("jp", f"falló la comprobación ({type(error).__name__})"))
        motivos.pop("jp", None)
        motivos.pop("orden", None)

        # Lo demas que quien llama no pudo leer (el libro del `desde`...).
        for seccion in sorted(motivos):
            if motivos[seccion]:
                alarmas.append(no_mirado(seccion, motivos[seccion]))

        alarmas = _con_desde(alarmas, previas, momento)
        return _el_resumen(alarmas, sin_mirar, momento, ronda)
    except Exception as error:                      # noqa: BLE001
        parte = el_parte_que_no_se_pudo_mirar(f"{type(error).__name__}: {error}")
        parte["sin_mirar"] = sin_mirar + parte["sin_mirar"]
        return parte


# ============================================================
# TODO JUNTO
# ============================================================

def _con_desde(alarmas, previas, ahora) -> list:
    """Lo que no trae `desde` lo hereda de la misma alarma en la foto
    anterior; si no estaba, la hora de esta foto."""
    antes = {}
    for a in _lista(previas):
        a = _dict(a)
        if a.get("clave") and a.get("desde"):
            antes[a["clave"]] = a["desde"]
    for a in alarmas:
        if not a.get("desde"):
            a["desde"] = antes.get(a["clave"]) or _iso(ahora)
    return alarmas


def el_parte(status, *, catalogo=None, calendario=None, ahora=None, previas=None,
             arreglos=False, jp=None, orden=None, motivos=None) -> dict:
    """
    Las alarmas de una foto:

        {"ok", "version", "at", "n", "urgentes", "avisos", "alarmas": [...],
         "sin_mirar": [motivo, ...]}

    `status`: el status.json (o un dict con sus piezas: meta, roster,
    lineup, solvency_clock, exposure, acquisition, pujas_del_dueno,
    summary). `catalogo`: el catalogo publico de Biwenger (la respuesta
    entera o `data.players`), para `fitness` y el estado mas reciente.
    `calendario`: el de LaLiga (`data/calendar/laliga_calendar.json`).
    `ahora`: la hora de referencia (si no, `meta.generated_at`).
    `previas`: las alarmas de la foto anterior, para `desde`.

    `arreglos` (V3): los cuatro arreglos de la cabecera. El parte trae
    ademas `infos` y `ronda_en_juego`, y `version` 2. Solo entonces
    cuentan `jp` (la lectura de `jornada_perfecta_mercado.leer_el_mercado`),
    `orden` (la orden del gestor ya leida; None = no se pudo) y `motivos`
    ({seccion: motivo} de lo que quien llama no pudo leer: «calendario»,
    «jp», «orden», «libro_del_desde»). Sin `arreglos`, lo de la V2.

    Pura y nunca lanza.
    """
    if arreglos:
        return _el_parte_con_arreglos(status, catalogo=catalogo, calendario=calendario,
                                      ahora=ahora, previas=previas, jp=jp, orden=orden,
                                      motivos=motivos)
    sin_mirar = []
    alarmas = []
    try:
        if not isinstance(status, dict):
            return {"ok": False, "version": VERSION, "at": None, "n": 0, "urgentes": 0,
                    "avisos": 0, "alarmas": [], "sin_mirar": ["sin status"]}
        momento = la_hora_de_la_foto(status, ahora)
        if momento is None:
            sin_mirar.append("sin la hora de la foto: `desde` y la caja no se miden")

        try:
            alarmas += los_jugadores(status, catalogo=catalogo, ahora=momento)
        except Exception as error:                  # noqa: BLE001
            sin_mirar.append(f"jugadores: {type(error).__name__}")
        try:
            alarmas += las_pujas(status, catalogo=catalogo)
        except Exception as error:                  # noqa: BLE001
            sin_mirar.append(f"pujas: {type(error).__name__}")
        try:
            de_caja, nota = la_caja_justa(status, calendario=calendario, ahora=momento)
            alarmas += de_caja
            if nota:
                sin_mirar.append(f"caja: {nota}")
        except Exception as error:                  # noqa: BLE001
            sin_mirar.append(f"caja: {type(error).__name__}")
        abiertas = []
        try:
            de_plantilla, abiertas = la_plantilla(status, catalogo=catalogo)
            alarmas += de_plantilla
        except Exception as error:                  # noqa: BLE001
            sin_mirar.append(f"plantilla: {type(error).__name__}")
        try:
            de_mercado, nota = los_candidatos(status, catalogo=catalogo, lineas_abiertas=abiertas)
            alarmas += de_mercado
            if nota:
                sin_mirar.append(f"mercado: {nota}")
        except Exception as error:                  # noqa: BLE001
            sin_mirar.append(f"mercado: {type(error).__name__}")

        alarmas = _con_desde(alarmas, previas, momento)
        alarmas.sort(key=lambda a: (0 if a["gravedad"] == URGENTE else 1,
                                    ORDEN.index(a["tipo"]) if a["tipo"] in ORDEN else 99,
                                    str(a.get("nombre") or "")))
        urgentes = sum(1 for a in alarmas if a["gravedad"] == URGENTE)
        return {"ok": True, "version": VERSION, "at": _iso(momento), "n": len(alarmas),
                "urgentes": urgentes, "avisos": len(alarmas) - urgentes,
                "alarmas": alarmas, "sin_mirar": sin_mirar}
    except Exception as error:                      # noqa: BLE001
        return {"ok": False, "version": VERSION, "at": None, "n": 0, "urgentes": 0, "avisos": 0,
                "alarmas": [], "sin_mirar": sin_mirar + [f"{type(error).__name__}: {error}"]}


def las_alarmas(status, **kwargs) -> list:
    """Solo la lista de `el_parte`. Nunca lanza."""
    try:
        return list(el_parte(status, **kwargs).get("alarmas") or [])
    except Exception:                               # noqa: BLE001
        return []


def en_texto(parte) -> str:
    """El parte en lineas para la consola. Nunca lanza."""
    try:
        p = _dict(parte)
        # Las INFO solo existen con los arreglos de la V3 (`infos`).
        infos = f", {p.get('infos', 0)} info" if "infos" in p else ""
        lineas = [f"LAS ALARMAS ({cuando(p.get('at'))}): {p.get('urgentes', 0)} urgente(s), "
                  f"{p.get('avisos', 0)} aviso(s){infos}."]
        if p.get("ronda_en_juego"):
            lineas.append(f"  {_en_juego(p.get('ronda_en_juego')).strip()}")
        for a in _lista(p.get("alarmas")):
            lineas.append(f"  [{str(a.get('gravedad') or '').upper()}] {a.get('texto')}"
                          + (f"  (desde {a.get('desde')})" if a.get("desde") else ""))
        if not _lista(p.get("alarmas")):
            lineas.append("  Ninguna.")
        for nota in _lista(p.get("sin_mirar")):
            lineas.append(f"  Sin mirar: {nota}")
        return "\n".join(lineas)
    except Exception as error:                      # noqa: BLE001
        return f"LAS ALARMAS: no se pudieron escribir ({type(error).__name__})"


# ============================================================
# (d) EL LIBRO DEL `desde` (V3). LO UNICO DE AQUI QUE TOCA EL DISCO.
# ============================================================
#
#     data/telemetry/las_alarmas_desde.json:
#
#         {"v": 1, "alarmas": {clave: {"desde", "tipo", "jugador_id", "nombre"}}}
#
#     Solo las alarmas activas. No lleva la hora de la vuelta, a proposito:
#     si no cambia ninguna alarma, el fichero no cambia y el guardado de la
#     vuelta no hace commit. Lo lee y lo escribe `dashboard_state`, SOLO con
#     `BORDALAS_LAS_ALARMAS` puesto; `scripts/las_alarmas.py` solo lo lee.

VERSION_DEL_LIBRO = 1


def leer_el_libro_del_desde(ruta=None) -> tuple:
    """`(libro o None, error o None)`. Sin fichero, `(None, None)`: es la
    primera vuelta. Un fichero que no se puede leer o sin la forma del
    libro, `(None, motivo)`. Nunca lanza."""
    try:
        ruta = Path(ruta or LIBRO_DEL_DESDE)
        if not ruta.exists():
            return None, None
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        if not isinstance(datos, dict) or not isinstance(datos.get("alarmas"), dict):
            return None, f"{ruta.as_posix()} no tiene la forma del libro"
        return datos, None
    except Exception as error:                      # noqa: BLE001
        return None, f"{type(error).__name__}: {error}"[:200]


def las_previas_del_libro(libro) -> list:
    """Las entradas del libro como `previas` de `el_parte`:
    [{"clave", "desde"}]. Nunca lanza."""
    try:
        return [{"clave": clave, "desde": _dict(entrada).get("desde")}
                for clave, entrada in sorted(_dict(_dict(libro).get("alarmas")).items())
                if _dict(entrada).get("desde")]
    except Exception:                               # noqa: BLE001
        return []


def el_libro_del_desde(anterior, parte) -> dict:
    """
    El libro nuevo: las alarmas activas del parte, con su `desde`, y las
    del libro anterior de una comprobacion que esta vuelta no se pudo hacer
    (lo que no se mira no se olvida: si se olvidara, al volver a mirarlo
    el `desde` saldria con la hora de esa vuelta). Si no se pudo mirar
    nada (la foto o todo), se queda entero. Pura; nunca lanza.

    «No se pudo mirar en Biwenger a quien JP da tocado» (V3.1, revision
    del 12/12) no se lleva la seccion «jp» entera: solo se quedan las
    `jp_lo_da_tocado` de los ids de su `datos["jugadores"]`, los que esta
    vuelta no se pudieron mirar. Los demas si se miraron: si ya no estan
    tocados, salen del libro, y si vuelven, con un `desde` nuevo.
    """
    try:
        antes = {str(k): dict(v) for k, v in _dict(_dict(anterior).get("alarmas")).items()
                 if isinstance(v, dict)}
        alarmas = [a for a in _lista(_dict(parte).get("alarmas")) if isinstance(a, dict)]
        caidas = set()
        sin_mirar_en_biwenger = set()
        for a in alarmas:
            if a.get("tipo") == NO_MIRADO:
                datos = _dict(a.get("datos"))
                seccion = datos.get("seccion")
                caidas.add(seccion)
                caidas.update(ARRASTRA.get(seccion, ()))
                if seccion == JP_SIN_BIWENGER:
                    for pid in _lista(datos.get("jugadores")):
                        if _int(pid) is not None:
                            sin_mirar_en_biwenger.add(f"{ADELANTO}:{_int(pid)}")
        nuevo = {}
        if caidas & {"todo", "foto"}:
            nuevo.update(antes)
        else:
            for clave, entrada in antes.items():
                if (SECCION_DE.get(entrada.get("tipo")) in caidas
                        or clave in sin_mirar_en_biwenger):
                    nuevo[clave] = entrada
        for a in alarmas:
            if a.get("clave"):
                nuevo[str(a["clave"])] = {"desde": a.get("desde"), "tipo": a.get("tipo"),
                                          "jugador_id": a.get("jugador_id"),
                                          "nombre": a.get("nombre")}
        return {"v": VERSION_DEL_LIBRO, "alarmas": dict(sorted(nuevo.items()))}
    except Exception:                               # noqa: BLE001
        return {"v": VERSION_DEL_LIBRO, "alarmas": _dict(_dict(anterior).get("alarmas"))}


def guardar_el_libro_del_desde(libro, ruta=None, anterior=None) -> tuple:
    """
    Escribe el libro si cambia respecto a `anterior` (el leido al empezar).
    Devuelve `(escrito, error o None)`. Escritura atomica: un `.tmp` que se
    renombra. Nunca lanza. Lo llama SOLO `dashboard_state` con el
    interruptor puesto.
    """
    try:
        if (isinstance(anterior, dict)
                and _dict(anterior).get("alarmas") == _dict(libro).get("alarmas")
                and _dict(anterior).get("v") == _dict(libro).get("v")):
            return False, None
        ruta = Path(ruta or LIBRO_DEL_DESDE)
        ruta.parent.mkdir(parents=True, exist_ok=True)
        temporal = ruta.with_suffix(".json.tmp")
        temporal.write_text(
            json.dumps(libro, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
            encoding="utf-8")
        temporal.replace(ruta)
        return True, None
    except Exception as error:                      # noqa: BLE001
        return False, f"{type(error).__name__}: {error}"[:200]
