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

LOS ARREGLOS DE LA V3 (09/12/2026)

    Con `--arreglos`, o con `BORDALAS_LAS_ALARMAS` puesto en el entorno de
    quien lo corre, da lo mismo que el panel con el interruptor puesto
    (ver `src/telemetry/las_alarmas.py`, «LOS ARREGLOS DE LA V3»): con la
    ronda en juego, lo del once sale como INFO («el once no se toca»); lo
    que JP da tocado antes que Biwenger; «No se pudo mirar ...» en vez de
    callarse; y el `desde` del libro. Sin ninguno de los dos, lo de la V2,
    letra por letra. Lee ademas:

    --orden RUTA        la orden del gestor (por defecto
                        config/la_orden_del_gestor.json), por sus `fichar`
                        (solo si el bot la cumple a la hora de la foto: no
                        caducada). Uno de `fichar` que no esta en la foto
                        necesita `--catalogo` para saber su estado en
                        Biwenger; sin el, sale en «No se pudo mirar en
                        Biwenger a quien JP da tocado».
    --jp RUTA           la cache de Jornada Perfecta (por defecto
                        data/intelligence/jp_mercado.json). Solo la cache:
                        no sale a la red. Su edad se mide contra la hora
                        de la foto: con un status.json mas viejo que la
                        cache (mas de 30 min) sale «la lectura de JP es
                        posterior a la hora de la foto» y ninguna alarma
                        de JP; para mirarla igual, `--ahora` con la hora
                        de la cache.
    --libro-desde RUTA  el libro del `desde` (por defecto
                        data/telemetry/las_alarmas_desde.json). Lo lee y no
                        lo escribe NUNCA: eso es del panel.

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

# V3: lo que lee con los arreglos (las mismas rutas que el panel).
ORDEN = RAIZ / "config" / "la_orden_del_gestor.json"
JP = RAIZ / "data" / "intelligence" / "jp_mercado.json"
LIBRO_DESDE = RAIZ / "data" / "telemetry" / "las_alarmas_desde.json"


def _leer(ruta):
    """El JSON de `ruta`, o None. Nunca lanza."""
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except Exception:                               # noqa: BLE001
        return None


def _con_los_arreglos(args, status, calendario, catalogo, ruta_calendario):
    """V3: lee la orden, la cache de JP y el libro del `desde` (sin
    escribir nada ni salir a la red) y devuelve `(parte, leido)`. Nunca
    lanza: lo que no se puede leer va a `motivos` y sale como «No se pudo
    mirar ...»."""
    from src.telemetry import las_alarmas as A

    motivos = {}
    if ruta_calendario is None:
        motivos["calendario"] = "no se paso y no existe data/calendar/laliga_calendar.json"
    elif not isinstance(calendario, dict):
        motivos["calendario"] = f"no se puede leer {ruta_calendario}"

    ruta_orden = Path(args.orden or ORDEN)
    orden = _leer(ruta_orden)
    if not isinstance(orden, dict):
        orden = None
        motivos["orden"] = f"no se puede leer {ruta_orden}"

    momento = A.la_hora_de_la_foto(status, args.ahora)
    ruta_jp = Path(args.jp or JP)
    jp, error = A.la_lectura_de_jp(momento, ruta_jp)
    if error:
        motivos["jp"] = error

    ruta_libro = Path(args.libro_desde or LIBRO_DESDE)
    libro, error = A.leer_el_libro_del_desde(ruta_libro)
    if error:
        motivos["libro_del_desde"] = error

    parte = A.el_parte(status, catalogo=catalogo, calendario=calendario, ahora=args.ahora,
                       previas=A.las_previas_del_libro(libro) if libro else None,
                       arreglos=True, jp=jp, orden=orden, motivos=motivos)
    leido = {"orden": str(ruta_orden) if orden is not None else None,
             "jp": str(ruta_jp) if (jp or {}).get("ok") else None,
             "libro_desde": str(ruta_libro) if libro is not None else None}
    return parte, leido


def main(argv=None) -> int:
    from src.telemetry.las_alarmas import activa, el_parte, en_texto

    parser = argparse.ArgumentParser(description="Las alarmas de una foto de Pepe (solo lectura).")
    parser.add_argument("--status", required=True, help="ruta de status.json")
    parser.add_argument("--catalogo", default=None, help="catalogo publico de Biwenger (JSON)")
    parser.add_argument("--calendario", default=None, help="calendario de LaLiga (JSON)")
    parser.add_argument("--ahora", default=None, help="hora de referencia (ISO)")
    parser.add_argument("--json", action="store_true", help="solo el JSON")
    parser.add_argument("--arreglos", action="store_true",
                        help="los arreglos de la V3 (tambien con BORDALAS_LAS_ALARMAS puesto)")
    parser.add_argument("--orden", default=None, help="V3: la orden del gestor (JSON)")
    parser.add_argument("--jp", default=None, help="V3: la cache de Jornada Perfecta (JSON)")
    parser.add_argument("--libro-desde", dest="libro_desde", default=None,
                        help="V3: el libro del desde (solo se lee)")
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

    if args.arreglos or activa():
        parte, leido_v3 = _con_los_arreglos(args, status, calendario, catalogo, ruta_calendario)
    else:
        parte, leido_v3 = el_parte(status, catalogo=catalogo, calendario=calendario,
                                   ahora=args.ahora), {}
    parte["leido"] = {
        "status": str(args.status),
        "catalogo": str(args.catalogo) if catalogo else None,
        "calendario": str(ruta_calendario) if calendario else None,
        "avisos": avisos,
        **leido_v3,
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
