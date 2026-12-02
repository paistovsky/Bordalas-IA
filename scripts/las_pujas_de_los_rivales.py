"""
LAS PUJAS DE LOS RIVALES (02/12/2026)

POR QUE EXISTE

    El dueño, 02/12: «Estaría bien tener a un agente que trackee cómo
    pujan nuestros rivales. Luismi y Pollo nos están ganando. Sobre todo
    Luismi, tiene el mejor equipo y está remontando mucho».

    Cada subasta del Computer que resuelve Biwenger deja en el tablón
    (`data/rival_intelligence/board_events.json`, eventos `market`) al
    ganador con su importe y TODAS las pujas perdedoras. Con el precio
    del jugador el día que salió (`data/autopilot/price_history.json`)
    sale la prima de cada puja. Este script la ordena por manager:

        · cuántas pujas, cuántas gana, prima mediana / p75 / p90 por
          tramo de precio (<1 M, 1-3 M, 3-8 M, >=8 M);
        · si puja por los que suben o por los que bajan;
        · sus últimas pujas;
        · el cara a cara con nosotros (subastas en las que pujamos los dos);
        · LO QUE HACE FALTA PARA GANAR: la prima del ganador en las
          subastas con dos o más pujadores, por tramo.

    Solo observa: no lo lee ninguna decisión. Escribe
    `docs/LAS-PUJAS-DE-LOS-RIVALES.md` (lo sube el laboratorio).

USO

    python scripts/las_pujas_de_los_rivales.py            # escribe el informe
    python scripts/las_pujas_de_los_rivales.py --stdout   # solo lo enseña

    Nunca lanza por un dato raro: lo que no se puede medir se salta.
"""

from __future__ import annotations

import bisect
import json
import statistics
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TABLON = RAIZ / "data" / "rival_intelligence" / "board_events.json"
PRECIOS = RAIZ / "data" / "autopilot" / "price_history.json"
INFORME = RAIZ / "docs" / "LAS-PUJAS-DE-LOS-RIVALES.md"

NOSOTROS = 14175949
MADRID = timezone(timedelta(hours=1))  # invierno; solo para fechas del informe
TRAMOS = ((1_000_000, "<1 M"), (3_000_000, "1-3 M"), (8_000_000, "3-8 M"), (None, ">=8 M"))
VIGILADOS = ("Luismi_Haz", "Pollo17", "Manzagool")  # los que van por delante o pujan fuerte


def _tramo(precio: int) -> str:
    for hasta, nombre in TRAMOS:
        if hasta is None or precio < hasta:
            return nombre
    return TRAMOS[-1][1]


def _cuantil(xs: list, q: float):
    if not xs:
        return None
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(len(xs) * q))]


def _pct(x) -> str:
    return "-" if x is None else f"{x:+.1f} %"


def cargar_series(ruta: Path = PRECIOS) -> dict:
    try:
        jugadores = json.loads(ruta.read_text()).get("players") or {}
    except Exception:                               # noqa: BLE001
        return {}
    series = {}
    for pid, v in jugadores.items():
        try:
            t, p = v.get("t") or [], v.get("p") or []
            if t and p and len(t) == len(p):
                series[int(pid)] = (t, p)
        except Exception:                           # noqa: BLE001
            continue
    return series


def precio_en(series: dict, pid, ts: float):
    try:
        t, p = series[int(pid)]
    except Exception:                               # noqa: BLE001
        return None
    j = bisect.bisect_right(t, ts) - 1
    return p[j] if j >= 0 else None


def las_pujas(eventos: list, series: dict) -> list:
    """
    Una fila por puja (ganadora o perdedora) en las subastas del Computer.
    El precio de salida es el del dia que salio: el de 20 h antes de que
    se resuelva (el reset de las 07:00 del dia anterior, ya actualizado).
    """

    filas = []
    for e in eventos or []:
        if not isinstance(e, dict) or e.get("type") != "market":
            continue
        ts = e.get("date")
        if not isinstance(ts, (int, float)):
            continue
        for c in e.get("content") or []:
            if not isinstance(c, dict) or c.get("from"):
                continue                            # solo el Computer vende
            pid = c.get("player")
            ganador = c.get("to") or {}
            precio = precio_en(series, pid, ts - 20 * 3600)
            antes = precio_en(series, pid, ts - 44 * 3600)
            if not precio:
                continue
            sube = None if not antes else precio > antes
            pujas = [(ganador.get("id"), ganador.get("name"), c.get("amount"), True)]
            for b in c.get("bids") or []:
                u = (b or {}).get("user") or {}
                pujas.append((u.get("id"), u.get("name"), (b or {}).get("amount"), False))
            n = len([x for x in pujas if x[2]])
            ganadora = c.get("amount") or 0
            for uid, nombre, importe, gana in pujas:
                if not importe or not nombre:
                    continue
                filas.append({
                    "ts": ts, "player_id": pid, "precio": precio, "sube": sube,
                    "manager_id": uid, "manager": nombre, "importe": importe,
                    "prima": 100.0 * (importe / precio - 1), "gana": gana,
                    "pujadores": n, "prima_ganadora": 100.0 * (ganadora / precio - 1),
                    "tramo": _tramo(precio),
                })
    return filas


def _nombres_de_jugadores(ruta_status: Path | None) -> dict:
    """{player_id: nombre} si hay un status a mano; si no, vacio."""
    if not ruta_status:
        return {}
    try:
        s = json.loads(Path(ruta_status).read_text())
        return {p["id"]: p["name"] for p in (s.get("todaLaLiga") or {}).get("players") or []}
    except Exception:                               # noqa: BLE001
        return {}


def informe(filas: list, nombres: dict | None = None, ahora_ts: float | None = None) -> str:
    nombres = nombres or {}
    if not filas:
        return "# LAS PUJAS DE LOS RIVALES\n\nSin subastas medibles todavia.\n"
    ahora_ts = ahora_ts or max(f["ts"] for f in filas)
    fecha = datetime.fromtimestamp(ahora_ts, MADRID).strftime("%d/%m/%Y %H:%M")
    reciente = ahora_ts - 14 * 86400
    L = [
        "# LAS PUJAS DE LOS RIVALES",
        "",
        f"Actualizado con el tablon hasta el {fecha} (hora de Madrid, invierno). "
        "Lo escribe `scripts/las_pujas_de_los_rivales.py` (el laboratorio, dos veces al dia). "
        "Prima = puja sobre el precio del dia que el jugador salio al mercado del Computer. "
        "Solo subastas del Computer (Biwenger enseña todas las pujas); las ventas entre managers no se ven.",
        "",
        "## Lo que hace falta para ganar (subastas con dos o mas pujadores)",
        "",
        "| Tramo | Subastas | Prima ganadora mediana | p75 | p90 | Ultimos 14 dias (mediana) |",
        "|---|---|---|---|---|---|",
    ]
    ganadoras = [f for f in filas if f["gana"] and f["pujadores"] >= 2]
    for _, tramo in TRAMOS:
        xs = [f["prima"] for f in ganadoras if f["tramo"] == tramo]
        rec = [f["prima"] for f in ganadoras if f["tramo"] == tramo and f["ts"] >= reciente]
        L.append(f"| {tramo} | {len(xs)} | {_pct(_cuantil(xs, .5))} | {_pct(_cuantil(xs, .75))} | "
                 f"{_pct(_cuantil(xs, .9))} | {_pct(_cuantil(rec, .5))} ({len(rec)}) |")

    L += ["", "## Por manager", "",
          "| Manager | Pujas | Ganadas | % gana | Prima mediana | p90 | Por los que suben | "
          "Pujas >=8 M | Ultimos 14 dias (pujas / ganadas) |",
          "|---|---|---|---|---|---|---|---|---|"]
    por = {}
    for f in filas:
        por.setdefault(f["manager"], []).append(f)
    orden = sorted(por, key=lambda m: -len(por[m]))
    for m in orden:
        xs = por[m]
        g = [f for f in xs if f["gana"]]
        sube = [f for f in xs if f["sube"] is not None]
        caras = [f for f in xs if f["tramo"] == ">=8 M"]
        rec = [f for f in xs if f["ts"] >= reciente]
        L.append(
            f"| {m} | {len(xs)} | {len(g)} | {100 * len(g) / len(xs):.0f} % | "
            f"{_pct(statistics.median([f['prima'] for f in xs]))} | "
            f"{_pct(_cuantil([f['prima'] for f in xs], .9))} | "
            f"{(100 * sum(1 for f in sube if f['sube']) / len(sube)) if sube else 0:.0f} % | "
            f"{len(caras)} | {len(rec)} / {sum(1 for f in rec if f['gana'])} |")

    for m in VIGILADOS:
        xs = por.get(m) or []
        if not xs:
            continue
        L += ["", f"## {m}", "", "| Tramo | Pujas | Ganadas | Prima mediana | p75 | p90 | Prima cuando gana (mediana) |",
              "|---|---|---|---|---|---|---|"]
        for _, tramo in TRAMOS:
            t = [f for f in xs if f["tramo"] == tramo]
            if not t:
                continue
            g = [f["prima"] for f in t if f["gana"]]
            L.append(f"| {tramo} | {len(t)} | {len(g)} | {_pct(_cuantil([f['prima'] for f in t], .5))} | "
                     f"{_pct(_cuantil([f['prima'] for f in t], .75))} | {_pct(_cuantil([f['prima'] for f in t], .9))} | "
                     f"{_pct(_cuantil(g, .5))} |")
        L += ["", "Ultimas 10 pujas:", "", "| Dia | Jugador | Precio | Puja | Prima | Sube | Resultado |",
              "|---|---|---|---|---|---|---|"]
        for f in sorted(xs, key=lambda f: -f["ts"])[:10]:
            dia = datetime.fromtimestamp(f["ts"], MADRID).strftime("%d/%m")
            nom = nombres.get(f["player_id"], str(f["player_id"]))
            res = "GANA" if f["gana"] else f"pierde (gano {f['prima_ganadora']:+.1f} %)"
            sube = "-" if f["sube"] is None else ("si" if f["sube"] else "no")
            L.append(f"| {dia} | {nom} | {f['precio']:,} | {f['importe']:,} | {f['prima']:+.1f} % | {sube} | {res} |".replace(",", "."))

    # cara a cara con nosotros
    nuestras = {(f["ts"], f["player_id"]) for f in filas if f["manager_id"] == NOSOTROS}
    L += ["", "## Cara a cara con nosotros (subastas en las que pujamos los dos)", "",
          "| Rival | Subastas | Gana el | Ganamos | Su prima mediana ahi | La nuestra |", "|---|---|---|---|---|---|"]
    for m in orden:
        if m == "Pepe Bordalás":
            continue
        suyas = [f for f in por[m] if (f["ts"], f["player_id"]) in nuestras]
        if not suyas:
            continue
        claves = {(f["ts"], f["player_id"]) for f in suyas}
        mias = [f for f in filas if f["manager_id"] == NOSOTROS and (f["ts"], f["player_id"]) in claves]
        L.append(f"| {m} | {len(suyas)} | {sum(1 for f in suyas if f['gana'])} | "
                 f"{sum(1 for f in mias if f['gana'])} | {_pct(statistics.median([f['prima'] for f in suyas]))} | "
                 f"{_pct(statistics.median([f['prima'] for f in mias]))} |")
    L.append("")
    return "\n".join(L)


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        eventos = json.loads(TABLON.read_text())
    except Exception as error:                      # noqa: BLE001
        print(f"Sin tablon: {error}")
        return 0
    status = None
    if "--status" in argv:
        i = argv.index("--status")
        status = Path(argv[i + 1]) if i + 1 < len(argv) else None
    texto = informe(las_pujas(eventos, cargar_series()), _nombres_de_jugadores(status))
    if "--stdout" in argv:
        print(texto)
    else:
        INFORME.write_text(texto, encoding="utf-8")
        print(f"Escrito {INFORME.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
