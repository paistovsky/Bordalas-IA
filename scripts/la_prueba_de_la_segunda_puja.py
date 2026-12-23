"""
LA PRUEBA DE LA SEGUNDA PUJA (23/12/2026, V5, pieza A)

QUE HACE

    Repite hacia atras TODAS nuestras pujas por jugadores del Computer
    (el libro de pujas, `data/trading/bid_outcome_ledger.json`, y las
    ventas del tablon en las que salimos) con la regla de
    `BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA` (`src/gestor/la_segunda_puja.py`):

        el maximo   lo que pujamos de verdad (lo que estabamos dispuestos
                    a pagar)
        el minimo   precio + 1 % (`la_ronda_de_la_manana.la_puja`), sin
                    pasar del maximo
        la regla    sin rival esperado, el minimo; con el p50 rival por
                    encima del maximo, no se puja; si no, la primera en
                    9.900 por encima del p75 rival, hasta el maximo

    La estimacion de cada puja usa SOLO las subastas de antes de su dia
    (sin fuga de futuro). Lo que habria pasado se sabe porque el tablon
    ensena la mejor puja rival de cada subasta: con la puja nueva se gana
    si la pasa (un empate cuenta como perdida).

    Frente a lo que paso dice: cuantas se habrian ganado, cuanto se habria
    pagado de mas sobre la segunda (la mejor rival; sin rival, el precio,
    que es lo minimo que se puede pujar), cuantas pujas perdidas se habrian
    ahorrado (el credito que habrian dejado libre) y que ganadas se habrian
    perdido. Y la calibracion hacia delante del estimador sobre todas las
    subastas de los que subian (que parte de las veces la mejor rival quedo
    por debajo del p50 y del p75 que se esperaba).

    Ni red, ni Biwenger, ni escrituras: solo lee los libros.

USO

    python scripts/la_prueba_de_la_segunda_puja.py
    python scripts/la_prueba_de_la_segunda_puja.py --detalle     # puja a puja
    python scripts/la_prueba_de_la_segunda_puja.py --desde 2026-10-20
"""

from __future__ import annotations

import argparse
import statistics
import sys

from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.gestor import la_segunda_puja as LSP          # noqa: E402

NOSOTROS = LSP.NOSOTROS
ESTA_SEMANA = ("Castrín", "Kochorashvili", "Drkusic", "Rüdiger", "Guridi", "Fofana")


def euros(x) -> str:
    try:
        return f"{int(x):,}".replace(",", ".")
    except Exception:                               # noqa: BLE001
        return "-"


def la_puja_minima(precio) -> int | None:
    """precio + 1 % redondeado a miles: `la_ronda_de_la_manana.la_puja`."""
    try:
        from src.actions.la_ronda_de_la_manana import la_puja

        return la_puja(int(precio))
    except Exception:                               # noqa: BLE001
        return None


def _vispera(dia):
    return (date.fromisoformat(dia) - timedelta(days=1)).isoformat()


def nuestras_pujas(libro, ventas, escaparate_de) -> list:
    """
    Una fila por subasta del Computer en la que pujamos: del libro de
    pujas (la ultima de cada jugador y dia; las de un manager fuera) y del
    tablon (las ventas en las que salimos y el libro no tiene).

        {dia, pid, nombre, importe, precio, base, origen, ganada, rival,
         venta}

    `ganada` y `rival` (la mejor puja que no es nuestra, None si no hubo)
    salen del tablon; sin venta en el tablon, `venta` False y la fila no
    se puede medir.
    """
    filas = {}
    bids = (libro or {}).get("bids") if isinstance(libro, dict) else None
    for fila in (bids or {}).values() if isinstance(bids, dict) else []:
        if not isinstance(fila, dict) or fila.get("outcome") not in ("WON", "LOST"):
            continue
        if fila.get("seller_user_id"):
            continue                                # un manager: no es subasta
        pid = LSP._int(fila.get("player_id"))
        dia = LSP.dia_de_mercado(fila.get("placed_at"))
        if pid is None or dia is None:
            continue
        if fila.get("placed_at_is_resolution"):
            dia = _vispera(dia)                     # apuntada al resolverse
        clave = (dia, pid)
        if clave in filas and str(filas[clave]["_at"]) > str(fila.get("placed_at")):
            continue
        filas[clave] = {"_at": fila.get("placed_at"), "dia": dia, "pid": pid,
                        "nombre": fila.get("player_name") or str(pid),
                        "importe": LSP._int(fila.get("amount")),
                        "precio": LSP._int(fila.get("market_price")),
                        "origen": fila.get("target_source") or "?",
                        "resultado_del_libro": fila.get("outcome")}
    for (dia, pid), pujas in (ventas or {}).items():
        mias = [i for u, i in pujas if u == NOSOTROS]
        if not mias:
            continue
        fila = filas.setdefault((dia, pid), {"_at": None, "dia": dia, "pid": pid,
                                             "nombre": str(pid), "importe": None,
                                             "precio": None, "origen": "TABLON",
                                             "resultado_del_libro": None})
        fila["importe"] = max(mias)                 # el tablon manda: es lo que valio
    salida = []
    for (dia, pid), fila in sorted(filas.items()):
        pujas = (ventas or {}).get((dia, pid))
        fila.pop("_at", None)
        fila["venta"] = pujas is not None
        fila["retirada"] = False
        if pujas is not None:
            fila["ganada"] = bool(pujas) and pujas[0][0] == NOSOTROS
            otras = [i for u, i in pujas if u != NOSOTROS]
            fila["rival"] = max(otras) if otras else None
            # No salimos en el tablon: o nos ganaron tres (el tablon ensena
            # tres pujas) o la puja no llego al reset (la retiramos: Tarrega,
            # Otorbi). Con menos de tres pujas, o con la nuestra por encima
            # de la mas baja que se ve, no estaba: no se mide.
            if not any(u == NOSOTROS for u, _ in pujas) and fila.get("importe"):
                fila["retirada"] = len(pujas) < 3 or fila["importe"] > min(i for _, i in pujas)
        else:
            fila["ganada"] = fila.get("resultado_del_libro") == "WON"
            fila["rival"] = None
        fila["base"] = escaparate_de.get((dia, pid)) or fila.get("precio")
        if not fila.get("precio"):
            fila["precio"] = fila["base"]
        if fila.get("importe") and fila.get("base"):
            salida.append(fila)
    return salida


def repetir(filas, subastas, por_subasta, precios=None) -> list:
    """Cada puja con la regla nueva (la estimacion, solo con las subastas
    de antes de su dia). Anade `estimacion`, `decision`, `nueva` (el
    importe o None si no se puja) y `ganada_nueva`."""
    for f in filas:
        s = dict(por_subasta.get((f["dia"], f["pid"])) or {})
        if s.get("sube") is None:
            antes = LSP.precio_antes_del_reset(precios, f["pid"], f["dia"])
            s["sube"] = (f["base"] - antes) if antes else None
        est = LSP.estimar(subastas, precio=f["base"], sube=s.get("sube"), ppp=s.get("ppp"),
                          posicion=s.get("posicion"), hasta=f["dia"], hoy=f["dia"])
        minimo = min(f["importe"], la_puja_minima(f["precio"]) or f["importe"])
        dec = LSP.decidir_la_puja(est, precio=f["base"], maximo=f["importe"], minimo=minimo)
        f["estimacion"], f["decision"] = est, dec
        f["nueva"] = dec["importe"] if dec["accion"] == "PUJAR" else None
        if f["nueva"] is None:
            f["ganada_nueva"] = False
        elif f["rival"] is None:
            f["ganada_nueva"] = True
        else:
            f["ganada_nueva"] = f["nueva"] > f["rival"]
    return filas


def _segunda(f):
    """Lo minimo que habria hecho falta: la mejor rival o, sin rival, el
    precio."""
    return f["rival"] if f["rival"] else f["precio"]


def resumen(filas) -> dict:
    medibles = [f for f in filas if f["venta"] and not f["retirada"]]
    con_estimacion = [f for f in medibles if f["estimacion"] is not None]
    ganadas = [f for f in medibles if f["ganada"]]
    perdidas = [f for f in medibles if not f["ganada"]]
    nuevas_ganadas = [f for f in medibles if f["ganada_nueva"]]
    no_pujadas = [f for f in medibles if f["nueva"] is None]
    ahorradas = [f for f in no_pujadas if not f["ganada"]]
    dejadas = [f for f in medibles if f["ganada"] and not f["ganada_nueva"]]
    perdidas_igual = [f for f in medibles if not f["ganada"] and f["nueva"] is not None]
    reglas = {}
    for f in medibles:
        reglas[f["decision"]["regla"]] = reglas.get(f["decision"]["regla"], 0) + 1
    margen = [f["rival"] - f["importe"] for f in perdidas if f["rival"]]
    return {
        "pujas": len(filas), "medibles": len(medibles), "con_estimacion": len(con_estimacion),
        "retiradas": sum(1 for f in filas if f["venta"] and f["retirada"]),
        "ganadas": len(ganadas), "perdidas": len(perdidas),
        "de_mas_hoy": sum(f["importe"] - _segunda(f) for f in ganadas),
        "pagado_hoy": sum(f["importe"] for f in ganadas),
        "ganadas_nueva": len(nuevas_ganadas),
        "de_mas_nueva": sum(f["nueva"] - _segunda(f) for f in nuevas_ganadas),
        "pagado_nueva": sum(f["nueva"] for f in nuevas_ganadas),
        "no_pujadas": len(no_pujadas),
        "perdidas_ahorradas": len(ahorradas),
        "credito_liberado": sum(f["importe"] for f in ahorradas),
        "perdidas_igual": len(perdidas_igual),
        "credito_aun_perdido": sum(f["nueva"] for f in perdidas_igual),
        "ganadas_dejadas": dejadas,
        "reglas": reglas,
        "nos_ganan_por": statistics.median(margen) if margen else None,
    }


def calibracion(subastas, desde="2026-10-20") -> dict:
    """Hacia delante, sobre las subastas de los que subian desde `desde`:
    en que parte la mejor rival quedo en o por debajo del p50 y del p75
    esperados (con solo las de antes de su dia)."""
    n = c50 = c75 = 0
    for x in subastas:
        if not (LSP._num(x.get("sube")) or 0) > 0 or str(x.get("dia")) < desde:
            continue
        est = LSP.estimar(subastas, precio=x["precio"], sube=x["sube"], ppp=x.get("ppp"),
                          posicion=x.get("posicion"), hasta=x["dia"], hoy=x["dia"])
        if est is None:
            continue
        r, _ = LSP._la_rival(x, x["precio"], NOSOTROS, None)
        n += 1
        c50 += r <= est["p50"]
        c75 += r <= est["p75"]
    return {"n": n, "p50": (c50 / n) if n else None, "p75": (c75 / n) if n else None}


def _linea(f) -> str:
    est = f["estimacion"] or {}
    dec = f["decision"]
    hoy = "GANADA" if f["ganada"] else "perdida"
    nueva = ("no puja" if f["nueva"] is None else
             f"{euros(f['nueva'])} {'GANA' if f['ganada_nueva'] else 'pierde'}")
    return (f"  {f['dia']} {f['nombre'][:16]:16s} precio {euros(f['base']):>10s} "
            f"pujamos {euros(f['importe']):>10s} {hoy:7s} rival {euros(f['rival']):>10s} | "
            f"P(rival) {est.get('p_rival', '-')!s:6s} p50 {euros(dec.get('rival_p50')):>10s} "
            f"p75 {euros(dec.get('rival_p75')):>10s} -> {dec['regla']:18s} {nueva}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--detalle", action="store_true")
    ap.add_argument("--desde", default=None)
    args = ap.parse_args(argv)

    f = LSP.las_fuentes()
    subastas = LSP.las_subastas(f["escaparates"], f["eventos"], precios=f["precios"],
                                libro_de_la_ronda=f["libro_de_la_ronda"],
                                valoracion=f["valoracion"])
    ventas = LSP.las_ventas(f["eventos"])
    escaparate_de = {(x["dia"], x["pid"]): x["precio"] for x in subastas}
    por_subasta = {(x["dia"], x["pid"]): x for x in subastas}
    libro = LSP.leer_json(LSP.RAIZ / LSP.LIBRO_DE_PUJAS, {})
    filas = nuestras_pujas(libro, ventas, escaparate_de)
    if args.desde:
        filas = [x for x in filas if x["dia"] >= args.desde]
    repetir(filas, subastas, por_subasta, f["precios"])

    suben = [x for x in subastas if (LSP._num(x.get("sube")) or 0) > 0]
    print("LA PRUEBA DE LA SEGUNDA PUJA")
    print("=" * 78)
    print(f"Muestra del estimador: {len(subastas)} subastas del escaparate ya resueltas "
          f"({min((x['dia'] for x in subastas), default='-')} a "
          f"{max((x['dia'] for x in subastas), default='-')}); de los que subian, {len(suben)} "
          f"({sum(1 for x in suben if any(u != NOSOTROS for u, _ in x['pujas']))} con rival).")
    cal = calibracion(subastas)
    if cal["n"]:
        print(f"Calibracion hacia delante (los que subian, desde el 20/10, n = {cal['n']}): "
              f"la mejor rival quedo en o por debajo del p50 esperado el {100 * cal['p50']:.0f} % "
              f"(deberia 50 %) y del p75 el {100 * cal['p75']:.0f} % (deberia 75 %).")
    print()

    for titulo, grupo in (("TODAS", filas),
                          ("DESDE EL 20/10 (con muestra del estimador)",
                           [x for x in filas if x["dia"] >= "2026-10-20"]),
                          ("ULTIMOS 14 DIAS", [x for x in filas if x["dia"] >= (
                              date.fromisoformat(max((y["dia"] for y in filas), default="2026-12-23"))
                              - timedelta(days=13)).isoformat()])):
        r = resumen(grupo)
        print(f"{titulo}")
        print("-" * 78)
        print(f"  pujas: {r['pujas']} (medibles con el tablon: {r['medibles']}; retiradas antes "
              f"del reset, fuera: {r['retiradas']}; con estimacion: {r['con_estimacion']}; sin "
              f"estimacion = la puja de siempre)")
        print(f"  reglas: {r['reglas']}")
        print(f"  LO QUE PASO:      ganadas {r['ganadas']}, perdidas {r['perdidas']}; pagado en las "
              f"ganadas {euros(r['pagado_hoy'])}, de mas sobre la segunda {euros(r['de_mas_hoy'])}"
              + (f"; nos ganan por {euros(r['nos_ganan_por'])} de mediana" if r["nos_ganan_por"] else ""))
        print(f"  CON LA REGLA:     ganadas {r['ganadas_nueva']}; pagado {euros(r['pagado_nueva'])}, "
              f"de mas sobre la segunda {euros(r['de_mas_nueva'])}")
        print(f"  no se pujan {r['no_pujadas']}: pujas perdidas ahorradas {r['perdidas_ahorradas']} "
              f"(credito liberado {euros(r['credito_liberado'])}); perdidas que se pujan igual "
              f"{r['perdidas_igual']} ({euros(r['credito_aun_perdido'])})")
        dejadas = r["ganadas_dejadas"]
        print(f"  ganadas que se dejarian: {len(dejadas)}"
              + (" -> " + ", ".join(f"{x['nombre']} {x['dia']} ({euros(x['importe'])})"
                                    for x in dejadas[:12]) if dejadas else ""))
        print()

    print("ESTA SEMANA Y LOS CASOS DEL ENCARGO")
    print("-" * 78)
    for x in filas:
        if x["nombre"] in ESTA_SEMANA and x["dia"] >= "2026-12-01" and x["venta"]:
            print(_linea(x))
    print()
    print("OJO CON LA MUESTRA: son pocas pujas (cada «medible» es una subasta) y el estimador se "
          "apoya en ~150 subastas de los que subian; una semana rara mueve los numeros. Lo que "
          "se ahorra en las ganadas es seguro (la regla nunca puja mas que nosotros); lo que se "
          "deja de ganar depende de que la mejor rival de entonces sea la de ahora.")
    if args.detalle:
        print()
        print("PUJA A PUJA")
        print("-" * 78)
        for x in filas:
            if x["venta"]:
                print(_linea(x) + ("  [retirada: no cuenta]" if x["retirada"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
