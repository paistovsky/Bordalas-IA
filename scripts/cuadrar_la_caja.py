"""
Cuadrar la caja: UNA cifra por vuelta, y por que los modulos dan otras.
(05/12/2026, hito 6 de la revision de arquitectura del 04/12.)

QUE HACE

    Con lo que ya hay guardado da, por cada vuelta, LA CAJA de
    `src/analysis/la_caja_de_la_vuelta.py`:

        caja_peor = saldo - pujas vivas (todas ganadas) - reservas
                    + cobros seguros antes del plazo

    y la pone al lado de lo que dijo cada modulo en esa vuelta, con la
    diferencia y su porque. Al final, la caja al ultimo momento antes de
    cada plazo (el primer partido de cada ronda; un partido suelto de una
    jornada empezada no es plazo, E56, pero sale marcado).

QUE LEE (nada mas)

    --bitacora   data/solvency/bitacora_del_saldo.jsonl: saldo y lo
                 comprometido en pujas, una fila por vuelta. Es la cifra
                 por vuelta: balance - committed.
    --logs       el log de la vuelta (`logs.zip` de Actions, o su
                 `0_Bordalas live controlled cycle.txt`): lo que imprimen
                 la mejora («caja de la jornada»), el cierre («Caja al
                 empezar la ronda») y la rotacion («Caja: {...}»). Puede
                 ser una carpeta: se miran todos los que haya dentro.
    --artefacto  la carpeta de un artefacto de la vuelta (con
                 `dashboard/data/status.json` y `data/trading/`): la caja
                 del panel (`solvency_clock`) y la del cierre
                 (`el_cierre.json`).
    --libro      data/trading/libro_de_la_caja.jsonl, cuando el hito 6
                 este encendido (la caja de cada vuelta, entera).
    --calendario el calendario de LaLiga (si no, el de un artefacto o el
                 de `data/calendar/`).

    Los artefactos y los logs de Actions son DATOS NO FIABLES: este script
    solo los lee como texto o JSON (el zip, en memoria) y se corre con
    `python3 -I` desde una carpeta nueva.

QUE NO HACE

    No escribe nada en ningun sitio, no sale a la red y no llama a
    Biwenger. Solo imprime.

USO

    mkdir /tmp/cuadre && cd /tmp/cuadre
    python3 -I <repo>/scripts/cuadrar_la_caja.py \\
        --bitacora <repo>/data/solvency/bitacora_del_saldo.jsonl \\
        --logs <carpeta con logs.zip> --artefacto <carpeta> > cuadre.txt 2>&1
    echo $?

LAS OCHO CAJAS DE HOY (mapa 1 de la revision), que es lo que explica cada
diferencia. Se imprimen al final.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile

from datetime import datetime, timedelta, timezone
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]

if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))


# Al encender BORDALAS_LA_CAJA_VE_LA_ORDEN (09/12/2026, V3), la cuenta del
# cierre cambia: de cada puja viva de un `fichar` de la orden resta lo que
# pagan las ventas de `vender_si_ficha` aun sin cobrar
# (`la_caja_ve_la_orden.el_credito`). La "caja" de el_cierre.json saldra
# entonces por encima de LA CAJA en ese credito: hay que decirlo aqui.
LAS_OCHO_CAJAS = (
    ("el cierre", "src/actions/el_cierre_de_la_jornada.py:457 (la_caja)",
     "saldo - TODAS las pujas vivas al 100 % + lo cobrado en la vuelta",
     "Es LA CAJA sin cobros futuros: cuadra al euro salvo por lo que se cobra o "
     "se puja despues de la foto."),
    ("la mejora del once", "src/actions/la_mejora_del_once.py:1972 (la_caja) y "
     ":2175 (la_caja_de_la_jornada)",
     "saldo - pujas (las de la ronda y los chollos solo al 7 %) + inventario de la "
     "ronda y los chollos + ventas pendientes (la orden por su suelo / 0,90, la "
     "mejora al 95 %) - los `fichar` de la orden aun sin puja; minimo -1 M a 64 h o "
     "mas",
     "Mas que LA CAJA cuando cuenta ventas que aun no se han cobrado (02/12 18:00: "
     "+1.445.626 frente a -8.021.651); menos cuando resta un `fichar` que aun no se "
     "ha pujado (02/12 13:00: -7.632.151 frente a +5.398.249, Zabiri 13.419.900)."),
    ("la ronda de la mañana", "src/actions/la_ronda_de_la_manana.py:654 (el_colchon)",
     "saldo - todas las pujas + 92 % del valor de la cartera de la ronda",
     "Mas que LA CAJA en lo que vale la cartera: cuenta como caja jugadores que aun "
     "no se han vendido."),
    ("la rotacion", "src/actions/la_rotacion.py:221 (VENTA_ESTIMADA)",
     "saldo - pujas vivas + 95 % de las salidas que cobran antes de la ronda + lo "
     "aceptado en la vuelta",
     "Mas que LA CAJA en `cobros_esperados` (ventas probables, no seguras)."),
    ("los chollos", "src/actions/los_chollos.py:61 (HORAS_SOLO_CAJA)",
     "a menos de 72 h de la jornada, solo la caja (sin contar ventas); tope de 3 M "
     "al dia",
     "No es otra cifra sino otra regla: lejos de la jornada puja sin mirar la caja."),
    ("la orden del gestor", "src/actions/la_orden_del_gestor.py:790 "
     "(el_credito_de_sus_ventas)",
     "saldo - pujas + el credito de las ventas de `vender_si_ficha`",
     "Mas que LA CAJA en lo que la orden espera cobrar de sus ventas."),
    ("el motor viejo", "src/analysis/speculation_engine.py:42-50",
     "15 % del presupuesto por especulacion, 40 % por jugador, 60 % de "
     "MAX_SAFE_DEBT con el saldo en rojo",
     "Presupuesto sobre deuda: puede pujar con LA CAJA en negativo (Manu Sanchez, "
     "17/10, con -432.317)."),
    ("la cesta del reset", "src/analysis/la_subasta.py (apagada desde el 31/10)",
     "min(presupuesto, 3 x saldo)",
     "Hasta tres veces el saldo: dejo -944.976 con Dani Lorenzo (31/10)."),
)


# ============================================================
# LECTURAS (nunca lanzan)
# ============================================================

def _int(x):
    try:
        if x is None or isinstance(x, bool):
            return None
        return int(x)
    except (TypeError, ValueError, OverflowError):
        return None


def _hora(valor):
    if not valor:
        return None
    try:
        t = datetime.fromisoformat(str(valor).strip().lstrip("﻿").replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def _euros(n) -> str:
    try:
        return f"{int(n):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "?"


def leer_jsonl(ruta) -> list:
    try:
        lineas = Path(ruta).read_text(encoding="utf-8").splitlines()
    except Exception:                               # noqa: BLE001
        return []
    filas = []
    for linea in lineas:
        try:
            fila = json.loads(linea)
        except Exception:                           # noqa: BLE001
            continue
        if isinstance(fila, dict):
            filas.append(fila)
    return filas


def leer_json(ruta):
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except Exception:                               # noqa: BLE001
        return None


def _textos_de_logs(rutas) -> list:
    """[(nombre, texto)] de cada log: `.txt` o el log de la vuelta dentro de
    un `.zip` (en memoria, sin extraer nada)."""
    ficheros = []
    for ruta in rutas or []:
        p = Path(ruta)
        if p.is_dir():
            ficheros += sorted(p.rglob("*.zip")) + sorted(
                q for q in p.rglob("*.txt") if q.name.startswith("0_"))
        else:
            ficheros.append(p)
    salida = []
    for f in ficheros:
        try:
            if f.suffix == ".zip":
                with zipfile.ZipFile(f) as z:
                    nombres = [n for n in z.namelist() if n.endswith(".txt")
                               and Path(n).name.startswith("0_")]
                    if not nombres:
                        continue
                    texto = z.read(nombres[0]).decode("utf-8", "replace")
            else:
                texto = f.read_text(encoding="utf-8", errors="replace")
        except Exception:                           # noqa: BLE001
            continue
        salida.append((str(f.parent.name if f.suffix == ".zip" else f.name), texto))
    return salida


_MEJORA = re.compile(r"caja de la jornada (-?\d+)")
_CIERRE = re.compile(r"Caja al empezar la ronda: (-?[\d.]+)")
_ROTACION = re.compile(
    r"Caja: \{'saldo': (-?\d+), 'pujas_vivas': (-?\d+), 'cobros_esperados': (-?\d+), "
    r"'aceptado_en_esta_vuelta': (-?\d+), 'antes': (-?\d+)")
_RUN = re.compile(r"(?:runs/|dl_|dl_logs_|art_)(\d{9,})")


def una_vuelta_del_log(nombre, texto) -> dict:
    """Lo que dijo cada modulo en una vuelta, del log."""
    hora = None
    for linea in texto.splitlines()[:5]:
        # «2026-12-01T19:07:12.1234567Z ...»: los segundos bastan.
        hora = _hora(linea.lstrip("﻿")[:19] + "+00:00") if linea else None
        if hora:
            break
    m = _MEJORA.search(texto)
    c = _CIERRE.search(texto)
    r = _ROTACION.search(texto)
    run = _RUN.search(nombre)
    return {
        "run": run.group(1) if run else nombre,
        "hora": hora,
        "mejora": _int(m.group(1)) if m else None,
        "cierre": _int(c.group(1).replace(".", "")) if c else None,
        "rotacion": ({"saldo": _int(r.group(1)), "pujas": _int(r.group(2)),
                      "cobros_esperados": _int(r.group(3)), "aceptado": _int(r.group(4)),
                      "antes": _int(r.group(5))} if r else None),
    }


def una_vuelta_del_artefacto(carpeta) -> dict | None:
    carpeta = Path(carpeta)
    status = leer_json(carpeta / "dashboard" / "data" / "status.json") or {}
    v10 = leer_json(carpeta / "data" / "trading" / "v10_full_autonomous_status.json") or {}
    cierre = leer_json(carpeta / "data" / "trading" / "el_cierre.json") or {}
    reloj = status.get("solvency_clock") or {}
    if not status and not v10:
        return None
    return {
        "run": str(v10.get("run_id") or carpeta.name),
        "hora": _hora(v10.get("timestamp")) or _hora((status.get("meta") or {}).get("generated_at")),
        "saldo": _int((status.get("summary") or {}).get("balance")),
        "pujas": _int(reloj.get("committed_bids")),
        "panel": _int(reloj.get("effective_balance")),
        "cierre": _int(cierre.get("caja")),
        "cierre_plazo": (cierre.get("plazo") or {}).get("start") if isinstance(
            cierre.get("plazo"), dict) else None,
    }


# ============================================================
# LA CIFRA Y LAS DIFERENCIAS
# ============================================================

def la_fila_de(bitacora, hora, margen_min=40):
    """La fila de la bitacora mas cercana a `hora` (a `margen_min` o menos)."""
    if hora is None:
        return None
    mejor, lejos = None, None
    for fila in bitacora:
        t = _hora(fila.get("at"))
        if t is None:
            continue
        d = abs((t - hora).total_seconds())
        if d <= margen_min * 60 and (lejos is None or d < lejos):
            mejor, lejos = fila, d
    return mejor


def la_caja(saldo, pujas) -> int | None:
    """LA CAJA de una foto sin apuntes, con la misma cuenta del modulo."""
    from src.analysis.la_caja_de_la_vuelta import caja_peor

    if saldo is None:
        return None
    caja = {"foto": {"saldo": saldo, "pujas_vivas": (
        {"todas": {"amount": pujas or 0}}), "cobros_seguros": []}, "apuntes": []}
    return caja_peor(caja, None)


def _diferencia(modulo, suya, nuestra) -> str:
    if suya is None or nuestra is None:
        return ""
    d = suya - nuestra
    if d == 0:
        return f"{modulo} {_euros(suya)} (=)"
    return f"{modulo} {_euros(suya)} ({'+' if d > 0 else ''}{_euros(d)})"


def por_vuelta(vueltas, bitacora) -> list:
    """Una linea por vuelta: LA CAJA y lo que dijo cada modulo."""
    lineas = []
    for v in sorted(vueltas, key=lambda x: x.get("hora") or datetime.min.replace(
            tzinfo=timezone.utc)):
        fila = la_fila_de(bitacora, v.get("hora"))
        rot = v.get("rotacion") or {}
        saldo = v.get("saldo") or rot.get("saldo") or _int((fila or {}).get("balance"))
        pujas = v.get("pujas")
        if pujas is None:
            pujas = rot.get("pujas")
        if pujas is None and fila:
            pujas = _int(fila.get("committed"))
        nuestra = la_caja(saldo, pujas)
        partes = [_diferencia("cierre", v.get("cierre"), nuestra),
                  _diferencia("mejora", v.get("mejora"), nuestra),
                  _diferencia("rotacion", rot.get("antes"), nuestra),
                  _diferencia("panel", v.get("panel"), nuestra)]
        cuadre = ""
        if fila is not None and nuestra is not None:
            b = _int(fila.get("balance", 0)) - (_int(fila.get("committed")) or 0)
            # La bitacora la escribe el panel con la foto del PRINCIPIO de la
            # vuelta: lo que la vuelta puja o cobra despues no esta en ella
            # (es el hueco que tapa el libro de la caja).
            cuadre = "bitacora =" if b == nuestra else (
                f"bitacora {_euros(b)} ({'+' if b > nuestra else ''}{_euros(b - nuestra)}: "
                f"foto de antes de lo que escribio la vuelta)")
        hora = v.get("hora").astimezone(timezone(timedelta(hours=1))).strftime(
            "%d/%m %H:%M") if v.get("hora") else "?"
        lineas.append({"hora": hora, "run": v.get("run"), "caja": nuestra,
                       "texto": "  ".join(p for p in partes + [cuadre] if p),
                       "mejora": v.get("mejora"), "cierre": v.get("cierre"),
                       "rotacion": rot.get("antes")})
    return lineas


def por_plazo(bitacora, calendario) -> list:
    """La caja en la ultima vuelta antes de cada ronda que cae dentro de la
    bitacora, y si las pujas se resolvian antes del saque (el reset)."""
    from src.analysis.la_caja_de_la_vuelta import las_rondas

    if not bitacora:
        return []
    horas = [(_hora(f.get("at")), f) for f in bitacora if _hora(f.get("at"))]
    if not horas:
        return []
    desde, hasta = min(h for h, _ in horas), max(h for h, _ in horas)
    salida = []
    for r in las_rondas(calendario):
        inicio = _hora(r.get("inicio"))
        if inicio is None or not desde <= inicio <= hasta + timedelta(hours=1):
            continue
        antes = [(h, f) for h, f in horas if h <= inicio]
        if not antes:
            continue
        h, fila = max(antes, key=lambda x: x[0])
        saldo, pujas = _int(fila.get("balance")), _int(fila.get("committed")) or 0
        reset = h + timedelta(hours=float(fila.get("hours_to_reset") or 0))
        salida.append({
            "jornada": r.get("jornada"), "clase": r.get("clase"), "inicio": inicio,
            "es_plazo": r.get("es_plazo"), "suelto": r.get("suelto_sin_plazo"),
            "vuelta": h, "saldo": saldo, "pujas": pujas, "caja": la_caja(saldo, pujas),
            "reset_antes": bool(pujas) and reset <= inicio,
        })
    return salida


# ============================================================
# MAIN
# ============================================================

def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Una cifra de caja por vuelta (solo lectura).")
    p.add_argument("--bitacora", default=str(RAIZ / "data" / "solvency" / "bitacora_del_saldo.jsonl"))
    p.add_argument("--logs", nargs="*", default=[])
    p.add_argument("--artefacto", nargs="*", default=[])
    p.add_argument("--libro", default=str(RAIZ / "data" / "trading" / "libro_de_la_caja.jsonl"))
    p.add_argument("--calendario", default=None)
    p.add_argument("--ultimas", type=int, default=24,
                   help="vueltas de la bitacora que se enseñan sin log ni artefacto")
    args = p.parse_args(argv)

    bitacora = leer_jsonl(args.bitacora)
    vueltas = [una_vuelta_del_log(n, t) for n, t in _textos_de_logs(args.logs)]
    vistas = {str(v.get("run")) for v in vueltas}
    for carpeta in args.artefacto:
        v = una_vuelta_del_artefacto(carpeta)
        # La misma vuelta en dos artefactos (o en el log) sale una vez.
        if v and str(v.get("run")) not in vistas:
            vistas.add(str(v.get("run")))
            vueltas.append(v)

    calendario = leer_json(args.calendario) if args.calendario else None
    if calendario is None:
        for carpeta in args.artefacto:
            calendario = leer_json(Path(carpeta) / "data" / "calendar" / "laliga_calendar.json")
            if calendario:
                break
    if calendario is None:
        calendario = leer_json(RAIZ / "data" / "calendar" / "laliga_calendar.json")

    print("CUADRAR LA CAJA (solo lectura)")
    print("=" * 78)
    print(f"  bitacora: {len(bitacora)} vueltas; logs: {len(args.logs)} rutas, "
          f"{sum(1 for v in vueltas if 'mejora' in v)} vueltas leidas; "
          f"artefactos: {len(args.artefacto)}; calendario: {'si' if calendario else 'NO'}")
    print("  LA CAJA = saldo - pujas vivas (todas ganadas) - reservas + cobros seguros")
    print()

    if not vueltas and bitacora:
        for fila in bitacora[-max(args.ultimas, 0):]:
            vueltas.append({"run": "", "hora": _hora(fila.get("at")),
                            "saldo": _int(fila.get("balance")),
                            "pujas": _int(fila.get("committed")) or 0})

    lineas = por_vuelta(vueltas, bitacora)
    print("POR VUELTA (hora de Madrid, invierno)")
    for l in lineas:
        print(f"  {l['hora']}  {str(l['run'])[:12]:>12}  LA CAJA {_euros(l['caja']):>12}  "
              f"{l['texto']}")
    distintas = []
    for l in lineas:
        cifras = {c for c in (l["caja"], l["mejora"], l["cierre"], l["rotacion"]) if c is not None}
        if len(cifras) > 1:
            distintas.append(max(cifras) - min(cifras))
    print()
    print(f"  {len(lineas)} vueltas; con cajas distintas entre modulos: {len(distintas)}"
          + (f"; la mayor diferencia, {_euros(max(distintas))}" if distintas else ""))

    plazos = por_plazo(bitacora, calendario) if calendario else []
    if plazos:
        print()
        print("AL SAQUE DE CADA RONDA (la ultima vuelta antes del primer partido)")
        for r in plazos:
            marca = ("PLAZO" if r["es_plazo"] else "suelto, NO es plazo (E56)")
            nota = ""
            if r["pujas"]:
                nota = ("  las pujas se resolvian ANTES del saque" if r["reset_antes"]
                        else f"  las pujas se resolvian DESPUES: al saque, saldo "
                             f"{_euros(r['saldo'])}")
            print(f"  J{r['jornada']:<3} {r['clase']:<10} "
                  f"{r['inicio'].astimezone(timezone(timedelta(hours=1))):%d/%m %H:%M}  "
                  f"{marca:<26} LA CAJA {_euros(r['caja']):>12}{nota}")

    libro = leer_jsonl(args.libro)
    if libro:
        from src.analysis.la_caja_de_la_vuelta import cuadrar_con_la_bitacora

        print()
        print(f"EL LIBRO DE LA CAJA ({len(libro)} vueltas cerradas)")
        for fila in libro[-max(args.ultimas, 0):]:
            c = cuadrar_con_la_bitacora(fila.get("caja"), bitacora)
            print(f"  {fila.get('abierta_en', '?')[:16]}  {str(fila.get('vuelta'))[:12]:>12}  "
                  f"caja_peor {_euros(fila.get('caja_peor')):>12} al J{fila.get('jornada')}  "
                  f"apuntes {fila.get('apuntes')}  sin resultado "
                  f"{fila.get('reservas_sin_resultado')}  bitacora "
                  f"{'=' if c.get('cuadra') else _euros(c.get('diferencia'))}")

    print()
    print("LAS OCHO CAJAS DE HOY (por que no dan la misma cifra)")
    for nombre, donde, cuenta, porque in LAS_OCHO_CAJAS:
        print(f"  - {nombre} ({donde})")
        print(f"      cuenta: {cuenta}")
        print(f"      frente a LA CAJA: {porque}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
