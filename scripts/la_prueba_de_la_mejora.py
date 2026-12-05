"""
LA PRUEBA DE LA MEJORA (05/12/2026, hito 7). SOLO LECTURA.

Prueba hacia atras, con PUNTOS REALES, de la mejora nueva en sombra
(`src/gestor/mejora_sombra.py`): dia a dia del mercado, con el escaparate
del Computer de ESE dia, ¿que habria comprado, a que precio, la habria
ganado frente al ganador real, y cuantos puntos habria dado por cada
millon? Y lo mismo de lo que de verdad compro el sistema viejo.

    CRITERIO DE ENCENDIDO (el del hito 7, no circular): mas puntos por M
    que lo viejo, con PUNTOS REALES; y 0 violaciones de caja.

LOS DATOS (no escribe nada: lee y pinta)

    data/trading/libro_del_escaparate.jsonl         el escaparate de cada dia
    data/intelligence/puntos_por_jornada.jsonl      fotos de cierre (puntos,
                                                    partidos y precio)
    data/intelligence/la_titularidad_del_dia.jsonl  FF y parte de cada mañana
    data/intelligence/marcador.json                 nuestro once y plantilla
                                                    de cada ronda
    data/rival_intelligence/board_events.json       quien gano cada subasta
    data/autopilot/price_history.json               si subio en el reset
    data/trading/bid_outcome_ledger.json            nuestras pujas
    data/solvency/bitacora_del_saldo.jsonl          el saldo de cada hora
    --status        un status.json (equipo y posicion de cada jugador, y la
                    clasificacion de LaLiga para el calendario)
    --calendario    data/calendar/laliga_calendar.json (no esta en git)

COMO SE SIMULA CADA DIA D (sin fuga de futuro)

    - El once: el de la ronda que se juega despues de D (el marcador), con
      los cambios que la sombra ya hubiera ganado antes (el que entra
      ocupa el sitio del que sale).
    - Lo nuestro: puntos y partidos de la ultima foto de cierre antes de D;
      el FF y el parte, los de la mañana de D. Lo del Computer, el
      escaparate de D.
    - El xP: el del gestor, con las medias de la ultima foto de cierre y
      las 3 rondas principales despues de D.
    - La puja: el modelo con las subastas de ANTES de D, y su ajuste con
      nuestras pujas de antes de D (desde el 20/10).
    - La caja: el saldo menos lo comprometido de la bitacora en la mañana
      de D, menos lo neto (puja - venta) de lo que la sombra ya hubiera
      comprado. NO se deshacen las compras del sistema viejo (la caja de
      verdad ya las lleva): la sombra sale con menos caja de la que habria
      tenido. La venta del sustituido, al 95 % de su precio.
    - ¿La habria ganado? Si su puja pasa a la mejor puja rival del tablon
      en esa subasta (la nuestra no cuenta). Si nadie mas pujo, si.
    - Los puntos: los de las rondas que empiezan despues del reset en que
      se resuelve, hasta la ultima foto de cierre (la J14 el 05/12),
      tanto del que entra como del que sale. Los del jugador, este o no
      en el once (una aproximacion: se le supone titular nuestro).

LO VIEJO: las compras al Computer que de verdad ganamos en el tablon con
escaparate en la ventana, con los mismos puntos y por M.

USO (el status y el calendario son artefactos: con `python3 -I`, desde una
carpeta vacia)

    python3 -I scripts/la_prueba_de_la_mejora.py --repo RUTA_DEL_REPO \\
        --status RUTA/status.json --calendario RUTA/laliga_calendar.json \\
        [--desde 2026-10-20] [--hasta 2026-12-04] [--json]
"""

from __future__ import annotations

import argparse
import json
import sys

from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ_DEL_CODIGO = Path(__file__).resolve().parents[1]
if str(RAIZ_DEL_CODIGO) not in sys.path:
    sys.path.insert(0, str(RAIZ_DEL_CODIGO))

from src.gestor import mejora_sombra as M   # noqa: E402
from src.gestor import puja as P            # noqa: E402
from src.gestor import xp as X              # noqa: E402

YO = P.NOSOTROS


def _leer(ruta, defecto):
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except Exception:                               # noqa: BLE001
        return defecto


def _jsonl(ruta):
    filas = []
    try:
        for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
            if linea.strip():
                try:
                    filas.append(json.loads(linea))
                except ValueError:
                    pass
    except OSError:
        pass
    return filas


def _hora(texto):
    try:
        t = datetime.fromisoformat(str(texto).replace(" ", "T").replace("Z", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def _madrid():
    from zoneinfo import ZoneInfo

    return ZoneInfo("Europe/Madrid")


def _manana_de(dia):
    """Las 08:30 de Madrid de un dia de mercado: la vuelta que mira el
    escaparate recien salido."""
    d = datetime.fromisoformat(dia)
    return datetime(d.year, d.month, d.day, 8, 30, tzinfo=_madrid()).astimezone(timezone.utc)


# ============================================================
# LOS DATOS
# ============================================================

def leer_todo(repo, status_ruta, calendario_ruta) -> dict:
    d = Path(repo) / "data"
    status = _leer(status_ruta, {}) if status_ruta else {}
    return {
        "escaparates": _jsonl(d / "trading" / "libro_del_escaparate.jsonl"),
        "cierres": _jsonl(d / "intelligence" / "puntos_por_jornada.jsonl"),
        "titularidad": {f.get("dia"): f for f in _jsonl(d / "intelligence" / "la_titularidad_del_dia.jsonl")},
        "marcador": (_leer(d / "intelligence" / "marcador.json", {}) or {}).get("jornadas") or {},
        "tablon": _leer(d / "rival_intelligence" / "board_events.json", []),
        "precios": (_leer(d / "autopilot" / "price_history.json", {}) or {}).get("players") or {},
        "pujas": _leer(d / "trading" / "bid_outcome_ledger.json", {"bids": {}}),
        "saldo": _jsonl(d / "solvency" / "bitacora_del_saldo.jsonl"),
        "status": status,
        "calendario": _leer(calendario_ruta, {}) if calendario_ruta else {},
        "objetivos": _leer(RAIZ_DEL_CODIGO / "config" / "los_objetivos.json", {}),
    }


def los_cierres(filas):
    """[(cerrada_en, jornada, players)] en orden."""
    salida = []
    for f in filas:
        t = _hora(f.get("cerrada_en"))
        if t is not None and isinstance(f.get("players"), dict):
            salida.append((t, f.get("jornada"), f["players"]))
    return sorted(salida, key=lambda x: x[0])


def el_once_de(marcador, cuando):
    """(once, plantilla, posiciones) de la ronda que se juega despues de
    `cuando` (la primera con `visto` posterior; si no, la ultima)."""
    filas = []
    for v in marcador.values():
        t = _hora(v.get("visto"))
        if t is not None and (v.get("mi_once") or {}).get("players"):
            filas.append((t, v))
    filas.sort(key=lambda x: x[0])
    elegida = next((v for t, v in filas if t >= cuando), filas[-1][1] if filas else {})
    posiciones = {p.get("id"): p.get("position") for p in elegida.get("plantilla") or []}
    return (list((elegida.get("mi_once") or {}).get("players") or []),
            set(posiciones), posiciones)


def la_caja_de_la_bitacora(filas, cuando):
    """(base, maximo) de la ultima fila de la bitacora antes de `cuando`."""
    mejor = None
    for f in filas:
        t = _hora(f.get("at"))
        if t is not None and t <= cuando:
            mejor = f
    if mejor is None:
        return None, None
    return ((mejor.get("balance") or 0) - (mejor.get("committed") or 0),
            mejor.get("maximum_bid"))


def los_puntos_despues(cierres, rondas, resuelve, pid):
    """
    (puntos, jornadas) del jugador en las rondas PRINCIPALES que empiezan
    despues de `resuelve`, hasta la ultima foto de cierre. None si no hay
    ninguna ronda cerrada despues.
    """
    primera = None
    for r in rondas:
        ini = _hora(r.get("start"))
        if r.get("principal") and ini is not None and ini > resuelve:
            primera = r.get("matchday")
            break
    if primera is None:
        return None, 0
    por_jornada = {j: pl for _, j, pl in cierres}
    ultima = max(por_jornada) if por_jornada else None
    if ultima is None or ultima < primera or (primera - 1) not in por_jornada:
        return None, 0
    antes = por_jornada[primera - 1].get(str(pid))
    despues = por_jornada[ultima].get(str(pid))
    if not antes or not despues:
        return None, 0
    return despues[0] - antes[0], ultima - primera + 1


# ============================================================
# LA SIMULACION
# ============================================================

def simular(datos, desde, hasta) -> dict:
    from src.analysis import la_caja_de_la_vuelta as C
    from src.analysis.el_calendario_de_puntos import las_rondas as rondas_de_puntos

    status = datos["status"]
    liga_hoy = {p.get("id"): p for p in (status.get("todaLaLiga") or {}).get("players") or []}
    clasificacion = ((status.get("league_center") or {}).get("laliga") or {}).get("standings")
    calendario = datos["calendario"]
    rondas_caja = C.las_rondas(calendario)
    rondas_pts = rondas_de_puntos(calendario)
    cierres = los_cierres(datos["cierres"])
    objetivos = M.los_objetivos(datos["objetivos"])
    criterio = objetivos["criterio"]

    ordenados = [(t, pl) for t, _, pl in cierres]

    def forma_de(pid, dia, ficha):
        reset = P.el_reset(dia)
        antes = [pl for t, pl in ordenados if reset is not None and t < reset]
        return X.forma(X.la_serie(pid, antes, ficha.get("points"), ficha.get("played")))

    subastas = P.las_subastas(datos["escaparates"], datos["tablon"], precios=datos["precios"],
                              forma_de=forma_de)
    por_subasta = {(s["dia"], s["pid"]): s for s in subastas}

    hechos = []            # cambios ganados por la sombra: (dia, entra, sale, neto)
    filas = []
    violaciones = 0
    dias = 0
    cortados = []          # cumplian el criterio y no cabian en la caja
    for esc in sorted(datos["escaparates"], key=lambda f: f.get("dia_de_mercado") or ""):
        dia = esc.get("dia_de_mercado")
        if not dia or dia < desde or dia > hasta:
            continue
        ahora = _manana_de(dia)
        antes = [pl for t, pl in ordenados if t < ahora]
        if not antes:
            continue
        ultimo = antes[-1]
        tit = datos["titularidad"].get(dia) or {}
        ff_del_dia = tit.get("ff") or {}
        partes = tit.get("biwenger") or {}

        once_ids, plantilla, posiciones = el_once_de(datos["marcador"], ahora)
        for _, entra, sale, _ in hechos:
            once_ids = [entra if x == sale else x for x in once_ids]
            plantilla = (plantilla - {sale}) | {entra}

        def ficha_nuestra(pid):
            fila = ultimo.get(str(pid)) or [None, None, None]
            hoy = liga_hoy.get(pid) or {}
            ff = (ff_del_dia.get(str(pid)) or [None])[0]
            return {"id": pid, "name": hoy.get("name"),
                    "position": posiciones.get(pid) or hoy.get("position"),
                    "team_id": hoy.get("team_id"), "points": fila[0], "played": fila[1],
                    "price": fila[2], "status": partes.get(str(pid)) or "ok",
                    "starter_probability": ff}

        once = [ficha_nuestra(p) for p in once_ids]
        mercado = []
        liga = {}
        for p in esc.get("players") or []:
            pid = p.get("id")
            hoy = liga_hoy.get(pid) or {}
            s = por_subasta.get((dia, pid)) or {}
            sube = s.get("sube")
            ficha = {**p, "team_id": hoy.get("team_id"),
                     "status": partes.get(str(pid)) or "ok",
                     "price_increment": None if sube is None else (1 if sube else 0)}
            mercado.append(ficha)
            liga[pid] = ficha
        for f in once:
            liga[f["id"]] = {k: v for k, v in f.items() if k != "starter_probability"}

        fichas_de_la_foto = [
            {"position": (liga_hoy.get(int(k)) or {}).get("position"), "points": v[0],
             "played": v[1], "price": v[2], "team_id": (liga_hoy.get(int(k)) or {}).get("team_id")}
            for k, v in ultimo.items() if isinstance(v, list) and len(v) >= 3]
        ctx = X.contexto(fichas_de_la_foto, calendario, clasificacion, ahora)

        libro = {"bids": {k: v for k, v in (datos["pujas"].get("bids") or {}).items()
                          if (P.dia_de_mercado(v.get("placed_at")) or "9") < dia}}
        modelo = P.con_el_ajuste(P.entrenar(subastas, hasta=dia),
                                 P.calibracion(subastas, libro, desde=P.DESDE_EL_AJUSTE))

        base, maximo = la_caja_de_la_bitacora(datos["saldo"], ahora)
        if base is None:
            continue
        base -= sum(neto for _, _, _, neto in hechos)
        caja = M.la_caja_del_plan(base, C.las_que_vienen(rondas_caja, ahora), ahora,
                                  fuente="LA_BITACORA", maximo_de_puja=maximo)
        plan = M.proponer(once=once, mercado=mercado, liga=liga, ctx=ctx, modelo=modelo,
                          caja=caja, objetivos=objetivos, cierres=antes,
                          protegidos=set(), vetados=set(), ya_pujados=set(),
                          plantilla=plantilla, ofertas={}, probabilidades={})
        violaciones += len(plan["violaciones"])
        dias += 1
        for d in plan["descartados"]:
            if d.get("motivo") == "NO_CABE_EN_LA_CAJA":
                cortados.append({"dia": dia, "entra": d.get("nombre"), "puja": d.get("puja"),
                                 "caja": base, "por_que": (d.get("por_que") or [None])[0]})
        resuelve = _hora(caja["resuelve"])
        for c in plan["cambios"]:
            s = por_subasta.get((dia, c["entra"])) or {}
            rival = P.la_rival(s) if s else None
            ganada = rival is None or c["prima"] > rival
            pts_e, rondas_e = los_puntos_despues(cierres, rondas_pts, resuelve, c["entra"])
            pts_s, _ = los_puntos_despues(cierres, rondas_pts, resuelve, c["sale"])
            nombres = {}
            for v in datos["marcador"].values():
                nombres.update({int(k): n for k, n in (v.get("nombres") or {}).items()
                                if str(k).isdigit()})
            fila = {"dia": dia, "entra": c["entra_nombre"] or c["entra"],
                    "sale": c["sale_nombre"] or nombres.get(c["sale"]) or c["sale"],
                    "posicion": c["posicion"], "precio": c["precio"], "puja": c["puja"],
                    "prima": c["prima"], "p_ganar": c["p_ganar"],
                    "rival": None if rival is None else round(rival, 4),
                    "ganador_real": (s.get("pujas") or [[None]])[0][0] if s.get("pujas") else None,
                    "ganada": ganada, "ganancia_xp": c["ganancia_por_ronda"],
                    "forma_entra": c["forma_entra"], "forma_sale": c["forma_sale"],
                    "puntos_entra": pts_e, "puntos_sale": pts_s, "rondas": rondas_e,
                    "venta": c["venta"]}
            filas.append(fila)
            if ganada:
                hechos.append((dia, c["entra"], c["sale"], c["puja"] - c["venta"]))

    return {"filas": filas, "violaciones": violaciones, "hechos": len(hechos), "dias": dias,
            "cortados_por_la_caja": cortados,
            "lo_viejo": lo_viejo(datos, desde, hasta, cierres, rondas_pts)}


def lo_viejo(datos, desde, hasta, cierres, rondas_pts) -> list:
    """Las compras al Computer que de verdad ganamos (tablon) con escaparate
    en la ventana: su importe y sus puntos despues."""
    dias = {f.get("dia_de_mercado") for f in datos["escaparates"]}
    intencion = {}
    for v in (datos["pujas"].get("bids") or {}).values():
        intencion[(P.dia_de_mercado(v.get("placed_at")), v.get("player_id"))] = (
            v.get("intent") or v.get("target_source"))
    salida = []
    for (dia, pid), pujas in P.las_compras(datos["tablon"]).items():
        if not (desde <= dia <= hasta) or dia not in dias or not pujas or pujas[0][0] != YO:
            continue
        resuelve = P.el_reset((datetime.fromisoformat(dia) + timedelta(days=1)).date().isoformat())
        pts, rondas = los_puntos_despues(cierres, rondas_pts, resuelve, pid)
        salida.append({"dia": dia, "pid": pid, "importe": pujas[0][1], "puntos": pts,
                       "rondas": rondas, "intencion": intencion.get((dia, pid))})
    return sorted(salida, key=lambda f: f["dia"])


# ============================================================
# EL INFORME
# ============================================================

def resumen(r) -> dict:
    ganadas = [f for f in r["filas"] if f["ganada"]]
    con_puntos = [f for f in ganadas if f["puntos_entra"] is not None]
    pagado = sum(f["puja"] for f in con_puntos) / 1e6
    puntos = sum(f["puntos_entra"] for f in con_puntos)
    neto = sum(f["puntos_entra"] - (f["puntos_sale"] or 0) for f in con_puntos)
    viejo = [f for f in r["lo_viejo"] if f["puntos"] is not None]
    pagado_v = sum(f["importe"] for f in viejo) / 1e6
    puntos_v = sum(f["puntos"] for f in viejo)
    nuevo_pm = puntos / pagado if pagado else None
    viejo_pm = puntos_v / pagado_v if pagado_v else None
    return {
        "dias": r.get("dias"), "cortados_por_la_caja": len(r.get("cortados_por_la_caja") or []),
        "propuestas": len(r["filas"]), "ganadas": len(ganadas),
        "perdidas": len(r["filas"]) - len(ganadas),
        "con_puntos": len(con_puntos), "pagado_M": round(pagado, 2), "puntos": puntos,
        "puntos_netos_sobre_el_sustituido": neto,
        "puntos_por_M": None if nuevo_pm is None else round(nuevo_pm, 2),
        "viejo_compras": len(r["lo_viejo"]), "viejo_con_puntos": len(viejo),
        "viejo_pagado_M": round(pagado_v, 2), "viejo_puntos": puntos_v,
        "viejo_puntos_por_M": None if viejo_pm is None else round(viejo_pm, 2),
        "violaciones_de_caja": r["violaciones"],
        "cumple": (nuevo_pm is not None and viejo_pm is not None and nuevo_pm > viejo_pm
                   and r["violaciones"] == 0),
    }


def pintar(r, s) -> None:
    print("=" * 100)
    print("LA PRUEBA DE LA MEJORA (hacia atras, con PUNTOS REALES)")
    print("=" * 100)
    for f in r["filas"]:
        print(f"  {f['dia']}  entra {f['entra']!s:<20} (pos {f['posicion']}) sale {f['sale']}: "
              f"puja {f['puja']:,} ({f['prima']:+.1%}, P {f['p_ganar']}) rival "
              f"{'-' if f['rival'] is None else format(f['rival'], '+.1%')} -> "
              f"{'GANADA' if f['ganada'] else 'perdida'}; xP {f['ganancia_xp']:+} /ronda; "
              f"puntos {f['puntos_entra']} (sale {f['puntos_sale']}) en {f['rondas']} rondas")
    print()
    print("  CUMPLIAN EL CRITERIO Y NO CABIAN EN LA CAJA:")
    for f in r.get("cortados_por_la_caja") or []:
        print(f"    {f['dia']}  {f['entra']}  puja {f['puja']:,}  caja {f['caja']:,}  {f['por_que']}")
    print()
    print("  LO VIEJO (compras al Computer ganadas):")
    for f in r["lo_viejo"]:
        print(f"    {f['dia']}  {f['pid']}  {f['importe']:,}  puntos {f['puntos']} "
              f"en {f['rondas']} rondas  ({f['intencion']})")
    print()
    for k, v in s.items():
        print(f"  {k:36s} {v}")
    print()
    print("  CRITERIO DE ENCENDIDO: " + ("CUMPLE" if s["cumple"] else "NO CUMPLE") +
          " (mas puntos por M que lo viejo y 0 violaciones de caja)")


def main(argv=None) -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--repo", default=str(RAIZ_DEL_CODIGO))
    a.add_argument("--status", required=True)
    a.add_argument("--calendario", required=True)
    a.add_argument("--desde", default="2026-10-20")
    a.add_argument("--hasta", default="2026-12-04")
    a.add_argument("--json", action="store_true")
    args = a.parse_args(argv)
    datos = leer_todo(args.repo, args.status, args.calendario)
    r = simular(datos, args.desde, args.hasta)
    s = resumen(r)
    if args.json:
        print(json.dumps({"resumen": s, **r}, ensure_ascii=False, indent=1, default=str))
    else:
        pintar(r, s)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
