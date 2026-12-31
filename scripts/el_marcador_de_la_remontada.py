"""
EL MARCADOR DE LA REMONTADA, PARA EL GESTOR (31/12/2026, V8). Solo lectura.

Lo mismo que la tarjeta del panel, en texto y con todo el detalle: la
clasificacion con la distancia, la media y la desviacion de las ultimas 8
de cada uno, las jornadas que quedan, la parte 2 de la J23 jugador a
jugador, P(1.º) y P(top 2) sin mejorar, con +4 y con +7 por jornada, el
modo que toca segun los hitos de LA-ESTRATEGIA, las estimaciones y lo que
falta. La logica es `src/analysis/el_marcador_de_la_remontada.py`; esto
solo lee ficheros locales y la imprime.

No mira ningun interruptor (el de la pieza solo decide si el panel la
publica), no escribe nada, no sale a la red y no llama a Biwenger.

DE DONDE LEE

    data/intelligence/marcador.json            la clasificacion
    data/rival_intelligence/board_events.json  el nombre de cada ronda
    data/calendar/laliga_calendar.json         el calendario (si no esta,
        data/calendar/calendar_changes.jsonl)
    data/intelligence/puntos_por_jornada.jsonl la media de cada jugador
    --foto RUTA (o el data/snapshot_*.json mas reciente, si hay): el club
        de cada jugador, para saber quien juega la J23-2. Sin foto, cada
        uno cuenta 16 de cada 20 (estimacion).

USO

    python3 scripts/el_marcador_de_la_remontada.py [--ahora ISO]
        [--foto RUTA] [--semilla N] [--simulaciones N] [--json]

    --ahora ISO   la hora a la que se miran los partidos que quedan (sin
                  zona, UTC); por defecto, el reloj.
"""

from __future__ import annotations

import argparse
import json
import sys

from datetime import datetime, timezone
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]

if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.analysis import el_marcador_de_la_remontada as M     # noqa: E402


def _la_foto(ruta):
    """La foto de Biwenger: la de `ruta` o la `data/snapshot_*.json` mas
    reciente. None si no hay o no se puede leer."""
    try:
        if ruta:
            return json.loads(Path(ruta).read_text(encoding="utf-8"))
        fotos = sorted((RAIZ / "data").glob("snapshot_*.json"),
                       key=lambda p: p.stat().st_mtime, reverse=True)
        if fotos:
            return json.loads(fotos[0].read_text(encoding="utf-8"))
    except Exception as error:                      # noqa: BLE001
        print(f"(no se pudo leer la foto: {type(error).__name__})", file=sys.stderr)
    return None


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="El marcador de la remontada, en texto.")
    parser.add_argument("--ahora", default=None)
    parser.add_argument("--foto", default=None)
    parser.add_argument("--semilla", type=int, default=M.SEMILLA)
    parser.add_argument("--simulaciones", type=int, default=M.SIMULACIONES)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    ahora = None
    if args.ahora:
        try:
            ahora = datetime.fromisoformat(args.ahora.replace("Z", "+00:00"))
            if ahora.tzinfo is None:
                ahora = ahora.replace(tzinfo=timezone.utc)
        except ValueError:
            print(f"--ahora no se entiende: {args.ahora!r}", file=sys.stderr)
            return 2

    bloque = M.calcular(snapshot=_la_foto(args.foto), ahora=ahora,
                        semilla=args.semilla, simulaciones=args.simulaciones)

    if args.json:
        print(json.dumps(bloque, ensure_ascii=False, indent=2, default=str))
    else:
        print(M.en_texto(bloque))
    return 0 if bloque.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
