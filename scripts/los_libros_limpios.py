"""
Los libros limpios, sobre los libros de verdad: que filas cambiarian con
`BORDALAS_LOS_LIBROS_LIMPIOS` puesto (26/12/2026, V6).

QUE HACE

    Lee el libro de pujas (`data/trading/bid_outcome_ledger.json`), el de
    posiciones (`data/trading/position_ledger.json`) y el tablon
    (`data/rival_intelligence/board_events.json`), les aplica en memoria
    lo que haria el interruptor y dice que cambia, fila a fila:

        PUJAS       las retiradas que pasan a CANCELLED (y como cambian
                    las cuentas de ganadas, perdidas y «nos ganan por») y
                    los importes que pasan al de Biwenger (el del tablon).
                    El de la oferta viva y la marca de la foto no se
                    pueden medir hacia atras: las fotos de cada vuelta no
                    se guardan.
        POSICIONES  las que se cierran con su venta, los viajes que el
                    libro habia juntado y lo realizado.

    Quienes somos sale del propio libro (`el_libro_de_pujas_limpio.
    quienes_somos`). La plantilla de hoy no esta en el repositorio: se
    toma la que vio V10.5 en su ultima vuelta (las posiciones
    `OPEN_POSITION`), que es con la que el libro dejo las demas como
    «MISSING».

NI RED, NI ESCRITURAS

    Solo lee esos tres ficheros: todo se hace sobre copias en memoria. No
    toca `data/`, ni el YAML, ni pone el interruptor.

USO

    python scripts/los_libros_limpios.py
"""

from __future__ import annotations

import argparse
import copy
import json
import sys

from collections import Counter
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]

if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.intelligence import bid_outcome_ledger as libro_mod     # noqa: E402
from src.intelligence import el_libro_de_pujas_limpio as limpio  # noqa: E402
from src.intelligence import los_libros_limpios as M             # noqa: E402


PUJAS = RAIZ / "data" / "trading" / "bid_outcome_ledger.json"
POSICIONES = RAIZ / "data" / "trading" / "position_ledger.json"
TABLON = RAIZ / "data" / "rival_intelligence" / "board_events.json"


def _leer(ruta, defecto):
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except Exception:                               # noqa: BLE001
        return defecto


def _m(valor):
    return "-" if valor is None else f"{int(valor):,}".replace(",", ".")


def _cuentas(libro):
    """Las cuentas del resumen, sin interruptores (lo que lee el panel)."""

    r = libro_mod.summary(copy.deepcopy(libro))
    canceladas = sum(1 for e in libro["bids"].values()
                     if isinstance(e, dict) and e.get("outcome") == M.CANCELADA)
    return (r["won"], r["lost"], canceladas, r["lost_with_margin"],
            r["median_lost_margin"])


def medir_las_pujas(libro, tablon) -> dict:
    yo = limpio.quienes_somos(libro, tablon)
    nuevo = copy.deepcopy(libro)
    r = M.repasar_el_libro(nuevo, tablon, yo)

    cambiadas = [
        clave for clave, fila in libro["bids"].items()
        if fila != nuevo["bids"].get(clave)
    ]

    print("EL LIBRO DE PUJAS")
    print("=" * 72)
    print(f"  Filas: {len(libro['bids'])}. Quienes somos: "
          f"{'deducido del libro' if yo else 'NO SE SABE (no se cancela nada por el tablon)'}.")
    print(f"  Filas que cambian: {len(cambiadas)} "
          f"({len(r['canceladas'])} a CANCELLED, {len(r['importes'])} de importe).")
    print()

    for c in r["canceladas"]:
        fila = nuevo["bids"][c["clave"]]
        print(f"  CANCELLED  {c['name'] or c['player_id']:<20} "
              f"{_m(fila.get('amount')):>11}  puesta {str(fila.get('placed_at'))[:16]}"
              f"  (ganador {_m(fila.get('winning_amount'))}; {c['por']})")

    for c in r["importes"]:
        print(f"  IMPORTE    {c['name'] or c['player_id']:<20} "
              f"{_m(c['antes']):>11} -> {_m(c['ahora'])}")

    antes, despues = _cuentas(libro), _cuentas(nuevo)
    print()
    print("  Cuentas      ganadas  perdidas  canceladas  con margen  mediana «nos ganan por»")
    for nombre, c in (("hoy", antes), ("limpias", despues)):
        print(f"  {nombre:<11} {c[0]:>8}  {c[1]:>8}  {c[2]:>10}  {c[3]:>10}  {_m(c[4]):>12}")
    print()

    return {"cambiadas": len(cambiadas), "canceladas": len(r["canceladas"]),
            "importes": len(r["importes"])}


def medir_las_posiciones(ledger, tablon, yo) -> dict:
    plantilla = [
        {"id": p.get("player_id"), "price": p.get("current_value")}
        for p in ledger.get("positions") or []
        if isinstance(p, dict) and p.get("status") == "OPEN_POSITION"
    ]
    foto = {"league": {"user": {"id": yo}}, "my_team": plantilla}

    nuevo = copy.deepcopy(ledger)
    r = M.cerrar_las_vendidas(nuevo, foto, tablon)

    print("EL LIBRO DE POSICIONES")
    print("=" * 72)
    print("  Estados hoy:     ", dict(Counter(p.get("status") for p in ledger["positions"])))
    print("  Estados limpios: ", dict(Counter(p.get("status") for p in nuevo["positions"])))
    print(f"  Se cierran {len(r['cerradas'])}; viajes aparte {len(r['viajes'])}; "
          f"recompras abiertas {len(r['abiertas'])}.")
    print()

    for c in r["cerradas"]:
        print(f"  CLOSED  {c['player_id']:>6}  entrada {_m(c['entry']):>10}  "
              f"venta {_m(c['exit']):>10}  {str(c['closed_at'])[:10]}  "
              f"realizado {_m(c['realized_profit']):>10}")

    for c in r["viajes"]:
        print(f"  VIAJE   {c['player_id']:>6}  entrada {_m(c['entry']):>10}  "
              f"venta {_m(c['exit']):>10}  realizado {_m(c['realized_profit']):>10}")

    corregidas = [p for p in nuevo["positions"] if M.ENTRADA_DEL_LIBRO in p]
    print()
    print(f"  Entradas que pasan a la compra del tablon: {len(corregidas)}")
    for p in corregidas:
        print(f"    {p['player_id']:>6}  {_m(p[M.ENTRADA_DEL_LIBRO])} -> {_m(p['entry_price'])}")
    print(f"  Realizado: hoy {ledger.get('realized')}; limpio {nuevo.get('realized')}")
    print()

    return {"cerradas": len(r["cerradas"]), "viajes": len(r["viajes"]),
            "abiertas": len(r["abiertas"]), "entradas": len(corregidas)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pujas", default=str(PUJAS))
    parser.add_argument("--posiciones", default=str(POSICIONES))
    parser.add_argument("--tablon", default=str(TABLON))
    args = parser.parse_args()

    libro = _leer(args.pujas, {"bids": {}})
    tablon = _leer(args.tablon, [])
    ledger = _leer(args.posiciones, {"positions": []})

    medir_las_pujas(libro, tablon)
    medir_las_posiciones(ledger, tablon, limpio.quienes_somos(libro, tablon))


if __name__ == "__main__":
    main()
