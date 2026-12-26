"""
La ronda no pisa el cierre, hacia atras: que pujas REALES de la ronda habria
frenado `BORDALAS_LA_RONDA_NO_PISA_EL_CIERRE` (16/12/2026, V4).

QUE HACE

    Repite cada puja de la ronda desde que se encendio LA CARTERA (16/10) con
    las funciones de la ronda (`la_ventana_del_cierre`: el reset que la
    resuelve y las horas al primer partido de la ronda o fase siguiente) y la
    caja de su vuelta en la bitacora del saldo (la linea de la vuelta es la
    foto de antes de escribir: saldo y pujas vivas). Por cada puja, con el
    objetivo del cierre de 1 M (el colchon, puesto desde el 16/12) y con 0:

        dentro  el reset cae a 64 h o menos del primer partido
        caja    saldo - pujas vivas - lo ya pujado en la vuelta - la puja
        FRENA   dentro y caja < objetivo; «deja» si cabe; «igual» si fuera
        SIN_FOTO dentro, pero sin la linea de la bitacora de su vuelta: no se
                sabe la caja. No cuenta ni como FRENA ni como «deja», ni en
                el criterio; se lista aparte (26/12/2026: antes contaba como
                FRENA sin avisar, y con la bitacora del repo, que empieza el
                11/11, Loureiro, 04/11, salia frenado)
        luego   la ronda puja en CADA vuelta: si en una vuelta posterior del
                mismo dia de mercado la caja ya da (una venta, un premio), la
                puja solo se RETRASA (mismo reset, misma puja)

    Y la comprobacion mecanica del criterio de encendido:

        Frena el caso Ruibal (19141, mie 16/12 07:26) todo su dia de
        mercado, con el objetivo de produccion (1 M: el colchon del cierre
        esta puesto desde el 16/12). Con objetivo 0 se retrasaria a las
        08:13 (tras vender a Cabrera quedaban 78.649 >= 0). Si Ruibal sale
        SIN_FOTO, NO CUMPLE: no se puede afirmar.

    Habia una segunda, «no frena ninguna puja que se resuelva fuera de la
    ventana», y se quita (26/12/2026): aqui no podia fallar (FRENA solo sale
    con `dentro` True, por construccion). Esa propiedad es de `decidir` y la
    mide la prueba (`test_la_ronda_no_pisa_el_cierre_v1`: fuera de la
    ventana, lo de siempre en 3.000 estados).

    LO QUE ESTO NO MIDE: repite la regla con la caja de la bitacora, no
    llama a `decidir`, y no ve lo que pujaron ANTES en la misma vuelta la
    cesta, el BUY de V10, el carril, la orden ni los chollos (produccion si
    lo descuenta: `_lo_de_antes`). Sus «deja» son una cota optimista. Lo
    que se enciende lo mide la prueba: el caso Ruibal, con la fila del libro
    de la ronda, por `decidir`.

    La otra (que no haya una venta forzada de un titular que no habria
    evitado) se mira con el tablon, los onces y la bitacora, y SOLO VALE
    para ventas causadas por pujas de la ronda resueltas DENTRO de la
    ventana: de esas no hubo ninguna desde el 16/10. Las ventas por caja que
    causo la ronda vinieron de pujas a credito resueltas FUERA, y este
    interruptor no las toca (a proposito):

        - 5678, mar 20/10 (el cierre): la causo Sergi Cardona, resuelta a
          109 h del aplazado de la J6.
        - Cabrera (11800), titular en la J14, la J15 y la J16, vendido el
          mie 16/12 por 4.856.000 (la orden, viaje) para la caja de la J17.
          La ronda habia ganado Guido (163, 2.679.900) e Isi (5069,
          2.799.900) en el reset del 12/12 (a 175 h de la J17) y Ciss
          (24326, 2.819.900) en el del 15/12 (a 103 h): 8.299.700 a
          credito. El saldo paso de 4.832.149 (11/12) a -4.797.451 (15/12)
          y estaba en -3.347.451 antes de vender a Cabrera (1.508.549
          despues). Sin esas tres compras habria estado en ~+4,95 M y
          Cabrera no habria tenido que irse. Con el interruptor puesto se
          habria vendido igual.

    Contra las pujas a credito que se resuelven fuera de la ventana estan el
    colchon del cierre (`el_cierre_de_la_jornada.ENV_COLCHON`, 1 M en sus
    64 h) y los limites de la propia cartera; esto no. Su efecto real en
    esta historia: frena a Fortuno y a Ruibal (los dos ya retirados a mano)
    y a Nacho Perez (perdida), y retrasa a Espi (la misma puja, el mismo
    reset): 0 puntos y 0 euros de diferencia. `a_credito_fuera` lista las pujas
    que dejaban la caja por debajo del objetivo y que esto deja pasar.

DE DONDE SALEN LAS PUJAS

    Desde el 03/12, del libro de la ronda (`libro_de_la_ronda.jsonl`: las
    filas con `freno` PUJA). Antes no habia libro: `ANTES_DEL_LIBRO` es la
    lista hecha a mano el 16/12 con el libro de pujas
    (`bid_outcome_ledger.json`) y la formula de la ronda (precio + 1 % a
    miles, o la prima de la cartera terminada en 9.900 y como mucho 3 M),
    sin las de la orden, la mejora, la rendija, la subasta y la rotacion.

NI RED, NI ESCRITURAS

    Solo lee. La bitacora guarda 1.000 lineas (~41 dias): para octubre hace
    falta una copia vieja (`git show f6af277e:data/solvency/bitacora_del_saldo.jsonl`)
    pasada con otro `--bitacora`.

USO

    python scripts/la_ronda_no_pisa_el_cierre.py --calendario data/calendar/laliga_calendar.json \\
        --bitacora vieja.jsonl --bitacora data/solvency/bitacora_del_saldo.jsonl
"""

from __future__ import annotations

import argparse
import json
import sys

from datetime import datetime
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]

if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.actions import la_ronda_de_la_manana as R     # noqa: E402


LIBRO = RAIZ / "data" / "trading" / "libro_de_la_ronda.jsonl"
BITACORA = RAIZ / "data" / "solvency" / "bitacora_del_saldo.jsonl"
CALENDARIO = RAIZ / "data" / "calendar" / "laliga_calendar.json"
OBJETIVOS = (1_000_000, 0)
RUIBAL = (19141, "2026-12-16")

# (hora UTC de la vuelta, id, nombre, puja, como acabo). En una misma
# vuelta, en el orden de la ronda (sube/precio, de mas a menos).
ANTES_DEL_LIBRO = (
    ("2026-10-16T19:10:00+00:00", 30493, "Sergi Cardona", 919_000, "GANADA"),
    ("2026-10-16T22:09:00+00:00", 39901, "Freeman (puerta)", 2_012_000, "PERDIDA"),
    ("2026-10-16T22:09:00+00:00", 37719, "Alvaro Nunez (puerta)", 1_091_000, "PERDIDA"),
    ("2026-10-28T06:19:00+00:00", 30334, "Fortuno", 1_848_000, "RETIRADA A MANO"),
    ("2026-10-28T06:19:00+00:00", 25815, "Nacho Perez", 838_000, "PERDIDA"),
    ("2026-10-30T20:10:00+00:00", 39357, "Macia", 709_900, "PERDIDA"),
    ("2026-10-30T20:10:00+00:00", 35765, "Angel Ortiz", 219_900, "GANADA"),
    ("2026-11-04T06:20:00+00:00", 41031, "Loureiro", 798_000, "PERDIDA"),
    ("2026-11-06T20:12:00+00:00", 34077, "Marc Bernal", 2_739_900, "PERDIDA"),
    ("2026-11-16T18:11:00+00:00", 34717, "Logan Costa", 439_900, "GANADA"),
    ("2026-11-24T06:20:00+00:00", 37711, "Espi", 1_669_900, "GANADA"),
    ("2026-11-29T06:20:00+00:00", 42277, "Marc Santos", 309_900, "GANADA"),
)


def _leer_jsonl(ruta) -> list:
    filas = []
    try:
        for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
            try:
                filas.append(json.loads(linea))
            except ValueError:
                continue
    except OSError:
        pass
    return [f for f in filas if isinstance(f, dict)]


def las_pujas_del_libro(filas) -> list:
    """[(hora ISO, id, nombre, puja, "?")] de las filas del libro de la
    ronda que pujaron, en el orden en que se apuntaron. Nunca lanza."""
    pujas = []
    for fila in filas or []:
        try:
            for m in fila.get("mercado") or []:
                if isinstance(m, dict) and m.get("freno") == "PUJA" and m.get("puja"):
                    pujas.append((fila["at"], int(m["id"]), str(m["id"]), int(m["puja"]), "?"))
        except Exception:                           # noqa: BLE001
            continue
    return pujas


def la_bitacora(filas) -> list:
    """[(hora, fila)] sin repetir, por hora."""
    vistas = {}
    for f in filas or []:
        try:
            vistas[datetime.fromisoformat(f["at"])] = f
        except Exception:                           # noqa: BLE001
            continue
    return sorted(vistas.items())


def la_foto(bitacora, cuando, margen=900):
    """La linea de la bitacora de la misma vuelta (a `margen` s o menos)."""
    cerca = [(abs((t - cuando).total_seconds()), f) for t, f in bitacora
             if abs((t - cuando).total_seconds()) <= margen]
    return min(cerca, key=lambda x: x[0])[1] if cerca else None


def mas_tarde(bitacora, cuando, reset, puja, objetivo):
    """La ronda puja en CADA vuelta: la frenada puede entrar en una vuelta
    posterior del mismo dia de mercado (el mismo reset) si la caja sube (una
    venta, un premio). La primera vuelta de la bitacora en que cabe, como
    (hora ISO, caja), o None. En esas lineas la puja real aun puede contar
    entre las vivas: si `committed` llega a ella, se descuenta."""
    try:
        hasta = datetime.fromisoformat(str(reset))
    except (TypeError, ValueError):
        return None
    for hora, f in bitacora:
        if not cuando < hora < hasta:
            continue
        vivas = f.get("committed") or 0
        vivas = vivas - puja if vivas >= puja else vivas
        caja = R.la_caja_libre(f.get("balance"), {0: {"amount": vivas}})
        if caja is not None and caja - puja >= objetivo:
            return hora.isoformat(), caja - puja
    return None


def repetir(pujas, bitacora, calendario, objetivos=OBJETIVOS) -> list:
    """Cada puja con su ventana, su caja y lo que haria el interruptor con
    cada objetivo. Lo frenado no cuenta como pujado en su vuelta; si cabe
    en una vuelta posterior del mismo dia de mercado, `luego` la dice."""
    filas, pujado = [], {o: {} for o in objetivos}
    for hora, pid, nombre, puja, final in pujas:
        cuando = datetime.fromisoformat(hora)
        ventana = R.la_ventana_del_cierre(cuando, calendario)
        foto = la_foto(bitacora, cuando)
        vuelta = cuando.replace(second=0, microsecond=0)
        fila = {"hora": hora, "id": pid, "nombre": nombre, "puja": puja, "final": final,
                "ventana": ventana, "por_objetivo": {}}
        for objetivo in objetivos:
            antes = pujado[objetivo].get(vuelta, 0)
            caja = None
            if foto is not None:
                caja = R.la_caja_libre(foto.get("balance"),
                                       {0: {"amount": foto.get("committed")}})
                caja = None if caja is None else caja - antes - puja
            if ventana["dentro"] is False:
                que = "igual"
            elif ventana["dentro"] is None:
                que = "SIN_RELOJ"
            elif caja is None:
                que = "SIN_FOTO"
            else:
                que = "FRENA" if caja < objetivo else "deja"
            if que != "FRENA":
                pujado[objetivo][vuelta] = antes + puja
            luego = (mas_tarde(bitacora, cuando, ventana.get("reset"), puja, objetivo)
                     if que == "FRENA" else None)
            fila["por_objetivo"][objetivo] = {"caja": caja, "que": que, "luego": luego}
        filas.append(fila)
    return filas


def el_criterio(filas, objetivo=OBJETIVOS[0]) -> dict:
    """La comprobacion mecanica, con el objetivo de produccion (el colchon
    del cierre, puesto desde el 16/12): Ruibal frenado todo su dia de
    mercado (SIN_FOTO no es frenado). `sin_foto`: cuantas pujas dentro de
    la ventana no tienen la caja de su vuelta; no cuentan en `cumple`, pero
    se dicen."""
    ruibal = [f for f in filas if f["id"] == RUIBAL[0] and f["hora"].startswith(RUIBAL[1])]
    frena_ruibal = bool(ruibal) and all(
        f["por_objetivo"][objetivo]["que"] == "FRENA" and not f["por_objetivo"][objetivo]["luego"]
        for f in ruibal)
    sin_foto = [f for f in filas if f["por_objetivo"][objetivo]["que"] == "SIN_FOTO"]
    return {"frena_a_ruibal": frena_ruibal, "sin_foto": len(sin_foto), "cumple": frena_ruibal}


def a_credito_fuera(filas, objetivo=OBJETIVOS[0]) -> list:
    """Las pujas que se resolvian FUERA de la ventana y dejaban la caja por
    debajo de `objetivo`: a credito, y el interruptor las deja pasar (a
    proposito). Si se ganan, la caja de la jornada la cuadran el colchon del
    cierre y los limites de la cartera. Asi entraron Guido (163) e Isi
    (5069), ganadas el 12/12, y Ciss (24326), el 15/12: por ellas se vendio a
    Cabrera el 16/12. Nunca lanza."""
    salida = []
    for f in filas or []:
        try:
            caja = f["por_objetivo"][objetivo]["caja"]
            if f["ventana"]["dentro"] is False and caja is not None and caja < objetivo:
                salida.append(f)
        except Exception:                           # noqa: BLE001
            continue
    return salida


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--calendario", default=str(CALENDARIO))
    p.add_argument("--bitacora", action="append")
    p.add_argument("--libro", default=str(LIBRO))
    a = p.parse_args()
    try:
        calendario = json.loads(Path(a.calendario).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        print(f"Sin calendario ({error}): no se puede repetir.")
        return 1
    bitacora = la_bitacora([f for r in (a.bitacora or [str(BITACORA)]) for f in _leer_jsonl(r)])
    del_libro = las_pujas_del_libro(_leer_jsonl(a.libro))
    desde = min((h for h, *_ in del_libro), default="9999")
    pujas = [x for x in ANTES_DEL_LIBRO if x[0] < desde] + del_libro
    filas = repetir(pujas, bitacora, calendario)
    from zoneinfo import ZoneInfo

    madrid = ZoneInfo("Europe/Madrid")
    def _que(v):
        if v["que"] == "FRENA" and v["luego"]:
            return f"RETRASA {datetime.fromisoformat(v['luego'][0]).astimezone(madrid):%H:%M}"
        return v["que"]

    print(f"{'puja (Madrid)':<17}{'jugador':<22}{'importe':>11} {'h_res':>6} {'dentro':<6}"
          f"{'caja 1M':>12}{'caja 0':>12}  {'con 1 M':<16}{'con 0':<16}final")
    for f in filas:
        v, o = f["ventana"], f["por_objetivo"]
        cajas = [o[x]["caja"] for x in OBJETIVOS]
        print(f"{datetime.fromisoformat(f['hora']).astimezone(madrid):%a %d/%m %H:%M}  "
              f"{f['nombre'][:21]:<22}{f['puja']:>11,} {str(v['horas']):>6} {str(v['dentro']):<6}"
              + "".join(f"{c:>12,}" if c is not None else f"{'?':>12}" for c in cajas)
              + "".join(f"  {_que(o[x]):<14}" for x in OBJETIVOS) + f"{f['final']}")
    c = el_criterio(filas)
    for objetivo in OBJETIVOS:
        frenadas = [f["nombre"] for f in filas if f["por_objetivo"][objetivo]["que"] == "FRENA"
                    and not f["por_objetivo"][objetivo]["luego"]]
        retrasadas = [f["nombre"] for f in filas if f["por_objetivo"][objetivo]["luego"]]
        print(f"Con objetivo {objetivo:,}: frena todo el dia {len(frenadas)} de {len(filas)} "
              f"{frenadas}; retrasa {len(retrasadas)} {retrasadas}")
    credito = a_credito_fuera(filas)
    print(f"A credito fuera de la ventana (no las frena, a proposito): {len(credito)} "
          f"{[f['nombre'] for f in credito]}")
    sin_foto = [f"{f['nombre']} ({datetime.fromisoformat(f['hora']).astimezone(madrid):%d/%m})"
                for f in filas if f["por_objetivo"][OBJETIVOS[0]]["que"] == "SIN_FOTO"]
    if sin_foto:
        print(f"SIN FOTO dentro de la ventana (sin la linea de la bitacora de su vuelta; "
              f"no cuentan ni como FRENA ni en el criterio; para octubre, la bitacora "
              f"vieja con otro --bitacora): {len(sin_foto)} {sin_foto}")
    print(f"Frena a Ruibal: {c['frena_a_ruibal']}. "
          f"{'CUMPLE' if c['cumple'] else 'NO CUMPLE'} (la mecanica).")
    print("La tercera solo vale para ventas causadas por pujas resueltas DENTRO de la "
          "ventana. La de Cabrera (16/12) la causaron pujas a credito resueltas fuera "
          "(163, 5069, 24326): con esto puesto se habria vendido igual.")
    return 0 if c["cumple"] else 1


if __name__ == "__main__":
    sys.exit(main())
