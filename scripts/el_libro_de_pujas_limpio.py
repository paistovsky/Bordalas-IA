"""
El libro de pujas limpio, hacia atras: lo que dice el libro de siempre y lo
que diria con `BORDALAS_EL_LIBRO_DE_PUJAS_LIMPIO` puesto (12/12/2026, V3.1).

QUE HACE

    Lee el libro de pujas (`data/trading/bid_outcome_ledger.json`) y el
    tablon (`data/rival_intelligence/board_events.json`), y saca las dos
    cuentas: la de siempre y la limpia (una fila por puja; las que
    retiramos nosotros antes del reset, como canceladas). Despues, lo que
    cambia, puja a puja, y las cuatro comprobaciones para encenderlo:

        1. Ninguna puja que el libro da por ganada deja de estarlo.
        2. Las tres retiradas que constan en la bitacora salen canceladas:
           Tarrega (la orden, sab 05/12 a la 01:13), Fortuño (el gestor,
           28/10) y Otorbi (el gestor, 07/12, para que aguantara la caja).
        3. LA CAJA: cada ganada que decide el tablon lleva lo que el tablon
           dice que pagamos, al euro, y ninguna compra del tablon sale dos
           veces. Se dice cuanto contaba de mas el libro de siempre en lo
           ganado.
        4. Ninguna perdida con «nos ganan por» negativo (pujabamos mas que
           el ganador: no estaba viva).

    No decide nada ni mueve un punto: ningun motor lee este resumen para
    pujar (`test_el_libro_sabe_perder_v1`). Lo que cambia es lo que leen
    el dueño y los agentes en el panel, el log y el status.json.

NI RED, NI ESCRITURAS

    Solo lee esos dos ficheros. El interruptor se pone y se quita DENTRO
    de este proceso para sacar las dos cuentas; no toca el YAML ni nada
    de `data/`.

USO

    python scripts/el_libro_de_pujas_limpio.py
    python scripts/el_libro_de_pujas_limpio.py --libro OTRO.json --tablon OTRO.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys

from contextlib import contextmanager
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]

if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.intelligence import bid_outcome_ledger as libro_mod     # noqa: E402
from src.intelligence import el_libro_de_pujas_limpio as limpio  # noqa: E402


LIBRO = RAIZ / "data" / "trading" / "bid_outcome_ledger.json"
TABLON = RAIZ / "data" / "rival_intelligence" / "board_events.json"

# Las retiradas que constan en la bitacora (EL-PLAN-DEL-GESTOR, el panel
# del gestor y el comentario de la ronda): jugador y dia del reset (UTC).
RETIRADAS_QUE_CONSTAN = {
    26592: ("Tárrega", "2026-12-05"),
    30334: ("Fortuño", "2026-10-29"),
    34599: ("Otorbi", "2026-12-08"),
}


@contextmanager
def _con(valor):
    """El interruptor, solo dentro de este proceso y solo un rato."""

    antes = os.environ.get(limpio.ENV)

    if valor is None:
        os.environ.pop(limpio.ENV, None)
    else:
        os.environ[limpio.ENV] = valor

    try:
        yield

    finally:
        if antes is None:
            os.environ.pop(limpio.ENV, None)
        else:
            os.environ[limpio.ENV] = antes


def _euros(n) -> str:
    if n is None:
        return "—"
    return f"{int(n):,}".replace(",", ".")


def _linea(r) -> str:
    texto = (
        f"{r['placed']} pujas: {r['won']} ganadas y {r['lost']} perdidas"
        + (f", {r['cancelled']} canceladas" if "cancelled" in r else "")
        + f"; nos ganan por {_euros(r['median_lost_margin'])} de mediana "
        f"({r['lost_with_margin']} con importe), "
        f"{_euros(r['mean_lost_margin'])} de media"
    )
    return texto


def _compras_del_tablon(tablon, yo) -> dict:
    """{(event_id, jugador): pagado} de lo que el tablon dice que compramos."""

    compras = {}

    for _fecha, evento, operaciones in limpio._mercados(tablon):
        for op in operaciones:
            if limpio._int((op.get("to") or {}).get("id")) == yo:
                compras[(str(evento), limpio._int(op.get("player")))] = (
                    limpio._int(op.get("amount"))
                )

    return compras


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--libro", default=str(LIBRO))
    parser.add_argument("--tablon", default=str(TABLON))
    args = parser.parse_args()

    libro = libro_mod.load_ledger(Path(args.libro))
    tablon = limpio.leer_el_tablon(args.tablon)
    yo = limpio.quienes_somos(libro, tablon)

    with _con(None):
        de_siempre = libro_mod.summary(libro)

    with _con("1"):
        limpia = libro_mod.summary(libro, board=tablon, yo=yo)

    filas = limpio.limpiar(libro, tablon, yo)

    print("EL LIBRO DE PUJAS, HACIA ATRAS")
    print(f"  {len(libro.get('bids') or {})} anotaciones; tablon con "
          f"{len(limpio._mercados(tablon))} eventos de mercado; "
          f"nosotros: {'deducido del libro' if yo else 'SIN DEDUCIR'}")
    print()
    print(f"  De siempre: {_linea(de_siempre)}")
    print(f"  Limpio:     {_linea(limpia)}")
    print()

    cambios = [
        f for f in filas
        if f["outcome"] != f["outcome_in_book"] or f["merged"] > 1
    ]

    print(f"LO QUE CAMBIA ({len(cambios)} pujas)")

    for f in cambios:
        print(
            f"  {str(f.get('placed_at'))[:16]}  {f.get('player_name')!s:<20} "
            f"{_euros(f.get('amount')):>12}  {f['outcome_in_book']:<8}-> "
            f"{f['outcome']:<9} ({f['decided_by']}"
            + (f", {f['merged']} anotaciones" if f["merged"] > 1 else "")
            + ")"
        )

    print()

    # 1. Lo ganado, ganado.
    ganadas_del_libro = {
        (limpio._int(e.get("player_id")), str(limpio._reset(e)))
        for e in (libro.get("bids") or {}).values()
        if isinstance(e, dict) and e.get("outcome") == "WON"
    }
    ganadas_limpias = {
        (limpio._int(f.get("player_id")), str(limpio._reset(f)))
        for f in filas if f["outcome"] == "WON"
    }
    uno = ganadas_del_libro <= ganadas_limpias

    # 2. Las retiradas que constan.
    canceladas = {
        (limpio._int(f.get("player_id")),
         str(limpio._reset(f))[:10] if limpio._reset(f) else None)
        for f in filas if f["outcome"] == limpio.CANCELADA
    }
    faltan = [
        nombre for pid, (nombre, dia) in RETIRADAS_QUE_CONSTAN.items()
        if (pid, dia) not in canceladas
    ]
    dos = not faltan

    # 3. La caja.
    compras = _compras_del_tablon(tablon, yo) if yo else {}
    del_tablon = [
        f for f in filas
        if f["outcome"] == "WON" and f["decided_by"] == "TABLON"
    ]
    descuadres = [
        f for f in del_tablon
        if compras.get((str(f.get("event_id")), limpio._int(f.get("player_id"))))
        != limpio._int(f.get("amount"))
    ]
    vistas = [
        (str(f.get("event_id")), limpio._int(f.get("player_id")))
        for f in filas if f["outcome"] == "WON" and f.get("event_id")
    ]
    tres = bool(yo) and not descuadres and len(vistas) == len(set(vistas))

    ganado_de_siempre = sum(
        libro_mod.safe_int(e.get("amount"))
        for e in (libro.get("bids") or {}).values()
        if isinstance(e, dict) and e.get("outcome") == "WON"
    )
    ganado_limpio = sum(
        libro_mod.safe_int(f.get("amount"))
        for f in filas if f["outcome"] == "WON"
    )

    # 4. Ningun «nos ganan por» negativo.
    negativas = [
        f for f in filas
        if f["outcome"] == "LOST" and (f.get("margin") or 0) < 0
    ]
    cuatro = not negativas

    print("PARA ENCENDERLO")
    print(f"  1. Lo ganado sigue ganado: {'SI' if uno else 'NO'}")
    print(
        f"  2. Las retiradas que constan salen canceladas: "
        + ("SI" if dos else "NO, faltan " + ", ".join(faltan))
    )
    print(
        f"  3. La caja: {len(del_tablon)} ganadas con el importe del tablon, "
        f"{len(descuadres)} descuadradas; lo ganado suma "
        f"{_euros(ganado_limpio)} y el libro de siempre decia "
        f"{_euros(ganado_de_siempre)} ({_euros(ganado_de_siempre - ganado_limpio)} "
        f"contados de mas): {'SI' if tres else 'NO'}"
    )
    print(
        f"  4. Ningun «nos ganan por» negativo: "
        + ("SI" if cuatro else f"NO ({len(negativas)})")
    )
    print()
    print("CUMPLE" if (uno and dos and tres and cuatro) else "NO CUMPLE")

    return 0


if __name__ == "__main__":
    sys.exit(main())
