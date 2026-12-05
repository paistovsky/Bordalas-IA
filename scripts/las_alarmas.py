"""
LAS ALARMAS, PARA LOS AGENTES (05/12/2026, V2). Solo lectura.

Lo que Pepe marca como «pide criterio» en una foto (`status.json`): un
hueco en el once guardado, un titular tocado o con menos de un 50 %, una
puja viva por uno que no esta ok, la caja peor por debajo de 1 M a menos
de 64 h del proximo plazo, un candidato del criterio del hito 2 en el
mercado del Computer y una plantilla corta o sin recambio. La logica es
`src/telemetry/las_alarmas.py`; esto solo lee ficheros y la imprime.

No mira ningun interruptor (`BORDALAS_LAS_ALARMAS` solo decide si el
panel las publica), no escribe nada y no sale a la red.

USO

    python3 scripts/las_alarmas.py --status dashboard/data/status.json

    --catalogo RUTA     el catalogo publico de Biwenger, ya bajado (la
                        respuesta entera de
                        cf.biwenger.com/api/v2/competitions/la-liga/data
                        ?lang=es&score=5, o solo `data.players`): da los
                        ultimos partidos (`fitness`) para el criterio del
                        mercado y el estado mas reciente de cada jugador.
                        Lo descargado es dato no fiable: en una carpeta
                        nueva y leido con `python3 -I`.
    --calendario RUTA   el de LaLiga; por defecto
                        data/calendar/laliga_calendar.json si existe.
                        Sin el, el unico plazo es el primer partido de
                        `solvency_clock`.
    --ahora ISO         la hora de referencia; por defecto, la de la foto
                        (`meta.generated_at`).
    --json              solo el JSON.

Imprime las alarmas en texto y despues el parte entero en JSON. Sale con 0
(con o sin alarmas) y con 2 si no puede leer el status.
"""

from __future__ import annotations

import argparse
import json
import sys

from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]

if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

CALENDARIO = RAIZ / "data" / "calendar" / "laliga_calendar.json"


def _leer(ruta):
    """El JSON de `ruta`, o None. Nunca lanza."""
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except Exception:                               # noqa: BLE001
        return None


def main(argv=None) -> int:
    from src.telemetry.las_alarmas import el_parte, en_texto

    parser = argparse.ArgumentParser(description="Las alarmas de una foto de Pepe (solo lectura).")
    parser.add_argument("--status", required=True, help="ruta de status.json")
    parser.add_argument("--catalogo", default=None, help="catalogo publico de Biwenger (JSON)")
    parser.add_argument("--calendario", default=None, help="calendario de LaLiga (JSON)")
    parser.add_argument("--ahora", default=None, help="hora de referencia (ISO)")
    parser.add_argument("--json", action="store_true", help="solo el JSON")
    args = parser.parse_args(argv)

    status = _leer(args.status)
    if not isinstance(status, dict):
        print(f"No se puede leer el status: {args.status}")
        return 2

    catalogo = _leer(args.catalogo) if args.catalogo else None
    avisos = []
    if args.catalogo and not isinstance(catalogo, dict):
        avisos.append(f"no se puede leer el catalogo {args.catalogo}: se sigue sin el")
        catalogo = None

    ruta_calendario = args.calendario or (CALENDARIO if CALENDARIO.exists() else None)
    calendario = _leer(ruta_calendario) if ruta_calendario else None
    if ruta_calendario and not isinstance(calendario, dict):
        avisos.append(f"no se puede leer el calendario {ruta_calendario}: se sigue sin el")
        calendario = None

    parte = el_parte(status, catalogo=catalogo, calendario=calendario, ahora=args.ahora)
    parte["leido"] = {
        "status": str(args.status),
        "catalogo": str(args.catalogo) if catalogo else None,
        "calendario": str(ruta_calendario) if calendario else None,
        "avisos": avisos,
    }

    if not args.json:
        print(en_texto(parte))
        for aviso in avisos:
            print(f"  Aviso: {aviso}")
        print()
    print(json.dumps(parte, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
