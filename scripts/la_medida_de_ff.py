"""
QUE SE VEA SI FF FALLA (30/12/2026, V7): la medida, solo con ficheros del
repo (sin red, sin credenciales, no escribe nada).

1. LOS ESTADOS CON APERCIBIDO. En `data/intelligence/la_titularidad_del_dia.
   jsonl` (la foto de cada mañana: el `data-estado` de FF y el estado de
   Biwenger de cada jugador el mismo dia), que estado de Biwenger tiene cada
   codigo de FF y su % de titular medio. Es lo que dice que 1 = disponible
   apercibido, 31 = tocado apercibido, 41 = duda apercibida y 51 = lesionado
   apercibido.

2. EL TTL DE FF. Las vueltas de verdad (la hora de cada apunte de
   `data/solvency/bitacora_del_saldo.jsonl`, uno por vuelta) y el calendario
   (rehecho con `data/calendar/calendar_changes.jsonl`, la ultima hora de
   cada partido): cuantas veces se bajan las 20 paginas de FF con el TTL de
   siempre y con el de QUE SE VEA SI FF FALLA (55 min como poco salvo
   en las 2 h antes del primer partido de una ronda), cuantas vueltas de esa
   ventana usarian un tablero viejo (debe ser 0 con los dos) y la edad del
   tablero con el que se decide. Aproximaciones: el refresco se escribe 15 s
   despues de mirarlo (lo que tardan las 20 paginas en el archivo), el cierre
   es el primer partido de la proxima ronda menos 15 min, y no se cuentan los
   refrescos por cambio de jornada ni los fallos de FF.

USO
    python scripts/la_medida_de_ff.py
"""

from __future__ import annotations

import json
import os
import statistics
import sys

from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.intelligence.ff_se_ve_si_falla import ENV                  # noqa: E402

ARCHIVO = RAIZ / "data" / "intelligence" / "la_titularidad_del_dia.jsonl"
BITACORA = RAIZ / "data" / "solvency" / "bitacora_del_saldo.jsonl"
CAMBIOS = RAIZ / "data" / "calendar" / "calendar_changes.jsonl"

ESCRIBIR = timedelta(seconds=15)


def _jsonl(ruta: Path):
    with ruta.open(encoding="utf-8") as fichero:
        for linea in fichero:
            linea = linea.strip()
            if linea:
                try:
                    yield json.loads(linea)
                except ValueError:
                    continue


def los_estados() -> dict:
    """{codigo: {"n", "biwenger": Counter, "titular_medio"}}."""
    por_codigo: dict = defaultdict(lambda: {"n": 0, "biwenger": Counter(), "titular": []})
    dias = set()
    for r in _jsonl(ARCHIVO):
        campos = r.get("campos_ff") or []
        if "parte" not in campos:
            continue
        i_parte, i_titular = campos.index("parte"), campos.index("titular")
        biwenger = r.get("biwenger") or {}
        dias.add(r.get("dia"))
        for pid, valores in (r.get("ff") or {}).items():
            try:
                codigo = valores[i_parte]
            except (IndexError, TypeError):
                continue
            fila = por_codigo[codigo]
            fila["n"] += 1
            fila["biwenger"][biwenger.get(pid, "?")] += 1
            if isinstance(valores[i_titular], (int, float)):
                fila["titular"].append(valores[i_titular])
    salida = {}
    for codigo, fila in por_codigo.items():
        salida[codigo] = {
            "n": fila["n"],
            "biwenger": dict(fila["biwenger"].most_common()),
            "titular_medio": (round(statistics.mean(fila["titular"]), 1)
                              if fila["titular"] else None),
        }
    return {"dias": len(dias), "codigos": salida}


def el_calendario() -> dict:
    partidos: dict = {}
    for r in _jsonl(CAMBIOS):
        clave = (r.get("matchday"), r.get("home"), r.get("away"))
        if r.get("new_kickoff"):
            partidos[clave] = r["new_kickoff"]
    por_jornada: dict = defaultdict(list)
    for (jornada, local, visitante), hora in partidos.items():
        por_jornada[jornada].append({"kickoff": hora, "home": local, "away": visitante})
    return {"matchdays": [{"matchday": j, "matches": m} for j, m in sorted(
        por_jornada.items(), key=lambda x: (x[0] is None, x[0] or 0))]}


def las_vueltas() -> list:
    horas = []
    for r in _jsonl(BITACORA):
        try:
            hora = datetime.fromisoformat(str(r.get("at")).replace("Z", "+00:00"))
        except ValueError:
            continue
        horas.append(hora if hora.tzinfo else hora.replace(tzinfo=timezone.utc))
    return sorted(set(horas))


def simular(vueltas: list, rondas: list, encendido: bool) -> dict:
    from src.intelligence.jornada_perfecta_provider import calculate_refresh_seconds
    from src.intelligence import ff_se_ve_si_falla as F

    antes = os.environ.get(ENV)
    if encendido:
        os.environ[ENV] = "1"
    else:
        os.environ.pop(ENV, None)
    try:
        inicios = sorted(r["inicio"] for r in rondas)
        escrito = None
        bajadas = 0
        edades, edades_ventana, viejas_en_ventana = [], [], 0
        for t in vueltas:
            proxima = next((x for x in inicios if x > t), None)
            al_saque = None if proxima is None else (proxima - t).total_seconds()
            al_cierre = None if al_saque is None else al_saque - 15 * 60
            ttl = calculate_refresh_seconds(
                al_cierre, para_ff=True, segundos_al_primer_partido=al_saque,
                horas_a_la_ronda=None if al_saque is None else al_saque / 3600)
            edad = None if escrito is None else (t - escrito).total_seconds()
            ventana = F._dentro(al_saque)
            if edad is None or edad >= ttl:
                bajadas += 1
                escrito = t + ESCRIBIR
                usada = 0.0
            else:
                usada = edad
                if ventana:
                    viejas_en_ventana += 1
            edades.append(usada / 60)
            if ventana:
                edades_ventana.append(usada / 60)
        return {
            "vueltas": len(vueltas),
            "bajadas": bajadas,
            "edad_media_min": round(statistics.mean(edades), 1) if edades else None,
            "edad_maxima_min": round(max(edades), 1) if edades else None,
            "vueltas_en_ventana": len(edades_ventana),
            "viejas_en_ventana": viejas_en_ventana,
            "edad_maxima_en_ventana_min": (round(max(edades_ventana), 1)
                                           if edades_ventana else None),
        }
    finally:
        os.environ.pop(ENV, None)
        if antes is not None:
            os.environ[ENV] = antes


def los_huecos(vueltas: list) -> dict:
    huecos = [(b - a).total_seconds() / 60 for a, b in zip(vueltas, vueltas[1:])]
    tramos = Counter()
    for h in huecos:
        tramos["<55" if h < 55 else "55-58" if h < 58 else "58-62" if h < 62
               else "62-125" if h < 125 else ">=125"] += 1
    return dict(sorted(tramos.items()))


def main() -> None:
    from src.analysis.la_proxima_jornada import las_rondas

    estados = los_estados()
    print(f"1. LOS ESTADOS DE FF ({estados['dias']} dias de la foto de la mañana)")
    print(f"   {'codigo':>6} {'dias-jug':>9} {'% FF':>6}  Biwenger")
    for codigo in sorted(estados["codigos"], key=lambda c: (c is None, c if isinstance(c, int) else 0)):
        fila = estados["codigos"][codigo]
        print(f"   {str(codigo):>6} {fila['n']:>9} {str(fila['titular_medio']):>6}  {fila['biwenger']}")

    vueltas = las_vueltas()
    rondas = las_rondas(el_calendario())
    print()
    print(f"2. EL TTL DE FF ({len(vueltas)} vueltas de verdad, "
          f"{vueltas[0]:%d/%m %H:%M} - {vueltas[-1]:%d/%m %H:%M} UTC; {len(rondas)} rondas)")
    print(f"   huecos entre vueltas (min): {los_huecos(vueltas)}")
    hoy = simular(vueltas, rondas, encendido=False)
    nuevo = simular(vueltas, rondas, encendido=True)
    for nombre, r in (("de siempre", hoy), ("55 min   ", nuevo)):
        print(f"   TTL {nombre}: {r['bajadas']} bajadas de FF en {r['vueltas']} vueltas; "
              f"edad del tablero al decidir media {r['edad_media_min']} min, maxima "
              f"{r['edad_maxima_min']} min; en las 2 h antes de una ronda "
              f"{r['vueltas_en_ventana']} vueltas, {r['viejas_en_ventana']} con tablero "
              f"viejo (maxima {r['edad_maxima_en_ventana_min']} min)")
    print(f"   ahorro: {hoy['bajadas'] - nuevo['bajadas']} bajadas "
          f"({(hoy['bajadas'] - nuevo['bajadas']) * 20} paginas)")


if __name__ == "__main__":
    main()
