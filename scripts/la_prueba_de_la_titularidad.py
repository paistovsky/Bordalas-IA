"""
LA PRUEBA DE LA TITULARIDAD (16/12/2026). SOLO LECTURA.

LA PREGUNTA

    ¿Gana puntos el once que se escribe con EL ONCE PESA LA TITULARIDAD
    (`BORDALAS_EL_ONCE_PESA_LA_TITULARIDAD`: la participacion por raiz de P,
    el 0 % con la marca del cero pesando como un 5 % y nadie con P > 0 por
    debajo, segunda revision del 17/12; el 0 % sin la marca, con su tabla,
    tambien como un 5 %, tercera mirada del 18/12) frente al de hoy? Con
    PUNTOS REALES.

    Criterio del gestor para construirlo: gana en el total de las rondas
    repetidas y no pierde mas de 3 puntos en ninguna.

COMO LO REPITE

    Con las piezas de `scripts/la_prueba_del_once.py` (la misma foto de FF
    de la mañana del primer saque, la plantilla del marcador, la calidad,
    los puntos reales y el mismo selector, que es una APROXIMACION a
    `build_lineup`: ver su docstring). La vara es la de verdad
    (`lineup_engine.weekly_expected_value`), con EL CERO DE FF como en
    produccion (encendido desde el 09/12; aqui con la jornada de la foto o
    estimada por el calendario) en las dos variantes:

        hoy           la vara de siempre
        titularidad   la misma con `peso_de_la_titularidad=EXPONENTE` y
                      `suelo_de_la_titularidad=PARTICIPACION_AL_CERO_DE_FF`

    Ronda a ronda: el once de cada una, sus puntos reales, la diferencia y
    el bootstrap por ronda de la suma de diferencias. Con `--rivales`, lo
    mismo con las plantillas de los rivales que guarde el status.json mas
    cercano antes del primer saque (como mucho 6 h antes; desde el 23/11):
    no es su once, es la misma regla con otras plantillas.

LO QUE NO MIDE

    La foto es la de la mañana; el once se escribe en la ultima vuelta
    antes del saque. El selector no lleva cobertura, calendario,
    confirmada ni local/visitante. Con pocas rondas y pocos onces
    cambiados, el bootstrap es estrecho porque casi todas las diferencias
    son 0: se dice cuantos onces cambian.

COMO SE USA

    python3 -I scripts/la_prueba_de_la_titularidad.py \\
        --calendario data/calendar/laliga_calendar.json \\
        [--estados CARPETA ...] [--rondas 10 11 ...] [--rivales] [--json SALIDA.json]

    Los status.json de los artefactos son datos no fiables: se leen como
    JSON y nada mas. No escribe nada salvo `--json`, si se pide.
"""

from __future__ import annotations

import argparse
import json
import random
import sys

from datetime import timedelta
from pathlib import Path


RAIZ = Path(__file__).resolve().parent.parent

if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from scripts import la_prueba_del_once as LPO  # noqa: E402


VARIANTES = ("hoy", "titularidad")

RONDAS = (10, 11, 12, 13, 14, 15, 16)

# Las plantillas de los rivales: el status.json de como mucho 6 h antes.
ANTES_DEL_SAQUE = timedelta(hours=6)

SEMILLA = 20261216
REMUESTREOS = 20_000

elegir_el_once = LPO.elegir_el_once


def la_vara(jerarquia, titular, posicion, calidad, variante, cero=False):
    """La vara de verdad. `cero`: EL CERO DE FF le toca (0 % de una pagina
    de la jornada), como en produccion."""
    from src.analysis.el_once_pesa_la_titularidad import EXPONENTE
    from src.analysis.lineup_engine import (
        PARTICIPACION_AL_CERO_DE_FF,
        weekly_expected_value,
    )

    argumentos = {}
    if cero:
        argumentos["participacion_al_cero"] = PARTICIPACION_AL_CERO_DE_FF
    if variante == "titularidad":
        argumentos["peso_de_la_titularidad"] = EXPONENTE
        # EL SUELO DEL PESO (segunda revision, 17/12/2026): con EL CERO DE
        # FF puesto, como en produccion, `prepare_players` se lo pasa a todos.
        argumentos["suelo_de_la_titularidad"] = PARTICIPACION_AL_CERO_DE_FF
    return weekly_expected_value(jerarquia, titular, position=posicion, quality=calidad, **argumentos)


def ficha(pid, posicion, ff, estado, calidad, variante, cero=False):
    """Como `la_prueba_del_once.ficha_del_jugador`, con la vara de esta
    prueba: vara x 1e6 + 3000 + FF% x 100 - 500 si es dudoso, y la regla
    del Dios."""
    from src.analysis.lineup_engine import (
        MANDATORY_HIERARCHY_BONUS,
        MANDATORY_HIERARCHY_VALUE,
        NO_ALINEABLE,
        suelo_sin_pronostico,
    )

    bloqueado = estado in LPO.BLOQUEADOS
    dudoso = estado in LPO.DUDOSOS
    titular = jerarquia = parte = None
    if ff is not None:
        titular, jerarquia, parte = (list(ff) + [None, None, None])[:3]
    vara = None
    if bloqueado:
        score = NO_ALINEABLE
    elif titular is None or isinstance(titular, bool):
        score = suelo_sin_pronostico()
    else:
        vara = la_vara(jerarquia, float(titular), posicion, calidad, variante, cero)
        score = vara * 1_000_000.0 + 3_000.0 + float(titular) * 100.0 + (-500.0 if dudoso else 0.0)
        if int(jerarquia or 0) == MANDATORY_HIERARCHY_VALUE:
            sentado = float(titular) <= 0 and (estado not in ("ok", "", None, "warned") or bool(parte))
            if not sentado:
                score += MANDATORY_HIERARCHY_BONUS
    return {"id": pid, "posicion": posicion, "elegible": not bloqueado, "dudoso": dudoso,
            "score": score, "vara": vara, "titular": titular}


def bootstrap(diferencias, remuestreos=REMUESTREOS, semilla=SEMILLA):
    """IC del 95 % de la SUMA de las diferencias, remuestreando rondas.
    (None, None) sin diferencias."""
    if not diferencias:
        return (None, None)
    azar = random.Random(semilla)
    n = len(diferencias)
    sumas = sorted(sum(azar.choice(diferencias) for _ in range(n)) for _ in range(remuestreos))
    return (sumas[int(0.025 * remuestreos)], sumas[int(0.975 * remuestreos) - 1])


def los_onces(plantilla, pos, ff, estado, calidades, cero, puntos):
    salida = {}
    for variante in VARIANTES:
        fichas = [ficha(p, pos.get(p), ff.get(p), estado.get(p), calidades.get(p), variante, cero.get(p, False))
                  for p in plantilla]
        dibujo, once = elegir_el_once(fichas)
        pts = [puntos[p]["pts"] for p in once]
        salida[variante] = {
            "dibujo": dibujo,
            "once": once,
            "puntos": None if any(x is None for x in pts) else sum(pts),
        }
    return salida


def _la_ronda(ronda, contexto):
    """Lo comun de una ronda: la foto de la mañana con la jornada de cada
    pagina (o estimada) y quien lleva el cero."""
    calendario = contexto["calendario"]
    saque = calendario["primer_saque"].get(ronda)
    if saque is None:
        return None
    foto_ff = LPO.la_foto_de_ff(contexto["titularidad"], saque, ronda)
    if foto_ff is None:
        return None
    ff = {int(k): v for k, v in (foto_ff.get("ff") or {}).items()}
    estado = {int(k): v for k, v in (foto_ff.get("biwenger") or {}).items()}
    raros = LPO.equipos_de_otra_jornada(
        calendario, LPO._instante(foto_ff.get("ff_at") or foto_ff.get("at")), ronda)
    paginas = LPO.las_paginas_de_la_ronda(foto_ff)
    LPO.con_las_fichas(ff, paginas, foto_ff)

    def cero_de(pid):
        v = ff.get(pid)
        if not v or v[0] is None or isinstance(v[0], bool) or float(v[0]) != 0.0:
            return False
        return LPO.de_esta_jornada_por_la_foto(
            pid, paginas, foto_ff.get("ff_jornada"), contexto["equipo"], raros) is True

    return {"saque": saque, "foto_ff": foto_ff, "ff": ff, "estado": estado, "cero_de": cero_de}


def _la_plantilla(ronda, base, plantilla, pos, contexto):
    calidades = {}
    for p in plantilla:
        jerarquia = (base["ff"].get(p) or [None, None])[1]
        calidades[p] = LPO.la_calidad(p, jerarquia, contexto["fotos"], base["saque"], contexto["pasada"])[0]
    puntos = {p: LPO.puntos_de_la_ronda(p, ronda, contexto["equipo"].get(p), contexto["calendario"],
                                        contexto["fotos"]) for p in plantilla}
    cero = {p: base["cero_de"](p) for p in plantilla}
    return los_onces(plantilla, pos, base["ff"], base["estado"], calidades, cero, puntos), puntos


def la_prueba(repo, calendario_ruta, carpetas, rondas=RONDAS, rivales=False, datos=None):
    datos = Path(datos) if datos is not None else repo / "data" / "intelligence"
    marcador = json.loads((datos / "marcador.json").read_text(encoding="utf-8")).get("jornadas") or {}
    onces = {int(d.get("matchday") or 0): d for d in LPO._leer_jsonl(datos / "onces_de_la_jornada.jsonl")}
    estados = LPO.cargar_estados(carpetas, repo)
    contexto = {
        "calendario": LPO.cargar_calendario(calendario_ruta),
        "titularidad": LPO._leer_jsonl(datos / "la_titularidad_del_dia.jsonl"),
        "equipo": LPO.equipos_de_los_jugadores(estados),
        "pasada": LPO.puntos_de_la_temporada_pasada(estados),
        "fotos": LPO.fotos_de_puntos(datos, estados, marcador),
    }
    informe = {"rondas": {}, "no_reconstruibles": {}, "rivales": {}}
    for ronda in rondas:
        base = _la_ronda(ronda, contexto)
        if base is None:
            informe["no_reconstruibles"][ronda] = "sin calendario o sin foto de FF de la mañana del saque"
            continue
        once_real = [int(x) for x in (onces.get(ronda) or {}).get("players") or []]
        rid, entrada = LPO.la_plantilla_de_la_ronda(marcador, base["saque"], once_real)
        if entrada is None:
            informe["no_reconstruibles"][ronda] = "sin plantilla en el marcador"
            continue
        plantilla = [int(x["id"]) for x in entrada.get("plantilla") or []]
        pos = {int(x["id"]): int(x.get("position") or 0) for x in entrada.get("plantilla") or []}
        nombres = {int(x["id"]): x.get("name") for x in entrada.get("plantilla") or []}
        variantes, puntos = _la_plantilla(ronda, base, plantilla, pos, contexto)
        if variantes["hoy"]["puntos"] is None:
            informe["no_reconstruibles"][ronda] = "a alguno del once de hoy le faltan los puntos"
            continue
        hoy = variantes["hoy"]
        informe["rondas"][ronda] = {
            "marcador": rid,
            "variantes": variantes,
            "el_escrito": sorted(once_real) == sorted(hoy["once"]) and
            (onces.get(ronda) or {}).get("formation") in (None, hoy["dibujo"]),
            "entran": [nombres.get(p) for p in variantes["titularidad"]["once"] if p not in hoy["once"]],
            "salen": [nombres.get(p) for p in hoy["once"] if p not in variantes["titularidad"]["once"]],
            "puntos_de_los_que_cambian": {
                nombres.get(p): puntos[p]["pts"]
                for p in set(hoy["once"]) ^ set(variantes["titularidad"]["once"])
            },
            "a_toro_pasado": LPO.el_mejor_a_toro_pasado(plantilla, pos, puntos),
        }
        if not rivales:
            continue
        cerca = [(c, s) for c, _, s in estados
                 if base["saque"] - ANTES_DEL_SAQUE <= c < base["saque"]
                 and ((s.get("rival_squads") or {}).get("managers"))]
        if not cerca:
            continue
        cuando, s = cerca[-1]
        for m in s["rival_squads"]["managers"]:
            if m.get("is_current_user") or not m.get("players"):
                continue
            jugadores = m["players"]
            plantilla_r = [int(j["id"]) for j in jugadores]
            pos_r = {int(j["id"]): int(j.get("position") or 0) for j in jugadores}
            variantes_r, _ = _la_plantilla(ronda, base, plantilla_r, pos_r, contexto)
            if any(v["puntos"] is None for v in variantes_r.values()):
                continue
            informe["rivales"][f"J{ronda} {m.get('name')}"] = variantes_r
    informe["resumen"] = resumen(informe)
    return informe


def _cambia(a, b):
    return (a["dibujo"], sorted(a["once"])) != (b["dibujo"], sorted(b["once"]))


def resumen(informe):
    salida = {}
    for clave, filas in (("nuestro", {k: v["variantes"] for k, v in informe["rondas"].items()}),
                         ("rivales", informe["rivales"])):
        difs = [v["titularidad"]["puntos"] - v["hoy"]["puntos"] for v in filas.values()]
        salida[clave] = {
            "n": len(difs),
            "hoy": sum(v["hoy"]["puntos"] for v in filas.values()),
            "titularidad": sum(v["titularidad"]["puntos"] for v in filas.values()),
            "diferencia": sum(difs),
            "peor": min(difs) if difs else None,
            "mejor": max(difs) if difs else None,
            "ic95": bootstrap(difs),
            "onces_cambiados": sum(1 for v in filas.values() if _cambia(v["hoy"], v["titularidad"])),
        }
    n = salida["nuestro"]
    salida["cumple"] = bool(n["n"]) and n["diferencia"] > 0 and (n["peor"] is not None and n["peor"] >= -3)
    return salida


def imprimir(informe):
    print("LA PRUEBA DE LA TITULARIDAD — puntos reales del once elegido (foto de FF de la mañana)")
    for ronda, motivo in sorted(informe["no_reconstruibles"].items()):
        print(f"J{ronda}: NO se puede repetir: {motivo}")
    print(f"{'':6s}{'hoy':>12s}{'titularidad':>14s}{'dif':>6s}  a toro pasado  cambios")
    for ronda, f in sorted(informe["rondas"].items()):
        h, t = f["variantes"]["hoy"], f["variantes"]["titularidad"]
        cambio = (f"entran {', '.join(map(str, f['entran']))}; salen {', '.join(map(str, f['salen']))} "
                  f"{f['puntos_de_los_que_cambian']}") if _cambia(h, t) else "-"
        toro = f["a_toro_pasado"]
        print(f"J{ronda:<4d} {h['dibujo']} {h['puntos']:>4d}   {t['dibujo']} {t['puntos']:>4d}  "
              f"{t['puntos'] - h['puntos']:+4d}   {toro[0] if toro else '-':>4}   {cambio}"
              + ("" if f["el_escrito"] else "   (hoy NO es el once que apunto el libro)"))
    r = informe["resumen"]
    for clave, titulo in (("nuestro", "NUESTRO ONCE"), ("rivales", "LOS RIVALES (otras plantillas, misma regla)")):
        x = r[clave]
        if not x["n"]:
            continue
        ic = x["ic95"]
        print(f"{titulo}: {x['n']} plantilla-ronda, hoy {x['hoy']}, titularidad {x['titularidad']}, "
              f"diferencia {x['diferencia']:+d} (peor {x['peor']:+d}, mejor {x['mejor']:+d}), "
              f"IC95 bootstrap por plantilla-ronda [{ic[0]:+d}, {ic[1]:+d}], onces cambiados {x['onces_cambiados']}")
    if r["nuestro"]["n"]:
        print(f"  ~{r['nuestro']['diferencia'] * LPO.EUROS_POR_PUNTO:+,d} € a {LPO.EUROS_POR_PUNTO:,d} € por punto".replace(",", "."))
    print("CRITERIO (gana en el total y no pierde mas de 3 en ninguna ronda): "
          + ("CUMPLE" if r["cumple"] else "NO CUMPLE"))
    print("OJO: la foto es la de la mañana y el selector es una aproximacion a build_lineup; "
          "con pocos onces cambiados, el total depende de muy pocas decisiones.")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="La prueba hacia atras de la titularidad (solo lectura).")
    parser.add_argument("--repo", default=str(RAIZ))
    parser.add_argument("--calendario", default=None, help="laliga_calendar.json (no esta en git)")
    parser.add_argument("--estados", nargs="*", default=[], help="carpetas con artefactos (status.json)")
    parser.add_argument("--rondas", nargs="*", type=int, default=None)
    parser.add_argument("--rivales", action="store_true", help="tambien las plantillas de los rivales")
    parser.add_argument("--json", default=None)
    args = parser.parse_args(argv)
    repo = Path(args.repo)
    calendario = Path(args.calendario) if args.calendario else repo / "data" / "calendar" / "laliga_calendar.json"
    if not calendario.exists():
        print(f"Falta el calendario ({calendario}): no esta en git, hay que darselo con --calendario.")
        return 2
    informe = la_prueba(repo, calendario, args.estados, tuple(args.rondas or RONDAS), args.rivales)
    imprimir(informe)
    if args.json:
        Path(args.json).write_text(json.dumps(informe, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
