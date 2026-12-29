"""
LA SEGUNDA PUJA DE UN FICHAJE (23/12/2026, V5, pieza A)

QUE HACE

    Para un jugador del Computer que el gestor quiere fichar (la orden
    `fichar` de `config/la_orden_del_gestor.json`), imprime la puja rival
    mas alta que cabe esperar (p50, p75, p90, en euros), cuantos rivales
    pujaran y la puja sugerida (`src/gestor/la_segunda_puja.py`):

        sin rival esperado     precio + 1 % terminado en 9.900 (lo minimo
                               de la ronda)
        con rival              la primera en 9.900 por encima del p75 rival
        con la orden puesta    lo mismo, sin pasar de lo que dice la orden;
                               si con la orden se ganaria menos de 1 de cada
                               5 (el p20 rival ya llega), lo dice

    Y la probabilidad de ganar con la sugerida y con la del p90 (para
    asegurarla).

    LA GUARDIA DEL 9.900 (26/12/2026, V6): la sugerida termina siempre en
    9.900, nunca baja del precio y nunca pasa de la orden (sin datos, la
    orden bajada al 9.900 de debajo). Solo si entre el precio y la orden
    no cabe ninguna en 9.900, la orden tal cual. Si la de asegurarla pasa
    de la orden, lo dice.

    El precio, lo que sube, los puntos, los partidos y la posicion salen
    del ultimo escaparate en que salio, del libro de la ronda y de
    `price_history.json`; cada uno se puede dar a mano. Ni red, ni
    Biwenger, ni escrituras: solo lee los libros.

USO

    python scripts/la_segunda_puja.py 38072
    python scripts/la_segunda_puja.py 38072 --precio 2640000 --sube 150000 \\
        --puntos 67 --partidos 16 --posicion 2 --maximo 2900000
"""

from __future__ import annotations

import argparse
import json
import sys

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.gestor import la_segunda_puja as LSP          # noqa: E402

ORDEN = RAIZ / "config" / "la_orden_del_gestor.json"


def euros(x) -> str:
    try:
        return f"{int(x):,}".replace(",", ".")
    except Exception:                               # noqa: BLE001
        return "-"


def la_ficha(pid, fuentes) -> dict:
    """Lo que se sabe del jugador en los libros: {nombre, precio, sube,
    puntos, partidos, posicion, dia, de_donde}. Nunca lanza."""
    ficha = {"nombre": None, "precio": None, "sube": None, "puntos": None, "partidos": None,
             "posicion": None, "dia": None, "de_donde": {}}
    try:
        for fila in reversed(fuentes.get("escaparates") or []):
            for p in fila.get("players") or []:
                if LSP._int(p.get("id")) == pid:
                    ficha.update(nombre=p.get("name"), precio=LSP._int(p.get("price")),
                                 puntos=LSP._int(p.get("points")), partidos=LSP._int(p.get("played")),
                                 posicion=LSP._int(p.get("position")),
                                 dia=str(fila.get("dia_de_mercado"))[:10])
                    ficha["de_donde"].update(precio="escaparate", puntos="escaparate")
                    break
            if ficha["dia"]:
                break
        serie = LSP._serie(fuentes.get("precios"), pid)
        if serie and serie.get("t") and serie.get("p"):
            ultimo_t, ultimo_p = serie["t"][-1], LSP._int(serie["p"][-1])
            dia = LSP.dia_de_mercado(ultimo_t)
            if ultimo_p and (ficha["dia"] is None or (dia or "") >= ficha["dia"]):
                antes = LSP.precio_antes_del_reset(fuentes.get("precios"), pid, dia)
                ficha.update(precio=ultimo_p, dia=dia)
                ficha["de_donde"]["precio"] = "price_history"
                if antes:
                    ficha["sube"] = ultimo_p - antes
                    ficha["de_donde"]["sube"] = "price_history"
        for fila in reversed(fuentes.get("libro_de_la_ronda") or []):
            dia = str(fila.get("dia") or "")[:10]
            if ficha["dia"] and dia < ficha["dia"]:
                break
            for m in fila.get("mercado") or []:
                if LSP._int(m.get("id")) == pid and LSP._int(m.get("sube")) is not None:
                    ficha["sube"] = LSP._int(m["sube"])
                    ficha["precio"] = LSP._int(m.get("valor")) or ficha["precio"]
                    ficha["de_donde"].update(sube="libro de la ronda", precio="libro de la ronda")
                    break
            if ficha["de_donde"].get("sube") == "libro de la ronda":
                break
    except Exception:                               # noqa: BLE001
        pass
    return ficha


def la_orden(pid, ruta=ORDEN):
    """La puja de la orden `fichar` para este jugador, o None."""
    try:
        orden = json.loads(Path(ruta).read_text(encoding="utf-8"))
        for f in orden.get("fichar") or []:
            if LSP._int(f.get("player_id")) == pid:
                return LSP._int(f.get("puja"))
    except Exception:                               # noqa: BLE001
        return None
    return None


def la_sugerencia(subastas, ficha, maximo=None) -> dict:
    """{estimacion, decision, asegurarla, asegurarla_pasa_del_maximo,
    p_ganar, p_ganar_asegurada}. El minimo, el de la ronda: precio + 1 %
    terminado en 9.900.

    LA GUARDIA DEL 9.900 (26/12/2026, V6): la sugerida termina siempre en
    9.900, nunca baja del precio y nunca pasa del `maximo` (la orden).
    Sin datos, el `maximo` bajado al 9.900 de debajo (si no baja del
    precio); solo si entre el precio y el `maximo` no cabe ninguna en
    9.900, el `maximo` (SIN_9900 o SIN_DATOS, y lo dice). La de
    asegurarla (por encima del p90) puede pasar del `maximo`: se dice
    (`asegurarla_pasa_del_maximo`)."""
    from src.actions.la_ronda_de_la_manana import en_9900, la_puja

    precio = ficha["precio"]
    suelo = en_9900(la_puja(precio))
    clase = dict(sube=ficha.get("sube"), puntos=ficha.get("puntos"),
                 partidos=ficha.get("partidos"), posicion=ficha.get("posicion"))
    est = LSP.estimar(subastas, precio=precio, **clase)
    asegurarla = None
    if est and est.get("p90"):
        asegurarla = max(suelo, LSP.por_encima_en_9900(est["p90"] * precio) or 0)
    tope = maximo or max(asegurarla or 0, suelo)
    dec = LSP.decidir_la_puja(est, precio=precio, maximo=tope, minimo=min(tope, suelo))
    if dec.get("accion") == "PUJAR" and dec.get("regla") == LSP.REGLA_SIN_DATOS:
        # Sin datos, la ronda puja su maximo tal cual (la de siempre); la
        # sugerida, el 9.900 de debajo si no baja de lo que pide.
        techo = LSP.hasta_en_9900(dec["importe"])
        if techo is not None and techo >= max(dec.get("pide") or 0, dec.get("minimo") or 0):
            dec = {**dec, "importe": techo}
    return {
        "estimacion": est, "decision": dec, "asegurarla": asegurarla,
        "asegurarla_pasa_del_maximo": bool(maximo and asegurarla and asegurarla > maximo),
        "p_ganar": LSP.p_ganar(subastas, dec["importe"], precio=precio, **clase)
        if dec.get("importe") else None,
        "p_ganar_asegurada": LSP.p_ganar(subastas, asegurarla, precio=precio, **clase)
        if asegurarla else None,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("player_id", type=int)
    ap.add_argument("--precio", type=int)
    ap.add_argument("--sube", type=int)
    ap.add_argument("--puntos", type=int)
    ap.add_argument("--partidos", type=int)
    ap.add_argument("--posicion", type=int)
    ap.add_argument("--maximo", type=int, help="lo mas que se pagaria (por defecto, la orden)")
    args = ap.parse_args(argv)

    fuentes = LSP.las_fuentes()
    subastas = LSP.las_subastas(fuentes["escaparates"], fuentes["eventos"],
                                precios=fuentes["precios"],
                                libro_de_la_ronda=fuentes["libro_de_la_ronda"],
                                valoracion=fuentes["valoracion"])
    ficha = la_ficha(args.player_id, fuentes)
    for campo in ("precio", "sube", "puntos", "partidos", "posicion"):
        if getattr(args, campo) is not None:
            ficha[campo] = getattr(args, campo)
            ficha["de_donde"][campo] = "a mano"
    de_la_orden = la_orden(args.player_id)
    maximo = args.maximo or de_la_orden

    print(f"LA SEGUNDA PUJA: {ficha.get('nombre') or args.player_id} ({args.player_id})")
    print("=" * 72)
    if not ficha.get("precio"):
        print("Sin precio en los libros: pasalo con --precio (y --sube, --puntos, --partidos).")
        return 0
    sube = ficha.get("sube")
    pct = (100 * sube / (ficha["precio"] - sube)) if sube is not None and ficha["precio"] > sube else None
    ppp = (ficha["puntos"] / ficha["partidos"]) if ficha.get("partidos") and ficha.get("puntos") is not None else None
    print(f"  precio {euros(ficha['precio'])} ({ficha['de_donde'].get('precio', '?')}, dia "
          f"{ficha.get('dia') or '-'}); sube {euros(sube) if sube is not None else 'no se sabe'}"
          + (f" ({pct:+.1f} %)" if pct is not None else "")
          + (f"; {ppp:.1f} puntos por partido" if ppp is not None else "")
          + (f"; posicion {ficha['posicion']}" if ficha.get("posicion") else ""))
    if de_la_orden:
        print(f"  la orden `fichar` lo puja a {euros(de_la_orden)}")
    s = la_sugerencia(subastas, ficha, maximo=maximo)
    est, dec = s["estimacion"], s["decision"]
    if est is None:
        print()
        print("  Sin datos para estimar (sin saber si sube o con menos de "
              f"{LSP.MINIMO_EFECTIVO:.0f} subastas parecidas): sugerida "
              f"{euros(dec.get('importe'))} ({dec['regla']}).")
        return 0
    precio = ficha["precio"]
    print()
    print(f"  P(alguien mas puja) {est['p_rival']:.2f}; rivales de media {est['n_rivales']:.1f} "
          f"(el tablon ensena tres pujas como mucho)")
    print(f"  puja rival mas alta esperada (contando que no haya): p20 {euros(est['p20'] * precio)} "
          f"(x{est['p20']:.3f}), p50 {euros(est['p50'] * precio)} "
          f"(x{est['p50']:.3f}), p75 {euros(est['p75'] * precio)} (x{est['p75']:.3f}), "
          f"p90 {euros(est['p90'] * precio)} (x{est['p90']:.3f})")
    if est.get("p50_si_hay"):
        print(f"  si hay rival: p50 x{est['p50_si_hay']:.3f}, p75 x{est['p75_si_hay']:.3f}, "
              f"p90 x{est['p90_si_hay']:.3f}")
    print(f"  muestra: {est['n']} subastas ({est['desde']} a {est['hasta']}), "
          f"{est['n_efectivo']:.0f} efectivas")
    print()
    if dec["accion"] == "PUJAR":
        print(f"  PUJA SUGERIDA: {euros(dec['importe'])} ({dec['regla']}"
              + (f", P(ganar) {s['p_ganar']:.2f}" if s["p_ganar"] is not None else "") + ")")
    else:
        print(f"  {dec['frase']}")
    if s["asegurarla"]:
        print(f"  para asegurarla (por encima del p90): {euros(s['asegurarla'])}"
              + (f" (P(ganar) {s['p_ganar_asegurada']:.2f})" if s["p_ganar_asegurada"] is not None else "")
              + (" -- OJO: pasa del maximo" if s.get("asegurarla_pasa_del_maximo") else ""))
    print()
    print("  Ojo: el estimador se apoya en ~150 subastas de los que subian; con pocas parecidas "
          "(efectivas < 20) la cifra es orientativa.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
