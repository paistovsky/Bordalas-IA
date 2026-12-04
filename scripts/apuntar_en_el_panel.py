"""
APUNTAR EN EL PANEL (04/12/2026). El dueno: «Todo al panel web.
Consume el minimo de tokens». Los agentes del gestor escriben aqui lo
que antes contaban en el chat; el panel lo pinta arriba en Inicio
(`src/telemetry/el_tablon.el_parte_del_gestor`).

USO
    python scripts/apuntar_en_el_panel.py TIPO "TITULO" "TEXTO"

    TIPO: urgente, marcador, parte, mercado, once, lab, hecho.
    Guarda las ultimas 40 entradas, lo mas reciente primero.
"""

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

RUTA = Path(__file__).resolve().parents[1] / "docs" / "EL-PANEL-DEL-GESTOR.json"
TIPOS = {"urgente", "marcador", "parte", "mercado", "once", "lab", "hecho"}
MAXIMO = 40


def apuntar(tipo, titulo, texto, ruta=RUTA, ahora=None) -> dict:
    tipo = str(tipo).strip().lower()
    if tipo not in TIPOS:
        raise ValueError(f"tipo desconocido: {tipo} (uno de {sorted(TIPOS)})")
    try:
        datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
    except Exception:                               # noqa: BLE001
        datos = {}
    entradas = [e for e in (datos.get("entradas") or []) if isinstance(e, dict)]
    ahora = ahora or datetime.now(timezone(timedelta(hours=1)))
    entradas.insert(0, {"fecha": ahora.isoformat(timespec="minutes"), "tipo": tipo,
                        "titulo": str(titulo).strip(), "texto": str(texto).strip()})
    datos = {"entradas": entradas[:MAXIMO]}
    Path(ruta).write_text(json.dumps(datos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return datos


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(2)
    apuntar(*sys.argv[1:4])
    print(f"Apuntado en {RUTA.relative_to(RUTA.parents[1])}")
