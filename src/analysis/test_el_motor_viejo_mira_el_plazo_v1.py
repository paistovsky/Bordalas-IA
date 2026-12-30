"""
EL MOTOR VIEJO MIRA EL PLAZO (30/12/2026, V7, puntos 1 y 2). Guardias de
`BORDALAS_EL_MOTOR_VIEJO_MIRA_EL_PLAZO` (`src/analysis/el_motor_viejo_mira_el_plazo.py`
y sus dos ganchos en `src/analysis/decision_orchestrator.py`:
`position_floor_lookup` y la cobranza de `build_global_decision_uncached`).

QUE SE COMPRUEBA

    1. Nace apagado y fuera del YAML, se lee en un solo sitio y al llamarse,
       con el patron de la casa; tiene frase en el tablon, esta en el
       inventario de interruptores y en la verja. Sus numeros son los del
       cierre (64 h, colchon de 1 M, 'injured' y 'sanctioned').
    2. APAGADO = MAIN BYTE A BYTE: la huella (sha256) de la guarda de
       posicion y de la cola de cobro en 3.000 fotos de mentira, y la del
       plan entero del motor viejo (`build_global_decision_uncached` con los
       tableros sustituidos) en 1.500 estados de mentira, es la de
       origin/main (d0e4e940), sacada antes de tocar nada. Cualquier valor
       que no enciende da lo mismo que quitarlo, y apagado los ganchos no
       miran nada.
    3. La guarda encendida: el sancionado y el lesionado no cubren su
       puesto ('doubt' y 'warned' si), y la guarda NUNCA afloja (lo que
       bloqueaba main lo sigue bloqueando, en las 3.000 fotos); vender al
       que no llega se mira como en main (con 3 sanos y 2 lesionados se
       puede vender a un lesionado), y en el plan con deficit se cobra la
       oferta del lesionado y no la de un sano de otro puesto; sin nadie
       que no llegue, la de siempre.
    4. El veredicto del plazo: falta de caja (saldo - pujas vivas < 1 M,
       con el borde justo), cerca del plazo (<= 64 h al primer partido, con
       el borde justo), en el paron y sin plazo; las pujas vivas cuentan
       (tablon y resta de la linea de credito; una contraoferta no) y sin
       reloj se cobra como siempre.
    5. El plan encendido: la cobranza se queda en NADA (MONITOR_OFFERS, no
       ejecutable) con el motivo legible, la vuelta queda para la siguiente
       accion y el estado lo apunta; el gancho va despues de conservar y
       antes de elegir, con su import dentro de un try.
    6. Con basura no lanza, y si un gancho revienta el plan es el de main.
    7. LA MEDIDA: el caso de Marc Santos (vie 25/12, vuelta 51737996833),
       rehecho con los ficheros del repo (libro de la caja, escrituras,
       titularidad del dia, historial de precios, marcador, tablon de la
       liga): apagado se vende como en produccion; encendido no (lo frena la
       guarda, Abde sancionado, y lo frena el plazo, 198,6 h y 2,2 M en
       caja, cada uno por su lado). En un caso hipotetico con falta de caja
       (la puja de Lago, de las 09:14, adelantada a la vuelta de las 07:24)
       o a 64 h o menos, se vende. La copia del caso va aqui (la
       verja no lee data/); la compara con los ficheros, dato a dato,
       `scripts/el_motor_viejo_mira_el_plazo.py`, que corre tambien la
       medida y dice CUMPLE o NO CUMPLE.
"""

import copy
import hashlib
import inspect
import json
import os
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).parents[2]
sys.path.insert(0, str(RAIZ))

import src.analysis.action_failure_backoff as backoff_mod          # noqa: E402
import src.analysis.decision_orchestrator as orq                   # noqa: E402
import src.analysis.el_motor_viejo_mira_el_plazo as M              # noqa: E402

ENV = "BORDALAS_EL_MOTOR_VIEJO_MIRA_EL_PLAZO"

# Los de la verja que no se tocan (los pone ella).
DE_LA_VERJA = {"BORDALAS_VIGILA_DATA"}

YO = 14175949

# Sacadas en origin/main (d0e4e940) antes de tocar nada, con
# `python3 -m src.analysis.test_el_motor_viejo_mira_el_plazo_v1 --huella`
# (3.13; el generador solo usa `random.Random` con semilla entera y
# `json.dumps(sort_keys=True)`, iguales en cualquier 3.x).
HUELLA_DEL_SUELO = "08817f3ebbeb351321bdf23169ddb6221f5b57a2f74cb98755a67d791ee9b8f3"
HUELLA_DEL_PLAN = "5a941027982fc120813f444d3abf6181fddc62838db8bad303a7700054e77739"


class _Interruptores:
    """Quita TODOS los `BORDALAS_*` (menos los de la verja) y `GITHUB_RUN_ID`
    y pone los que se pidan. La verja corre con los del YAML encendidos
    (la orden, conservar...), que leen ficheros de verdad: aqui no."""

    def __init__(self, **valores):
        self.valores = valores

    def __enter__(self):
        self.antes = dict(os.environ)
        for k in list(os.environ):
            if (k.startswith("BORDALAS_") and k not in DE_LA_VERJA) or k == "GITHUB_RUN_ID":
                os.environ.pop(k)
        for k, v in self.valores.items():
            if v is not None:
                os.environ[k] = v
        return self

    def __exit__(self, *a):
        os.environ.clear()
        os.environ.update(self.antes)


class _Sustituye:
    def __init__(self, objeto, **atributos):
        self.objeto = objeto
        self.atributos = atributos

    def __enter__(self):
        self.antes = {k: getattr(self.objeto, k) for k in self.atributos}
        for k, v in self.atributos.items():
            setattr(self.objeto, k, v)
        return self

    def __exit__(self, *a):
        for k, v in self.antes.items():
            setattr(self.objeto, k, v)


# ------------------------------------------------------------------
# LOS ESTADOS DE MENTIRA (los mismos con los que se saco la huella)
# ------------------------------------------------------------------

ESTADOS_JUGADOR = ("ok",) * 6 + ("injured", "sanctioned", "doubt", "warned", None, "raro")
DECISIONES = ("ACCEPT_NOW", "ACCEPT_NOW", "ACCEPT_FOR_SOLVENCY", "KEEP_GOOD_OFFER",
              "HOLD_OFFER", "NEVER_SELL", "REROLL_CANDIDATE", "HOLD_SOLVENCY_RESERVED")
SALDOS = (-4_797_451, -421_792, -1, 0, 78_649, 999_999, 1_000_000, 1_000_001,
          1_479_549, 2_224_849, 4_808_349, 9_000_000)
HORAS = (None, 0.0, 0.2, 5.9, 6.0, 20.0, 39.9, 55.0, 63.74, 63.75, 63.76, 64.0, 64.1,
         79.0, 100.0, 198.6)
PRECIOS = (150_000, 410_000, 744_600, 1_140_000, 2_500_000, 3_126_200, 6_590_000)


def un_equipo(g):
    n = g.randint(0, 20)
    equipo = []
    for k in range(n):
        pid = 30_000 + k
        jugador = {"id": pid, "name": f"Jugador {pid}",
                   "position": g.choice((1, 2, 2, 2, 3, 3, 3, 4, 4, None, "2", "x", 5)),
                   "price": g.choice(PRECIOS), "status": g.choice(ESTADOS_JUGADOR)}
        if g.random() < 0.05:
            jugador.pop("status")
        if g.random() < 0.03:
            jugador["id"] = g.choice((None, "x", 0))
        equipo.append(jugador)
    if g.random() < 0.05:
        equipo.append("no es un jugador")
    return equipo


def un_mercado(g, equipo, saldo):
    """El mercado de la foto: saldo, maximumBid (cuadrado con la linea de
    credito o no) y nuestras pujas vivas en el tablon."""
    valor = sum(j.get("price") or 0 for j in equipo if isinstance(j, dict))
    pujas = []
    for k in range(g.choice((0, 0, 0, 1, 2))):
        pujas.append({"id": 5_000 + k, "type": g.choice(("purchase", "purchase", "counterOffer")),
                      "status": g.choice(("waiting", "waiting", "accepted")),
                      "from": {"id": YO}, "to": None,
                      "amount": g.choice((0, 410_000, 1_229_900, 1_489_900, 5_849_900)),
                      "requestedPlayers": [{"id": 40_000 + k}]})
    vivas = sum(p["amount"] for p in pujas
                if p["type"] == "purchase" and p["status"] == "waiting")
    maximo = saldo + valor // 4 - vivas
    if g.random() < 0.2:
        maximo = g.choice((0, None, maximo + 1_000_000, maximo - 2_000_000))
    return {"status": {"balance": saldo, "maximumBid": maximo}, "offers": pujas}


def una_foto(g, saldo=0):
    equipo = un_equipo(g)
    foto = {"my_team": equipo, "league": {"user": {"id": YO}},
            "market": un_mercado(g, equipo, saldo)}
    if g.random() < 0.03:
        foto = g.choice(({}, {"my_team": None}, {"my_team": "x"}))
    return foto


def las_ofertas(g, equipo):
    ids = [j["id"] for j in equipo if isinstance(j, dict)] or [99_999]
    ofertas = []
    for k in range(g.randint(0, 5)):
        pid = g.choice(ids + [88_888])
        ofertas.append({
            "offer_id": g.choice((7_000 + k, 7_000 + k, 7_000 + k, None)),
            "player_id": pid, "player_name": f"Jugador {pid}",
            "amount": g.choice(PRECIOS), "premium_percent": g.choice((-2.0, 0.0, 3.4, 6.1)),
            "decision": g.choice(DECISIONES),
            "protection": g.choice(("NORMAL",) * 5 + ("NEVER_AUTO_SELL",)),
            "sale_score": g.choice((0.0, 55.0, 80.0)),
            "reasons": [f"motivo {k}"],
        })
    return ofertas


def las_fotos_del_suelo(n=3_000):
    """(foto, ofertas, deficit) de la huella de la guarda."""
    for i in range(n):
        g = random.Random(7_000_003 * i + 11)
        foto = una_foto(g)
        equipo = foto.get("my_team") if isinstance(foto.get("my_team"), list) else []
        ofertas = las_ofertas(g, [j for j in equipo if isinstance(j, dict)])
        deficit = g.choice((0, 0, 421_792, 4_797_451))
        yield foto, ofertas, deficit


def la_huella_del_suelo(n=3_000):
    h = hashlib.sha256()
    for foto, ofertas, deficit in las_fotos_del_suelo(n):
        suelo = orq.position_floor_lookup(copy.deepcopy(foto))
        cola = orq.offers_to_collect(copy.deepcopy(ofertas), position_floor=suelo,
                                     deficit=deficit)
        h.update(json.dumps([sorted(suelo.items(), key=str), cola], sort_keys=True,
                            default=str).encode())
    return h.hexdigest()


def la_solvencia(g, saldo):
    horas = g.choice(HORAS)
    con_fecha = g.random() < 0.85
    return {
        "balance": saldo,
        "deadline": {
            "phase": g.choice(("NORMAL",) * 6 + ("FINALIZATION", "HARD_SAFETY")),
            "calendar": {"source": "CALENDARIO"},
            "lineup_pressure_score": 0, "target_matchday": 18, "next_matchday": 19,
            "operations_locked": False, "hard_safety_mode": False,
            "first_kickoff": "2027-01-02T14:00:00+01:00" if con_fecha else None,
            "real_deadline": "2027-01-02T13:45:00+01:00" if con_fecha else None,
            "next_round_unlock": "2027-01-02T16:00:00+01:00" if con_fecha else None,
        },
        "seconds_to_deadline": None if horas is None else int(horas * 3600),
        "lineup_risk": "BAJO",
        "hard_safety": {"active": False},
    }


def los_constructores(g, ofertas, equipo, saldo):
    publicar = [{"id": j["id"], "name": j["name"], "listing_price": j["price"],
                 "listing_action": "LIST_FOR_LIQUIDITY"}
                for j in equipo[:g.randint(0, 2)] if isinstance(j, dict)]
    return {
        "build_solvency_state": la_solvencia(g, saldo),
        "build_t15_solvency_forecast": {"available": True, "safe": True},
        "build_franchise_autopilot_state": {"state": "NO_FRANCHISE", "reason": None},
        "build_lineup_monitor_state": {"lineup": {"playable_count": 11},
                                       "should_save": False, "complete": True},
        "build_liquidity_state": {"recovery": {"needed": False, "possible": True},
                                  "to_list": publicar, "incoming_offers": []},
        "build_offer_board": {"offers": len(ofertas)},
        "build_offer_decision_board": {"decisions": ofertas},
        "build_computer_offer_reroll_board": {"reroll_candidates": []},
        "build_accept_before_expiry_safety_board": {"urgent_clusters": [],
                                                    "watch_clusters": []},
        "build_market_listing_lifecycle_board": {
            "players": [], "listing_count": 0, "renew_required": [],
            "renew_required_count": 0, "renew_urgent": [], "renew_urgent_count": 0,
            "expiry_warnings": [], "expiry_warning_count": 0, "healthy": [],
            "healthy_count": 0},
        "build_portfolio_roi_board": {"exits": []},
        "build_speculation_board": {
            "budget": {"enabled": False, "reason": "Sin presupuesto de especular."},
            "acquisition_budget": {"enabled": False, "reason": "Sin presupuesto."},
            "executable_buys": [], "buy_candidates": [],
            "bid_exposure": {"available": True, "committed_total": 0, "operations": []}},
    }


def _planear(foto, piezas):
    """`build_global_decision_uncached` con los tableros sustituidos por
    `piezas` (copias) y el backoff con la hora fija."""
    viejos = {n: getattr(orq, n) for n in list(piezas) + ["apply_backoff_to_candidates"]}
    real = backoff_mod.apply_backoff_to_candidates
    ahora = datetime(2026, 12, 25, 7, 24)
    try:
        for n, v in piezas.items():
            setattr(orq, n, (lambda v: (lambda *a, **k: copy.deepcopy(v)))(v))
        orq.apply_backoff_to_candidates = (
            lambda candidates, state=None, now=None: real(candidates=candidates, state=state,
                                                          now=ahora))
        foto = {**foto, "timestamp": "snapshot_de_mentira"}
        return orq.build_global_decision_uncached(foto, failure_backoff={},
                                                  acquisition_board=None)
    finally:
        for n, v in viejos.items():
            setattr(orq, n, v)


def el_plan(g):
    saldo = g.choice(SALDOS)
    foto = una_foto(g, saldo)
    equipo = foto.get("my_team") if isinstance(foto.get("my_team"), list) else []
    equipo = [j for j in equipo if isinstance(j, dict)]
    ofertas = las_ofertas(g, equipo)
    piezas = los_constructores(g, ofertas, equipo, saldo)
    r = _planear(foto, piezas)
    return {"decision": r.get("decision"), "action_decision": r.get("action_decision"),
            "action_queue": r.get("action_queue"), "candidates": r.get("candidates")}


def la_huella_del_plan(n=1_500):
    h = hashlib.sha256()
    for i in range(n):
        g = random.Random(9_000_011 * i + 5)
        h.update(json.dumps(el_plan(g), sort_keys=True, default=str).encode())
    return h.hexdigest()


def _cobranza(plan):
    for c in plan.get("candidates") or []:
        if c.get("type") == "OFFER_DECISION_INTELLIGENCE":
            return c
    return None


# ------------------------------------------------------------------
# 1. UN LECTOR, SU FRASE, LA VERJA Y NO EL YAML
# ------------------------------------------------------------------

def test_un_lector_su_frase_y_la_verja():
    assert M.ENV == ENV
    with _Interruptores():
        assert M.activo() is False
    for v in ("", "0", "no", "false", "off", "2", "nunca"):
        with _Interruptores(**{ENV: v}):
            assert M.activo() is False, v
    for v in ("1", "true", "yes", "si", "sí", "on", " TRUE ", "Si", "ON"):
        with _Interruptores(**{ENV: v}):
            assert M.activo() is True, v
    from src.telemetry.el_tablon import QUE_HACE
    frase = QUE_HACE.get(ENV) or ""
    assert len(frase) > 40, frase
    assert "64 horas" in frase and "millón" in frase, frase
    assert "sancionado" in frase and "lesionado" in frase, frase
    # Dice a que guarda toca (la del cobro) y que las otras siguen igual.
    assert "ACCEPT_RECOVERY_OFFER" in frase and "otras guardas" in frase, frase
    lectores = []
    for camino in sorted(list((RAIZ / "src").rglob("*.py")) + list((RAIZ / "scripts").rglob("*.py"))):
        if camino.name.startswith("test_") or "PRE_" in camino.name or "BACKUP" in camino.name:
            continue
        if camino.name != "el_tablon.py" and ENV in camino.read_text(errors="ignore"):
            lectores.append(camino.relative_to(RAIZ).as_posix())
    assert lectores == ["src/analysis/el_motor_viejo_mira_el_plazo.py"], lectores
    # En el inventario: `inventario()` pasa `lectores` por cada fichero de
    # `ficheros()`, asi que con el modulo dentro y su lectura, el
    # interruptor esta (sin recorrer el repo entero otra vez: 10 s).
    from scripts.los_interruptores import ficheros, lectores as cuando_se_lee
    ruta = RAIZ / "src" / "analysis" / "el_motor_viejo_mira_el_plazo.py"
    assert cuando_se_lee(ruta).get(ENV) == "AL_LLAMARSE", cuando_se_lee(ruta)
    assert ruta.resolve() in {f.resolve() for f in ficheros()}
    verja = (RAIZ / "scripts" / "run_validation_gate.py").read_text(encoding="utf-8")
    assert '"src.analysis.test_el_motor_viejo_mira_el_plazo_v1"' in verja
    # El patron de la casa, copiado: `in {...}` con los seis valores.
    fuente = inspect.getsource(M.activo)
    assert 'str(os.environ.get(ENV, "")).strip().lower() in {' in fuente, fuente
    assert '"1", "true", "yes", "si", "sí", "on"}' in fuente, fuente


def test_nace_apagado_no_va_en_el_yaml():
    yaml = (RAIZ / ".github" / "workflows" / "bordalas-live.yml").read_text(encoding="utf-8")
    assert ENV not in yaml, "nace apagado: ni la linea ni un comentario que lo nombre"
    assert "EL_MOTOR_VIEJO_MIRA_EL_PLAZO" not in yaml


def test_los_numeros_son_los_del_cierre():
    from src.actions import el_cierre_de_la_jornada as cierre
    from src.analysis.matchday_calendar_engine import REAL_DEADLINE_MINUTES
    from src.analysis.sales_analyzer import MIN_POSITION_COUNTS

    assert M.HORAS_DEL_PLAZO == cierre.HORAS_CIERRE == 64
    assert M.COLCHON == cierre.COLCHON_DEL_CIERRE == 1_000_000
    assert M.NO_LLEGAN == frozenset(cierre.FUERA_SEGURO) == frozenset({"injured", "sanctioned"})
    assert M.MINUTOS_DEL_CIERRE == REAL_DEADLINE_MINUTES == 15
    # El minimo de la guarda no cambia: 4 defensas, como siempre.
    assert MIN_POSITION_COUNTS == {1: 1, 2: 4, 3: 3, 4: 3}, MIN_POSITION_COUNTS


# ------------------------------------------------------------------
# 2. APAGADO = MAIN BYTE A BYTE
# ------------------------------------------------------------------

def test_apagado_la_guarda_es_la_de_main():
    with _Interruptores():
        assert la_huella_del_suelo() == HUELLA_DEL_SUELO


def test_apagado_el_plan_es_el_de_main():
    with _Interruptores():
        assert la_huella_del_plan() == HUELLA_DEL_PLAN


def test_lo_que_no_enciende_es_apagado():
    # Tres valores bastan (el lector ya se prueba con todos arriba): la
    # verja corre en cada vuelta de produccion.
    for v in ("", "0", "off"):
        with _Interruptores(**{ENV: v}):
            assert la_huella_del_suelo(600) == la_huella_del_suelo_sin(600), v
            assert la_huella_del_plan(200) == la_huella_del_plan_sin(200), v


_SIN = {}


def la_huella_del_suelo_sin(n):
    if ("suelo", n) not in _SIN:
        with _Interruptores():
            _SIN[("suelo", n)] = la_huella_del_suelo(n)
    return _SIN[("suelo", n)]


def la_huella_del_plan_sin(n):
    if ("plan", n) not in _SIN:
        with _Interruptores():
            _SIN[("plan", n)] = la_huella_del_plan(n)
    return _SIN[("plan", n)]


def test_apagado_los_ganchos_no_miran_nada():
    llamadas = []

    def espia(*a, **k):
        llamadas.append((a, k))
        raise AssertionError("apagado no se mira el plazo")

    with _Interruptores():
        assert M.los_que_no_cubren_el_plazo([{"id": 1, "status": "sanctioned"}]) is None
        assert M.el_cobro_mira_el_plazo([{"player_id": 1}], snapshot={}, balance=0,
                                        hours_to_deadline=200.0) is None
        with _Sustituye(M, el_plazo_del_cobro=espia, los_que_no_cubren=espia):
            for i in range(60):
                el_plan(random.Random(9_000_011 * i + 5))
    assert llamadas == []


# ------------------------------------------------------------------
# 3. LA GUARDA ENCENDIDA
# ------------------------------------------------------------------

def _defensas(*estados, extra=()):
    equipo = [{"id": 1, "position": 1, "status": "ok"}]
    equipo += [{"id": 100 + k, "position": 2, "status": e} for k, e in enumerate(estados)]
    equipo += list(extra)
    return {"my_team": equipo}


def test_la_guarda_no_cuenta_al_sancionado_ni_al_lesionado():
    cinco = _defensas("ok", "ok", "ok", "ok", "sanctioned")
    with _Interruptores():
        apagado = orq.position_floor_lookup(cinco)
    with _Interruptores(**{ENV: "1"}):
        encendido = orq.position_floor_lookup(cinco)
    # Main: cinco cuerpos, vender uno deja cuatro: ninguno bloqueado.
    assert not any(apagado[100 + k] for k in range(5)), apagado
    # Encendido: cuatro sanos; vender un sano deja tres para el plazo.
    assert all(encendido[100 + k] for k in range(4)), encendido
    # Vender al sancionado no baja de cuatro sanos.
    assert encendido[104] is False, encendido
    with _Interruptores(**{ENV: "1"}):
        lesionado = orq.position_floor_lookup(_defensas("ok", "ok", "ok", "ok", "injured"))
        assert all(lesionado[100 + k] for k in range(4)) and lesionado[104] is False
        # 'doubt' y 'warned' pueden jugar: cubren.
        dudas = orq.position_floor_lookup(_defensas("ok", "ok", "ok", "doubt", "warned"))
        assert not any(dudas[100 + k] for k in range(5)), dudas
        # Con mayusculas o espacios tambien es sancionado.
        raro = orq.position_floor_lookup(_defensas("ok", "ok", "ok", "ok", " Sanctioned "))
        assert raro[100] is True and raro[104] is False, raro
        # Cuatro cuerpos: vender al que no llega deja tres, y main ya lo
        # bloqueaba (no afloja).
        cortos = orq.position_floor_lookup(_defensas("ok", "ok", "ok", "injured"))
        assert all(cortos.values()), cortos
        # Tres sanos y dos lesionados: vender a un sano deja dos sanos
        # (bloqueado); vender a un lesionado no quita a nadie que juegue y
        # deja cuatro cuerpos: como en main, se puede.
        dos = orq.position_floor_lookup(_defensas("ok", "ok", "ok", "injured", "injured"))
        assert all(dos[100 + k] for k in range(3)), dos
        assert dos[103] is False and dos[104] is False, dos
        mezcla = orq.position_floor_lookup(_defensas("ok", "ok", "ok", "sanctioned", "injured"))
        assert mezcla[103] is False and mezcla[104] is False and mezcla[100] is True, mezcla
        # El portero unico: bloqueado como siempre.
        assert orq.position_floor_lookup(cinco)[1] is True
    # Main, con los mismos: cinco cuerpos, ningun defensa bloqueado.
    with _Interruptores():
        main = orq.position_floor_lookup(_defensas("ok", "ok", "ok", "injured", "injured"))
    assert not any(main[100 + k] for k in range(5)), main


def test_la_guarda_nunca_afloja():
    # Una pasada apagado y otra encendido (cambiar el entorno en cada foto
    # es lo que mas tarda).
    fotos = list(las_fotos_del_suelo())
    with _Interruptores():
        apagados = [orq.position_floor_lookup(copy.deepcopy(f)) for f, _, _ in fotos]
    with _Interruptores(**{ENV: "1"}):
        encendidos = [orq.position_floor_lookup(copy.deepcopy(f)) for f, _, _ in fotos]
    vistos = cambian = fuera_vistos = 0
    for (foto, _, _), apagado, encendido in zip(fotos, apagados, encendidos):
        assert set(apagado) == set(encendido), (foto, apagado, encendido)
        for pid, bloqueado in apagado.items():
            vistos += 1
            assert not bloqueado or encendido[pid], (foto, pid)
            cambian += bloqueado != encendido[pid]
        equipo = foto.get("my_team") if isinstance(foto.get("my_team"), list) else []
        no_llegan = M.los_que_no_cubren(equipo)
        if not no_llegan:
            assert apagado == encendido, foto
        # Vender al que no llega: exactamente lo de main (ni mas ni menos).
        for pid in no_llegan & set(apagado):
            fuera_vistos += 1
            assert encendido[pid] == apagado[pid], (foto, pid)
    assert vistos > 10_000 and cambian > 100 and fuera_vistos > 1_000, (
        vistos, cambian, fuera_vistos)
    # Con el saldo del plan en rojo, encendido es main exacto; en verde, la
    # de sin los que no llegan (la de arriba, que nunca afloja).
    pocas = fotos[:600]
    with _Interruptores(**{ENV: "1"}):
        rojos = [orq.position_floor_lookup(copy.deepcopy(f), balance=-1) for f, _, _ in pocas]
        verdes = [orq.position_floor_lookup(copy.deepcopy(f), balance=10**12)
                  for f, _, _ in pocas]
    assert rojos == apagados[:600]
    assert verdes == encendidos[:600]


# ------------------------------------------------------------------
# 4. EL VEREDICTO DEL PLAZO
# ------------------------------------------------------------------

def _foto_de_caja(saldo, pujas=(), valor=40_000_000, maximo=None):
    """Foto con saldo, pujas vivas en el tablon y el maximumBid cuadrado
    (o el que se diga)."""
    vivas = sum(a for t, e, a in pujas if t == "purchase" and e == "waiting")
    return {
        "my_team": [{"id": 1, "position": 1, "price": valor}],
        "league": {"user": {"id": YO}},
        "market": {
            "status": {"balance": saldo,
                       "maximumBid": saldo + valor // 4 - vivas if maximo is None else maximo},
            "offers": [{"id": 9_000 + k, "type": t, "status": e, "from": {"id": YO}, "to": None,
                        "amount": a, "requestedPlayers": [{"id": 50_000 + k}]}
                       for k, (t, e, a) in enumerate(pujas)],
        },
    }


PLAZO_J18 = {"first_kickoff": "2027-01-02T14:00:00+01:00",
             "real_deadline": "2027-01-02T13:45:00+01:00"}


def _veredicto(saldo, horas_cierre, pujas=(), maximo=None, deadline=PLAZO_J18):
    return M.el_plazo_del_cobro(snapshot=_foto_de_caja(saldo, pujas, maximo=maximo),
                                balance=saldo, hours_to_deadline=horas_cierre,
                                deadline=deadline)


def test_el_veredicto_del_plazo():
    # Falta de caja, con el borde justo (1 M no falta).
    assert _veredicto(999_999, 150.0)["motivo"] == M.FALTA_DE_CAJA
    assert _veredicto(-421_792, 150.0)["motivo"] == M.FALTA_DE_CAJA
    assert _veredicto(1_000_000, 150.0)["motivo"] == M.EN_EL_PARON
    # Cerca del plazo: las horas del reloj (al cierre del once) + 15 min.
    assert _veredicto(5_000_000, 63.75)["motivo"] == M.CERCA_DEL_PLAZO
    assert _veredicto(5_000_000, 63.75)["horas"] == 64.0
    assert _veredicto(5_000_000, 63.76)["motivo"] == M.EN_EL_PARON
    assert _veredicto(5_000_000, 0.0)["motivo"] == M.CERCA_DEL_PLAZO
    # Sin plazo y sin falta de caja: nada.
    sin = _veredicto(5_000_000, None, deadline={})
    assert sin["motivo"] == M.SIN_PLAZO and sin["se_cobra"] is False, sin
    # Sin plazo pero con falta de caja: se cobra.
    assert _veredicto(500_000, None, deadline={})["motivo"] == M.FALTA_DE_CAJA
    paron = _veredicto(2_224_849, 198.34)
    assert paron["se_cobra"] is False and paron["motivo"] == M.EN_EL_PARON, paron
    assert paron["texto"].startswith("NADA: EN_EL_PARON_SIN_FALTA_DE_CAJA."), paron["texto"]
    assert "198,6 h" in paron["texto"] and "2.224.849 EUR" in paron["texto"], paron["texto"]
    assert paron["caja"] == 2_224_849 and paron["pujas"] == 0
    assert paron["primer_partido"] == PLAZO_J18["first_kickoff"]
    for motivo in (M.FALTA_DE_CAJA, M.CERCA_DEL_PLAZO, M.SIN_RELOJ):
        assert motivo in M.SE_COBRA
    assert M.EN_EL_PARON not in M.SE_COBRA and M.SIN_PLAZO not in M.SE_COBRA


def test_las_pujas_vivas_cuentan():
    # Por el tablon: 2,2 M - 1,49 M (Lago) = 734.949 < 1 M.
    lago = _veredicto(2_224_849, 198.34, pujas=[("purchase", "waiting", 1_489_900)])
    assert lago["motivo"] == M.FALTA_DE_CAJA and lago["caja"] == 734_949, lago
    assert lago["pujas"] == 1_489_900
    # Una contraoferta no es dinero nuestro comprometido; una aceptada ya no
    # esta viva.
    contra = _veredicto(2_224_849, 198.34, pujas=[("counterOffer", "waiting", 1_489_900),
                                                  ("purchase", "accepted", 1_489_900)])
    assert contra["motivo"] == M.EN_EL_PARON and contra["pujas"] == 0, contra
    # Por la resta de la linea de credito (una puja que el tablon no ve):
    # el maximumBid baja 1,5 M.
    resta = _veredicto(2_224_849, 198.34, maximo=2_224_849 + 10_000_000 - 1_500_000)
    assert resta["motivo"] == M.FALTA_DE_CAJA and resta["pujas"] == 1_500_000, resta
    # La misma cuenta que el reloj del panel.
    from src.analysis.bid_exposure_engine import build_bid_exposure
    from src.analysis.pujas_del_dueno import pujas_comprometidas, valor_de_plantilla
    foto = _foto_de_caja(2_224_849, [("purchase", "waiting", 1_489_900)])
    panel = pujas_comprometidas(exposicion=build_bid_exposure(foto),
                                balance=foto["market"]["status"]["balance"],
                                maximum_bid=foto["market"]["status"]["maximumBid"],
                                valor_plantilla=valor_de_plantilla(foto["my_team"]))
    assert M.las_pujas_vivas(foto)["committed"] == panel["committed"] == 1_489_900


def test_sin_reloj_se_cobra():
    import src.analysis.solvency_clock as reloj

    def revienta(*a, **k):
        raise RuntimeError("reloj roto")

    with _Sustituye(reloj, build_solvency_clock=lambda *a, **k: {"available": False,
                                                                  "reason": "roto"}):
        v = _veredicto(5_000_000, 198.34)
        assert v["se_cobra"] is True and v["motivo"] == M.SIN_RELOJ, v
    with _Sustituye(reloj, build_solvency_clock=revienta):
        v = _veredicto(5_000_000, 198.34)
        assert v["se_cobra"] is True and v["motivo"] == M.SIN_RELOJ, v
        assert "RuntimeError" in v["texto"]
        with _Interruptores(**{ENV: "1"}):
            r = M.el_cobro_mira_el_plazo([{"player_id": 7}], snapshot={}, balance=5_000_000,
                                         hours_to_deadline=198.34, deadline=PLAZO_J18)
        assert r["quedan"] == [{"player_id": 7}] and r["fuera"] == [], r


def test_el_cobro_encendido():
    cola = [{"player_id": 42277, "player_name": "Marc Santos", "offer_id": 396167665,
             "amount": 744_600}, {"player_id": 5069, "player_name": "Isi", "amount": 3_126_200}]
    with _Interruptores(**{ENV: "1"}):
        paron = M.el_cobro_mira_el_plazo(cola, snapshot=_foto_de_caja(2_224_849),
                                         balance=2_224_849, hours_to_deadline=198.34,
                                         deadline=PLAZO_J18)
        falta = M.el_cobro_mira_el_plazo(cola, snapshot=_foto_de_caja(-421_792),
                                         balance=-421_792, hours_to_deadline=198.34,
                                         deadline=PLAZO_J18)
    assert paron["quedan"] == []
    assert paron["fuera"] == [
        {"player_id": 42277, "name": "Marc Santos", "offer_id": 396167665, "amount": 744_600,
         "motivo": M.EN_EL_PARON},
        {"player_id": 5069, "name": "Isi", "offer_id": None, "amount": 3_126_200,
         "motivo": M.EN_EL_PARON}], paron["fuera"]
    assert falta["quedan"] == cola and falta["fuera"] == [], falta
    assert falta["plazo"]["motivo"] == M.FALTA_DE_CAJA


# ------------------------------------------------------------------
# 5. EL PLAN ENCENDIDO
# ------------------------------------------------------------------

def _estado_de_paron(saldo=3_000_000, horas=100.0, publicar=True, decision="ACCEPT_NOW"):
    equipo = ([{"id": 1, "name": "Portero", "position": 1, "price": 1_000_000, "status": "ok"},
               {"id": 2, "name": "Portero 2", "position": 1, "price": 900_000, "status": "ok"}]
              + [{"id": 10 + k, "name": f"Defensa {k}", "position": 2, "price": 800_000,
                  "status": "ok"} for k in range(5)]
              + [{"id": 20 + k, "name": f"Medio {k}", "position": 3, "price": 800_000,
                  "status": "ok"} for k in range(5)]
              + [{"id": 30 + k, "name": f"Delantero {k}", "position": 4, "price": 800_000,
                  "status": "ok"} for k in range(4)])
    valor = sum(j["price"] for j in equipo)
    foto = {"my_team": equipo, "league": {"user": {"id": YO}},
            "market": {"status": {"balance": saldo, "maximumBid": saldo + valor // 4},
                       "offers": []}}
    oferta = {"offer_id": 7001, "player_id": 2, "player_name": "Portero 2", "amount": 950_000,
              "premium_percent": 5.6, "decision": decision, "protection": "NORMAL",
              "sale_score": 80.0, "reasons": ["Buena prima."]}
    g = random.Random(1)
    piezas = los_constructores(g, [oferta], [], saldo)
    piezas["build_solvency_state"] = {
        "balance": saldo,
        "deadline": {"phase": "NORMAL", "calendar": {"source": "CALENDARIO"},
                     "lineup_pressure_score": 0, "target_matchday": 18, "next_matchday": 19,
                     "operations_locked": False, "hard_safety_mode": False, **PLAZO_J18,
                     "next_round_unlock": "2027-01-02T16:00:00+01:00"},
        "seconds_to_deadline": None if horas is None else int(horas * 3600),
        "lineup_risk": "BAJO", "hard_safety": {"active": False}}
    piezas["build_liquidity_state"]["to_list"] = (
        [{"id": 33, "name": "Delantero 3", "listing_price": 800_000,
          "listing_action": "LIST_FOR_LIQUIDITY"}] if publicar else [])
    return foto, piezas


def test_el_plan_encendido_no_gasta_la_vuelta():
    foto, piezas = _estado_de_paron()
    with _Interruptores():
        apagado = _planear(foto, piezas)
    with _Interruptores(**{ENV: "1"}):
        encendido = _planear(foto, piezas)
    assert apagado["action_decision"]["action"] == "ACCEPT_RECOVERY_OFFER"
    assert "no_se_cobran_por_el_plazo" not in apagado["state"]
    assert "el_motor_viejo_mira_el_plazo" not in _cobranza(apagado)["data"]
    cobro = _cobranza(encendido)
    assert cobro["action"] == "MONITOR_OFFERS" and cobro["executable"] is False, cobro
    assert cobro["executor"] is None and cobro["data"]["offer"] is None
    assert cobro["reason"].startswith("NADA: EN_EL_PARON_SIN_FALTA_DE_CAJA."), cobro["reason"]
    assert "Portero 2 (950.000" in cobro["reason"], cobro["reason"]
    assert cobro["data"]["el_motor_viejo_mira_el_plazo"]["plazo"]["horas"] == 100.25
    # La vuelta no se gasta: la siguiente accion del plan se la queda.
    assert encendido["action_decision"]["action"] == "LIST_FOR_LIQUIDITY", \
        encendido["action_decision"]
    assert encendido["state"]["no_se_cobran_por_el_plazo"] == [
        {"player_id": 2, "name": "Portero 2", "offer_id": 7001, "amount": 950_000,
         "motivo": M.EN_EL_PARON}]
    # Sin nada mas que hacer: NADA de verdad (ninguna accion ejecutable).
    foto, piezas = _estado_de_paron(publicar=False)
    with _Interruptores(**{ENV: "1"}):
        nada = _planear(foto, piezas)
    assert nada["action_decision"] is None, nada["action_decision"]


def test_el_plan_encendido_cobra_con_falta_de_caja_o_cerca():
    for saldo, horas, motivo in ((400_000, 100.0, M.FALTA_DE_CAJA),
                                 (-421_792, 100.0, M.FALTA_DE_CAJA),
                                 (3_000_000, 63.0, M.CERCA_DEL_PLAZO),
                                 (3_000_000, 63.75, M.CERCA_DEL_PLAZO)):
        foto, piezas = _estado_de_paron(saldo=saldo, horas=horas,
                                        decision="ACCEPT_FOR_SOLVENCY")
        with _Interruptores():
            apagado = _planear(foto, piezas)
        with _Interruptores(**{ENV: "1"}):
            encendido = _planear(foto, piezas)
        assert encendido["action_decision"]["action"] == "ACCEPT_RECOVERY_OFFER", (saldo, horas)
        # Lo mismo que main, mas el veredicto apuntado en el candidato.
        decision = copy.deepcopy(encendido["action_decision"])
        assert decision["data"].pop("el_motor_viejo_mira_el_plazo")["fuera"] == []
        assert decision == apagado["action_decision"], (saldo, horas)
        cobro = _cobranza(encendido)
        assert cobro["data"]["el_motor_viejo_mira_el_plazo"]["plazo"]["motivo"] == motivo
        assert cobro["reason"] == _cobranza(apagado)["reason"]
        assert encendido["state"]["no_se_cobran_por_el_plazo"] == []


def _estado_con_lesionados(saldo, horas, ofertas):
    """1 portero, 5 defensas (3 sanos y 2 lesionados: ids 13 y 14), 5 medios
    y 3 delanteros, con las ofertas que se digan y nada que publicar."""
    equipo = ([{"id": 1, "name": "Portero", "position": 1, "price": 1_000_000, "status": "ok"}]
              + [{"id": 10 + k, "name": f"Defensa {k}", "position": 2, "price": 800_000,
                  "status": "ok" if k < 3 else "injured"} for k in range(5)]
              + [{"id": 20 + k, "name": f"Medio {k}", "position": 3, "price": 800_000,
                  "status": "ok"} for k in range(5)]
              + [{"id": 30 + k, "name": f"Delantero {k}", "position": 4, "price": 800_000,
                  "status": "ok"} for k in range(3)])
    foto, piezas = _estado_de_paron(saldo=saldo, horas=horas, publicar=False)
    valor = sum(j["price"] for j in equipo)
    foto = {**foto, "my_team": equipo,
            "market": {"status": {"balance": saldo, "maximumBid": saldo + valor // 4},
                       "offers": []}}
    piezas["build_offer_board"] = {"offers": len(ofertas)}
    piezas["build_offer_decision_board"] = {"decisions": ofertas}
    return foto, piezas


def _oferta(pid, nombre, importe, decision, oferta_id):
    return {"offer_id": oferta_id, "player_id": pid, "player_name": nombre, "amount": importe,
            "premium_percent": 4.0, "decision": decision, "protection": "NORMAL",
            "sale_score": 80.0, "reasons": ["Buena prima."]}


def test_el_plan_cobra_al_lesionado_y_no_a_un_sano():
    """Vender al que no juega el proximo plazo no le quita a su puesto a
    nadie que juegue: encendido se cobra su oferta como en main, y no la
    de un sano de otro puesto."""
    lesionado = _oferta(13, "Defensa 3", 600_000, "ACCEPT_FOR_SOLVENCY", 7101)
    medio = _oferta(20, "Medio 0", 700_000, "ACCEPT_FOR_SOLVENCY", 7102)
    casos = (
        # (a) Deficit de 500.000 a 100 h: la mas pequeña que lo tapa.
        (-500_000, 100.0, [lesionado, medio], M.FALTA_DE_CAJA),
        # (b) Sin deficit, a 40 h: la mayor.
        (3_000_000, 40.0, [{**lesionado, "amount": 900_000, "decision": "ACCEPT_NOW"},
                           {**medio, "decision": "ACCEPT_NOW"}], M.CERCA_DEL_PLAZO),
        # (c) Solo la del lesionado.
        (-500_000, 100.0, [lesionado], M.FALTA_DE_CAJA),
    )
    for saldo, horas, ofertas, motivo in casos:
        foto, piezas = _estado_con_lesionados(saldo, horas, ofertas)
        with _Interruptores():
            apagado = _planear(foto, piezas)
        with _Interruptores(**{ENV: "1"}):
            encendido = _planear(foto, piezas)
        assert _se_vende(apagado, 13), (saldo, horas, apagado["action_decision"])
        assert _se_vende(encendido, 13), (saldo, horas, encendido["action_decision"])
        decision = copy.deepcopy(encendido["action_decision"])
        plazo = decision["data"].pop("el_motor_viejo_mira_el_plazo")
        assert plazo["plazo"]["motivo"] == motivo and plazo["fuera"] == [], plazo
        assert decision == apagado["action_decision"], (saldo, horas)
    # Y la de un defensa SANO si se frena (quedarian dos sanos) con la caja
    # por debajo del colchon pero en verde (400.000, FALTA_DE_CAJA sin rojo):
    # encendido se cobra la del medio; main cobraba la del defensa (la mayor).
    sano = _oferta(10, "Defensa 0", 900_000, "ACCEPT_FOR_SOLVENCY", 7103)
    foto, piezas = _estado_con_lesionados(400_000, 100.0, [sano, medio])
    with _Interruptores():
        apagado = _planear(foto, piezas)
    with _Interruptores(**{ENV: "1"}):
        encendido = _planear(foto, piezas)
    assert _se_vende(apagado, 10), apagado["action_decision"]
    assert _se_vende(encendido, 20), encendido["action_decision"]
    plazo = _cobranza(encendido)["data"]["el_motor_viejo_mira_el_plazo"]
    assert plazo["plazo"]["motivo"] == M.FALTA_DE_CAJA, plazo
    assert plazo["la_guarda"] == "SIN_LOS_QUE_NO_LLEGAN", plazo
    # Con la caja EN ROJO (-500.000), la guarda de siempre: encendido = main,
    # la del defensa sano (600.000, la mas pequeña que tapa el agujero).
    sano = {**sano, "amount": 600_000}
    foto, piezas = _estado_con_lesionados(-500_000, 100.0, [sano, medio])
    with _Interruptores():
        apagado = _planear(foto, piezas)
    with _Interruptores(**{ENV: "1"}):
        encendido = _planear(foto, piezas)
    assert _se_vende(apagado, 10), apagado["action_decision"]
    assert _se_vende(encendido, 10), encendido["action_decision"]
    decision = copy.deepcopy(encendido["action_decision"])
    plazo = decision["data"].pop("el_motor_viejo_mira_el_plazo")
    assert plazo["la_guarda"] == "LA_DE_SIEMPRE_CON_LA_CAJA_EN_ROJO", plazo
    assert decision == apagado["action_decision"]


def test_con_la_caja_en_rojo_la_guarda_es_la_de_siempre():
    """Un hueco cuesta un jugador; empezar en rojo, el once entero. Con la
    caja en rojo (saldo, o saldo - pujas vivas, por debajo de 0) la guarda
    cuenta a todos, como en main, tambien encendido: si no, con la plantilla
    de la J18 (5 defensas, Abde sancionado) ninguna oferta de un defensa
    sano se podia cobrar, y o la ronda empezaba en rojo o se cobraba una
    oferta mucho mayor que la que tapa el agujero."""
    # (1) La plantilla REAL del 25/12 (Abde sancionado), en rojo y cerca del
    # saque (y a 30 h): encendido se vende a Marc Santos, como en main.
    for saldo, horas in ((-421_792, 2.0), (-421_792, 30.0), (-100_000, 0.5),
                         (-421_792, 198.6)):
        foto, piezas = _el_25_12(saldo=saldo, segundos=int((horas - 0.25) * 3600))
        with _Interruptores():
            apagado = _planear(foto, piezas)
            suelo_apagado = orq.position_floor_lookup(foto, balance=saldo)
        with _Interruptores(**{ENV: "1"}):
            encendido = _planear(foto, piezas)
            suelo = orq.position_floor_lookup(foto, balance=saldo)
            # Sin saldo (como la llamaban antes): sin los que no llegan.
            assert orq.position_floor_lookup(foto)[42277] is True
        assert suelo == suelo_apagado and suelo[42277] is False, (saldo, suelo)
        assert _se_vende(apagado) and _se_vende(encendido), (saldo, horas,
                                                             encendido["action_decision"])
        decision = copy.deepcopy(encendido["action_decision"])
        plazo = decision["data"].pop("el_motor_viejo_mira_el_plazo")
        assert plazo["plazo"]["motivo"] == M.FALTA_DE_CAJA, plazo
        assert plazo["la_guarda"] == "LA_DE_SIEMPRE_CON_LA_CAJA_EN_ROJO", plazo
        assert decision == apagado["action_decision"], (saldo, horas)
    # (2) Saldo en verde y una puja viva que lo deja en rojo (300.000 -
    # 500.000): tambien es rojo, la guarda de siempre.
    foto, piezas = _el_25_12(saldo=300_000, pujas=[(33474, 500_000)])
    with _Interruptores(**{ENV: "1"}):
        assert M.la_caja_en_rojo(foto, 300_000) is True
        assert orq.position_floor_lookup(foto, balance=300_000)[42277] is False
        plan = _planear(foto, piezas)
    assert _se_vende(plan), plan["action_decision"]
    plazo = _cobranza(plan)["data"]["el_motor_viejo_mira_el_plazo"]
    assert plazo["plazo"]["caja"] == -200_000 and plazo["la_guarda"].startswith("LA_DE_SIEMPRE")
    # En verde por poco (0 y 1): sin los que no llegan.
    for saldo in (0, 1, 400_000):
        foto, piezas = _el_25_12(saldo=saldo)
        with _Interruptores(**{ENV: "1"}):
            assert M.la_caja_en_rojo(foto, saldo) is False, saldo
            assert orq.position_floor_lookup(foto, balance=saldo)[42277] is True, saldo
            assert not _se_vende(_planear(foto, piezas)), saldo
    # (3) Deficit de 500.000 a 20 h, ofertas del Defensa 0 sano (600.000) y del
    # Medio 0 titular (3.200.000): se cobra lo justo, el defensa, como en
    # main (no el medio, cinco veces lo que hacia falta).
    sano = _oferta(10, "Defensa 0", 600_000, "ACCEPT_FOR_SOLVENCY", 7103)
    medio = _oferta(20, "Medio 0", 3_200_000, "ACCEPT_FOR_SOLVENCY", 7104)
    for saldo, horas in ((-500_000, 20.0), (-500_000, 2.0), (-2_000_000, 10.0)):
        foto, piezas = _estado_con_lesionados(saldo, horas, [sano, medio])
        with _Interruptores():
            apagado = _planear(foto, piezas)
        with _Interruptores(**{ENV: "1"}):
            encendido = _planear(foto, piezas)
        assert _se_vende(apagado, 10 if -saldo <= 600_000 else 20), apagado["action_decision"]
        decision = copy.deepcopy(encendido["action_decision"])
        decision["data"].pop("el_motor_viejo_mira_el_plazo")
        assert decision == apagado["action_decision"], (saldo, horas)
    # (4) Solo la oferta del defensa sano, en rojo: se cobra (main tambien).
    foto, piezas = _estado_con_lesionados(-500_000, 2.0, [sano])
    with _Interruptores(**{ENV: "1"}):
        assert _se_vende(_planear(foto, piezas), 10)
    # (5) Sin saldo que se lea, la de siempre (no se sabe si hay agujero).
    with _Interruptores(**{ENV: "1"}):
        for raro in ("x", float("nan"), [], {}):
            assert M.la_caja_en_rojo(foto, raro) is None, raro
            assert M.los_que_no_cubren_el_plazo(foto["my_team"], snapshot=foto,
                                                balance=raro) == frozenset()
        assert M.la_caja_en_rojo(foto, None) is None
        # Sin `balance`, no se mira la caja.
        assert M.los_que_no_cubren_el_plazo(foto["my_team"]) == frozenset({13, 14})
    # Apagado, nada de esto se mira.
    with _Interruptores():
        assert M.los_que_no_cubren_el_plazo(foto["my_team"], snapshot=foto,
                                            balance=-1) is None


def test_el_gancho_va_donde_toca():
    fuente = inspect.getsource(orq.build_global_decision_uncached)
    conservar = fuente.index("fuera_los_conservados(cobrables)")
    plazo = fuente.index("el_cobro_mira_el_plazo(")
    elegir = fuente.index("a_cobrar = cobrables[0] if cobrables else None")
    assert conservar < plazo < elegir
    importa = fuente.index("from src.analysis.el_motor_viejo_mira_el_plazo import")
    assert fuente[:importa].rstrip().endswith("try:"), "el import, dentro de un try"
    # Y lo devuelto se lee solo si no es None (apagado, nada).
    assert "if el_plazo_del_cobro is not None:" in fuente
    # La guarda del cobro, con el saldo (con la caja en rojo, la de siempre).
    assert "position_floor=position_floor_lookup(snapshot, balance=balance)" in fuente
    suelo = inspect.getsource(orq.position_floor_lookup)
    importa = suelo.index("from src.analysis.el_motor_viejo_mira_el_plazo import")
    assert suelo[:importa].rstrip().endswith("try:"), "el import, dentro de un try"
    # Nadie mas propone cobrar una oferta en el motor viejo.
    assert fuente.count('"ACCEPT_RECOVERY_OFFER"') == 1, fuente.count('"ACCEPT_RECOVERY_OFFER"')


# ------------------------------------------------------------------
# 6. CON BASURA NO LANZA
# ------------------------------------------------------------------

def test_con_basura_no_lanza():
    basura = (None, 0, "x", [], {}, [None, "x", {"id": "x", "status": 3}],
              {"market": "x"}, {"market": {"status": None, "offers": "x"}},
              {"my_team": [{"id": None, "position": "x", "status": None}]})
    with _Interruptores(**{ENV: "1"}):
        for b in basura:
            assert isinstance(M.los_que_no_cubren_el_plazo(b), frozenset)
            assert isinstance(orq.position_floor_lookup(b if isinstance(b, dict) else None), dict)
            assert isinstance(orq.position_floor_lookup(b if isinstance(b, dict) else None,
                                                        balance=b), dict)
            assert M.la_caja_en_rojo(b, b) in (True, False, None)
            assert isinstance(M.los_que_no_cubren_el_plazo(b, snapshot=b, balance=b), frozenset)
            for horas in (None, "x", -3, float("nan"), 1e30):
                r = M.el_cobro_mira_el_plazo(b, snapshot=b, balance=b, hours_to_deadline=horas,
                                             deadline=b)
                assert set(r) == {"quedan", "fuera", "plazo"}, r
                v = M.el_plazo_del_cobro(snapshot=b, balance=b, hours_to_deadline=horas,
                                         deadline=b)
                assert isinstance(v["se_cobra"], bool) and v["motivo"], v
            assert isinstance(M.las_pujas_vivas(b), dict)


def test_si_un_gancho_revienta_el_plan_es_el_de_main():
    def revienta(*a, **k):
        raise RuntimeError("roto")

    with _Interruptores(**{ENV: "1"}):
        with _Sustituye(M, los_que_no_cubren_el_plazo=revienta,
                        el_cobro_mira_el_plazo=revienta):
            assert la_huella_del_suelo(600) == la_huella_del_suelo_sin(600)
            assert la_huella_del_plan(200) == la_huella_del_plan_sin(200)
        # Y si devuelven algo sin la forma de siempre, tampoco para la vuelta
        # (el otro gancho, apagado: None).
        nada = (lambda *a, **k: None)
        for raro in ({}, "x", 3, {"quedan": None}):
            with _Sustituye(M, el_cobro_mira_el_plazo=lambda *a, **k: raro,
                            los_que_no_cubren_el_plazo=nada):
                assert la_huella_del_plan(100) == la_huella_del_plan_sin(100), raro
        for raro in ("x", 3, [None], {"a": 1}):
            with _Sustituye(M, los_que_no_cubren_el_plazo=lambda *a, **k: raro,
                            el_cobro_mira_el_plazo=nada):
                assert la_huella_del_suelo(300) == la_huella_del_suelo_sin(300), raro
                assert la_huella_del_plan(100) == la_huella_del_plan_sin(100), raro


# ------------------------------------------------------------------
# 7. LA MEDIDA: MARC SANTOS, VIE 25/12/2026 07:24 (vuelta 51737996833)
# ------------------------------------------------------------------
#
#     La plantilla de esa vuelta (17), con su posicion, su precio y su
#     estado en Biwenger a las 06:23:39 UTC (la foto de la vuelta):
#
#       - quienes: la plantilla de la J17 del marcador (ronda 4914, vista el
#         19/12) menos Ramon Enriquez (vendido el 21/12 23:13) mas Guridi
#         (fichado el 21/12 06:04) y Ure (fichado el 25/12 06:07), segun el
#         tablon de la liga; Marc Santos se vende a las 06:24:21;
#       - posicion: la del marcador; Abde pasa a defensa el 23/12 09:48
#         (playerMovements del tablon); Guridi, la de la J18; Ure, la del
#         catalogo (data/fotos/2026-09-18.json);
#       - precio: el historial de precios (data/autopilot/price_history.json)
#         a las 06:23:39 UTC. Suman 78.390.000 = (21.822.349 - 2.224.849) x 4,
#         la linea de credito de esa foto (libro de la caja): la plantilla
#         esta entera, y no hay pujas vivas (la resta da 0, como el tablon);
#       - estado: la titularidad del dia del 25/12 (06:24:35 UTC): Abde
#         'sanctioned' (fuera para la J18), Iglesias 'warned', Yamal 'doubt'.
#
#     La oferta: la del Computer por Marc Santos, 744.600 (offer 396167665,
#     escrituras.jsonl). Precio 720.000: prima +3,4 %. La de Isi (3.126.200,
#     censo de ofertas de las 00:15) no la aprobo el motor de ofertas (con
#     mas prima habria ido primero y la guarda de delanteros la dejaba): no
#     va. El primer partido de la J18, sab 02/01 14:00 (libro de la caja).

VUELTA = "51737996833"
AHORA_25_12 = datetime(2026, 12, 25, 6, 24, 20, tzinfo=timezone.utc)
FOTO_25_12 = datetime(2026, 12, 25, 6, 23, 39, tzinfo=timezone.utc)
SALDO_25_12 = 2_224_849
MAXIMO_25_12 = 21_822_349

#            id     nombre               pos  precio      estado
PLANTILLA_25_12 = (
    (11,    "David Soria",       1, 4_460_000, "ok"),
    (18251, "Sergio Herrera",    1, 1_600_000, "ok"),
    (23840, "Juan Iglesias",     2, 5_200_000, "warned"),
    (28115, "Kike Salas",        2, 7_370_000, "ok"),
    (33839, "Javi Rodríguez",    2, 1_470_000, "ok"),
    (42277, "Marc Santos",       2,   720_000, "ok"),
    (30510, "Abde Rebbach",      2, 1_130_000, "sanctioned"),
    (163,   "Guido Rodríguez",   3, 2_690_000, "ok"),
    (12403, "Iván Martín",       3, 2_180_000, "ok"),
    (24326, "Pathé Ciss",        3, 3_200_000, "ok"),
    (29661, "Olasagasti",        3, 3_440_000, "ok"),
    (43272, "Fofana",            3, 7_150_000, "ok"),
    (10158, "Guridi",            3, 1_150_000, "ok"),
    (5069,  "Isi Palazón",       4, 3_000_000, "ok"),
    (26271, "Yamal",             4, 23_680_000, "doubt"),
    (35678, "Roberto Fernández", 4, 8_730_000, "ok"),
    (41807, "Robbie Ure",        4, 1_220_000, "ok"),
)

OFERTA_MARC = {"offer_id": 396167665, "player_id": 42277, "player_name": "Marc Santos",
               "amount": 744_600, "premium_percent": round((744_600 / 720_000 - 1) * 100, 1),
               "decision": "ACCEPT_NOW", "protection": "NORMAL", "sale_score": 70.0,
               "reasons": ["Prima +3,4 % sobre su precio."]}

# 02/01 13:45 (cierre del once) - 25/12 07:24:20, en segundos.
SEGUNDOS_25_12 = int((datetime(2027, 1, 2, 12, 45, tzinfo=timezone.utc)
                      - AHORA_25_12).total_seconds())


def test_el_caso_cuadra():
    """La copia del caso cuadra por dentro. Contra los ficheros del repo la
    compara `scripts/el_motor_viejo_mira_el_plazo.py` (esta prueba no lee
    data/: la verja no lee estado, `test_verja_determinista_v1`)."""

    assert len(PLANTILLA_25_12) == len({p[0] for p in PLANTILLA_25_12}) == 17
    # La plantilla esta entera y sin pujas vivas: la linea de credito de la
    # foto (maximumBid = saldo + plantilla / 4 - pujas) la cuenta toda.
    assert sum(p[3] for p in PLANTILLA_25_12) == (MAXIMO_25_12 - SALDO_25_12) * 4 == 78_390_000
    defensas = [p for p in PLANTILLA_25_12 if p[2] == 2]
    assert len(defensas) == 5 and sum(p[4] not in M.NO_LLEGAN for p in defensas) == 4
    assert [p[1] for p in PLANTILLA_25_12 if p[4] in M.NO_LLEGAN] == ["Abde Rebbach"]
    assert OFERTA_MARC["premium_percent"] == 3.4
    assert SEGUNDOS_25_12 == 198 * 3600 + 20 * 60 + 40
    # El script de la medida existe, compila y usa esta copia.
    script = RAIZ / "scripts" / "el_motor_viejo_mira_el_plazo.py"
    fuente = script.read_text(encoding="utf-8")
    compile(fuente, str(script), "exec")
    for nombre in ("PLANTILLA_25_12", "SALDO_25_12", "MAXIMO_25_12", "OFERTA_MARC",
                   "def el_caso(", "def la_medida(", "_el_25_12(", "_planear("):
        assert nombre in fuente, nombre


def _el_25_12(saldo=SALDO_25_12, segundos=SEGUNDOS_25_12, pujas=(), estados=None,
              oferta=OFERTA_MARC):
    """La foto y los tableros de la vuelta 51737996833 (o la misma con lo que
    se cambie)."""
    estados = estados or {}
    equipo = [{"id": i, "name": n, "position": p, "price": v, "status": estados.get(i, e)}
              for i, n, p, v, e in PLANTILLA_25_12]
    valor = sum(j["price"] for j in equipo)
    vivas = sum(a for _, a in pujas)
    foto = {"my_team": equipo, "league": {"user": {"id": YO}},
            "market": {"status": {"balance": saldo, "maximumBid": saldo + valor // 4 - vivas},
                       "offers": [{"id": 8_000 + k, "type": "purchase", "status": "waiting",
                                   "from": {"id": YO}, "to": None, "amount": a,
                                   "requestedPlayers": [{"id": pid}]}
                                  for k, (pid, a) in enumerate(pujas)]}}
    piezas = los_constructores(random.Random(25_12), [oferta], [], saldo)
    piezas["build_solvency_state"] = {
        "balance": saldo,
        "deadline": {"phase": "NORMAL", "calendar": {"source": "CALENDARIO"},
                     "lineup_pressure_score": 0, "target_matchday": 18, "next_matchday": 18,
                     "operations_locked": False, "hard_safety_mode": False, **PLAZO_J18,
                     "next_round_unlock": "2027-01-02T16:00:00+01:00"},
        "seconds_to_deadline": segundos, "lineup_risk": "BAJO",
        "hard_safety": {"active": False}}
    return foto, piezas


def _se_vende(plan, pid=42277):
    a = plan.get("action_decision") or {}
    return (a.get("action") == "ACCEPT_RECOVERY_OFFER"
            and ((a.get("data") or {}).get("offer") or {}).get("player_id") == pid)


def test_el_25_12_apagado_se_vende_como_en_produccion():
    foto, piezas = _el_25_12()
    with _Interruptores():
        plan = _planear(foto, piezas)
        suelo = orq.position_floor_lookup(foto)
    assert _se_vende(plan), plan["action_decision"]
    assert plan["action_decision"]["data"]["offer"]["amount"] == 744_600
    # La guarda de main conto cinco defensas (Abde dentro).
    assert suelo[42277] is False and suelo[30510] is False, suelo


def test_el_25_12_encendido_no_se_vende():
    foto, piezas = _el_25_12()
    with _Interruptores(**{ENV: "1"}):
        plan = _planear(foto, piezas)
        suelo = orq.position_floor_lookup(foto)
    assert not _se_vende(plan), plan["action_decision"]
    assert all(not _se_vende(plan, pid) for pid in (5069, 42277))
    cobro = _cobranza(plan)
    assert cobro["action"] == "MONITOR_OFFERS" and cobro["executable"] is False, cobro
    # (1) La guarda: sin Abde quedan 4 defensas sanos; vender a uno deja 3.
    assert suelo[42277] is True and suelo[23840] is True, suelo
    assert suelo[30510] is False, suelo
    # (2) El plazo: 198,6 h al primer partido y 2,2 M en caja.
    plazo = cobro["data"]["el_motor_viejo_mira_el_plazo"]["plazo"]
    assert plazo["motivo"] == M.EN_EL_PARON and plazo["se_cobra"] is False, plazo
    assert plazo["horas"] == 198.59 and plazo["caja"] == SALDO_25_12 and plazo["pujas"] == 0


def test_el_25_12_cada_freno_por_su_lado():
    # Solo el plazo: con Abde sano (la guarda lo deja), el paron lo frena.
    foto, piezas = _el_25_12(estados={30510: "ok"})
    with _Interruptores(**{ENV: "1"}):
        plan = _planear(foto, piezas)
        assert orq.position_floor_lookup(foto)[42277] is False
    cobro = _cobranza(plan)
    assert not _se_vende(plan)
    assert cobro["reason"].startswith("NADA: EN_EL_PARON_SIN_FALTA_DE_CAJA."), cobro["reason"]
    assert "Marc Santos (744.600" in cobro["reason"], cobro["reason"]
    assert plan["state"]["no_se_cobran_por_el_plazo"][0]["player_id"] == 42277
    # Solo la guarda: con falta de caja (el plazo lo dejaria), Abde lo frena.
    foto, piezas = _el_25_12(saldo=400_000)
    with _Interruptores(**{ENV: "1"}):
        plan = _planear(foto, piezas)
    assert not _se_vende(plan), plan["action_decision"]
    plazo = _cobranza(plan)["data"]["el_motor_viejo_mira_el_plazo"]["plazo"]
    assert plazo["motivo"] == M.FALTA_DE_CAJA


def test_el_25_12_hipotetico_con_falta_de_caja_se_vende():
    # CASO HIPOTETICO con falta de caja: la puja de Lago (1.489.900, puesta
    # el 25/12 a las 09:14 y ganada el 26/12) adelantada a la vuelta de las
    # 07:24: caja = 2.224.849 - 1.489.900 = 734.949 < 1 M. Y Abde puesto
    # sano a mano (sancionado, lo frena la guarda: arriba). Se vende. En
    # escrituras.jsonl no hay ningun ACCEPT_RECOVERY_OFFER del motor viejo con
    # falta de caja que rehacer con ficheros.
    foto, piezas = _el_25_12(pujas=[(33474, 1_489_900)], estados={30510: "ok"})
    with _Interruptores(**{ENV: "1"}):
        plan = _planear(foto, piezas)
    assert _se_vende(plan), plan["action_decision"]
    plazo = _cobranza(plan)["data"]["el_motor_viejo_mira_el_plazo"]["plazo"]
    assert plazo["motivo"] == M.FALTA_DE_CAJA and plazo["caja"] == 734_949, plazo
    assert plazo["pujas"] == 1_489_900
    # Con la plantilla del 25/12 (Abde sancionado) y la misma falta de caja
    # hipotetica, se cobra la oferta que la guarda deja: si el motor de
    # ofertas hubiera aprobado la de Isi (censo
    # de las 00:15, 3.126.200), la de un delantero (4 sanos, quedan 3); la de
    # Marc Santos sigue fuera (Abde). Main tambien cobraria la de Isi (la
    # mayor va primero).
    isi = {**OFERTA_MARC, "offer_id": 1, "player_id": 5069, "player_name": "Isi Palazón",
           "amount": 3_126_200, "premium_percent": 4.2, "decision": "ACCEPT_FOR_SOLVENCY"}
    foto, piezas = _el_25_12(pujas=[(33474, 1_489_900)])
    piezas["build_offer_decision_board"] = {"decisions": [OFERTA_MARC, isi]}
    with _Interruptores(**{ENV: "1"}):
        plan = _planear(foto, piezas)
    assert _se_vende(plan, 5069) and not _se_vende(plan, 42277), plan["action_decision"]
    # Hipotetico, saldo en rojo (el deficit del 05/09, -421.792, aplicado a
    # la plantilla del 25/12, con Abde sano): se vende.
    foto, piezas = _el_25_12(saldo=-421_792, estados={30510: "ok"})
    with _Interruptores(**{ENV: "1"}):
        assert _se_vende(_planear(foto, piezas))


def test_el_25_12_a_64_h_o_menos_se_vende():
    # El mismo 25/12 movido al mie 30/12 22:00 UTC: 63,0 h al primer partido.
    for horas_al_partido, vende in ((63.0, True), (64.0, True), (64.25, False)):
        segundos = int(round((horas_al_partido - 0.25) * 3600))
        foto, piezas = _el_25_12(segundos=segundos, estados={30510: "ok"})
        with _Interruptores(**{ENV: "1"}):
            plan = _planear(foto, piezas)
        assert _se_vende(plan) is vende, (horas_al_partido, plan["action_decision"])


# ------------------------------------------------------------------

TESTS = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]


def main() -> None:
    if "--huella" in sys.argv:
        with _Interruptores():
            print(f"{tuple(sys.version_info[:2])} suelo {la_huella_del_suelo()}")
            print(f"{tuple(sys.version_info[:2])} plan  {la_huella_del_plan()}")
        return
    fallos = 0
    for test in TESTS:
        try:
            test()
            print(f"OK   {test.__name__}")
        except AssertionError as error:
            fallos += 1
            print(f"FALLA {test.__name__}: {error}")
        except Exception as error:                  # noqa: BLE001
            fallos += 1
            print(f"FALLA {test.__name__}: {type(error).__name__}: {error}")
    print("=" * 60)
    print(f"{len(TESTS) - fallos}/{len(TESTS)} en verde")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
