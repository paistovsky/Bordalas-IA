"""
LA MEDIDA DE CONSERVAR SE RESPETA (23/12/2026, V5)

QUE MIDE

    Con la orden de hoy (`config/la_orden_del_gestor.json`) y la plantilla
    de la ultima jornada (`data/intelligence/marcador.json`), que
    publicaciones y que ofertas del Computer de los ultimos dias habria
    frenado CONSERVAR SE RESPETA encendido
    (`src/analysis/conservar_se_respeta.py`), y cuales frenaba ya
    `proteger`.

DE DONDE SALE (y lo que no se sabe)

    - Las publicaciones: `data/intelligence/libro_de_publicacion.jsonl`
      (cuando se vio por primera vez a cada jugador nuestro en venta). El
      libro NO dice quien publico, asi que se atribuye:
          LA_RONDA               un jugador que la ronda pujo
                                 (`data/trading/libro_de_la_ronda.jsonl`,
                                 freno PUJA): su salida publica lo de su
                                 libro (encendido no publica a un conservado)
          EL_CIERRE              si no, dos o mas de la plantilla vistos en
                                 venta en el mismo minuto: el cierre publica
                                 a todos sus candidatos a la vez a 64 h de
                                 la jornada (no lo frena: el cierre no
                                 cambia)
          EL_MOTOR_VIEJO_U_OTRO  el resto, suelto: la liquidez del motor
                                 viejo (encendido no publica a un
                                 conservado), pero tambien puede ser la
                                 orden, el parte o una mano: es una COTA
      No hay en el repositorio un libro de LIST_FOR_LIQUIDITY ni de las
      aceptaciones (el log del motor viejo va en el artefacto de cada
      vuelta): el caso conocido es el del ensayo del 22/12 (Soria por
      6.590.000, docs/EL-PUESTO-DE-MANDO.md).
    - Las ofertas: `data/solvency/censo_de_ofertas.jsonl` (las del Computer
      encima de la mesa, por nombre). Una oferta por un conservado,
      encendido, solo la pueden aceptar la orden y el cierre.

USO

    python scripts/conservar_se_respeta.py [--dias 21]

    Solo lee. Ni red, ni escrituras, ni `data/`.
"""

from __future__ import annotations

import argparse
import json
import sys

from datetime import datetime, timedelta, timezone
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

ORDEN = RAIZ / "config" / "la_orden_del_gestor.json"
MARCADOR = RAIZ / "data" / "intelligence" / "marcador.json"
PUBLICACIONES = RAIZ / "data" / "intelligence" / "libro_de_publicacion.jsonl"
LIBRO_DE_LA_RONDA = RAIZ / "data" / "trading" / "libro_de_la_ronda.jsonl"
CENSO = RAIZ / "data" / "solvency" / "censo_de_ofertas.jsonl"

EL_CIERRE = "EL_CIERRE"
LA_RONDA = "LA_RONDA"
SUELTA = "EL_MOTOR_VIEJO_U_OTRO"

# Los que pueden aceptar la oferta del Computer por un conservado, encendido.
CON_PERMISO = ["LA_ORDEN", "EL_CIERRE"]

# Cuantos de la plantilla vistos en venta en el mismo minuto hacen un lote
# del cierre (la ronda publica de uno en uno lo que acaba de ganar).
LOTE = 2


def _int(x):
    try:
        if x is None or isinstance(x, bool):
            return None
        v = int(x)
        return v if v > 0 else None
    except (TypeError, ValueError, OverflowError):
        return None


def _ids(filas) -> set:
    return {p for p in (_int((f or {}).get("player_id")) for f in (filas or [])
                        if isinstance(f, dict)) if p is not None}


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


def la_plantilla(marcador) -> dict:
    """{player_id: nombre} de la ultima jornada del marcador (la de `visto`
    mas reciente)."""
    jornadas = (marcador or {}).get("jornadas") or {}
    if not isinstance(jornadas, dict) or not jornadas:
        return {}
    ultima = max(jornadas.values(), key=lambda j: str((j or {}).get("visto") or ""))
    salida = {}
    for p in (ultima or {}).get("plantilla") or []:
        pid = _int((p or {}).get("id"))
        if pid is not None:
            salida[pid] = str(p.get("name") or pid)
    return salida


def los_de_la_ronda(libro) -> set:
    """Los que la ronda pujo (freno PUJA en su libro)."""
    salida = set()
    for fila in libro or []:
        for m in fila.get("mercado") or []:
            if isinstance(m, dict) and m.get("freno") == "PUJA" and _int(m.get("id")):
                salida.add(_int(m.get("id")))
    return salida


def _minuto(texto) -> str:
    return str(texto or "")[:16]


def medir(*, orden, plantilla, publicaciones, de_la_ronda, ofertas, desde) -> dict:
    """
    Pura. `orden` (la del gestor), `plantilla` ({id: nombre}),
    `publicaciones` (filas del libro de publicacion), `de_la_ronda` (ids),
    `ofertas` (filas del censo), `desde` (texto ISO: lo de antes no cuenta).

    Dos ordenes: la de hoy y la misma SIN los de `conservar` en `proteger`
    (lo que el gestor puede hacer con esto encendido: `proteger` solo para
    los que no estan en `conservar`).
    """
    orden = orden if isinstance(orden, dict) else {}
    conservar = _ids(orden.get("conservar"))
    protegidos = _ids(orden.get("proteger")) | _ids(orden.get("fichar"))
    # `la_orden_del_gestor.conservados()`: conservar + proteger + fichar.
    conservados = conservar | protegidos
    protegidos_sin_temporales = protegidos - conservar
    nuestros = set(plantilla)

    recientes = [p for p in publicaciones or []
                 if isinstance(p, dict) and _int(p.get("player_id")) in nuestros
                 and str(p.get("first_listed_at") or "") >= str(desde)]
    por_minuto = {}
    for p in recientes:
        por_minuto.setdefault(_minuto(p.get("first_listed_at")), set()).add(
            _int(p.get("player_id")))

    filas = []
    for p in sorted(recientes, key=lambda x: (str(x.get("first_listed_at")),
                                               _int(x.get("player_id")))):
        pid = _int(p.get("player_id"))
        if pid in de_la_ronda:
            quien = LA_RONDA
        elif len(por_minuto.get(_minuto(p.get("first_listed_at")), ())) >= LOTE:
            quien = EL_CIERRE
        else:
            quien = SUELTA
        frenada = quien != EL_CIERRE and pid in conservados
        filas.append({
            "player_id": pid, "nombre": plantilla.get(pid), "cuando": p.get("first_listed_at"),
            "precio": p.get("listed_price"), "quien": quien, "frenada": frenada,
            "ya_en_proteger": pid in protegidos,
            "en_proteger_sin_temporales": pid in protegidos_sin_temporales,
        })

    por_nombre = {str(n).strip().lower(): pid for pid, n in plantilla.items()}
    por_jugador = {}
    for fila in ofertas or []:
        if not isinstance(fila, dict) or str(fila.get("at") or "") < str(desde):
            continue
        for o in fila.get("players") or []:
            pid = por_nombre.get(str((o or {}).get("name") or "").strip().lower())
            importe = _int((o or {}).get("amount"))
            if pid is None or pid not in conservar or importe is None:
                continue
            j = por_jugador.setdefault(pid, {
                "player_id": pid, "name": plantilla.get(pid), "dias": set(),
                "primera": fila.get("at"), "ultima": None, "ultimo_importe": None,
                "maximo": 0, "quien_la_puede_aceptar": list(CON_PERMISO),
                "ya_en_proteger": pid in protegidos})
            j["dias"].add(str(fila.get("at"))[:10])
            j["ultima"], j["ultimo_importe"] = fila.get("at"), importe
            j["maximo"] = max(j["maximo"], importe)
    de_las_ofertas = []
    for pid in sorted(por_jugador, key=lambda q: (-por_jugador[q]["maximo"], q)):
        j = dict(por_jugador[pid])
        j["dias"] = len(j["dias"])
        de_las_ofertas.append(j)

    sueltas = [f for f in filas if f["frenada"] and f["quien"] == SUELTA]
    return {
        "desde": str(desde),
        "plantilla": len(plantilla),
        "conservados_en_la_plantilla": sorted(conservar & nuestros),
        "protegidos_en_la_plantilla": sorted(protegidos & nuestros),
        "libres": sorted(nuestros - conservados),
        "publicaciones": filas,
        "frenadas": sum(1 for f in filas if f["frenada"]),
        "frenadas_seguras": sum(1 for f in filas if f["frenada"] and f["quien"] == LA_RONDA),
        "frenadas_sueltas": len(sueltas),
        # Con la orden de hoy: lo que `proteger` no frenaba ya.
        "frenadas_que_proteger_no_frenaba": sum(
            1 for f in filas if f["frenada"] and not f["ya_en_proteger"]),
        # Con la orden sin los de `conservar` en `proteger`.
        "frenadas_sin_los_temporales": sum(
            1 for f in filas if f["frenada"] and not f["en_proteger_sin_temporales"]),
        "ofertas": de_las_ofertas,
    }


def medir_con_los_libros(dias: int = 21) -> dict:
    marcador = _json(MARCADOR)
    plantilla = la_plantilla(marcador)
    hasta = None
    try:
        jornadas = (marcador or {}).get("jornadas") or {}
        ultima = max(jornadas.values(), key=lambda j: str((j or {}).get("visto") or ""))
        hasta = datetime.fromisoformat(str(ultima.get("datos_de")).replace("Z", "+00:00"))
    except Exception:                               # noqa: BLE001
        hasta = None
    hasta = hasta or datetime.now(timezone.utc)
    if hasta.tzinfo is None:
        hasta = hasta.replace(tzinfo=timezone.utc)
    desde = (hasta - timedelta(days=int(dias))).astimezone(timezone.utc).isoformat()
    salida = medir(orden=_json(ORDEN), plantilla=plantilla,
                   publicaciones=_jsonl(PUBLICACIONES),
                   de_la_ronda=los_de_la_ronda(_jsonl(LIBRO_DE_LA_RONDA)),
                   ofertas=_jsonl(CENSO), desde=desde)
    salida["nombres"] = {str(k): v for k, v in plantilla.items()}
    return salida


def informe(m: dict) -> str:
    nombres = {int(k): v for k, v in (m.get("nombres") or {}).items()}

    def n(pid):
        return nombres.get(pid) or str(pid)

    def euros(x):
        return f"{x or 0:,}".replace(",", ".")

    lineas = [
        "CONSERVAR SE RESPETA: lo que habria frenado",
        "=" * 66,
        f"  Desde {m['desde'][:16]}. Plantilla de la ultima jornada: {m['plantilla']}.",
        f"  En conservar: {len(m['conservados_en_la_plantilla'])} "
        f"({', '.join(n(p) for p in m['conservados_en_la_plantilla'])}).",
        f"  En proteger (o fichar): {len(m['protegidos_en_la_plantilla'])}. "
        f"Libres: {', '.join(n(p) for p in m['libres']) or 'nadie'}.",
        "",
        "  Encendido, la liquidez del motor viejo solo puede publicar a los libres.",
        "",
        "  PUBLICACIONES DE NUESTROS JUGADORES (libro de publicacion; quien, "
        "atribuido):",
    ]
    for f in m["publicaciones"]:
        if not f["frenada"]:
            estado = "pasa"
        elif f["ya_en_proteger"]:
            estado = "FRENADA (hoy ya la frena proteger)"
        else:
            estado = "FRENADA"
        lineas.append(
            f"    {str(f['cuando'])[:16]}  {str(f['nombre'] or f['player_id']):22s} "
            f"{f['quien']:22s} {estado}")
    lineas += [
        "",
        f"  Frenadas: {m['frenadas']} (de la ronda: {m['frenadas_seguras']}; "
        f"sueltas: {m['frenadas_sueltas']}, una cota: pueden ser de la orden).",
        f"  Con la orden de hoy, que proteger no frenaba ya: "
        f"{m['frenadas_que_proteger_no_frenaba']}.",
        f"  Con la misma orden sin los de conservar en proteger: "
        f"{m['frenadas_sin_los_temporales']}.",
        "",
        "  OFERTAS DEL COMPUTER POR UN CONSERVADO (censo de ofertas), encendido "
        "solo las aceptan la orden y el cierre:",
    ]
    for o in m["ofertas"]:
        lineas.append(
            f"    {str(o['name']):22s} {o['dias']:>2} dias, la ultima "
            f"{str(o['ultima'])[:10]} {euros(o['ultimo_importe']):>10s}, maxima "
            f"{euros(o['maximo']):>10s}"
            + ("  (hoy, en proteger: nadie)" if o["ya_en_proteger"] else ""))
    if not m["ofertas"]:
        lineas.append("    ninguna")
    lineas += [
        "",
        "  Caso conocido sin libro en el repositorio: el ensayo del 22/12 (la "
        "orden sin los temporales en proteger), LIQUIDITY_MAINTENANCE habria "
        "publicado a David Soria por 6.590.000: encendido, no.",
    ]
    return "\n".join(lineas)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dias", type=int, default=21)
    args = parser.parse_args()
    print(informe(medir_con_los_libros(args.dias)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
