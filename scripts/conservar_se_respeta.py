"""
LA MEDIDA DE CONSERVAR SE RESPETA (23/12/2026, V5; rehecha fecha a fecha)

QUE MIDE

    Lo que CONSERVAR SE RESPETA encendido (`src/analysis/conservar_se_respeta.py`)
    habria cambiado en los ultimos dias, FECHA A FECHA: cada cosa se mira con
    la orden del gestor VIGENTE ese dia y con los jugadores que eran nuestros
    entonces (tambien los que ya se vendieron).

    1. LAS PUBLICACIONES de nuestros jugadores
       (`data/intelligence/libro_de_publicacion.jsonl`, todas sus filas: el
       libro solo apunta a jugadores nuestros) de un jugador que ENTONCES era
       conservado (`conservar`, `proteger` o `fichar` de la orden de ese dia,
       como `la_orden_del_gestor.conservados()`).
    2. LAS VENTAS de los que entonces estaban en `conservar`: quien las hizo
       y si encendido habrian salido (la orden y el cierre, para llegar a 0,
       tienen permiso).
    3. LAS OFERTAS DEL COMPUTER por un conservado de entonces
       (`data/solvency/censo_de_ofertas.jsonl`): lo que main ya frenaba (el
       motor viejo y el parte ya saltaban a los conservados) y lo nuevo (la
       ronda, si estaba en su libro; el cierre, que encendido solo vende a
       un conservado para llegar a 0). Solo se mira el dia fuera de
       `proteger` (`proteger` ya frenaba a todos). Los chollos no tienen
       historia de su libro en el repositorio: no se miran.
    4. LOS CONSERVADOS EN VENTA AHORA (la ultima vez que se vio el mercado):
       el paso 2 de AL ENCENDERLO (`src/analysis/conservar_se_respeta.py`).

    No mide aceptaciones de verdad: no hay en el repositorio un libro de lo
    que acepto cada escritor (el embudo, `data/trading/escrituras.jsonl`, lo
    apunta con LA VUELTA CON TURNO puesta; si esta, se usa).

LA ORDEN DE CADA FECHA

    Del historial de git de `config/la_orden_del_gestor.json` que se ve desde
    HEAD (`git log --full-history`, solo local, sin red): para cada fecha, la
    ultima version anterior. El clon es superficial: una version sin padre
    visible tiene un HUECO antes (pudo haber cambios que no se ven). Una
    fecha dentro de un hueco usa la version de antes, y es DUDOSA si la de
    despues dice otra cosa de ese jugador. Si el jugador ENTRA en la version
    de despues con un `por_que` que empieza por la fecha ("20/12: ..."), esa
    fecha decide (`resuelta`): asi, Ciss, Guido e Isi son conservados desde
    el 20/12, no desde el 21/12 de la version. Sin version anterior:
    SIN_ORDEN, no cuenta.

QUIEN PUBLICO

    El libro de publicacion no lo dice. Se atribuye SOLO con un libro que lo
    diga: el embudo (`origen` de `list_player_for_sale`) o el plan del cierre
    (`--plan-del-cierre`, el `el_cierre.json` del artefacto de una vuelta).
    Si no, TRES CUBOS SIN ATRIBUIR:

        EN_LA_VENTANA_DEL_CIERRE  a menos de 64 h del inicio de una jornada y
                                  sin jornada en juego: pudo ser el cierre
                                  (encendido pasa) u otro (frenada)
        DEL_LIBRO_DE_LA_RONDA     fuera de esa ventana, y la ronda habia pujado
                                  por el antes (`libro_de_la_ronda.jsonl`,
                                  freno PUJA): lo mas probable, su salida
        OTRA                      el resto: la liquidez del motor viejo, la
                                  orden, el parte o una mano

    Las jornadas salen de `data/calendar/calendar_changes.jsonl`: el bloque
    principal de cada jornada de LaLiga (inicio, el primer partido; fin, el
    ultimo mas 2 h). Es una aproximacion de la ventana del cierre, no la del
    cierre (que mira las rondas de Biwenger). Que la orden tuviera al jugador
    en `vender_si_ficha` o en `viajes` se dice aparte: pudo publicarlo ella
    (encendido pasa).

USO

    python scripts/conservar_se_respeta.py [--dias 30] [--plan-del-cierre RUTA]

    Solo lee. Ni red, ni escrituras, ni `data/`.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys

from datetime import datetime, timedelta, timezone
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

ORDEN_RELATIVA = "config/la_orden_del_gestor.json"
ORDEN = RAIZ / ORDEN_RELATIVA
MARCADOR = RAIZ / "data" / "intelligence" / "marcador.json"
PUBLICACIONES = RAIZ / "data" / "intelligence" / "libro_de_publicacion.jsonl"
LIBRO_DE_LA_RONDA = RAIZ / "data" / "trading" / "libro_de_la_ronda.jsonl"
CENSO = RAIZ / "data" / "solvency" / "censo_de_ofertas.jsonl"
CALENDARIO = RAIZ / "data" / "calendar" / "calendar_changes.jsonl"
ESCRITURAS = RAIZ / "data" / "trading" / "escrituras.jsonl"

# Los tres cubos sin atribuir.
VENTANA = "EN_LA_VENTANA_DEL_CIERRE"
DE_LA_RONDA = "DEL_LIBRO_DE_LA_RONDA"
OTRA = "OTRA"

# Quien, cuando un libro lo dice.
EL_CIERRE = "EL_CIERRE"
LA_ORDEN = "LA_ORDEN"
LA_RONDA = "LA_RONDA"
LOS_CHOLLOS = "LOS_CHOLLOS"
CON_PERMISO = frozenset({EL_CIERRE, LA_ORDEN})

# Encendido, que habria pasado con cada publicacion.
SIN_ORDEN = "SIN_ORDEN"
NO_ERA = "NO_ERA_CONSERVADO"
YA_PROTEGER = "YA_LA_FRENABA_PROTEGER"
PASA = "PASA"                       # un libro dice que fue el cierre o la orden
FRENADA = "FRENADA"                 # un libro dice que fue otro
PROBABLE = "FRENADA_PROBABLE"       # sin libro, del libro de la ronda
NO_SE_SABE = "NO_SE_SABE"           # sin libro: pudo ser el cierre o la orden

# La ventana del cierre (`el_cierre_de_la_jornada.HORAS_CIERRE`).
HORAS_CIERRE = 64
# Lo que dura un partido, para el fin de la jornada.
HORAS_DE_PARTIDO = 2
# El bloque principal de una jornada: los partidos a menos de esto de la
# mediana (fuera, aplazados o adelantados).
DIAS_DEL_BLOQUE = 4
# Una escritura del embudo o un plan del cierre casa con una fila del libro
# de publicacion si es de hasta esto antes (o 5 minutos despues).
MINUTOS_DE_CASAR = 75
# Lo que se da por "en venta ahora": visto hasta esto antes de la ultima vez
# que se miro el mercado.
MINUTOS_DE_AHORA = 90


# ============================================================
# AYUDAS
# ============================================================

def _int(x):
    try:
        if x is None or isinstance(x, bool):
            return None
        v = int(x)
        return v if v > 0 else None
    except (TypeError, ValueError, OverflowError):
        return None


def _cuando(texto):
    """Un texto ISO como datetime en UTC (sin zona, UTC); None si no lo es."""
    try:
        t = datetime.fromisoformat(str(texto).replace("Z", "+00:00"))
        return t.replace(tzinfo=timezone.utc) if t.tzinfo is None else t.astimezone(timezone.utc)
    except (TypeError, ValueError):
        return None


def _jsonl(ruta) -> list:
    filas = []
    try:
        for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
            try:
                fila = json.loads(linea)
            except ValueError:
                continue
            if isinstance(fila, dict):
                filas.append(fila)
    except OSError:
        pass
    return filas


def _json(ruta):
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _entradas(xs) -> list:
    return [x for x in (xs or []) if isinstance(x, dict)] if isinstance(xs, list) else []


def _fecha_del_por_que(entrada, referencia):
    """La fecha con la que empieza el `por_que` de una entrada de la orden
    ("20/12: ..."), en el año de `referencia` (o el anterior si saldria
    despues); None si no empieza por una fecha."""
    try:
        m = re.match(r"\s*(\d{1,2})/(\d{1,2})\b", str((entrada or {}).get("por_que") or ""))
        ref = _cuando(referencia)
        if not m or ref is None:
            return None
        fecha = datetime(ref.year, int(m.group(2)), int(m.group(1)), tzinfo=timezone.utc)
        if fecha.date() > ref.date():
            fecha = fecha.replace(year=ref.year - 1)
        return fecha
    except (TypeError, ValueError):
        return None


def los_de(orden) -> dict:
    """De una orden: `conservar`, `protegidos` (`proteger` y `fichar`),
    `conservados` (los tres, `la_orden_del_gestor.conservados()`), `para_vender`
    (`vender_si_ficha` y `viajes`) y sus nombres. Nunca lanza."""
    orden = orden if isinstance(orden, dict) else {}
    nombres = {}

    def ids(xs):
        salida = set()
        for x in _entradas(xs):
            pid = _int(x.get("player_id"))
            if pid is not None:
                salida.add(pid)
                if x.get("nombre"):
                    nombres.setdefault(pid, str(x["nombre"]))
        return salida

    conservar = ids(orden.get("conservar"))
    protegidos = ids(orden.get("proteger")) | ids(orden.get("fichar"))
    vsf = orden.get("vender_si_ficha") if isinstance(orden.get("vender_si_ficha"), dict) else {}
    viajes = orden.get("viajes") if isinstance(orden.get("viajes"), dict) else {}
    return {"conservar": conservar, "protegidos": protegidos,
            "conservados": conservar | protegidos,
            "vender_si_ficha": ids(vsf.get("jugadores")),
            "viajes": ids(viajes.get("candidatos")), "nombres": nombres}


# ============================================================
# LA ORDEN DE CADA FECHA
# ============================================================

def las_ordenes(raiz=RAIZ) -> list:
    """Las versiones de la orden que se ven desde HEAD, de la mas vieja a la
    mas nueva: `{"commit", "at", "hueco_antes", "asunto", "orden"}`.
    `hueco_antes`: la version no tiene padre visible (clon superficial).
    Solo git local. Nunca lanza: sin git, []."""
    try:
        salida = subprocess.run(
            ["git", "log", "--full-history", "--format=%H%x09%cI%x09%P%x09%s", "HEAD",
             "--", ORDEN_RELATIVA],
            cwd=str(raiz), capture_output=True, text=True, timeout=60, check=True).stdout
    except Exception:                               # noqa: BLE001
        return []
    versiones = []
    for linea in salida.splitlines():
        partes = linea.split("\t")
        if len(partes) < 4:
            continue
        commit, at, padres, asunto = partes[0], partes[1], partes[2], "\t".join(partes[3:])
        try:
            texto = subprocess.run(["git", "show", f"{commit}:{ORDEN_RELATIVA}"],
                                   cwd=str(raiz), capture_output=True, text=True,
                                   timeout=60, check=True).stdout
            orden = json.loads(texto)
        except Exception:                           # noqa: BLE001
            continue
        if not isinstance(orden, dict) or _cuando(at) is None:
            continue
        versiones.append({"commit": commit[:8], "at": _cuando(at).isoformat(),
                          "hueco_antes": not padres.strip(), "asunto": asunto,
                          "orden": orden})
    return sorted(versiones, key=lambda v: v["at"])


def _vecinas(versiones, t):
    """(la ultima version con `at` <= t, la primera despues) o None."""
    antes = despues = None
    for v in versiones:
        if v["at"] <= t:
            antes = v
        elif despues is None:
            despues = v
    return antes, despues


def la_orden_de(versiones, cuando, pid) -> dict:
    """Lo que la orden vigente en `cuando` decia de `pid`: `commit`, `de`
    (cuando se escribio), `era_conservado`, `en_proteger`, `para_vender`
    (`vender_si_ficha` o `viajes`) y `dudosa` (dentro de un hueco y la
    version de despues dice otra cosa). Sin version anterior, `commit`
    None."""
    t = _cuando(cuando)
    if t is None:
        return {"commit": None}
    antes, despues = _vecinas(versiones, t.isoformat())
    if antes is None:
        return {"commit": None}
    de = los_de(antes["orden"])
    salida = {"commit": antes["commit"], "de": antes["at"],
              "era_conservado": pid in de["conservados"],
              "en_conservar": pid in de["conservar"],
              "en_proteger": pid in de["protegidos"],
              "para_vender": pid in de["vender_si_ficha"] | de["viajes"],
              "dudosa": False, "resuelta": None}
    if despues is not None and despues.get("hueco_antes"):
        luego = los_de(despues["orden"])
        cambia_conservado = (pid in luego["conservados"]) != salida["era_conservado"]
        cambia_proteger = (pid in luego["protegidos"]) != salida["en_proteger"]
        salida["dudosa"] = cambia_conservado or cambia_proteger
        # Entra en `conservar` en la version de despues con la fecha en su
        # `por_que`: esa fecha decide si ya era conservado.
        if (cambia_conservado and not cambia_proteger and not salida["era_conservado"]
                and pid in luego["conservar"]):
            entrada = next((x for x in _entradas(despues["orden"].get("conservar"))
                            if _int(x.get("player_id")) == pid), None)
            fecha = _fecha_del_por_que(entrada, despues["at"])
            if fecha is not None:
                salida.update(era_conservado=t.date() >= fecha.date(), en_conservar=
                              t.date() >= fecha.date(), dudosa=False,
                              resuelta=f"por_que de {despues['commit']}: {fecha.date()}")
    return salida


# ============================================================
# LAS JORNADAS (la ventana del cierre, aproximada)
# ============================================================

def las_jornadas(cambios) -> list:
    """`[{"jornada", "inicio", "fin"}]` (UTC, ISO) del calendario de cambios:
    la ultima hora de cada partido; el bloque principal de cada jornada (los
    partidos a menos de `DIAS_DEL_BLOQUE` de la mediana), del primero al
    ultimo mas `HORAS_DE_PARTIDO`. Nunca lanza."""
    partidos = {}
    try:
        for fila in sorted(_entradas(cambios), key=lambda f: str(f.get("detected_at") or "")):
            if fila.get("type") not in ("MATCH_ADDED", "KICKOFF_CHANGED"):
                continue
            t = _cuando(fila.get("new_kickoff"))
            jornada = _int(fila.get("matchday"))
            if t is None or jornada is None:
                continue
            partidos[(jornada, fila.get("home"), fila.get("away"))] = t
    except Exception:                               # noqa: BLE001
        return []
    por_jornada = {}
    for (jornada, _, _), t in partidos.items():
        por_jornada.setdefault(jornada, []).append(t)
    salida = []
    for jornada, horas in sorted(por_jornada.items()):
        horas.sort()
        mediana = horas[len(horas) // 2]
        bloque = [h for h in horas if abs(h - mediana) <= timedelta(days=DIAS_DEL_BLOQUE)]
        salida.append({"jornada": jornada, "inicio": bloque[0].isoformat(),
                       "fin": (bloque[-1] + timedelta(hours=HORAS_DE_PARTIDO)).isoformat()})
    return salida


def en_la_ventana_del_cierre(jornadas, cuando) -> bool:
    """A menos de `HORAS_CIERRE` del inicio de una jornada y sin ninguna en
    juego (el cierre devuelve JORNADA_EN_CURSO)."""
    t = _cuando(cuando)
    if t is None:
        return False
    en_juego = any(_cuando(j["inicio"]) <= t <= _cuando(j["fin"]) for j in jornadas)
    if en_juego:
        return False
    return any(timedelta(0) < _cuando(j["inicio"]) - t <= timedelta(hours=HORAS_CIERRE)
               for j in jornadas)


# ============================================================
# QUIEN (solo con un libro que lo diga)
# ============================================================

def _quien_por_el_origen(origen) -> str | None:
    texto = str(origen or "").lower()
    if not texto:
        return None
    for trozo, quien in (("el_cierre", EL_CIERRE), ("la_orden_del_gestor", LA_ORDEN),
                         ("la_ronda", LA_RONDA), ("los_chollos", LOS_CHOLLOS)):
        if trozo in texto:
            return quien
    return str(origen)


def _casa(cuando_libro, cuando_escritura) -> bool:
    a, b = _cuando(cuando_libro), _cuando(cuando_escritura)
    if a is None or b is None:
        return False
    return -timedelta(minutes=5) <= a - b <= timedelta(minutes=MINUTOS_DE_CASAR)


def quien_publico(pid, cuando, escrituras=None, planes=None) -> str | None:
    """Quien publico a `pid` visto en venta por primera vez en `cuando`: el
    `origen` de un `list_player_for_sale` del embudo que case, o EL_CIERRE si
    un plan del cierre que case tiene su PONER_A_LA_VENTA. None si ningun
    libro lo dice."""
    for fila in _entradas(escrituras):
        if (fila.get("metodo") == "list_player_for_sale" and _int(fila.get("jugador")) == pid
                and _casa(cuando, fila.get("at"))):
            return _quien_por_el_origen(fila.get("origen"))
    for plan in _entradas(planes):
        if not _casa(cuando, plan.get("generated_at")):
            continue
        for a in _entradas(plan.get("acciones")):
            if a.get("accion") == "PONER_A_LA_VENTA" and _int(a.get("player_id")) == pid:
                return EL_CIERRE
        for h in _entradas(plan.get("hechas")):
            if h.get("accion") == "PONER_A_LA_VENTA" and _int(h.get("player_id")) == pid:
                return EL_CIERRE
    return None


def quien_vendio(pid, desde, hasta, escrituras=None) -> str | None:
    """El `origen` de un `accept_offer` del embudo por `pid` entre `desde` y
    `hasta`; None si el embudo no lo dice."""
    for fila in _entradas(escrituras):
        cuando = _cuando(fila.get("at"))
        if (fila.get("metodo") == "accept_offer" and _int(fila.get("jugador")) == pid
                and cuando is not None and str(desde) <= cuando.isoformat() <= str(hasta)):
            return _quien_por_el_origen(fila.get("origen"))
    return None


# ============================================================
# LA MEDIDA (pura)
# ============================================================

def _encendido(orden, quien, cubo) -> str:
    if orden.get("commit") is None:
        return SIN_ORDEN
    if not orden.get("era_conservado"):
        return NO_ERA
    if orden.get("en_proteger"):
        return YA_PROTEGER
    if quien is not None:
        return PASA if quien in CON_PERMISO else FRENADA
    if cubo == DE_LA_RONDA and not orden.get("para_vender"):
        return PROBABLE
    return NO_SE_SABE


def medir(*, versiones, publicaciones, de_la_ronda, ofertas, jornadas, desde, hasta,
          orden_de_hoy=None, escrituras=None, planes=None, nombres=None) -> dict:
    """
    Pura. `versiones` (las de `las_ordenes`), `publicaciones` (filas del libro
    de publicacion), `de_la_ronda` ({player_id: primera puja de la ronda,
    ISO}), `ofertas` (filas del censo), `jornadas` (las de `las_jornadas`),
    `desde`/`hasta` (ISO), `orden_de_hoy` (la orden de `config/`, para lo que
    esta en venta ahora), `escrituras` (filas del embudo, o None), `planes`
    (planes del cierre, o None), `nombres` ({player_id: nombre}).
    """
    versiones = [v for v in _entradas(versiones) if v.get("at") and isinstance(v.get("orden"), dict)]
    versiones.sort(key=lambda v: v["at"])
    de_la_ronda = {p: str(t) for p, t in (de_la_ronda or {}).items() if _int(p) is not None}
    jornadas = [j for j in _entradas(jornadas) if _cuando(j.get("inicio")) and _cuando(j.get("fin"))]
    desde, hasta = str(desde or ""), str(hasta or "9999")
    nombres = dict(nombres or {})
    for v in versiones:
        for pid, n in los_de(v["orden"])["nombres"].items():
            nombres.setdefault(pid, n)
    filas_libro = [p for p in _entradas(publicaciones) if _int(p.get("player_id")) is not None]
    for p in filas_libro:
        if p.get("player_name"):
            nombres.setdefault(_int(p["player_id"]), str(p["player_name"]))

    # 1. LAS PUBLICACIONES.
    filas = []
    for p in sorted(filas_libro, key=lambda x: (str(x.get("first_listed_at")),
                                                 _int(x.get("player_id")))):
        t = _cuando(p.get("first_listed_at"))
        if t is None or not desde <= t.isoformat() <= hasta:
            continue
        pid = _int(p.get("player_id"))
        orden = la_orden_de(versiones, t.isoformat(), pid)
        quien = quien_publico(pid, t.isoformat(), escrituras, planes)
        cubo = None
        if quien is None:
            if en_la_ventana_del_cierre(jornadas, t.isoformat()):
                cubo = VENTANA
            elif pid in de_la_ronda and de_la_ronda[pid] <= t.isoformat():
                cubo = DE_LA_RONDA
            else:
                cubo = OTRA
        filas.append({
            "player_id": pid, "nombre": nombres.get(pid), "cuando": t.isoformat(),
            "precio": p.get("listed_price"), "orden": orden.get("commit"),
            "orden_de": orden.get("de"), "dudosa": bool(orden.get("dudosa")),
            "resuelta": orden.get("resuelta"),
            "era_conservado": orden.get("era_conservado"),
            "en_proteger": bool(orden.get("en_proteger")),
            "para_vender": bool(orden.get("para_vender")),
            "quien": quien, "cubo": cubo, "encendido": _encendido(orden, quien, cubo),
        })
    cuenta = {}
    for f in filas:
        cuenta[f["encendido"]] = cuenta.get(f["encendido"], 0) + 1
    de_conservados = [f for f in filas if f["era_conservado"]]
    cubos = {}
    for f in de_conservados:
        if not f["en_proteger"]:
            clave = f["quien"] or f["cubo"]
            cubos[clave] = cubos.get(clave, 0) + 1

    # 2. LAS VENTAS de los que estaban en `conservar`: los que salen de
    # `conservar` (y de la orden) de una version a la siguiente.
    ventas = []
    for antes, luego in zip(versiones, versiones[1:]):
        if not desde <= luego["at"] <= hasta:
            continue
        a, b = los_de(antes["orden"]), los_de(luego["orden"])
        for pid in sorted(a["conservar"] - b["conservados"]):
            if pid in a["vender_si_ficha"]:
                quien = f"{LA_ORDEN} (vender_si_ficha)"
            elif pid in a["viajes"]:
                quien = f"{LA_ORDEN} (viajes)"
            else:
                quien = quien_vendio(pid, antes["at"], luego["at"], escrituras) or NO_SE_SABE
            ventas.append({
                "player_id": pid, "nombre": nombres.get(pid), "entre": antes["at"],
                "y": luego["at"], "commit": luego["commit"],
                "hueco": bool(luego.get("hueco_antes")),
                "asunto": None if luego.get("hueco_antes") else luego.get("asunto"),
                "quien": quien,
                "encendido": (PASA if quien.split(" ")[0] in CON_PERMISO
                              else "SOLO_LA_ORDEN_O_EL_CIERRE_PARA_LLEGAR_A_0"),
            })

    # 3. LAS OFERTAS DEL COMPUTER por un conservado de entonces.
    por_nombre = {str(n).strip().lower(): pid for pid, n in nombres.items()}
    por_jugador = {}
    for fila in _entradas(ofertas):
        t = _cuando(fila.get("at"))
        if t is None or not desde <= t.isoformat() <= hasta:
            continue
        for o in _entradas(fila.get("players")):
            pid = por_nombre.get(str(o.get("name") or "").strip().lower())
            importe = _int(o.get("amount"))
            if pid is None or importe is None:
                continue
            orden = la_orden_de(versiones, t.isoformat(), pid)
            if not orden.get("era_conservado"):
                continue
            j = por_jugador.setdefault(pid, {
                "player_id": pid, "name": nombres.get(pid), "dias": set(),
                "dias_fuera_de_proteger": set(), "primera": t.isoformat(), "ultima": None,
                "ultimo_importe": None, "maximo": 0, "en_su_libro": False, "dudosa": False})
            j["dias"].add(t.isoformat()[:10])
            j["ultima"], j["ultimo_importe"] = t.isoformat(), importe
            j["maximo"] = max(j["maximo"], importe)
            j["dudosa"] = j["dudosa"] or bool(orden.get("dudosa"))
            # Lo que `proteger` ya frenaba a todos (tambien al cierre) no
            # cambia: solo cuentan los dias fuera de `proteger`.
            if not orden.get("en_proteger"):
                j["dias_fuera_de_proteger"].add(t.isoformat()[:10])
                if pid in de_la_ronda and de_la_ronda[pid] <= t.isoformat():
                    j["en_su_libro"] = True
    de_las_ofertas = []
    for pid in sorted(por_jugador, key=lambda q: (-por_jugador[q]["maximo"], q)):
        j = dict(por_jugador[pid])
        j["dias"] = len(j["dias"])
        j["dias_fuera_de_proteger"] = len(j["dias_fuera_de_proteger"])
        if not j["dias_fuera_de_proteger"]:
            j["nuevo"] = "NADA: proteger ya la frenaba a todos"
        elif j["en_su_libro"]:
            j["nuevo"] = "la ronda ya no la acepta; el cierre, solo para llegar a 0"
        else:
            j["nuevo"] = "el cierre, solo para llegar a 0"
        de_las_ofertas.append(j)

    # 4. LOS CONSERVADOS EN VENTA AHORA (paso 2 de AL ENCENDERLO).
    ahora = []
    vistos = [_cuando(p.get("last_seen")) for p in filas_libro if _cuando(p.get("last_seen"))]
    if vistos and isinstance(orden_de_hoy, dict):
        ultima = max(vistos)
        hoy = los_de(orden_de_hoy)
        for p in filas_libro:
            pid, visto = _int(p.get("player_id")), _cuando(p.get("last_seen"))
            if (visto is None or ultima - visto > timedelta(minutes=MINUTOS_DE_AHORA)
                    or pid not in hoy["conservados"]):
                continue
            listado = _cuando(p.get("first_listed_at"))
            desde_cuando = listado.isoformat() if listado else str(p.get("first_listed_at"))
            quien = quien_publico(pid, desde_cuando, escrituras, planes)
            cubo = None
            if quien is None:
                if en_la_ventana_del_cierre(jornadas, desde_cuando):
                    cubo = VENTANA
                elif pid in de_la_ronda and de_la_ronda[pid] <= desde_cuando:
                    cubo = DE_LA_RONDA
                else:
                    cubo = OTRA
            ahora.append({"player_id": pid, "nombre": nombres.get(pid),
                          "desde": desde_cuando, "visto": visto.isoformat(),
                          "en_proteger": pid in hoy["protegidos"],
                          "quien": quien, "cubo": cubo,
                          "retirar": quien not in CON_PERMISO})

    return {
        "desde": desde, "hasta": hasta,
        "versiones": [{"commit": v["commit"], "at": v["at"],
                       "hueco_antes": bool(v.get("hueco_antes"))} for v in versiones],
        "publicaciones": filas,
        "por_encendido": cuenta,
        "de_conservados": len(de_conservados),
        "de_conservados_fuera_de_proteger": sum(1 for f in de_conservados if not f["en_proteger"]),
        "por_cubo": cubos,
        "atribuidas": sum(1 for f in filas if f["quien"] is not None),
        "cota_inferior": cuenta.get(FRENADA, 0),
        "probables": cuenta.get(FRENADA, 0) + cuenta.get(PROBABLE, 0),
        "cota_superior": cuenta.get(FRENADA, 0) + cuenta.get(PROBABLE, 0) + cuenta.get(NO_SE_SABE, 0),
        "dudosas": sum(1 for f in filas if f["dudosa"]),
        "sin_orden": cuenta.get(SIN_ORDEN, 0),
        "ventas": ventas,
        "ofertas": de_las_ofertas,
        "en_venta_ahora": ahora,
    }


# ============================================================
# CON LOS LIBROS DE VERDAD
# ============================================================

def la_primera_puja_de_la_ronda(libro) -> dict:
    """{player_id: la primera vez que la ronda pujo por el} (freno PUJA en
    `libro_de_la_ronda.jsonl`)."""
    salida = {}
    for fila in _entradas(libro):
        t = _cuando(fila.get("at"))
        if t is None:
            continue
        for m in _entradas(fila.get("mercado")):
            pid = _int(m.get("id"))
            if m.get("freno") == "PUJA" and pid is not None:
                if pid not in salida or t.isoformat() < salida[pid]:
                    salida[pid] = t.isoformat()
    return salida


def los_nombres_del_marcador(marcador) -> dict:
    salida = {}
    jornadas = (marcador or {}).get("jornadas") if isinstance(marcador, dict) else None
    for j in (jornadas or {}).values() if isinstance(jornadas, dict) else ():
        for k, n in ((j or {}).get("nombres") or {}).items():
            if _int(k) is not None and n:
                salida.setdefault(_int(k), str(n))
        for p in _entradas((j or {}).get("plantilla")):
            if _int(p.get("id")) is not None and p.get("name"):
                salida.setdefault(_int(p["id"]), str(p["name"]))
    return salida


def medir_con_los_libros(dias: int = 30, plan_del_cierre=None) -> dict:
    publicaciones = _jsonl(PUBLICACIONES)
    vistos = [_cuando(p.get("last_seen")) for p in publicaciones if _cuando(p.get("last_seen"))]
    hasta = max(vistos) if vistos else datetime.now(timezone.utc)
    desde = hasta - timedelta(days=int(dias))
    escrituras = _jsonl(ESCRITURAS) if ESCRITURAS.exists() else None
    planes = None
    if plan_del_cierre:
        plan = _json(plan_del_cierre)
        planes = plan if isinstance(plan, list) else [plan] if isinstance(plan, dict) else None
    salida = medir(
        versiones=las_ordenes(), publicaciones=publicaciones,
        de_la_ronda=la_primera_puja_de_la_ronda(_jsonl(LIBRO_DE_LA_RONDA)),
        ofertas=_jsonl(CENSO), jornadas=las_jornadas(_jsonl(CALENDARIO)),
        desde=desde.isoformat(), hasta=hasta.isoformat(), orden_de_hoy=_json(ORDEN),
        escrituras=escrituras, planes=planes,
        nombres=los_nombres_del_marcador(_json(MARCADOR)))
    salida["con_el_embudo"] = escrituras is not None
    salida["con_planes_del_cierre"] = bool(planes)
    return salida


def informe(m: dict) -> str:
    def euros(x):
        return f"{x or 0:,}".replace(",", ".")

    def corto(t):
        return str(t or "")[:16]

    huecos = [v for v in m.get("versiones") or [] if v.get("hueco_antes")]
    lineas = [
        "CONSERVAR SE RESPETA: lo que habria cambiado, fecha a fecha",
        "=" * 70,
        f"  Del {corto(m['desde'])} al {corto(m['hasta'])} (UTC). Versiones de la orden: "
        f"{len(m.get('versiones') or [])}, {len(huecos)} con un hueco antes (clon "
        "superficial).",
        f"  Quien publico: {m.get('atribuidas', 0)} atribuidas con un libro"
        + ("" if m.get("con_el_embudo") else " (sin el embudo en el repositorio)")
        + ("" if m.get("con_planes_del_cierre") else " (sin planes del cierre)")
        + "; el resto, en tres cubos sin atribuir.",
        "",
        "  1. PUBLICACIONES DE UN CONSERVADO DE ENTONCES (orden vigente ese dia):",
    ]
    for f in m["publicaciones"]:
        if not f["era_conservado"] and not f["dudosa"]:
            continue
        lineas.append(
            f"    {corto(f['cuando'])}  {str(f['nombre'] or f['player_id']):20s} "
            f"{str(f['quien'] or f['cubo']):26s} {f['encendido']}"
            + (" (dudosa: en un hueco)" if f["dudosa"] else "")
            + (f" ({f['resuelta']})" if f.get("resuelta") else "")
            + (" (en vender_si_ficha o viajes)" if f["para_vender"] else "")
            + f"  [orden {f['orden']}]")
    if not m["de_conservados"]:
        lineas.append("    ninguna")
    lineas += [
        "",
        f"  De un conservado de entonces: {m['de_conservados']}; fuera de proteger: "
        f"{m['de_conservados_fuera_de_proteger']} "
        f"({', '.join(f'{k}: {v}' for k, v in sorted(m['por_cubo'].items())) or 'ninguna'}).",
        f"  Encendido, frenadas: {m['cota_inferior']} seguras (un libro dice quien), "
        f"{m['probables']} contando las probables (del libro de la ronda) y "
        f"{m['cota_superior']} como mucho (tambien las que pudo hacer el cierre o la orden). "
        f"Dudosas (en un hueco del historial): {m['dudosas']}. Sin orden: {m['sin_orden']}.",
        "",
        "  2. VENTAS DE LOS QUE ESTABAN EN CONSERVAR (salen de la orden):",
    ]
    for v in m["ventas"]:
        lineas.append(
            f"    {str(v['nombre'] or v['player_id']):20s} entre {corto(v['entre'])} y "
            f"{corto(v['y'])}{' (hueco)' if v['hueco'] else ''}: {v['quien']} -> "
            f"{v['encendido']}" + (f"  [{v['asunto'][:70]}]" if v.get("asunto") else ""))
    if not m["ventas"]:
        lineas.append("    ninguna")
    lineas += [
        "    Encendido pasan las de la orden (permiso LA_ORDEN) y las del cierre para",
        "    llegar a 0 (EL_CIERRE con para_el_0). Ninguna de las que hizo la orden se",
        "    habria frenado.",
        "",
        "  3. OFERTAS DEL COMPUTER POR UN CONSERVADO DE ENTONCES (censo):",
        "    En main ya no las aceptaban el motor viejo ni el parte (saltan a los",
        "    conservados). Lo nuevo encendido, por jugador:",
    ]
    for o in m["ofertas"]:
        lineas.append(
            f"    {str(o['name'] or o['player_id']):20s} {o['dias']:>2} dias "
            f"({o['dias_fuera_de_proteger']} fuera de proteger), la ultima "
            f"{str(o['ultima'])[:10]} {euros(o['ultimo_importe']):>10s}, maxima "
            f"{euros(o['maximo']):>10s}: {o['nuevo']}"
            + (" (dudosa)" if o["dudosa"] else ""))
    if not m["ofertas"]:
        lineas.append("    ninguna")
    lineas += ["", "  4. CONSERVADOS EN VENTA AHORA (paso 2 de AL ENCENDERLO):"]
    for a in m["en_venta_ahora"]:
        lineas.append(
            f"    {str(a['nombre'] or a['player_id']):20s} en venta desde {corto(a['desde'])} "
            f"({a['quien'] or a['cubo']}){' en proteger' if a['en_proteger'] else ''}: "
            + ("RETIRAR antes de sacarlo de proteger" if a["retirar"]
               else "es del cierre o de la orden: se deja"))
    if not m["en_venta_ahora"]:
        lineas.append("    ninguno")
    lineas += [
        "",
        "  Caso conocido sin libro en el repositorio: el ensayo del 22/12 (la orden sin",
        "  los temporales en proteger), LIQUIDITY_MAINTENANCE habria publicado a David",
        "  Soria por 6.590.000: encendido, no.",
    ]
    return "\n".join(lineas)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dias", type=int, default=30)
    parser.add_argument("--plan-del-cierre", default=None)
    args = parser.parse_args()
    print(informe(medir_con_los_libros(args.dias, args.plan_del_cierre)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
