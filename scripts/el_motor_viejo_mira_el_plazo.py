"""
El motor viejo mira el plazo: LA MEDIDA (30/12/2026, V7, puntos 1 y 2).

    python3 scripts/el_motor_viejo_mira_el_plazo.py

QUE HACE

    1. Rehace la vuelta del vie 25/12 07:24 de Madrid (51737996833), en la
       que el motor viejo vendio a Marc Santos por 744.600, con los ficheros
       del repo, y la compara dato a dato con la copia que usa la prueba
       (`src/analysis/test_el_motor_viejo_mira_el_plazo_v1.py`,
       `PLANTILLA_25_12` y compania):

         - libro de la caja (data/trading/libro_de_la_caja.jsonl): saldo,
           pujas de la foto, maximo de puja, plazo y jornada;
         - escrituras (data/trading/escrituras.jsonl): la venta;
         - titularidad del dia (data/intelligence/la_titularidad_del_dia.jsonl):
           el estado de Biwenger de cada uno el 25/12;
         - historial de precios (data/autopilot/price_history.json): el
           precio de cada uno en la foto de la vuelta (06:23:39 UTC);
         - marcador (data/intelligence/marcador.json) y tablon de la liga
           (data/rival_intelligence/board_events.json): quienes eran y en
           que posicion (Abde pasa a defensa el 23/12);
         - catalogo (data/fotos/2026-09-18.json): la posicion de Ure.

       Si un libro ya no trae la fila (rotado), lo dice (FALTA) y sigue.

    2. Pasa ese caso por el plan del motor viejo (`decision_orchestrator`,
       con los tableros de la prueba) apagado y encendido, y los casos de
       al lado, HIPOTETICOS (el 25/12 cambiado a mano): cada freno por su
       lado, con falta de caja (la puja de Lago, de las 09:14, adelantada a
       la vuelta de las 07:24), con el saldo en rojo (el deficit del 05/09
       sobre la plantilla del 25/12) y a 63, 64 y 64,25 h. En
       escrituras.jsonl no hay ningun ACCEPT_RECOVERY_OFFER del motor viejo
       con falta de caja que rehacer con ficheros.

    Solo lee. No escribe nada ni llama a nadie. Sale con 1 si un dato no
    cuadra o la medida no da lo esperado.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))


def _jsonl(ruta: Path):
    try:
        with open(ruta, encoding="utf-8") as f:
            for linea in f:
                try:
                    yield json.loads(linea)
                except ValueError:
                    continue
    except OSError:
        return


def _json(ruta: Path):
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _posicion_en(o, pid):
    if isinstance(o, dict):
        if o.get("id") == pid and "position" in o:
            return o.get("position")
        for v in o.values():
            r = _posicion_en(v, pid)
            if r is not None:
                return r
    elif isinstance(o, list):
        for v in o:
            r = _posicion_en(v, pid)
            if r is not None:
                return r
    return None


def el_caso(raiz: Path = RAIZ) -> dict:
    """`{"cuadra": [...], "no_cuadra": [...], "falta": [...]}`: cada fichero,
    contra la copia de la prueba. Nunca lanza."""

    import src.analysis.test_el_motor_viejo_mira_el_plazo_v1 as T

    datos = raiz / "data"
    salida = {"cuadra": [], "no_cuadra": [], "falta": []}
    ids = [p[0] for p in T.PLANTILLA_25_12]

    def apunta(nombre, ok, detalle=""):
        salida["cuadra" if ok else "no_cuadra"].append(f"{nombre} {detalle}".strip())

    try:
        caja = next((r for r in _jsonl(datos / "trading" / "libro_de_la_caja.jsonl")
                     if r.get("vuelta") == T.VUELTA), None)
        if caja is None:
            salida["falta"].append("libro_de_la_caja")
        else:
            leido = (caja.get("saldo"), caja.get("pujas_de_la_foto"),
                     ((caja.get("caja") or {}).get("foto") or {}).get("maximo_de_puja"),
                     caja.get("plazo"), caja.get("jornada"))
            copia = (T.SALDO_25_12, 0, T.MAXIMO_25_12, T.PLAZO_J18["first_kickoff"], 18)
            apunta("libro_de_la_caja", leido == copia, f"{leido}")

        venta = next((r for r in _jsonl(datos / "trading" / "escrituras.jsonl")
                      if r.get("vuelta") == T.VUELTA and r.get("metodo") == "accept_offer"),
                     None)
        if venta is None:
            salida["falta"].append("escrituras")
        else:
            leido = (venta.get("jugador"), venta.get("offer_id"), venta.get("importe"),
                     venta.get("origen"), venta.get("resultado"))
            copia = (T.OFERTA_MARC["player_id"], T.OFERTA_MARC["offer_id"],
                     T.OFERTA_MARC["amount"], "src.autopilot.run_cycle", "OK")
            apunta("escrituras", leido == copia, f"{leido}")

        dia = next((r for r in _jsonl(datos / "intelligence" / "la_titularidad_del_dia.jsonl")
                    if r.get("dia") == "2026-12-25"), None)
        if dia is None:
            salida["falta"].append("la_titularidad_del_dia")
        else:
            estados = {pid: (dia.get("biwenger") or {}).get(str(pid)) for pid in ids}
            apunta("la_titularidad_del_dia",
                   estados == {p[0]: p[4] for p in T.PLANTILLA_25_12},
                   f"Abde={estados.get(30510)}")

        precios = (_json(datos / "autopilot" / "price_history.json") or {}).get("players") or {}
        hasta = T.FOTO_25_12.timestamp()
        hoy = {}
        for pid in ids:
            serie = precios.get(str(pid)) or {}
            antes = [p for t, p in zip(serie.get("t") or [], serie.get("p") or []) if t <= hasta]
            if antes:
                hoy[pid] = antes[-1]
        if len(hoy) < len(ids):
            salida["falta"].append("price_history")
        else:
            apunta("price_history", hoy == {p[0]: p[3] for p in T.PLANTILLA_25_12},
                   f"suman {sum(hoy.values()):,}".replace(",", "."))

        jornadas = (_json(datos / "intelligence" / "marcador.json") or {}).get("jornadas") or {}
        j17 = {p["id"]: p["position"]
               for p in (jornadas.get("4914") or {}).get("plantilla") or []}
        j18 = {p["id"]: p["position"]
               for p in (jornadas.get("4915") or {}).get("plantilla") or []}
        eventos = _json(datos / "rival_intelligence" / "board_events.json") or []

        def evento(tipo, pid, cuando):
            for e in eventos:
                if not isinstance(e, dict) or e.get("type") != tipo:
                    continue
                try:
                    hora = datetime.fromtimestamp(int(e.get("date")), timezone.utc)
                except (TypeError, ValueError):
                    continue
                for c in e.get("content") or []:
                    if isinstance(c, dict) and c.get("player") == pid and \
                            hora.strftime("%Y-%m-%d %H:%M") == cuando:
                        return c
            return None

        guridi = evento("market", 10158, "2026-12-21 06:04")
        ramon = evento("transfer", 41411, "2026-12-21 23:13")
        ure = evento("market", 41807, "2026-12-25 06:07")
        marc = evento("transfer", 42277, "2026-12-25 06:24")
        abde = evento("playerMovements", 30510, "2026-12-23 09:48")
        if not j17 or not all((guridi, ramon, ure, marc, abde)):
            salida["falta"].append("marcador_y_tablon")
        else:
            quienes = sorted(set(j17) - {41411} | {10158, 41807})
            posiciones = {**j17, 30510: (abde.get("to") or [None])[0],
                          10158: j18.get(10158), 41807: 4}
            ok = (quienes == sorted(ids)
                  and {pid: posiciones.get(pid) for pid in ids}
                  == {p[0]: p[2] for p in T.PLANTILLA_25_12}
                  and (guridi["to"]["id"], ure["to"]["id"], ramon["from"]["id"],
                       marc["from"]["id"]) == (T.YO,) * 4
                  and marc.get("amount") == T.OFERTA_MARC["amount"])
            apunta("marcador_y_tablon", ok, f"{len(quienes)} jugadores")

        catalogo = _json(datos / "fotos" / "2026-09-18.json")
        if catalogo is None:
            salida["falta"].append("catalogo")
        else:
            apunta("catalogo", _posicion_en(catalogo, 41807) == 4, "Ure delantero")

    except Exception as error:                      # noqa: BLE001
        salida["no_cuadra"].append(f"ERROR {type(error).__name__}: {error}")

    return salida


def la_medida() -> list[dict]:
    """Cada escenario, apagado y encendido: si se vende a Marc Santos (o a
    quien se diga) y el veredicto del plazo. Con los tableros de la prueba;
    no lee el disco."""

    import src.analysis.test_el_motor_viejo_mira_el_plazo_v1 as T

    lago = [(33474, 1_489_900)]
    isi = {**T.OFERTA_MARC, "offer_id": 1, "player_id": 5069, "player_name": "Isi Palazón",
           "amount": 3_126_200, "premium_percent": 4.2, "decision": "ACCEPT_FOR_SOLVENCY"}

    escenarios = [
        ("25/12 tal cual (198,6 h, caja 2.224.849, Abde sancionado)", {}, 42277, (True, False)),
        ("hipotetico, solo el plazo: Abde sano", {"estados": {30510: "ok"}}, 42277,
         (True, False)),
        ("hipotetico, solo la guarda: saldo 400.000 (falta caja)", {"saldo": 400_000},
         42277, (True, False)),
        ("caso hipotetico con falta de caja (la puja de Lago adelantada a la vuelta de "
         "las 07:24), Abde sano",
         {"pujas": lago, "estados": {30510: "ok"}}, 42277, (True, True)),
        ("hipotetico, la misma falta de caja, Abde sancionado, y la oferta por Isi "
         "aprobada: se cobra la de Isi (la mayor; la guarda de delanteros la deja)",
         {"pujas": lago, "ofertas": [T.OFERTA_MARC, isi]}, 5069, (True, True)),
        ("hipotetico, saldo en rojo (el -421.792 del 05/09), Abde sano",
         {"saldo": -421_792, "estados": {30510: "ok"}}, 42277, (True, True)),
        ("hipotetico, a 63 h del primer partido, Abde sano",
         {"segundos": int(round((63.0 - 0.25) * 3600)), "estados": {30510: "ok"}}, 42277,
         (True, True)),
        ("hipotetico, a 64 h justas, Abde sano",
         {"segundos": int(round((64.0 - 0.25) * 3600)), "estados": {30510: "ok"}}, 42277,
         (True, True)),
        ("hipotetico, a 64,25 h, Abde sano",
         {"segundos": int(round((64.25 - 0.25) * 3600)), "estados": {30510: "ok"}}, 42277,
         (True, False)),
    ]

    filas = []
    for nombre, cambios, pid, esperado in escenarios:
        ofertas = cambios.pop("ofertas", None)
        foto, piezas = T._el_25_12(**cambios)
        if ofertas:
            piezas["build_offer_decision_board"] = {"decisions": ofertas}
        with T._Interruptores():
            apagado = T._planear(foto, piezas)
        with T._Interruptores(**{T.ENV: "1"}):
            encendido = T._planear(foto, piezas)
        plazo = ((T._cobranza(encendido) or {}).get("data") or {}).get(
            "el_motor_viejo_mira_el_plazo", {}).get("plazo") or {}
        resultado = (T._se_vende(apagado, pid), T._se_vende(encendido, pid))
        filas.append({"escenario": nombre, "jugador": pid, "apagado": resultado[0],
                      "encendido": resultado[1], "motivo": plazo.get("motivo"),
                      "horas": plazo.get("horas"), "caja": plazo.get("caja"),
                      "como_se_espera": resultado == esperado})
    return filas


def main() -> int:
    caso = el_caso()
    print("EL CASO DEL 25/12 (vuelta 51737996833), CONTRA LOS FICHEROS DEL REPO")
    for linea in caso["cuadra"]:
        print(f"  CUADRA     {linea}")
    for linea in caso["no_cuadra"]:
        print(f"  NO CUADRA  {linea}")
    for linea in caso["falta"]:
        print(f"  FALTA      {linea} (se usa la copia de la prueba)")
    print()
    print("LA MEDIDA (se vende = ACCEPT_RECOVERY_OFFER por ese jugador)")
    filas = la_medida()
    for f in filas:
        print(f"  {'OK ' if f['como_se_espera'] else 'MAL'} {f['escenario']}")
        print(f"        apagado: {'vende' if f['apagado'] else 'no vende'}; "
              f"encendido: {'vende' if f['encendido'] else 'no vende'} "
              f"({f['motivo']}, {f['horas']} h, caja {f['caja']})")
    bien = not caso["no_cuadra"] and all(f["como_se_espera"] for f in filas)
    print()
    print("CUMPLE" if bien else "NO CUMPLE")
    return 0 if bien else 1


if __name__ == "__main__":
    sys.exit(main())
