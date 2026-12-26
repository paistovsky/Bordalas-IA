"""
LA RONDA NO PISA EL CIERRE (16/12/2026, V4). Guardias de
`BORDALAS_LA_RONDA_NO_PISA_EL_CIERRE` (`src/actions/la_ronda_de_la_manana.py`:
`la_ventana_del_cierre`, `el_objetivo_del_cierre`, `la_caja_libre`,
`decidir`, `el_resumen_de_no_pisar`, `correr`).

QUE SE COMPRUEBA

    1. Nace apagado, se lee en un sitio con el patron de la casa, tiene
       frase en el tablon y esta en la verja. Y NO esta en el YAML: esa
       prueba va aparte (`test_nace_apagado_no_va_en_el_yaml`) y se da la
       vuelta en el MISMO commit que lo encienda (AL ENCENDERLO, en la nota
       de la pieza): la verja corre en cada vuelta de produccion antes de
       V10 y del cierre, y `--con` no lo caza.
    2. APAGADO = MAIN BYTE A BYTE: la huella (sha256) de lo que `decidir`
       devuelve, y de su traza, en 3.000 estados de mentira es la de
       origin/main (23b7142e), con y sin las primas medidas, en 3.11 y en
       3.13. Y `correr` apagado no mira el reloj ni le pasa nada a
       `decidir`.
    3. La cuenta de la ventana: el reset que RESUELVE la puja (el de las
       07:00 de Madrid; la vuelta de las 04:50 resuelve el mismo dia), la
       primera ronda que empieza despues (entera, aplazada o fase de la
       J23, con LA FASE encendida o no), el borde de 64 h, el cambio de
       hora de octubre, una ronda en juego y el reloj que no se sabe.
    4. El caso Ruibal (mie 16/12 07:26), rehecho con la fila del libro de
       la ronda: apagado puja 1.429.900 como en produccion; encendido no
       puja (dentro de la ventana, caja muy por debajo del millon); con la
       caja de despues de vender a Cabrera (1.508.549) tampoco con el
       colchon (78.649 < 1 M) y si sin el (objetivo 0).
    5. La caja: saldo - pujas vivas - lo pujado en esta vuelta - la puja
       >= objetivo, con el borde justo; sin saldo nada; fuera de la
       ventana nada cambia; sin reloj no se compra pero se vende igual.
       Propiedad en los 3.000 estados: lo pujado cabe siempre y lo que no
       es pujar es lo de siempre.
    6. Con SOLO CON CAJA puesto: su freno primero; este pide ademas el
       objetivo.
    7. `correr` encendido: el objetivo sale del colchon del cierre, la
       salida lo cuenta (motivo NO_PISA_EL_CIERRE y una frase), no escribe
       lo frenado y el libro de la ronda apunta el freno. Y la repeticion
       hacia atras (`scripts/la_ronda_no_pisa_el_cierre.py`) da CUMPLE con
       Ruibal frenado y NO CUMPLE si no lo frena; sin la foto de su vuelta,
       SIN_FOTO (ni FRENA ni CUMPLE).
    8. Con basura no lanza.
    9. LO DE ESTA VUELTA (segunda revision, 17/12/2026): lo que ya pujaron
       antes en la vuelta la cesta, el BUY de V10, el carril, la orden y los
       chollos cuenta en la caja del cierre (el caso rehecho de las 04:50
       del jue 17/12: chollos 1,4 M y la ronda 1,43 M con 2,5 M de caja), la orden
       una sola vez con LA CAJA VE LA ORDEN, y v10 solo lo pasa con el
       interruptor.
   10. El resumen no promete una cuenta que no se hizo: si `decidir` se
       corta antes (cerca de la jornada, sin hueco...), CORTE_PREVIO.
   11. LA CESTA Y EL MOTOR VIEJO (tercera mirada, 18/12/2026): la cesta,
       por jugador, solo lo que no esta ya en las pujas vivas (con
       `BORDALAS_LA_SUBASTA_EN_EL_COLCHON` ya va en la foto de la ronda y
       se contaba dos veces: con 3 M, la cesta a 400.000 y SUBE a 1.569.900
       la caja queda en 1.030.100 y la ronda veia 630.100 y no pujaba); lo
       que revento al mandarse (un timeout) cuenta; y la puja del motor
       viejo (`run_cycle`) cuenta por la foto de `post_action`.
   12. LO FRENADO SE APUNTA (revision del 26/12/2026): el libro de la ronda
       escribe tambien las vueltas que no son la primera del dia si esto
       frena a alguien (antes solo quedaba en el estado, que se pisa cada
       vuelta); sin ese freno, lo de siempre.
   13. LA J18, LO QUE NO CUBRE: la puja del mar 29/12 se resuelve en el
       reset del mie 30/12, a 79 h del sab 02/01 14:00: fuera, pasa. La del
       30/12, a 55 h: dentro.
"""

import hashlib
import inspect
import json
import os
import random
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).parents[2]
sys.path.insert(0, str(RAIZ))

from src.actions import la_ronda_de_la_manana as R   # noqa: E402

ENV = "BORDALAS_LA_RONDA_NO_PISA_EL_CIERRE"
ENV_COLCHON = "BORDALAS_EL_CIERRE_DEJA_EL_COLCHON"
ENV_PRIMAS = "BORDALAS_LAS_PRIMAS_MEDIDAS"
ENV_FASE = "BORDALAS_LA_FASE_DE_LA_J23"
MILLON = 1_000_000

# Los de la ronda que cambian lo que hace `decidir` o `correr`: cada prueba
# los pone o los quita ella (doctrina 104: la verja corre con los de
# produccion encendidos).
LIMPIO = {ENV: None, ENV_COLCHON: None, ENV_PRIMAS: None, ENV_FASE: None,
          R.ENV_CUALQUIER_SUBIDA: None, R.ENV_LIBRO_DE_LA_RONDA: None,
          R.ENV_PUERTA: None, R.ENV_SOLO_LO_QUE_PAGA: None, "BORDALAS_LA_HUCHA": None,
          "BORDALAS_LA_CAJA_VE_LA_ORDEN": None,
          # LA PUJA SEGUN LA SEGUNDA (23/12/2026): con ella puesta la ronda
          # estima la puja rival con los libros de verdad y cambia lo que
          # puja; esta guardia mide la caja del cierre: se quita. Su sombra
          # no cambia lo que puja, pero lee los libros: tambien se quita.
          R.ENV_SEGUNDA: None, R.ENV_SEGUNDA_EN_SOMBRA: None,
          # CONSERVAR SE RESPETA (V5; V6 lo quita aqui): con el puesto la ronda
          # lee la orden de verdad y saca de su salida y de su colchon a los
          # conservados de su libro; esta guardia mide la caja del cierre: se
          # quita.
          "BORDALAS_CONSERVAR_SE_RESPETA": None}


class _Entorno:
    def __init__(self, **valores):
        self.valores = valores

    def __enter__(self):
        self.antes = {k: os.environ.get(k) for k in self.valores}
        for k, v in self.valores.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def __exit__(self, *a):
        for k, v in self.antes.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v


def _utc(*a):
    return datetime(*a, tzinfo=timezone.utc)


def _pujas(acciones):
    return {a["player_id"]: a["importe"] for a in acciones if a.get("accion") == "PUJAR"}


def _no_pujar(acciones):
    return [a for a in acciones if a.get("accion") != "PUJAR"]


# ------------------------------------------------------------------
# 1. UN LECTOR, SU FRASE, LA VERJA Y NO EL YAML
# ------------------------------------------------------------------

def test_un_lector_su_frase_y_la_verja():
    assert R.ENV_NO_PISA_EL_CIERRE == ENV
    with _Entorno(**{ENV: None}):
        assert R.no_pisa_el_cierre_activo() is False
    for v in ("", "0", "no", "false", "off", "2", "sí"):
        with _Entorno(**{ENV: v}):
            assert R.no_pisa_el_cierre_activo() is False, v
    for v in ("1", "true", "si", "yes", " TRUE ", "Si"):
        with _Entorno(**{ENV: v}):
            assert R.no_pisa_el_cierre_activo() is True, v
    from src.telemetry.el_tablon import QUE_HACE
    assert len(QUE_HACE.get(ENV) or "") > 40, QUE_HACE.get(ENV)
    # La frase no promete mas de lo que hace: solo las pujas que se resuelven
    # dentro de la ventana; la venta de Cabrera (16/12) vino de pujas a
    # credito resueltas fuera, y esas pasan igual.
    assert "Solo cubre las pujas que se resuelven dentro de esa ventana" in QUE_HACE[ENV]
    assert "Cabrera" in QUE_HACE[ENV] and "a credito" in QUE_HACE[ENV], QUE_HACE[ENV]
    assert "no obliga al cierre a vender" not in QUE_HACE[ENV], QUE_HACE[ENV]
    lectores = []
    for camino in (RAIZ / "src").rglob("*.py"):
        if camino.name.startswith("test_") or "PRE_" in camino.name or "BACKUP" in camino.name:
            continue
        if camino.name != "el_tablon.py" and ENV in camino.read_text(errors="ignore"):
            lectores.append(camino.name)
    assert lectores == ["la_ronda_de_la_manana.py"], lectores
    from scripts.los_interruptores import inventario, lectores as cuando_se_lee
    ruta = RAIZ / "src" / "actions" / "la_ronda_de_la_manana.py"
    assert cuando_se_lee(ruta).get(ENV) == "AL_LLAMARSE", cuando_se_lee(ruta)
    assert ENV in inventario()
    verja = (RAIZ / "scripts" / "run_validation_gate.py").read_text(encoding="utf-8")
    assert '"src.analysis.test_la_ronda_no_pisa_el_cierre_v1"' in verja
    assert inspect.signature(R.decidir).parameters["no_pisa_el_cierre"].default is None
    # Lo que hay que hacer al encenderlo esta escrito en la nota de la pieza.
    fuente = inspect.getsource(R)
    assert "AL ENCENDERLO" in fuente and "test_encendido_va_en_el_yaml" in fuente
    assert "--paso-0" in fuente


def test_nace_apagado_no_va_en_el_yaml():
    """
    AL ENCENDERLO, en el MISMO commit que la linea del YAML: esta prueba
    pasa a `test_encendido_va_en_el_yaml` con
    `assert ENV in yaml, "encendido el DD/MM: va en el YAML"` (como el
    colchon del cierre, `test_el_cierre_deja_el_colchon_v1`), y en ese arbol
    se corre la verja entera SIN `--con` y luego el paso 0. La verja corre
    en cada vuelta de produccion antes de V10 y del cierre: si solo cambia el
    YAML, esta sale roja y la vuelta no corre ni V10, ni el cierre, ni el
    once. `--con` no lo caza: no toca el YAML. Y el comentario de la linea
    en el YAML nombra el interruptor (como el del colchon): si no, su marcha
    atras («quitar esta linea») pone roja `test_encendido_va_en_el_yaml` y
    para la vuelta igual.
    """
    yaml = (RAIZ / ".github" / "workflows" / "bordalas-live.yml").read_text(encoding="utf-8")
    assert ENV not in yaml, (
        "nace apagado: no va en el YAML. Si este commit lo enciende, esta prueba "
        "pasa a `assert ENV in yaml` EN EL MISMO COMMIT (AL ENCENDERLO, en "
        "src/actions/la_ronda_de_la_manana.py)")


# ------------------------------------------------------------------
# 2. APAGADO = MAIN BYTE A BYTE
# ------------------------------------------------------------------
#
#     Los estados de mentira: mercados de 0 a 9 jugadores en todos los
#     tramos, subidas y estados; plantillas de 8 a 20; pujas vivas (tambien
#     por jugadores del mercado); libro con y sin ofertas del Computer; horas
#     alrededor de 40 y 64; saldos en rojo, en 0, justo debajo y encima del
#     millon y sin saldo; con y sin cartera, cualquier subida, solo con caja,
#     solo lo que paga, managers, protegidos, silencio y ronda en juego. La
#     traza (el libro de la ronda) en la mitad. La huella se saco de
#     origin/main (23b7142e) antes de tocar nada, en 3.11 y en 3.13.

HORAS = (None, 10.0, 39.9, 40.0, 41.5, 55.0, 63.9, 64.0, 64.1, 78.56, 88.0, 100.0, 184.76)
SALDOS = (None, -4_797_451, -3_347_451, -1, 0, 78_649, 999_999, 1_000_000, 1_508_549,
          2_500_000, 4_808_349, 9_000_000)
PRECIOS = (150_000, 340_000, 600_000, 950_000, 999_999, 1_000_000, 1_410_000, 1_860_000,
           2_700_000, 2_999_999, 3_000_000, 3_150_000, 4_340_000, 6_500_000)
SUBIDAS = (-70_000, -10_000, 0, 5_000, 10_000, 19_999, 20_000, 30_000, 60_000, 120_000)
ESTADOS = ("ok",) * 9 + ("injured", "doubt", "sanctioned", None)

HUELLA_DE_MAIN = {None: "8a20dd8901be0a00", "1": "95f5df894ab7d5e8"}   # por ENV_PRIMAS
ESTADOS_DE_LA_HUELLA = 3_000


def un_estado(i):
    """Un estado de `decidir` de mentira, fijo para cada `i`."""
    g = random.Random(1_000_003 * i + 17)
    ids = list(range(100, 100 + g.randint(0, 9)))
    fichas, mercado = {}, {}
    for pid in ids:
        precio = g.choice(PRECIOS)
        partidos = g.randint(2, 16)
        fichas[pid] = {"price": precio if g.random() > 0.1 else precio + 10_000,
                       "priceIncrement": g.choice(SUBIDAS), "status": g.choice(ESTADOS),
                       "points": g.randint(5, 120), "playedHome": partidos // 2,
                       "playedAway": partidos - partidos // 2}
        mercado[pid] = precio if g.random() > 0.05 else 0
    plantilla = set(range(500, 500 + g.randint(8, 20)))
    for pid in plantilla:
        fichas[pid] = {"price": g.choice(PRECIOS), "priceIncrement": g.choice(SUBIDAS),
                       "status": "ok", "points": 30, "playedHome": 5, "playedAway": 5}
    vivas = {}
    for pid in g.sample(range(900, 920), g.randint(0, 3)):
        vivas[pid] = {"amount": g.choice(PRECIOS) + 9_900, "offer_id": pid}
        fichas[pid] = {"price": g.choice(PRECIOS), "priceIncrement": 10_000, "status": "ok"}
    if ids and g.random() < 0.3:
        pid = g.choice(ids)
        vivas[pid] = {"amount": mercado[pid] + 9_900, "offer_id": pid}
    libro = {}
    for pid in g.sample(sorted(plantilla), min(len(plantilla), g.randint(0, 4))):
        libro[str(pid)] = g.choice(PRECIOS)
    for pid in list(vivas)[:g.randint(0, len(vivas))]:
        libro[str(pid)] = vivas[pid]["amount"]
    ofertas = {}
    for k in libro:
        if int(k) in plantilla and g.random() < 0.6:
            ofertas[int(k)] = {"offer_id": int(k) + 7, "amount": g.choice(PRECIOS)}
    en_venta = {int(k) for k in libro if g.random() < 0.4}
    de_managers = frozenset(p for p in ids if g.random() < 0.15)
    protegidos = {p for p in ids + sorted(plantilla) if g.random() < 0.08}
    return dict(
        mercado=mercado, fichas=fichas, nuestras_pujas=vivas, plantilla=plantilla,
        ofertas_del_computer=ofertas, en_venta=en_venta,
        maximo_de_puja=g.choice((0, 900_000, 2_000_000, 8_000_000, 16_065_049)),
        minutos_al_reset=g.choice((5, 129, 600, 1_400)), horas_jornada=g.choice(HORAS),
        libro=libro, protegidos=protegidos, puede_escribir=g.random() > 0.1,
        en_curso=g.random() < 0.2, cartera=g.random() < 0.7, de_managers=de_managers,
        saldo=g.choice(SALDOS), solo_lo_que_paga=g.random() < 0.2,
        cualquier_subida=g.random() < 0.4, reset_en_ronda=g.choice((False, False, True, None)),
        solo_con_caja=g.random() < 0.4,
    )


def la_huella(decidir, n=ESTADOS_DE_LA_HUELLA, **extra):
    """sha256 de lo que `decidir` devuelve (y la traza) en `n` estados."""
    h = hashlib.sha256()
    for i in range(n):
        estado = un_estado(i)
        traza = {} if i % 2 else None
        acciones = decidir(**estado, traza=traza, **extra)
        h.update(json.dumps([acciones, traza], sort_keys=True, default=str).encode())
    return h.hexdigest()[:16]


def test_apagado_la_huella_de_main():
    for primas, huella in HUELLA_DE_MAIN.items():
        with _Entorno(**{**LIMPIO, ENV_PRIMAS: primas}):
            assert la_huella(R.decidir) == huella, (primas, la_huella(R.decidir))
            # Pasarle None a mano es lo mismo que no pasarle nada.
            assert la_huella(R.decidir, no_pisa_el_cierre=None) == huella, primas


def test_encendido_fuera_de_la_ventana_es_lo_de_siempre():
    """Con `dentro` False (fuera de las 64 h) todo es lo de siempre; la
    traza solo lleva ademas el bloque `no_pisa_el_cierre`."""
    with _Entorno(**LIMPIO):
        for i in range(600):
            estado = un_estado(i)
            hoy = R.decidir(**estado)
            fuera = {"dentro": False, "objetivo": MILLON}
            assert R.decidir(**estado, no_pisa_el_cierre=fuera) == hoy, i
            assert not fuera.get("frenadas") and not fuera.get("cortada"), fuera
            t_hoy, t_fuera = {}, {}
            R.decidir(**estado, traza=t_hoy)
            R.decidir(**estado, traza=t_fuera, no_pisa_el_cierre={"dentro": False, "objetivo": 0})
            bloque = t_fuera.pop("no_pisa_el_cierre", None)
            assert t_fuera == t_hoy, i
            assert bloque is None or bloque["dentro"] is False, bloque


def test_correr_apagado_no_mira_el_reloj_ni_toca_decidir():
    llamadas = []
    viejos = (R.la_ventana_del_cierre, R.decidir)

    def _espia_ventana(*a, **k):
        llamadas.append("ventana")
        return viejos[0](*a, **k)

    def _espia_decidir(**k):
        llamadas.append(sorted(k))
        return viejos[1](**k)

    try:
        R.la_ventana_del_cierre, R.decidir = _espia_ventana, _espia_decidir
        claves = {**LIMPIO, "BORDALAS_LA_RONDA_DE_LA_MANANA": "1", R.ENV_CARTERA: "1"}
        salidas = []
        for v in (None, "", "0", "no", "off"):
            with _Entorno(**{**claves, ENV: v}), tempfile.TemporaryDirectory() as d:
                llamadas.clear()
                r = _correr(d)
                assert "no_pisa_el_cierre" not in r, r
                assert "ventana" not in llamadas, llamadas
                assert all("no_pisa_el_cierre" not in x for x in llamadas if isinstance(x, list))
                salidas.append(r)
        assert all(s == salidas[0] for s in salidas), salidas
    finally:
        R.la_ventana_del_cierre, R.decidir = viejos


# ------------------------------------------------------------------
# 3. LA CUENTA DE LA VENTANA
# ------------------------------------------------------------------

def _partidos(j, *horas):
    return {"matchday": j, "matches": [
        {"matchday": j, "home": f"Local {j}-{n}", "away": f"Visitante {j}-{n}", "kickoff": h}
        for n, h in enumerate(horas)]}


def _jornada(j, viernes, sabado, domingo, lunes):
    """Una jornada entera de 10 partidos, de viernes a lunes."""
    return _partidos(j, f"{viernes}T21:00:00+01:00", *(f"{sabado}T{h}:00+01:00" for h in
                     ("14:00", "16:15", "18:30", "21:00")),
                     *(f"{domingo}T{h}:00+01:00" for h in ("14:00", "16:15", "18:30", "21:00")),
                     f"{lunes}T21:00:00+01:00")


# El calendario de la prueba (horas de Madrid, como el de produccion):
#   J8   09-12/10 (9 partidos) y el Rayo-Athletic aplazado, mie 09/12 20:00
#   J14  vie 27/11 21:00 - lun 30/11 21:00
#   J23  parte 1: mie 02/12 19:00 y 21:30; parte 2: dom 07/02 - lun 08/02
#   J16  vie 11/12 21:00 - lun 14/12 21:00
#   J17  sab 19/12 14:00 - lun 21/12 21:00 (9 partidos el sab y dom)
#   J18  sab 02/01 14:00 - lun 04/01 21:00
#   J10  la del cambio de hora: mar 27/10 23:00 (un partido de mentira)
CAL = {"matchdays": [
    _partidos(8, *(f"2026-10-{d}T{h}:00+02:00" for d, h in
                   (("09", "21:00"), ("10", "14:00"), ("10", "16:15"), ("10", "18:30"),
                    ("10", "21:00"), ("11", "14:00"), ("11", "16:15"), ("11", "18:30"),
                    ("12", "21:00"))), "2026-12-09T20:00:00+01:00"),
    _jornada(14, "2026-11-27", "2026-11-28", "2026-11-29", "2026-11-30"),
    _partidos(23, "2026-12-02T19:00:00+01:00", "2026-12-02T21:30:00+01:00",
              *(f"2027-02-0{d}T{h}:00+01:00" for d, h in
                (("7", "14:00"), ("7", "16:15"), ("7", "18:30"), ("7", "21:00"),
                 ("8", "14:00"), ("8", "16:15"), ("8", "18:30"), ("8", "21:00")))),
    _jornada(16, "2026-12-11", "2026-12-12", "2026-12-13", "2026-12-14"),
    _partidos(17, "2026-12-19T14:00:00+01:00", "2026-12-19T16:15:00+01:00",
              "2026-12-19T18:30:00+01:00", "2026-12-19T21:00:00+01:00",
              "2026-12-20T14:00:00+01:00", "2026-12-20T16:15:00+01:00",
              "2026-12-20T18:30:00+01:00", "2026-12-20T21:00:00+01:00",
              "2026-12-21T19:00:00+01:00", "2026-12-21T21:00:00+01:00"),
    _jornada(18, "2027-01-01", "2027-01-02", "2027-01-03", "2027-01-04"),
]}


def _ventana(ahora, cal=CAL):
    with _Entorno(**{ENV_FASE: None}):
        return R.la_ventana_del_cierre(ahora, cal)


def test_la_ventana_el_caso_ruibal_y_el_dia_de_antes():
    # Mie 16/12 07:26 de Madrid: el reset que la resuelve es el del jue
    # 17/12 07:00, a 55 h del primer partido de la J17 (sab 14:00).
    v = _ventana(_utc(2026, 12, 16, 6, 26, 19))
    assert v["reset"] == "2026-12-17T06:00:00+00:00", v
    assert v["horas"] == 55.0 and v["dentro"] is True, v
    assert v["ronda"]["jornada"] == 17 and v["ronda"]["aparte"] is False, v
    # La vuelta de las 04:50 del jue se resuelve en el reset del mismo jue.
    v = _ventana(_utc(2026, 12, 17, 3, 50))
    assert v["reset"] == "2026-12-17T06:00:00+00:00" and v["dentro"] is True, v
    # La de las 04:50 del mie, en el del mie: 79 h, fuera.
    v = _ventana(_utc(2026, 12, 16, 3, 50))
    assert v["reset"] == "2026-12-16T06:00:00+00:00" and v["horas"] == 79.0, v
    assert v["dentro"] is False
    # Mar 15/12 07:20: el reset del mie, a 79 h: fuera (Ciss y Belocian, igual).
    assert _ventana(_utc(2026, 12, 15, 6, 20))["dentro"] is False
    assert _ventana(_utc(2026, 12, 14, 6, 20))["horas"] == 103.0


def test_la_ventana_mira_la_ronda_aparte_y_la_fase():
    # Lun 07/12 07:21 (Otorbi): el reset del mar 08/12 cae a 37 h del
    # Rayo-Athletic aplazado de la J8 (su propia ronda), no de la J16.
    v = _ventana(_utc(2026, 12, 7, 6, 21))
    assert (v["ronda"]["jornada"], v["ronda"]["aparte"], v["horas"], v["dentro"]) == \
        (8, True, 37.0, True), v
    # Dom 29/11 07:20 (Marc Santos): el reset del lun 30/11 cae DENTRO de la
    # J14 en juego; la primera ronda que empieza despues es la parte 1 de la
    # J23 (mie 02/12 19:00), a 60 h.
    v = _ventana(_utc(2026, 11, 29, 6, 20))
    assert (v["ronda"]["jornada"], v["horas"], v["dentro"]) == (23, 60.0, True), v
    # Jue 04/02 07:15: la parte 2 de la J23 (dom 07/02 14:00), a 55 h; con LA
    # FASE DE LA J23 encendida va aparte (es una fase), las horas son las mismas.
    ahora = _utc(2027, 2, 4, 6, 15)
    apagada = _ventana(ahora)
    with _Entorno(**{ENV_FASE: "1"}):
        puesta = R.la_ventana_del_cierre(ahora, CAL)
    assert apagada["horas"] == puesta["horas"] == 55.0, (apagada, puesta)
    assert apagada["dentro"] is puesta["dentro"] is True
    assert apagada["ronda"]["aparte"] is False and puesta["ronda"]["aparte"] is True


def test_la_ventana_con_una_ronda_en_juego_mira_la_siguiente():
    # Sab 19/12 15:00, la J17 jugandose: el reset del dom cae dentro de ella
    # y la siguiente es la J18: fuera.
    v = _ventana(_utc(2026, 12, 19, 14, 0))
    assert v["ronda"]["jornada"] == 18 and v["dentro"] is False, v


def test_la_ventana_el_borde_y_el_cambio_de_hora():
    # El dom 25/10/2026 se atrasa la hora: el reset del sab es 05:00 UTC y
    # el del dom 06:00 UTC. Un partido el mar 27/10 a las 23:00 de Madrid
    # (22:00 UTC) queda a 64 h justas del reset del dom: DENTRO (el cierre
    # abre con 64 h); un minuto mas tarde, fuera.
    for minuto, horas, dentro in ((0, 64.0, True), (1, 64.02, False)):
        cal = {"matchdays": [_partidos(10, f"2026-10-27T23:{minuto:02d}:00+01:00")]}
        v = _ventana(_utc(2026, 10, 24, 6, 0), cal)          # sab 08:00 de Madrid
        assert v["reset"] == "2026-10-25T06:00:00+00:00", v
        assert (v["horas"], v["dentro"]) == (horas, dentro), (minuto, v)
    # El sab antes del reset (04:50 de Madrid = 02:50 UTC): el del mismo sab.
    v = _ventana(_utc(2026, 10, 24, 2, 50), cal)
    assert v["reset"] == "2026-10-24T05:00:00+00:00", v


def test_la_ventana_sin_reloj_no_se_sabe():
    vacio = {"reset": None, "ronda": None, "horas": None, "dentro": None}
    assert _ventana(None) == vacio
    assert _ventana("x") == vacio
    for cal in ({}, {"matchdays": []}, {"matchdays": "x"}):
        v = _ventana(_utc(2026, 12, 16, 6, 26), cal)
        assert v["dentro"] is None and v["horas"] is None, (cal, v)
    # Sin ninguna ronda por delante: no se sabe.
    v = _ventana(_utc(2027, 3, 1, 6, 0))
    assert v["dentro"] is None and v["reset"], v
    # Un calendario que no existe.
    v = R.la_ventana_del_cierre(_utc(2026, 12, 16, 6, 26), Path("/no/existe.json"))
    assert v["dentro"] is None


def test_el_objetivo_es_el_del_cierre():
    from src.actions.el_cierre_de_la_jornada import COLCHON_DEL_CIERRE

    with _Entorno(**{ENV_COLCHON: "1"}):
        assert R.el_objetivo_del_cierre() == COLCHON_DEL_CIERRE == MILLON
    for v in (None, "0", "no"):
        with _Entorno(**{ENV_COLCHON: v}):
            assert R.el_objetivo_del_cierre() == 0, v


# ------------------------------------------------------------------
# 4. EL CASO RUIBAL (mie 16/12 07:26), CON LA FILA DEL LIBRO DE LA RONDA
# ------------------------------------------------------------------
#
#     data/trading/libro_de_la_ronda.jsonl, 2026-12-16T06:26:19: saldo
#     -3.347.451, maximumBid 16.065.049, 78,56 h a la J17, hueco 3 (17 en
#     plantilla), colchon 4.628.949, expuesto 8.299.700 (lo de la ronda:
#     Guido, Isi y Ciss) y 20 del Computer. La ronda pujo 1.429.900 por
#     Ruibal (1.410.000, +30.000) y se quedo con el colchon en 4.496.249.

RUIBAL = 19141
MERCADO_DEL_16 = (   # (id, precio, valor, sube, freno del libro)
    (1523, 950_000, 950_000, -10_000, "ESTADO"),
    (1760, 4_340_000, 4_340_000, 60_000, "TOPE_POR_VIAJE"),
    (1927, 2_910_000, 2_910_000, -70_000, "NO_SUBE"),
    (10997, 350_000, 340_000, -10_000, "NO_SUBE"),
    (11686, 1_170_000, 1_170_000, -10_000, "ESTADO"),
    (15719, 840_000, 840_000, 0, "NO_SUBE"),
    (18174, 4_520_000, 4_520_000, -50_000, "ESTADO"),
    (RUIBAL, 1_410_000, 1_410_000, 30_000, "PUJA"),
    (21132, 3_840_000, 3_790_000, -50_000, "NO_SUBE"),
    (25327, 150_000, 150_000, 0, "NO_SUBE"),
    (27960, 300_000, 300_000, 0, "ESTADO"),
    (30493, 1_160_000, 1_160_000, -10_000, "NO_SUBE"),
    (30502, 1_620_000, 1_600_000, -20_000, "NO_SUBE"),
    (33938, 230_000, 230_000, 0, "NO_SUBE"),
    (35055, 3_190_000, 3_150_000, -40_000, "NO_SUBE"),
    (37863, 220_000, 220_000, 0, "NO_SUBE"),
    (39223, 150_000, 150_000, 0, "NO_SUBE"),
    (42021, 160_000, 160_000, 0, "NO_SUBE"),
    (42726, 420_000, 420_000, 0, "NO_SUBE"),
    (42748, 1_620_000, 1_620_000, -30_000, "NO_SUBE"),
)
DE_LA_RONDA = {163: (2_679_900, 2_850_000), 5069: (2_799_900, 2_930_000),
               24326: (2_819_900, 2_890_000)}          # pagado, valor (suman 8.670.000)


def _el_16(saldo=-3_347_451, **cambios):
    fichas = {}
    for pid, _, valor, sube, freno in MERCADO_DEL_16:
        fichas[pid] = {"price": valor, "priceIncrement": sube,
                       "status": "doubt" if freno == "ESTADO" else "ok",
                       "points": 40, "playedHome": 5, "playedAway": 5}
    plantilla = set(DE_LA_RONDA) | set(range(800, 814))
    for pid in plantilla:
        fichas.setdefault(pid, {"price": 1_000_000, "priceIncrement": 0, "status": "ok"})
    for pid, (_, valor) in DE_LA_RONDA.items():
        fichas[pid] = {"price": valor, "priceIncrement": 10_000, "status": "ok"}
    base = dict(
        mercado={pid: precio for pid, precio, *_ in MERCADO_DEL_16}, fichas=fichas,
        nuestras_pujas={}, plantilla=plantilla, ofertas_del_computer={},
        en_venta=set(DE_LA_RONDA), maximo_de_puja=16_065_049, minutos_al_reset=1_414,
        horas_jornada=78.56, libro={str(p): pagado for p, (pagado, _) in DE_LA_RONDA.items()},
        protegidos=set(), puede_escribir=True, en_curso=False, cartera=True, saldo=saldo)
    base.update(cambios)
    with _Entorno(**{**LIMPIO, ENV_PRIMAS: "1"}):
        return R.decidir(**base)


def test_el_caso_ruibal_apagado_es_lo_que_paso():
    t = {}
    a = _el_16(traza=t)
    assert a == [{"accion": "PUJAR", "player_id": RUIBAL, "importe": 1_429_900,
                  "pide": 1_410_000, "sube": 30_000, "sustituye": None, "ronda": True}], a
    assert {f["id"]: f["freno"] for f in t["mercado"]} == \
        {pid: freno for pid, _, _, _, freno in MERCADO_DEL_16}, t["mercado"]
    assert (t["hueco"], t["colchon"], t["disponible"], t["expuesto"]) == \
        (3, 4_628_949.0, 15_065_049, 8_299_700), t
    assert (t["colchon_tras"], t["hueco_tras"]) == (4_496_249.0, 2), t
    assert "no_pisa_el_cierre" not in t


def test_el_caso_ruibal_encendido_no_puja():
    # La ventana de verdad: jue 17/12 07:00, 55 h a la J17.
    ventana = _ventana(_utc(2026, 12, 16, 6, 26, 19))
    for objetivo in (MILLON, 0):
        no_pisa = {**ventana, "objetivo": objetivo}
        t = {}
        a = _el_16(traza=t, no_pisa_el_cierre=no_pisa)
        assert a == [], (objetivo, a)
        freno = {f["id"]: f for f in t["mercado"]}[RUIBAL]
        assert freno["freno"] == "NO_PISA_EL_CIERRE" and freno["puja"] == 1_429_900, freno
        assert no_pisa["caja"] == -3_347_451, no_pisa
        assert no_pisa["frenadas"] == [{"player_id": RUIBAL, "puja": 1_429_900,
                                        "caja_tras": -4_777_351}], no_pisa
        assert t["no_pisa_el_cierre"] == {"dentro": True, "horas": 55.0,
                                          "objetivo": objetivo, "caja": -3_347_451}, t
        # El colchon de la cartera no se gasta en lo frenado.
        assert t["colchon_tras"] == t["colchon"] == 4_628_949.0, t
    # Con la caja de despues de vender a Cabrera (1.508.549): con el colchon
    # del cierre, 78.649 < 1 M: no; sin el (objetivo 0), si.
    no_pisa = {**ventana, "objetivo": MILLON}
    assert _el_16(saldo=1_508_549, no_pisa_el_cierre=no_pisa) == []
    assert no_pisa["frenadas"][0]["caja_tras"] == 78_649, no_pisa
    no_pisa = {**ventana, "objetivo": 0}
    assert _pujas(_el_16(saldo=1_508_549, no_pisa_el_cierre=no_pisa)) == {RUIBAL: 1_429_900}
    assert no_pisa["frenadas"] == []
    # El dia antes (mar 15/12 07:20, el reset del mie a 79 h): fuera, se puja.
    fuera = {**_ventana(_utc(2026, 12, 15, 6, 20)), "objetivo": MILLON}
    assert fuera["dentro"] is False
    assert _el_16(no_pisa_el_cierre=fuera) == _el_16()


# ------------------------------------------------------------------
# 5. LA CAJA
# ------------------------------------------------------------------

def _ficha(precio, sube, status="ok"):
    return {"price": precio, "priceIncrement": sube, "status": status,
            "points": 40, "playedHome": 5, "playedAway": 5}


# Tres candidatos del Computer que suben (a + 1 %, sin cartera): por
# sube/precio, primero 1 (900.000 +30.000: puja 909.000), luego 2 (1,5 M
# +30.000: 1.515.000) y 3 (2,0 M +25.000: 2.020.000). Uno de la ronda en la
# plantilla (50) con oferta del Computer que llega a su suelo.
FICHAS = {1: _ficha(900_000, 30_000), 2: _ficha(1_500_000, 30_000),
          3: _ficha(2_000_000, 25_000), 50: _ficha(3_000_000, -10_000)}
MERCADO = {1: 900_000, 2: 1_500_000, 3: 2_000_000}
PLANTILLA = set(range(50, 61))


def _decidir(no_pisa=None, **cambios):
    base = dict(mercado=MERCADO, fichas=FICHAS, nuestras_pujas={}, plantilla=PLANTILLA,
                ofertas_del_computer={50: {"offer_id": 9, "amount": 3_100_000}},
                en_venta=set(), maximo_de_puja=20_000_000, minutos_al_reset=600,
                horas_jornada=70, libro={"50": 2_900_000}, protegidos=set(),
                puede_escribir=True, en_curso=False, cartera=False, saldo=5_000_000)
    base.update(cambios)
    if no_pisa is not None:
        base["no_pisa_el_cierre"] = no_pisa
    with _Entorno(**LIMPIO):
        return R.decidir(**base)


def test_la_caja_libre():
    assert R.la_caja_libre(5_000_000, {}) == 5_000_000
    assert R.la_caja_libre(5_000_000, {9: {"amount": 1_200_000}, 8: {"amount": 300_000}}) \
        == 3_500_000
    assert R.la_caja_libre(-1, {9: {"amount": 1}}) == -2
    assert R.la_caja_libre(None, {}) is None
    assert R.la_caja_libre("x", {}) is None
    # Lo que no es un dict no cuenta (como SOLO CON CAJA en main).
    assert R.la_caja_libre(100, {9: 50, 8: {"amount": None}, 7: {"amount": "x"}}) == 100
    assert R.la_caja_libre(100, "x") is None


def test_la_caja_dentro_de_la_ventana():
    hoy = _decidir()
    assert _pujas(hoy) == {1: 909_000, 2: 1_515_000, 3: 2_020_000}, hoy
    # Saldo 5 M, una puja viva de 1,2 M: caja 3,8 M. Con el millon: 1
    # (909.000 -> 2.891.000) y 2 (1.515.000 -> 1.376.000) caben; 3 no
    # (1.376.000 - 2.020.000 < 1 M). Con 0, 3 tampoco (-644.000).
    vivas = {99: {"amount": 1_200_000, "offer_id": 7}}
    for objetivo, esperadas in ((MILLON, {1, 2}), (0, {1, 2})):
        no_pisa = {"dentro": True, "objetivo": objetivo}
        a = _decidir(no_pisa, nuestras_pujas=vivas)
        assert set(_pujas(a)) == esperadas, (objetivo, a)
        assert no_pisa["caja"] == 3_800_000
        assert [f["player_id"] for f in no_pisa["frenadas"]] == [3], no_pisa
        assert no_pisa["frenadas"][0]["caja_tras"] == 3_800_000 - 909_000 - 1_515_000 - 2_020_000
        # Vender, lo de siempre.
        assert _no_pujar(a) == _no_pujar(hoy)
    # Con 2,5 M de caja y el millon, solo 1 (2,5 - 0,909 = 1,591 M); 2 y 3 no
    # (1.591.000 - 1.515.000 < 1 M). Con objetivo 0, 1 y 2 (1.591.000 -
    # 1.515.000 = 76.000 >= 0) y 3 no.
    no_pisa = {"dentro": True, "objetivo": MILLON}
    assert set(_pujas(_decidir(no_pisa, saldo=2_500_000))) == {1}
    assert [f["player_id"] for f in no_pisa["frenadas"]] == [2, 3]
    no_pisa = {"dentro": True, "objetivo": 0}
    assert set(_pujas(_decidir(no_pisa, saldo=2_500_000))) == {1, 2}
    # El borde: la caja queda en el objetivo JUSTO -> se puja; un euro menos, no.
    justo = MILLON + 909_000
    assert set(_pujas(_decidir({"dentro": True, "objetivo": MILLON}, saldo=justo))) == {1}
    assert _pujas(_decidir({"dentro": True, "objetivo": MILLON}, saldo=justo - 1)) == {}
    # Lo pujado en esta vuelta cuenta: con 2 M + 909.000 + 1.515.000 justos,
    # 1 y 2 si; 3 ya no.
    caja = MILLON + 909_000 + 1_515_000
    assert set(_pujas(_decidir({"dentro": True, "objetivo": MILLON}, saldo=caja))) == {1, 2}
    # Sin saldo, nada; vender, igual.
    no_pisa = {"dentro": True, "objetivo": 0}
    a = _decidir(no_pisa, saldo=None)
    assert _pujas(a) == {} and _no_pujar(a) == _no_pujar(hoy), a
    assert no_pisa["caja"] is None and len(no_pisa["frenadas"]) == 3
    # Un objetivo negativo o basura es 0 (como el cierre).
    for basura in (-5, "x", None):
        assert set(_pujas(_decidir({"dentro": True, "objetivo": basura}, saldo=2_500_000))) \
            == {1, 2}, basura


def test_fuera_de_la_ventana_nada_cambia_y_sin_reloj_no_se_compra():
    hoy = _decidir()
    assert _decidir({"dentro": False, "objetivo": MILLON}, saldo=-9_000_000) == \
        _decidir(saldo=-9_000_000)
    assert _decidir({"dentro": False, "objetivo": MILLON}) == hoy
    for basura in (None, "x", 1, [True]):
        no_pisa = {"dentro": basura, "objetivo": MILLON}
        t = {}
        a = _decidir(no_pisa, traza=t)
        assert _pujas(a) == {} and _no_pujar(a) == _no_pujar(hoy), (basura, a)
        assert t["corte"] == "NO_PISA_SIN_RELOJ" and no_pisa["cortada"] is True, t
        assert {f["id"]: f["freno"] for f in t["mercado"]} == \
            {1: "CANDIDATO", 2: "CANDIDATO", 3: "CANDIDATO"}, t["mercado"]
    # Lo que no es un dict tampoco deja comprar.
    for basura in ("x", 7, [1]):
        a = _decidir(basura)
        assert _pujas(a) == {} and _no_pujar(a) == _no_pujar(hoy), basura
    # Los cortes de siempre van antes: a menos de 40 h, CERCA_DE_LA_JORNADA.
    t = {}
    _decidir({"dentro": None, "objetivo": 0}, horas_jornada=39, traza=t)
    assert t["corte"] == "CERCA_DE_LA_JORNADA", t


def test_la_propiedad_en_los_estados_de_mentira():
    """En los 3.000 estados de la huella: dentro, lo pujado cabe siempre
    (caja - todo lo pujado >= objetivo) y lo que no es pujar es lo de
    siempre; sin reloj, ni una puja."""
    with _Entorno(**LIMPIO):
        vistas = 0
        for i in range(ESTADOS_DE_LA_HUELLA):
            estado = un_estado(i)
            hoy = R.decidir(**estado)
            for objetivo in (0, MILLON):
                no_pisa = {"dentro": True, "objetivo": objetivo}
                a = R.decidir(**estado, no_pisa_el_cierre=no_pisa)
                assert _no_pujar(a) == _no_pujar(hoy), i
                pujado = sum(_pujas(a).values())
                if pujado:
                    vistas += 1
                    assert no_pisa["caja"] - pujado >= objetivo, (i, objetivo, no_pisa, a)
                # Nada que hoy no pasara los frenos de siempre.
                assert set(_pujas(a)) <= set(estado["mercado"]), i
            a = R.decidir(**estado, no_pisa_el_cierre={"dentro": None, "objetivo": 0})
            assert _pujas(a) == {} and _no_pujar(a) == _no_pujar(hoy), i
        assert vistas > 50, vistas


# ------------------------------------------------------------------
# 6. CON SOLO CON CAJA (CUALQUIER SUBIDA) PUESTO
# ------------------------------------------------------------------

def test_con_solo_con_caja_va_primero_y_esto_pide_el_objetivo():
    # Saldo 2,5 M: SOLO CON CAJA deja 1 y 2 (2,5 - 0,909 - 1,515 = 76.000 >=
    # 0) y frena 3. Con esto y el millon, 2 queda frenado por el objetivo.
    comun = dict(cualquier_subida=True, reset_en_ronda=False, solo_con_caja=True,
                 saldo=2_500_000)
    t = {}
    solo = _decidir(traza=t, **comun)
    assert set(_pujas(solo)) == {1, 2}, solo
    assert {f["id"]: f["freno"] for f in t["mercado"]}[3] == "SOLO_CON_CAJA"
    t = {}
    no_pisa = {"dentro": True, "objetivo": MILLON}
    a = _decidir(no_pisa, traza=t, **comun)
    assert set(_pujas(a)) == {1}, a
    frenos = {f["id"]: f["freno"] for f in t["mercado"]}
    assert frenos == {1: "PUJA", 2: "NO_PISA_EL_CIERRE", 3: "SOLO_CON_CAJA"}, frenos
    assert [f["player_id"] for f in no_pisa["frenadas"]] == [2]
    # Con objetivo 0 los dos dicen lo mismo: SOLO CON CAJA manda y esto no
    # frena nada mas.
    no_pisa = {"dentro": True, "objetivo": 0}
    assert _decidir(no_pisa, **comun) == solo and no_pisa["frenadas"] == []


# ------------------------------------------------------------------
# 7. CORRER ENCENDIDO
# ------------------------------------------------------------------

YO = 77
SUBE = 777_001              # del Computer, 1,5 M, +30.000
DE_LA_RONDA_C = 777_050     # de la ronda en la plantilla


def _foto(saldo):
    plantilla = [{"id": DE_LA_RONDA_C, "price": 3_000_000}] + \
        [{"id": 777_100 + n, "price": 1_000_000} for n in range(10)]
    catalogo = {str(p["id"]): _ficha(p["price"], 0) for p in plantilla}
    catalogo[str(SUBE)] = _ficha(1_500_000, 30_000)
    return {
        "league": {"user": {"id": YO}},
        "market": {"status": {"balance": saldo, "maximumBid": 20_000_000},
                   "sales": [{"player": {"id": SUBE}, "user": None, "price": 1_500_000},
                             {"player": {"id": DE_LA_RONDA_C}, "user": {"id": YO},
                              "price": 3_000_000}],
                   "offers": []},
        "my_team": plantilla,
        "catalog": {"data": {"players": catalogo}},
    }


class _Escritor:
    llamadas: list = []

    def _ok(self, *a, **k):
        type(self).llamadas.append(k)
        return {"sent": True, "success": True, "http_status": 200}

    accept_offer = list_player_for_sale = cancel_bid = place_bid = _ok


AHORA = _utc(2026, 12, 16, 9, 10)          # mie 10:10 de Madrid: escribe


def _correr(carpeta, saldo=2_000_000, ventana=None, cycle=None, **extra):
    """`correr` con el reloj fijo: 70 h a la jornada, el calendario de la
    prueba (no el de `data/`) y, si se da, la ventana. `cycle`: el de la
    vuelta (por defecto, solo la foto con `saldo`)."""
    calendario = Path(carpeta) / "calendario.json"
    calendario.write_text(json.dumps(CAL))
    cambios = [(R, "horas_a_la_jornada", lambda ahora, *a, **k: 70.0),
               (R, "_puede_escribir", lambda ahora: True), (R, "CALENDARIO", calendario)]
    if ventana is not None:
        cambios.append((R, "la_ventana_del_cierre", lambda ahora, *a, **k: dict(ventana)))
    antes = [(m, n, getattr(m, n)) for m, n, _ in cambios]
    try:
        for m, n, v in cambios:
            setattr(m, n, v)
        ruta = Path(carpeta) / "la_ronda.json"
        if not ruta.exists():
            ruta.write_text(json.dumps({str(DE_LA_RONDA_C): 2_900_000}))
        _Escritor.llamadas = []
        return R.correr(cycle if cycle is not None else {"snapshot": _foto(saldo)}, 600,
                        escritor_factory=_Escritor, ahora=AHORA, libro_ruta=ruta, **extra)
    finally:
        for m, n, v in antes:
            setattr(m, n, v)


DENTRO = {"reset": "2026-12-17T06:00:00+00:00", "horas": 55.0, "dentro": True,
          "ronda": {"jornada": 17, "inicio": "2026-12-19T14:00:00+01:00", "aparte": False}}


def _nuestra(oferta, pid, importe):
    """Una puja viva nuestra en `market.offers`."""
    return {"id": oferta, "from": {"id": YO}, "status": "waiting", "amount": importe,
            "requestedPlayers": [{"id": pid}]}


def test_correr_encendido():
    claves = {**LIMPIO, "BORDALAS_LA_RONDA_DE_LA_MANANA": "1", R.ENV_CARTERA: "1"}
    # Apagado: puja por SUBE (1,5 M +30.000; a 70 h, la prima de 1-3 M:
    # 1.569.900).
    with _Entorno(**claves), tempfile.TemporaryDirectory() as d:
        hoy = _correr(d)
        assert list(_pujas(hoy["acciones"])) == [SUBE], hoy
        assert [k.get("player_id") for k in _Escritor.llamadas] == [SUBE]
    # Encendido con el colchon del cierre: 2.000.000 - 1.569.900 = 430.100
    # < 1 M: no puja, no escribe, y lo dice.
    with _Entorno(**{**claves, ENV: "1", ENV_COLCHON: "1"}), tempfile.TemporaryDirectory() as d:
        r = _correr(d, ventana=DENTRO)
        assert r["acciones"] == [] and r["motivo"] == "NO_PISA_EL_CIERRE", r
        assert _Escritor.llamadas == []
        b = r["no_pisa_el_cierre"]
        assert (b["activa"], b["motivo"], b["objetivo"], b["caja"], b["dentro"]) == \
            (True, "FRENADA", MILLON, 2_000_000, True), b
        assert b["frenadas"][0]["caja_tras"] == 430_100, b
        assert [f["player_id"] for f in b["frenadas"]] == [SUBE], b
        assert "jue 17/12 a las 07:00" in b["frase"] and "J17" in b["frase"], b["frase"]
        assert "55.0 h" in b["frase"] and "1.000.000" in b["frase"], b["frase"]
        json.dumps(r)
    # Encendido sin el colchon del cierre (objetivo 0): cabe, puja como hoy.
    with _Entorno(**{**claves, ENV: "1"}), tempfile.TemporaryDirectory() as d:
        r = _correr(d, ventana=DENTRO)
        assert r["acciones"] == hoy["acciones"] and r["motivo"] == "EJECUTADA", r
        assert r["no_pisa_el_cierre"]["motivo"] == "DENTRO_CON_CAJA"
        assert r["no_pisa_el_cierre"]["objetivo"] == 0
    # Fuera de la ventana: como hoy.
    with _Entorno(**{**claves, ENV: "1", ENV_COLCHON: "1"}), tempfile.TemporaryDirectory() as d:
        r = _correr(d, ventana={**DENTRO, "horas": 79.0, "dentro": False})
        assert r["acciones"] == hoy["acciones"], r
        assert r["no_pisa_el_cierre"]["motivo"] == "FUERA_DE_LA_VENTANA"
    # Sin reloj: no compra y lo dice.
    with _Entorno(**{**claves, ENV: "1", ENV_COLCHON: "1"}), tempfile.TemporaryDirectory() as d:
        r = _correr(d, ventana={"reset": None, "ronda": None, "horas": None, "dentro": None})
        assert r["acciones"] == [] and r["motivo"] == "NO_PISA_EL_CIERRE", r
        assert r["no_pisa_el_cierre"]["motivo"] == "SIN_RELOJ" and \
            r["no_pisa_el_cierre"]["cortada"] is True, r
    # Con el libro de la ronda encendido, la linea apunta el freno.
    with _Entorno(**{**claves, ENV: "1", ENV_COLCHON: "1", R.ENV_LIBRO_DE_LA_RONDA: "1"}), \
            tempfile.TemporaryDirectory() as d:
        r = _correr(d, ventana=DENTRO)
        assert r["libro_de_la_ronda"] is True, r
        fila = json.loads((Path(d) / "libro_de_la_ronda.jsonl").read_text().splitlines()[-1])
        assert {f["id"]: f["freno"] for f in fila["mercado"]}[SUBE] == "NO_PISA_EL_CIERRE"
        assert fila["no_pisa_el_cierre"]["objetivo"] == MILLON, fila


def test_correr_encendido_con_el_reloj_de_verdad():
    """Sin parchear la ventana: `correr` la saca del calendario de los
    chollos (el de la prueba) y del reset de `la_rotacion`."""
    claves = {**LIMPIO, "BORDALAS_LA_RONDA_DE_LA_MANANA": "1", R.ENV_CARTERA: "1",
              ENV: "1", ENV_COLCHON: "1"}
    with _Entorno(**claves), tempfile.TemporaryDirectory() as d:
        r = _correr(d)
        b = r["no_pisa_el_cierre"]
        # Mie 16/12 10:10: el reset del jue 17/12, a 55 h de la J17.
        assert (b["reset"], b["horas"], b["dentro"], b["ronda"]["jornada"]) == \
            ("2026-12-17T06:00:00+00:00", 55.0, True, 17), b
        assert r["acciones"] == [] and b["motivo"] == "FRENADA", r


def test_el_resumen():
    r = R.el_resumen_de_no_pisar({**DENTRO, "objetivo": MILLON, "caja": 78_649,
                                  "frenadas": [{"player_id": 1, "puja": 5, "caja_tras": -3},
                                               {"player_id": 2, "puja": 9, "caja_tras": -7}]})
    assert r["motivo"] == "FRENADA" and "2 jugadores" in r["frase"] and "-7" in r["frase"], r
    r = R.el_resumen_de_no_pisar({**DENTRO, "objetivo": 0, "frenadas": [
        {"player_id": 1, "puja": 5, "caja_tras": None}]})
    assert "1 jugador:" in r["frase"] and "sin saldo" in r["frase"], r
    assert R.el_resumen_de_no_pisar({**DENTRO, "dentro": False})["motivo"] == "FUERA_DE_LA_VENTANA"
    assert R.el_resumen_de_no_pisar({"dentro": None})["motivo"] == "SIN_RELOJ"
    for basura in (None, "x", 5, [], {"reset": "x", "ronda": "y", "frenadas": "z", "dentro": True}):
        r = R.el_resumen_de_no_pisar(basura)
        assert isinstance(r, dict) and r["activa"] is True and r["motivo"], (basura, r)
        json.dumps(r)


def test_la_repeticion_hacia_atras():
    """`scripts/la_ronda_no_pisa_el_cierre.py`: Ciss (lun 14/12, el reset del
    mar a 103 h) igual; Ruibal frenado con los dos objetivos; CUMPLE. Si la
    caja hubiera dado para Ruibal con el millon, NO CUMPLE. Ciss sale en
    `a_credito_fuera`: lo que esto deja pasar (la venta de Cabrera)."""
    from scripts import la_ronda_no_pisa_el_cierre as S

    pujas = [("2026-12-14T06:20:25+00:00", 24326, "Ciss", 2_819_900, "GANADA"),
             ("2026-12-16T06:26:19+00:00", 19141, "Ruibal", 1_429_900, "RETIRADA")]
    bitacora = S.la_bitacora([
        {"at": "2026-12-14T06:20:30+00:00", "balance": -2_227_551, "committed": 0},
        {"at": "2026-12-16T06:26:31+00:00", "balance": -3_347_451, "committed": 0},
        {"at": "basura"}])
    filas = S.repetir(pujas, bitacora, CAL)
    assert [f["por_objetivo"][MILLON]["que"] for f in filas] == ["igual", "FRENA"], filas
    assert [f["por_objetivo"][0]["que"] for f in filas] == ["igual", "FRENA"], filas
    assert filas[1]["por_objetivo"][MILLON]["caja"] == -4_777_351
    assert S.el_criterio(filas) == {"frena_a_ruibal": True, "sin_foto": 0, "cumple": True}
    rica = S.la_bitacora([{"at": "2026-12-16T06:26:31+00:00", "balance": 9_000_000,
                           "committed": 0}])
    assert S.el_criterio(S.repetir(pujas[1:], rica, CAL))["cumple"] is False
    # A credito fuera de la ventana: Ciss (caja -5.047.451, reset a 103 h)
    # pasa igual y la lista lo dice; Ruibal (dentro) no esta. Con la caja
    # rica, nada a credito. Con basura, lista vacia.
    assert [f["id"] for f in S.a_credito_fuera(filas)] == [24326], filas
    assert filas[0]["por_objetivo"][MILLON]["caja"] == -5_047_451
    assert [f["id"] for f in S.a_credito_fuera(filas, objetivo=0)] == [24326]
    assert S.a_credito_fuera(S.repetir(pujas[:1], S.la_bitacora([
        {"at": "2026-12-14T06:20:30+00:00", "balance": 9_000_000, "committed": 0}]),
        CAL)) == []
    sin_foto = S.repetir(pujas[:1], S.la_bitacora([]), CAL)
    assert sin_foto[0]["por_objetivo"][MILLON]["caja"] is None
    assert S.a_credito_fuera(sin_foto) == []
    # SIN FOTO (26/12/2026): dentro de la ventana y sin la linea de la
    # bitacora de su vuelta no es FRENA (antes lo era, sin avisar): se
    # dice aparte y no cuenta en el criterio. Ruibal sin foto: NO CUMPLE
    # (no se puede afirmar). Ciss (fuera) sigue «igual».
    sin_foto = S.repetir(pujas, S.la_bitacora([]), CAL)
    assert [f["por_objetivo"][MILLON]["que"] for f in sin_foto] == ["igual", "SIN_FOTO"]
    assert [f["por_objetivo"][0]["que"] for f in sin_foto] == ["igual", "SIN_FOTO"]
    assert sin_foto[1]["por_objetivo"][MILLON]["luego"] is None
    assert S.el_criterio(sin_foto) == {"frena_a_ruibal": False, "sin_foto": 1, "cumple": False}
    # Otra puja dentro sin foto (mie 16/12 09:00, 1,5 h despues de la ultima
    # linea): SIN_FOTO, y Ruibal, con la suya, sigue frenado: CUMPLE, con
    # una sin foto dicha.
    otra = ("2026-12-16T08:00:00+00:00", 1, "Otra", 500_000, "?")
    filas = S.repetir(pujas + [otra], bitacora, CAL)
    assert [f["por_objetivo"][MILLON]["que"] for f in filas] == ["igual", "FRENA", "SIN_FOTO"]
    assert S.el_criterio(filas) == {"frena_a_ruibal": True, "sin_foto": 1, "cumple": True}
    for basura in (None, [], ["x"], [{"ventana": "y"}], [{"ventana": {"dentro": False}}]):
        assert S.a_credito_fuera(basura) == [], basura
    # Las pujas del libro de la ronda: las filas con freno PUJA.
    filas_del_libro = [{"at": "2026-12-16T06:26:19+00:00", "mercado": [
        {"id": 19141, "freno": "PUJA", "puja": 1_429_900}, {"id": 1, "freno": "NO_SUBE"}]},
        {"at": "x", "mercado": "y"}, "basura"]
    assert S.las_pujas_del_libro(filas_del_libro) == [
        ("2026-12-16T06:26:19+00:00", 19141, "19141", 1_429_900, "?")]


# ------------------------------------------------------------------
# 9. LO DE ESTA VUELTA (segunda revision, 17/12/2026)
# ------------------------------------------------------------------

def test_lo_pujado_antes_de_la_ronda():
    hechas = {"hechas": [
        {"accion": "PUJAR", "player_id": 1, "importe": 1_400_000, "exito": True},
        {"accion": "PUJAR", "player_id": 2, "importe": 900_000, "exito": False},
        {"accion": "PUJAR", "player_id": 3, "importe": 500_000, "enviada": True,
         "sustituye": {"amount": 200_000}},
        {"accion": "CANCELAR_PUJA", "player_id": 4, "exito": True}]}
    todo = dict(subasta={"sent": [{"amount": 700_000, "sent": True},
                                  {"amount": 50_000, "sent": False}, "x"]},
                buy={"writes_biwenger": True,
                     "execution": {"sent": True, "success": True, "amount": 300_000}},
                carril={"bids": [{"sent": True, "amount": 100_000}]},
                orden={"hechas": [{"accion": "PUJAR", "importe": 2_000_000, "exito": True}]},
                chollos=hechas)
    # Apagado, nada: la llamada de siempre.
    for v in (None, "", "0", "no"):
        with _Entorno(**{**LIMPIO, ENV: v}):
            assert R.lo_pujado_antes_de_la_ronda(**todo) == {}, v
    with _Entorno(**{**LIMPIO, ENV: "1"}):
        # Los chollos: 1,4 M (exito) + 300.000 (500.000 que sustituye a
        # 200.000); el que fallo no. La cesta 700.000, el BUY 300.000, el
        # carril 100.000. La orden aparte: 2 M.
        # (La cesta sin jugador legible, entera en `otros`.)
        assert R.lo_pujado_antes_de_la_ronda(**todo) == {"lo_pujado_antes": {
            "orden": 2_000_000, "otros": 700_000 + 300_000 + 100_000 + 1_700_000, "cesta": {}}}
        assert R.lo_pujado_antes_de_la_ronda() == {"lo_pujado_antes": {
            "orden": 0, "otros": 0, "cesta": {}}}
        # El BUY que no escribio no cuenta.
        assert R.lo_pujado_antes_de_la_ronda(buy={"writes_biwenger": False, "execution": {
            "sent": True, "amount": 9}}) == {"lo_pujado_antes": {"orden": 0, "otros": 0, "cesta": {}}}
        for basura in ("x", 5, [1], {"sent": "x", "hechas": 7, "bids": None},
                       {"sent": 5, "bids": "x", "failed": [None, {"id": "x", "error": 1}]}):
            r = R.lo_pujado_antes_de_la_ronda(subasta=basura, buy=basura, carril=basura,
                                              orden=basura, chollos=basura)
            assert r == {"lo_pujado_antes": {"orden": 0, "otros": 0, "cesta": {}}}, (basura, r)
        # LA CESTA POR JUGADOR (tercera mirada, 18/12/2026): lo que salio
        # (`sent`) y lo que revento al mandarse (`failed` con `error`, con el
        # importe del plan: un timeout despues del POST pudo entrar). El que
        # no se mando (el ensayo) no; el que fallo sin error o sin estar en el
        # plan, tampoco. Por jugador, la mayor.
        cesta = {"bids": [{"id": 1, "bid": 400_000}, {"id": 2, "bid": 900_000},
                          {"id": 3, "bid": 50_000}, {"id": 4, "bid": 70_000}],
                 "sent": [{"id": 1, "amount": 400_000, "sent": True},
                          {"id": 1, "amount": 350_000, "sent": True},
                          {"id": 3, "amount": 50_000, "sent": False}],
                 "failed": [{"id": 2, "error": "ReadTimeout: x"}, {"id": 4},
                            {"id": 5, "error": "ReadTimeout: x"}]}
        assert R.lo_pujado_antes_de_la_ronda(subasta=cesta) == {"lo_pujado_antes": {
            "orden": 0, "otros": 0, "cesta": {1: 400_000, 2: 900_000}}}
        # El caso de la revision: antes, el timeout de la cesta contaba 0 y el
        # de los chollos entero.
        assert R.lo_pujado_antes_de_la_ronda(subasta={
            "bids": [{"id": 1, "bid": 900_000}], "sent": [],
            "failed": [{"id": 1, "error": "ReadTimeout"}]})["lo_pujado_antes"]["cesta"] == \
            {1: 900_000}
        assert R.lo_pujado_antes_de_la_ronda(chollos={"hechas": [
            {"accion": "PUJAR", "player_id": 1, "importe": 900_000, "error": "ReadTimeout"}]}
        )["lo_pujado_antes"]["otros"] == 900_000
    # La orden una sola vez: con LA CAJA VE LA ORDEN ya va en las pujas vivas.
    assert R._lo_de_antes({"orden": 2_000_000, "otros": 300_000}, False) == 2_300_000
    assert R._lo_de_antes({"orden": 2_000_000, "otros": 300_000}, True) == 300_000
    for basura in (None, "x", {"orden": "x", "otros": -5}, {"otros": object()}):
        assert R._lo_de_antes(basura, False) == 0, basura
    # La cesta y el motor viejo (tercera mirada): de cada jugador, solo lo que
    # pasa de su puja viva.
    cesta = {"orden": 0, "otros": 300_000, "cesta": {1: 400_000}}
    assert R._lo_de_antes(cesta, False) == 700_000
    assert R._lo_de_antes(cesta, False, {}) == 700_000
    assert R._lo_de_antes(cesta, False, {1: {"amount": 400_000}}) == 300_000   # en la foto
    assert R._lo_de_antes(cesta, False, {1: {"amount": 300_000}}) == 400_000   # la sube
    assert R._lo_de_antes(cesta, False, {1: {"amount": 900_000}}) == 300_000
    assert R._lo_de_antes(cesta, False, {2: {"amount": 400_000}}) == 700_000   # otro jugador
    assert R._lo_de_antes(None, False, {}, del_motor_viejo={9: 1_000_000}) == 1_000_000
    assert R._lo_de_antes(cesta, False, {}, del_motor_viejo={1: 500_000}) == 800_000  # la mayor
    assert R._lo_de_antes(cesta, False, {9: {"amount": 1_000_000}},
                          del_motor_viejo={9: 1_000_000}) == 700_000
    # Con basura en la cesta o en las vivas, lo demas cuenta igual.
    for mala in ({"x": 5, None: 3, 1: "y"}, "x", [1], 7):
        assert R._lo_de_antes({"orden": 0, "otros": 300_000, "cesta": mala}, False,
                              {1: "x"}) == 300_000, mala
    assert R._lo_de_antes(cesta, False, "x", del_motor_viejo="y") == 700_000
    # La puja del motor viejo: la foto de `post_action`, lo que no esta en la
    # de la ronda o esta mas alto.
    antes = _foto(3_000_000)
    antes["market"]["offers"] = [_nuestra(5, 999, 200_000)]
    despues = _foto(3_000_000)
    despues["market"]["offers"] = [_nuestra(5, 999, 200_000), _nuestra(6, 998, 1_000_000),
                                   {**_nuestra(7, 997, 9_000_000), "status": "accepted"}]
    vivas = {999: {"amount": 200_000, "offer_id": 5}}
    assert R._lo_del_motor_viejo({"snapshot": antes, "post_action": {"snapshot": despues}},
                                 YO, vivas) == {998: 1_000_000}
    despues["market"]["offers"][0] = _nuestra(5, 999, 260_000)
    assert R._lo_del_motor_viejo({"snapshot": antes, "post_action": {"snapshot": despues}},
                                 YO, vivas) == {999: 260_000, 998: 1_000_000}
    for basura in (None, "x", {"post_action": None}, {"post_action": {"snapshot": "x"}},
                   {"post_action": {"snapshot": {"market": 5}}}):
        assert R._lo_del_motor_viejo(basura, YO, vivas) == {}, basura
    assert R._lo_del_motor_viejo({"post_action": {"snapshot": despues}}, None, vivas) == {}


def test_correr_cuenta_lo_pujado_antes():
    """El caso rehecho de las 04:50 del jue 17/12, en pequeño: saldo 3 M, la ronda
    puja 1.569.900 por SUBE. Sola, la caja queda en 1.430.100 >= 1 M y puja.
    Si los chollos ya pujaron 1,4 M en esta vuelta, quedaria en 30.100: no."""
    claves = {**LIMPIO, "BORDALAS_LA_RONDA_DE_LA_MANANA": "1", R.ENV_CARTERA: "1",
              ENV: "1", ENV_COLCHON: "1"}
    with _Entorno(**claves), tempfile.TemporaryDirectory() as d:
        r = _correr(d, saldo=3_000_000, ventana=DENTRO)
        assert list(_pujas(r["acciones"])) == [SUBE], r
        assert r["no_pisa_el_cierre"]["pujado_antes"] == 0
    with _Entorno(**claves), tempfile.TemporaryDirectory() as d:
        r = _correr(d, saldo=3_000_000, ventana=DENTRO,
                    lo_pujado_antes={"orden": 0, "otros": 1_400_000})
        assert r["acciones"] == [] and r["motivo"] == "NO_PISA_EL_CIERRE", r
        assert _Escritor.llamadas == []
        b = r["no_pisa_el_cierre"]
        assert (b["motivo"], b["caja"], b["pujado_antes"]) == ("FRENADA", 1_600_000, 1_400_000), b
        assert b["frenadas"][0]["caja_tras"] == 30_100, b
    # La orden sin LA CAJA VE LA ORDEN: cuenta aqui.
    with _Entorno(**claves), tempfile.TemporaryDirectory() as d:
        r = _correr(d, saldo=3_000_000, ventana=DENTRO,
                    de_esta_vuelta=[],
                    lo_pujado_antes={"orden": 1_400_000, "otros": 0})
        assert r["acciones"] == [] and r["no_pisa_el_cierre"]["caja"] == 1_600_000, r
    # Con LA CAJA VE LA ORDEN la puja de la orden ya va en las pujas vivas: no
    # se cuenta dos veces (caja 3 M - 1,4 M una vez).
    from src.actions import la_caja_ve_la_orden as V
    orden = [{"accion": "PUJAR", "player_id": 4_242, "importe": 1_400_000,
              "exito": True, "enviada": True}]
    with _Entorno(**{**claves, "BORDALAS_LA_CAJA_VE_LA_ORDEN": "1"}), \
            tempfile.TemporaryDirectory() as d:
        assert V.activa() is True
        r = _correr(d, saldo=3_000_000, ventana=DENTRO,
                    de_esta_vuelta=orden,
                    lo_pujado_antes={"orden": 1_400_000, "otros": 0})
        assert r["la_caja_ve_la_orden"]["pujas"] == {"4242": 1_400_000}, r
        b = r["no_pisa_el_cierre"]
        assert (b["caja"], b["pujado_antes"]) == (1_600_000, 0), b
    # Apagado, aunque llegue, ni se mira.
    with _Entorno(**{**claves, ENV: None}), tempfile.TemporaryDirectory() as d:
        r = _correr(d, saldo=3_000_000, ventana=DENTRO,
                    lo_pujado_antes={"orden": 0, "otros": 9_000_000})
        assert list(_pujas(r["acciones"])) == [SUBE] and "no_pisa_el_cierre" not in r, r


def test_v10_pasa_lo_pujado_antes_solo_con_el_interruptor():
    from src.analysis import test_la_caja_ve_la_orden_v1 as C

    vistos = []
    real = R.lo_pujado_antes_de_la_ronda

    def _espia(**k):
        vistos.append(k)
        return real(**k)

    try:
        R.lo_pujado_antes_de_la_ronda = _espia
        with C._Entorno():
            assert C._la_vuelta_de_v10() == {}, "quitado: la llamada de siempre"
        with C._Entorno(**{ENV: "1"}):
            recibido = C._la_vuelta_de_v10()
        # La orden pujo PUJA por Pepelu; la cesta, el carril y los chollos,
        # nada; el BUY no escribio.
        assert recibido == {"lo_pujado_antes": {"orden": C.PUJA, "otros": 0, "cesta": {}}}, \
            recibido
        k = vistos[-1]
        assert k["buy"] is None and k["subasta"] == {"sent": []}, k
        assert k["carril"] == {"bids": []} and k["chollos"]["hechas"] == [], k
        assert k["orden"]["hechas"] == C.HECHAS_DE_LA_ORDEN, k
        # Con LA CAJA VE LA ORDEN tambien: las dos cosas (la ronda no cuenta
        # la orden dos veces, prueba de arriba).
        with C._Entorno(**{ENV: "1", C.ENV: "1"}):
            recibido = C._la_vuelta_de_v10()
        assert set(recibido) == {"lo_pujado_antes", "de_esta_vuelta"}, recibido
        # Si revienta, la llamada de siempre.
        R.lo_pujado_antes_de_la_ronda = lambda **k: 1 / 0
        with C._Entorno(**{ENV: "1"}):
            assert C._la_vuelta_de_v10() == {}
        for basura in ("basura", {"x": 1}, {"de_esta_vuelta": 5}):
            R.lo_pujado_antes_de_la_ronda = lambda b=basura, **k: b
            with C._Entorno(**{ENV: "1"}):
                assert C._la_vuelta_de_v10() == {}, basura
    finally:
        R.lo_pujado_antes_de_la_ronda = real


# ------------------------------------------------------------------
# 11. LA CESTA Y EL MOTOR VIEJO (tercera mirada, 18/12/2026)
# ------------------------------------------------------------------

CESTA_PID, CESTA = 888_001, 400_000


def test_correr_no_cuenta_dos_veces_la_cesta_ni_olvida_el_motor_viejo():
    """Saldo 3 M y la ronda quiere SUBE a 1.569.900 dentro de las 64 h. Si la
    cesta del reset pujo 400.000 en la vuelta, la caja de verdad queda en
    3.000.000 - 400.000 - 1.569.900 = 1.030.100 >= 1 M: puja, con el colchon
    de la subasta o sin el. Si el motor viejo pujo 1.000.000, 430.100: no."""
    claves = {**LIMPIO, "BORDALAS_LA_RONDA_DE_LA_MANANA": "1", R.ENV_CARTERA: "1",
              ENV: "1", ENV_COLCHON: "1"}
    puja = {"id": CESTA_PID, "bid": CESTA, "name": "cesta"}
    subasta = {"bids": [puja], "sent": [{"id": CESTA_PID, "amount": CESTA, "sent": True}],
               "failed": []}
    from src.actions.la_orden_del_gestor import leer_la_foto
    import src.v10_full_autonomous_live as V
    for colchon in ("1", None):
        with _Entorno(**{**claves, "BORDALAS_LA_SUBASTA_EN_EL_COLCHON": colchon}), \
                tempfile.TemporaryDirectory() as d:
            # Lo que hace `_pujar_en_el_reset` despues de mandar la cesta: con
            # el colchon de la subasta, la deja en la foto de la vuelta.
            cycle = {"snapshot": _foto(3_000_000)}
            V._reservar_lo_pujado(cycle, {"bids": [puja]},
                                  [(puja, {"sent": True, "success": True, "http_status": 200},
                                    None)])
            en_la_foto = leer_la_foto(cycle["snapshot"], YO)["nuestras_pujas"]
            assert (CESTA_PID in en_la_foto) is (colchon == "1"), (colchon, en_la_foto)
            antes = R.lo_pujado_antes_de_la_ronda(subasta=subasta)
            r = _correr(d, ventana=DENTRO, cycle=cycle, **antes)
            b = r["no_pisa_el_cierre"]
            # La cesta una vez: en las vivas (con el colchon) o en lo de antes
            # (`caja` ya lleva descontado `pujado_antes`).
            assert b["caja"] == 2_600_000, (colchon, b)
            assert _pujas(r["acciones"]) == {SUBE: 1_569_900}, (colchon, r)
            assert b["pujado_antes"] == (0 if colchon else CESTA), (colchon, b)
            assert b["motivo"] == "DENTRO_CON_CAJA" and not b["frenadas"], b
            assert antes == {"lo_pujado_antes": {"orden": 0, "otros": 0,
                                                 "cesta": {CESTA_PID: CESTA}}}, antes
    # El motor viejo pujo 1 M en `run_cycle`: esta en la foto de `post_action`,
    # no en la de la vuelta. Cuenta, y la ronda no puja (430.100 < 1 M).
    with _Entorno(**claves), tempfile.TemporaryDirectory() as d:
        pre = _foto(3_000_000)
        post = _foto(3_000_000)
        post["market"]["offers"] = [_nuestra(5, 999, 1_000_000)]
        cycle = {"snapshot": pre, "post_action": {"snapshot": post}}
        r = _correr(d, ventana=DENTRO, cycle=cycle,
                    **R.lo_pujado_antes_de_la_ronda(subasta={"sent": []}))
        assert r["acciones"] == [] and r["motivo"] == "NO_PISA_EL_CIERRE", r
        assert _Escritor.llamadas == []
        b = r["no_pisa_el_cierre"]
        assert (b["caja"], b["pujado_antes"]) == (2_000_000, 1_000_000), b
        assert b["frenadas"][0]["caja_tras"] == 430_100, b
    # Si la puja del motor viejo ya estaba en la foto de la vuelta (la misma
    # en las dos), no se cuenta dos veces.
    with _Entorno(**claves), tempfile.TemporaryDirectory() as d:
        pre = _foto(3_000_000)
        pre["market"]["offers"] = [_nuestra(5, 999, 400_000)]
        post = _foto(3_000_000)
        post["market"]["offers"] = [_nuestra(5, 999, 400_000)]
        r = _correr(d, ventana=DENTRO, cycle={"snapshot": pre, "post_action": {"snapshot": post}},
                    **R.lo_pujado_antes_de_la_ronda())
        b = r["no_pisa_el_cierre"]
        assert (b["caja"], b["pujado_antes"]) == (2_600_000, 0), b
        assert _pujas(r["acciones"]) == {SUBE: 1_569_900}, r
    # Apagado, ni se mira: la puja de siempre.
    with _Entorno(**{**claves, ENV: None}), tempfile.TemporaryDirectory() as d:
        post = _foto(3_000_000)
        post["market"]["offers"] = [_nuestra(5, 999, 9_000_000)]
        r = _correr(d, ventana=DENTRO,
                    cycle={"snapshot": _foto(3_000_000), "post_action": {"snapshot": post}})
        assert _pujas(r["acciones"]) == {SUBE: 1_569_900} and "no_pisa_el_cierre" not in r, r


# ------------------------------------------------------------------
# 10. EL RESUMEN CON UN CORTE PREVIO (segunda revision, 17/12/2026)
# ------------------------------------------------------------------

def test_el_resumen_con_un_corte_previo():
    # Vie 18/12 08:00, a 30 h de la J17: CERCA_DE_LA_JORNADA antes de mirar
    # la caja del cierre. Antes el resumen decia DENTRO_CON_CAJA.
    for dentro in (True, None):
        no_pisa = {**DENTRO, "dentro": dentro, "objetivo": MILLON}
        t = {}
        a = _decidir(no_pisa, horas_jornada=30, traza=t)
        assert t["corte"] == "CERCA_DE_LA_JORNADA" and _pujas(a) == {}, t
        assert no_pisa["corte_previo"] == "CERCA_DE_LA_JORNADA" and "mirada" not in no_pisa
        r = R.el_resumen_de_no_pisar(no_pisa)
        assert r["motivo"] == "CORTE_PREVIO" and r["corte"] == "CERCA_DE_LA_JORNADA", r
        assert "CERCA_DE_LA_JORNADA" in r["frase"] and "1.000.000" not in r["frase"], r
    # Sin hueco, igual.
    no_pisa = {**DENTRO, "objetivo": MILLON}
    _decidir(no_pisa, cartera=True, plantilla=set(range(50, 50 + R.MAXIMO_EN_PLANTILLA)))
    assert R.el_resumen_de_no_pisar(no_pisa)["motivo"] == "CORTE_PREVIO", no_pisa
    # Mirada la caja, lo de antes: el corte sin reloj es SIN_RELOJ, no previo.
    no_pisa = {**DENTRO, "dentro": None, "objetivo": MILLON}
    _decidir(no_pisa)
    assert no_pisa["mirada"] is True and "corte_previo" not in no_pisa, no_pisa
    assert R.el_resumen_de_no_pisar(no_pisa)["motivo"] == "SIN_RELOJ"
    no_pisa = {**DENTRO, "objetivo": 0}
    _decidir(no_pisa)
    assert R.el_resumen_de_no_pisar(no_pisa)["motivo"] == "DENTRO_CON_CAJA"
    # Apagado (None), `decidir` no anota nada en ningun sitio.
    assert _decidir(None, horas_jornada=30) == _decidir(horas_jornada=30)


# ------------------------------------------------------------------
# 8. CON BASURA NO LANZA
# ------------------------------------------------------------------

def test_con_basura_no_lanza():
    for basura in ({"dentro": True, "objetivo": MILLON, "frenadas": "x"},
                   {"dentro": True}, {}, {"dentro": True, "objetivo": object()}):
        a = _decidir(dict(basura) if isinstance(basura, dict) else basura,
                     traza={}, saldo=2_500_000)
        assert isinstance(a, list), basura
    assert R.la_ventana_del_cierre(_utc(2026, 12, 16, 6, 0), {"matchdays": [{"matches": "x"}]}
                                   )["dentro"] is None
    assert R.la_ventana_del_cierre(datetime(2026, 12, 16, 6, 26), CAL)["horas"] == 55.0


# ------------------------------------------------------------------
# 12. LO FRENADO SE APUNTA (revision del 26/12/2026)
# ------------------------------------------------------------------

def test_lo_frenado_se_apunta_en_el_libro():
    """`apuntar_la_ronda`: escribe la primera vuelta del dia de mercado, la
    que puja y, desde el 26/12, la que frena NO_PISA_EL_CIERRE. Con otro
    freno (o con basura), las demas vueltas del dia no: lo de siempre."""
    ahora = _utc(2026, 12, 30, 7, 15)          # mie 30/12 08:15 de Madrid
    luego = ahora + timedelta(hours=1)

    def _traza(freno):
        return {"corte": None, "mercado": [{"id": 1, "freno": freno, "puja": 909_000},
                                           {"id": 2, "freno": "NO_SUBE"}]}

    pujar = [{"accion": "PUJAR", "player_id": 1, "importe": 909_000}]
    with tempfile.TemporaryDirectory() as d:
        ruta = Path(d) / "libro_de_la_ronda.jsonl"
        assert R.apuntar_la_ronda(_traza("SOLO_CON_CAJA"), [], ahora, ruta=ruta) is True
        for freno in ("SOLO_CON_CAJA", "HUCHA", "COLCHON", "CANDIDATO"):
            assert R.apuntar_la_ronda(_traza(freno), [], luego, ruta=ruta) is False, freno
        for basura in ({"mercado": "x"}, {"mercado": [None, 5, "NO_PISA_EL_CIERRE"]},
                       {"mercado": None}, {}):
            assert R.apuntar_la_ronda(basura, [], luego, ruta=ruta) is False, basura
        assert R.apuntar_la_ronda(_traza("NO_PISA_EL_CIERRE"), [], luego, ruta=ruta) is True
        assert R.apuntar_la_ronda(_traza("NO_PISA_EL_CIERRE"), [], luego + timedelta(hours=1),
                                  ruta=ruta) is True
        assert R.apuntar_la_ronda(_traza("PUJA"), pujar, luego, ruta=ruta) is True
        filas = [json.loads(x) for x in ruta.read_text().splitlines()]
        assert [f["puja"] for f in filas] == [False, False, False, True], filas
        assert [f["mercado"][0]["freno"] for f in filas] == \
            ["SOLO_CON_CAJA", "NO_PISA_EL_CIERRE", "NO_PISA_EL_CIERRE", "PUJA"], filas
        # Con un `mercado` que no se puede recorrer, la primera del dia se
        # apunta igual (como antes).
        assert R.apuntar_la_ronda({"mercado": 5}, [], ahora, ruta=Path(d) / "otro.jsonl") is True
    # Por `correr`, encendido: dos vueltas del mismo dia, las dos frenadas,
    # dos lineas (antes, solo la primera).
    claves = {**LIMPIO, "BORDALAS_LA_RONDA_DE_LA_MANANA": "1", R.ENV_CARTERA: "1",
              ENV: "1", ENV_COLCHON: "1", R.ENV_LIBRO_DE_LA_RONDA: "1"}
    with _Entorno(**claves), tempfile.TemporaryDirectory() as d:
        for vuelta in (1, 2):
            r = _correr(d, ventana=DENTRO)
            assert r["motivo"] == "NO_PISA_EL_CIERRE" and r["libro_de_la_ronda"] is True, \
                (vuelta, r)
        lineas = (Path(d) / "libro_de_la_ronda.jsonl").read_text().splitlines()
        assert len(lineas) == 2, lineas


# ------------------------------------------------------------------
# 13. LA J18, LO QUE NO CUBRE (revision del 26/12/2026)
# ------------------------------------------------------------------

# La J18 de verdad: sab 02/01 14:00 - lun 04/01 21:00 (horas de Madrid).
CAL_J18 = {"matchdays": [_partidos(18, *(f"2027-01-0{d}T{h}:00+01:00" for d, h in (
    ("2", "14:00"), ("2", "16:15"), ("2", "18:30"), ("2", "21:00"),
    ("3", "14:00"), ("3", "16:15"), ("3", "18:30"), ("3", "21:00"),
    ("4", "19:00"), ("4", "21:00"))))]}


def test_la_j18_lo_que_no_cubre():
    """Lo que puja la ronda el mar 29/12 se resuelve en el reset del mie
    30/12 07:00, a 79 h: fuera de la ventana, pasa a credito con la caja que
    sea (LO QUE NO CUBRE, en la nota de la pieza). La primera que frena es
    la de despues de ese reset (se resuelve el 31/12, a 55 h). Si un dia se
    pide la caja tambien a esa (88 h), esta prueba cambia con esa pieza."""
    for ahora in (_utc(2026, 12, 29, 6, 15), _utc(2026, 12, 30, 3, 50)):
        v = _ventana(ahora, CAL_J18)
        assert (v["reset"], v["horas"], v["dentro"]) == \
            ("2026-12-30T06:00:00+00:00", 79.0, False), (ahora, v)
        assert v["ronda"]["jornada"] == 18, v
    v = _ventana(_utc(2026, 12, 30, 6, 15), CAL_J18)
    assert (v["reset"], v["horas"], v["dentro"]) == ("2026-12-31T06:00:00+00:00", 55.0, True), v
    # Fuera, con la caja en rojo y el colchon del cierre: lo de siempre.
    fuera = {**_ventana(_utc(2026, 12, 29, 6, 15), CAL_J18), "objetivo": MILLON}
    hoy = _decidir(saldo=-3_000_000)
    assert _pujas(hoy), hoy
    assert _decidir(fuera, saldo=-3_000_000) == hoy and fuera["frenadas"] == []
    # Dentro, la misma caja no puja.
    dentro = {**v, "objetivo": MILLON}
    assert _pujas(_decidir(dentro, saldo=-3_000_000)) == {}, dentro


TESTS = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]


def main() -> None:
    if "--huella" in sys.argv:
        for primas in HUELLA_DE_MAIN:
            with _Entorno(**{**LIMPIO, ENV_PRIMAS: primas}):
                print(f"{tuple(sys.version_info[:2])} primas={primas} {la_huella(R.decidir)}")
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
