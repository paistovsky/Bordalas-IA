"""
LA MEDIDA DE LAS DOS PASADAS (26/12/2026, V6)

QUE MIDE

    Que haria el cierre de la jornada (`el_cierre_de_la_jornada.decidir`) con
    CONSERVAR SE RESPETA encendido en la proxima ronda, con la plantilla y la
    orden de hoy, si `conservar` NO estuviera dentro de `proteger` (en
    `proteger` se queda solo lo que no esta en `conservar`: hoy, Yamal):

        SIN EL ARREGLO   el cierre de la V5 (`--antes`, por defecto el commit
                         que publico la V5: 6e3ec541), leido de git en local
        CON EL ARREGLO   el de este arbol (LAS DOS PASADAS)

    La caja de hoy y, como la ronda puede comprar a credito antes del cierre,
    una barrida de cajas al empezar la ronda (`--cajas`), a menos de 40 h
    (`--horas`, 30) y a 40 h o mas (50): a menos de 40 h el cierre ya retiro
    las pujas especulativas, asi que el rojo se modela como saldo.

    ENCADENADO (revision de la V6). Cada hora de arriba se decide desde cero,
    pero en produccion la vuelta de 50 h vende de verdad antes de que llegue
    la de 30 h. Por eso, por caja, tambien la cadena (`--encadenado`, 50 y
    30): se decide a 50 h, sus ACEPTAR_OFERTA_DEL_COMPUTER pasan a
    `vendidos` (fuera de la plantilla y cobrados en la caja) y se decide a
    30 h; el total vendido y la caja final, frente a decidir solo a 30 h,
    sin y con el arreglo.

DE DONDE SALE CADA COSA (solo lee; ni red, ni escrituras, ni `data/`)

    la orden          `config/la_orden_del_gestor.json`
    la plantilla      `data/intelligence/marcador.json`, la ultima ronda:
                      `plantilla` y el once escrito (`once_editable`)
    el libro de la    `data/trading/la_ronda.json` si esta (no va en git: vive
    ronda             en la cache de la vuelta); si no, lo que dice
                      `data/trading/libro_de_la_ronda.jsonl`: los de la
                      plantilla por los que la ronda pujo (freno PUJA) desde
                      el ultimo dia con el libro vacio (`expuesto` 0). El
                      informe dice cual uso y el `expuesto` del ultimo dia
    puntos y partidos `data/intelligence/puntos_por_jornada.jsonl` (la ultima)
    el precio         `data/autopilot/price_history.json` (el ultimo)
    el estado         `data/intelligence/la_titularidad_del_dia.jsonl`
    el saldo          `data/trading/libro_de_la_caja.jsonl` (la ultima vuelta;
                      su `plazo` es el inicio de la ronda)

    APROXIMACIONES (lo que el cierre de verdad lee del panel y aqui no hay):
    la titularidad es la parte de jornadas jugadas (como el informe de la
    mañana sin FF), el calendario es neutro (factor 1,0: sin equipos casados)
    y toda oferta del Computer llega al 95 % del valor. Sirven para ver A
    QUIEN elige cada cierre, no para el xP de nadie.

USO

    python scripts/el_cierre_en_dos_pasadas.py [--antes REF] [--horas 30 50]
        [--cajas 0 -500000 ...] [--ronda ID ID ...] [--encadenado 50 30]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
import tempfile

from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

ORDEN = RAIZ / "config" / "la_orden_del_gestor.json"
MARCADOR = RAIZ / "data" / "intelligence" / "marcador.json"
LIBRO_RONDA = RAIZ / "data" / "trading" / "la_ronda.json"
LIBRO_DE_LA_RONDA = RAIZ / "data" / "trading" / "libro_de_la_ronda.jsonl"
PUNTOS = RAIZ / "data" / "intelligence" / "puntos_por_jornada.jsonl"
PRECIOS = RAIZ / "data" / "autopilot" / "price_history.json"
TITULARIDAD = RAIZ / "data" / "intelligence" / "la_titularidad_del_dia.jsonl"
CAJA = RAIZ / "data" / "trading" / "libro_de_la_caja.jsonl"

# El commit que publico la V5 (el cierre con conservar en una pasada).
ANTES = "6e3ec541"
CIERRE = "src/actions/el_cierre_de_la_jornada.py"
HORAS = (30.0, 50.0)
# La cadena de vueltas: la primera vende de verdad antes de la siguiente.
ENCADENADO = (50.0, 30.0)
# Cajas al empezar la ronda (ademas de la de hoy).
CAJAS = (500_000, 0, -500_000, -1_000_000, -2_000_000, -3_000_000, -5_000_000,
         -8_000_000)
OFERTA = 0.95


def _int(x, defecto=None):
    try:
        if x is None or isinstance(x, bool):
            return defecto
        return int(x)
    except (TypeError, ValueError, OverflowError):
        return defecto


def leer_json(ruta, defecto=None):
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except Exception:                               # noqa: BLE001
        return defecto


def leer_jsonl(ruta) -> list:
    filas = []
    try:
        for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
            linea = linea.strip()
            if not linea:
                continue
            try:
                fila = json.loads(linea)
            except ValueError:
                continue
            if isinstance(fila, dict):
                filas.append(fila)
    except Exception:                               # noqa: BLE001
        pass
    return filas


# ============================================================
# LOS DATOS
# ============================================================

def la_ultima_ronda(marcador) -> dict:
    """La ultima ronda del marcador (la de `escrito_en` mas reciente)."""
    rondas = [r for r in ((marcador or {}).get("jornadas") or {}).values()
              if isinstance(r, dict)]
    if not rondas:
        return {}
    return max(rondas, key=lambda r: str(r.get("escrito_en") or r.get("visto") or ""))


def el_libro_de_la_ronda(plantilla, libro=None, filas=None) -> dict:
    """`{"ids", "de_donde", "expuesto"}`. `libro`: el de la ronda (`{id:
    importe}`) si se pudo leer. Si no, de `filas` (`libro_de_la_ronda.jsonl`):
    los de `plantilla` con una puja de la ronda (freno PUJA) desde el ultimo
    dia con el libro vacio."""
    plantilla = {_int(p) for p in plantilla if _int(p) is not None}
    if isinstance(libro, dict) and libro:
        return {"ids": sorted(p for p in (_int(k) for k in libro) if p in plantilla),
                "de_donde": "la_ronda.json", "expuesto": sum(_int(v, 0) or 0 for v in libro.values())}
    filas = [f for f in (filas or []) if isinstance(f, dict)]
    desde = 0
    for i, f in enumerate(filas):
        if f.get("expuesto") == 0:
            desde = i
    ids = set()
    for f in filas[desde:]:
        for m in f.get("mercado") or []:
            if isinstance(m, dict) and m.get("freno") == "PUJA" and _int(m.get("id")) in plantilla:
                ids.add(_int(m.get("id")))
    expuesto = next((f.get("expuesto") for f in reversed(filas) if f.get("expuesto") is not None),
                    None)
    return {"ids": sorted(ids), "de_donde": "libro_de_la_ronda.jsonl", "expuesto": expuesto}


def las_fichas(plantilla, puntos, precios, estados) -> list:
    """Las fichas para `decidir`. La titularidad, la parte de jornadas
    jugadas; sin equipo (calendario neutro)."""
    jornadas = max([_int(v[1], 0) or 0 for v in (puntos or {}).values()
                    if isinstance(v, list) and len(v) > 1] or [0])
    fichas = []
    for p in plantilla:
        pid = _int(p.get("id"))
        if pid is None:
            continue
        fila = (puntos or {}).get(str(pid)) or [None, None, None]
        jugados = _int(fila[1] if len(fila) > 1 else None, 0) or 0
        precio = _int(((precios or {}).get(str(pid)) or {}).get("p", [None])[-1]) \
            or _int(fila[2] if len(fila) > 2 else None, 0) or 0
        fichas.append({
            "id": pid, "name": p.get("name"), "position": _int(p.get("position")),
            "team_id": None, "points": _int(fila[0], 0) or 0, "played": jugados,
            "starter_probability": round(100.0 * jugados / jornadas, 1) if jornadas else None,
            "price": precio, "status": (estados or {}).get(str(pid)) or "ok",
        })
    return fichas


def el_contexto(inicio) -> dict:
    """Tres rondas principales sin partidos: el xP neutro (factor 1,0)."""
    rondas = [{"label": f"Ronda {i + 1}", "start": inicio if i == 0 else None,
               "principal": True, "matches": []} for i in range(3)]
    return {"rondas": rondas, "ids": {}, "duros": set(), "tramos": {}}


def la_orden_sin_proteger_conservar(orden) -> dict:
    """`{"conservados", "protegidos"}`: los de `conservar` y `fichar`, y
    `proteger` sin los de `conservar` (como si conservar no estuviera dentro
    de proteger)."""
    orden = orden if isinstance(orden, dict) else {}
    conservar = {_int(x.get("player_id")) for x in orden.get("conservar") or []
                 if isinstance(x, dict)} - {None}
    fichar = {_int(x.get("player_id")) for x in orden.get("fichar") or []
              if isinstance(x, dict)} - {None}
    proteger = {_int(x.get("player_id")) for x in orden.get("proteger") or []
                if isinstance(x, dict)} - {None}
    protegidos = (proteger - conservar) | fichar
    # `la_orden_del_gestor.conservados()`: conservar, proteger y fichar.
    return {"conservados": sorted(conservar | protegidos), "protegidos": sorted(protegidos)}


def el_cierre_de(ref) -> object | None:
    """El modulo del cierre de `ref`, de git en local (sin red). None si no
    se puede (un clon sin ese commit)."""
    try:
        fuente = subprocess.run(["git", "show", f"{ref}:{CIERRE}"], cwd=RAIZ,
                                capture_output=True, check=True).stdout
    except Exception:                               # noqa: BLE001
        return None
    carpeta = Path(tempfile.mkdtemp(prefix="el_cierre_antes_"))
    ruta = carpeta / "el_cierre_antes.py"
    ruta.write_bytes(fuente)
    spec = importlib.util.spec_from_file_location("el_cierre_antes", ruta)
    modulo = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(modulo)
    except Exception:                               # noqa: BLE001
        return None
    return modulo


# ============================================================
# LA MEDIDA (pura, con los datos ya leidos)
# ============================================================

def encadenar(modulo, base, conservados, horas=ENCADENADO) -> dict:
    """
    Las vueltas de `horas`, una tras otra, con el `decidir` de `modulo`:
    lo que acepta cada una (ACEPTAR_OFERTA_DEL_COMPUTER) pasa a `vendidos` de
    la siguiente (fuera de la plantilla, cobrado en la caja).
    `{"vendidos", "por_vuelta", "caja_final"}`; la caja final es el saldo de
    `base` (sin pujas) mas lo cobrado.
    """
    vendidos, por_vuelta = {}, []
    for h in horas:
        d = modulo.decidir(**{**base, "horas": float(h), "vendidos": dict(vendidos)},
                           conservados=conservados)
        esta = []
        for a in d.get("acciones") or []:
            pid = _int(a.get("player_id"))
            if (a.get("accion") == "ACEPTAR_OFERTA_DEL_COMPUTER" and pid is not None
                    and pid not in vendidos):
                vendidos[pid] = _int(a.get("importe"), 0) or 0
                esta.append(pid)
        por_vuelta.append({"horas": h, "vende": esta})
    return {"vendidos": sorted(vendidos), "por_vuelta": por_vuelta,
            "caja_final": (_int(base.get("saldo"), 0) or 0) + sum(vendidos.values())}


def medir(datos, antes=None, ahora=None, horas=HORAS, cajas=CAJAS,
          encadenado=ENCADENADO) -> dict:
    """
    `datos`: {"orden", "marcador", "ronda" ({"ids", ...}), "puntos",
    "precios", "estados", "saldo", "plazo"}. `antes` y `ahora`: los modulos
    del cierre (sin el arreglo y con el). Lo que decide cada uno por caja y
    hora y, por caja, la cadena `encadenado` frente a su ultima hora sola
    (`encadenadas`).
    """
    from src.actions import el_cierre_de_la_jornada as este

    ahora = ahora or este
    ultima = la_ultima_ronda(datos.get("marcador"))
    plantilla = [p for p in ultima.get("plantilla") or [] if isinstance(p, dict)]
    ids = [_int(p.get("id")) for p in plantilla]
    once_escrito = {_int(x) for x in ((ultima.get("once_editable") or {}).get("players") or [])}
    orden = la_orden_sin_proteger_conservar(datos.get("orden"))
    fichas = las_fichas(plantilla, datos.get("puntos"), datos.get("precios"), datos.get("estados"))
    nombres = {f["id"]: f["name"] for f in fichas}
    ctx = el_contexto(datos.get("plazo"))
    inventario = set((datos.get("ronda") or {}).get("ids") or []) & set(ids)
    ofertas = {f["id"]: {"offer_id": 1_000_000 + f["id"], "amount": int(f["price"] * OFERTA)}
               for f in fichas if f["price"]}
    saldo = _int(datos.get("saldo"), 0) or 0
    conservados = frozenset(orden["conservados"])
    filas, encadenadas = [], []
    for caja in [saldo] + [c for c in cajas if c != saldo]:
        base = dict(plantilla=fichas, ctx=ctx, saldo=caja, pujas={},
                    ofertas=ofertas, intocables={"yamal"},
                    protegidos=set(orden["protegidos"]), once_escrito=once_escrito,
                    inventario=inventario, especulativas=inventario, cartera=True,
                    objetivo=este.COLCHON_DEL_CIERRE)
        if encadenado:
            cadena = {"caja": caja, "hoy": caja == saldo, "horas": list(encadenado)}
            for clave, modulo in (("sin", antes), ("con", ahora)):
                if modulo is None:
                    cadena[clave] = None
                    continue
                junto = encadenar(modulo, base, conservados, encadenado)
                solo = encadenar(modulo, base, conservados, encadenado[-1:])
                cadena[clave] = {**junto, "directo": solo["vendidos"],
                                 "caja_directo": solo["caja_final"],
                                 "igual": (junto["vendidos"] == solo["vendidos"]
                                           and junto["caja_final"] == solo["caja_final"])}
            encadenadas.append(cadena)
        for h in horas:
            base = {**base, "horas": float(h)}
            fila = {"caja": caja, "horas": h, "hoy": caja == saldo}
            for clave, modulo in (("sin", antes), ("con", ahora)):
                if modulo is None:
                    fila[clave] = None
                    continue
                d = modulo.decidir(**base, conservados=conservados)
                fila[clave] = {
                    "motivo": d.get("motivo"), "vender": list(d.get("vender") or []),
                    "hasta_0": list(d.get("vender_hasta_0") or []),
                    "falta": d.get("falta"),
                    "para_el_0": sorted(a["player_id"] for a in d.get("acciones") or []
                                        if a.get("para_el_0") is True),
                    "segunda": d.get("la_segunda_pasada"),
                    "once": list((d.get("once") or {}).get("ids") or []),
                }
            filas.append(fila)
    return {"filas": filas, "encadenadas": encadenadas, "nombres": nombres,
            "conservados": orden["conservados"],
            "protegidos": orden["protegidos"], "inventario": sorted(inventario),
            "once_escrito": sorted(once_escrito - {None}), "saldo": saldo,
            "plazo": datos.get("plazo"), "ronda": datos.get("ronda") or {},
            "ronda_de_biwenger": ultima.get("round_id")}


def _euros(x) -> str:
    try:
        return f"{int(x):,}".replace(",", ".")
    except Exception:                               # noqa: BLE001
        return str(x)


def informe(m) -> str:
    nombres, cons = m["nombres"], set(m["conservados"])

    def quien(ids):
        if not ids:
            return "nadie"
        return ", ".join(f"{nombres.get(i, i)}{' (C)' if i in cons else ''}" for i in ids)

    lineas = [
        "LAS DOS PASADAS: EL CIERRE CON CONSERVAR, SIN Y CON EL ARREGLO",
        f"  Ronda {m['ronda_de_biwenger']}, plazo de la caja {m['plazo']}; saldo de hoy "
        f"{_euros(m['saldo'])}, sin pujas vivas; colchon del cierre 1.000.000.",
        f"  Conservar fuera de proteger: protegidos {quien(m['protegidos'])}.",
        f"  Libro de la ronda (la cartera): {quien(m['inventario'])}  "
        f"[{m['ronda'].get('de_donde')}, expuesto {_euros(m['ronda'].get('expuesto'))}]",
        f"  Once escrito: {quien(m['once_escrito'])}",
        "  (C) = de conservar. Aproximaciones: titularidad = jornadas jugadas, calendario "
        "neutro, ofertas al 95 %.",
        "",
    ]
    for f in m["filas"]:
        cabeza = (f"  caja {_euros(f['caja'])}{' (HOY)' if f['hoy'] else ''} a "
                  f"{f['horas']:.0f} h")
        lineas.append(cabeza)
        for clave, titulo in (("sin", "SIN el arreglo (V5)"), ("con", "CON el arreglo")):
            d = f.get(clave)
            if d is None:
                lineas.append(f"      {titulo}: no se pudo leer de git")
                continue
            lineas.append(f"      {titulo}: {d['motivo']}; vende {quien(d['vender'])}"
                          f" (para llegar a 0: {quien(d['hasta_0'])}); falta {_euros(d['falta'])}"
                          + (f"; para_el_0 {quien(d['para_el_0'])}" if d["para_el_0"] else ""))
            if d.get("segunda"):
                lineas.append(f"          segunda pasada: {d['segunda'].get('motivo')}")
    for c in m.get("encadenadas") or []:
        if c is m["encadenadas"][0]:
            horas = " h -> ".join(f"{h:.0f}" for h in c["horas"])
            lineas += ["", f"  ENCADENADO {horas} h (lo que acepta una vuelta ya no esta en "
                           f"la siguiente) frente a {c['horas'][-1]:.0f} h directo:"]
        lineas.append(f"  caja {_euros(c['caja'])}{' (HOY)' if c['hoy'] else ''}")
        for clave, titulo in (("sin", "SIN el arreglo (V5)"), ("con", "CON el arreglo")):
            d = c.get(clave)
            if d is None:
                lineas.append(f"      {titulo}: no se pudo leer de git")
                continue
            vueltas = "; ".join(f"{v['horas']:.0f} h: {quien(v['vende'])}"
                                for v in d["por_vuelta"])
            lineas.append(f"      {titulo}: encadenado vende {quien(d['vendidos'])} ({vueltas}), "
                          f"caja final {_euros(d['caja_final'])}; directo vende "
                          f"{quien(d['directo'])}, caja final {_euros(d['caja_directo'])}: "
                          + ("IGUAL" if d["igual"] else "DIFIERE"))
    return "\n".join(lineas)


def los_datos(ronda_ids=None) -> dict:
    marcador = leer_json(MARCADOR, {})
    ultima = la_ultima_ronda(marcador)
    plantilla = [_int(p.get("id")) for p in ultima.get("plantilla") or [] if isinstance(p, dict)]
    if ronda_ids:
        ronda = {"ids": sorted(_int(x) for x in ronda_ids), "de_donde": "--ronda",
                 "expuesto": None}
    else:
        ronda = el_libro_de_la_ronda(plantilla, leer_json(LIBRO_RONDA, None),
                                     leer_jsonl(LIBRO_DE_LA_RONDA))
    puntos = (leer_jsonl(PUNTOS) or [{}])[-1].get("players") or {}
    precios = (leer_json(PRECIOS, {}) or {}).get("players") or {}
    estados = (leer_jsonl(TITULARIDAD) or [{}])[-1].get("biwenger") or {}
    caja = (leer_jsonl(CAJA) or [{}])[-1]
    return {"orden": leer_json(ORDEN, {}), "marcador": marcador, "ronda": ronda,
            "puntos": puntos, "precios": precios, "estados": estados,
            "saldo": caja.get("saldo"), "plazo": caja.get("plazo")}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    p.add_argument("--antes", default=ANTES)
    p.add_argument("--horas", type=float, nargs="*", default=list(HORAS))
    p.add_argument("--cajas", type=int, nargs="*", default=list(CAJAS))
    p.add_argument("--ronda", type=int, nargs="*", default=None)
    p.add_argument("--encadenado", type=float, nargs="*", default=list(ENCADENADO))
    a = p.parse_args()
    m = medir(los_datos(a.ronda), antes=el_cierre_de(a.antes), horas=a.horas, cajas=a.cajas,
              encadenado=tuple(a.encadenado))
    print(informe(m))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
