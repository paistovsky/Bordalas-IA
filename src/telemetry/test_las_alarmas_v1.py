"""
LAS ALARMAS (05/12/2026, V2): Pepe marca lo que pide criterio.

QUE SE COMPRUEBA

    1. La foto real del sab 05/12 08:12 (recortada en
       `la_foto_de_las_alarmas_0512.json`): Ramon en el once guardado al
       40 % (urgente), Yamal lesionado fuera del once (aviso, desde el
       02/12), Boye y Roberto ok en Biwenger sin alarma (solo FF los da
       tocados), 12 sanos de 13 y la porteria sin recambio, la puja viva por
       Barrios (ok) sin alarma, la caja sin alarma a 84 h del Rayo-Athletic,
       y ningun portero del mercado cumple el criterio aunque todos hubieran
       hecho 9 puntos en cada partido.
    2. La caja de esa foto a menos de 64 h: el plazo es la fase de la J8
       (rollingLockout) y, pasada, el primer partido de la J16; el borde de
       las 64 h y el colchon de 1 M.
    3. Casos fabricados: el hueco (lesionado, sancionado, FF <= 10 %,
       vendido, once de 10), el tocado dentro y fuera del once, la puja
       por un tocado, el criterio del hito 2 (portero por las dos vias,
       precio, FF, parte, 4 jugados; medio; defensa y delantero solo sin
       recambio), la plantilla corta, el once justo y la linea sin recambio.
    4. `desde`: del parte, del catalogo y heredado de la foto anterior.
    5. Nunca lanza, con cualquier basura.
    6. El interruptor: apagado, `dashboard_state` no añade nada ni lee la
       foto anterior; encendido, publica el parte. La cadena hasta INICIO
       (normalizador, AlarmasPanel arriba del todo, que no pinta nada sin
       alarmas), la frase de QUE_HACE y el registro en la verja.
    7. `scripts/las_alarmas.py` lee, imprime texto y JSON, y sale con 2 si
       no hay status.

    No lee `data/`, no sale a la red y no mira el reloj: la hora se pasa.
"""

from __future__ import annotations

import contextlib
import copy
import io
import json
import os
import sys
import tempfile
import time
from pathlib import Path

RAIZ = Path(__file__).parents[2]
sys.path.insert(0, str(RAIZ))

from src.telemetry import las_alarmas as A                    # noqa: E402

FOTO = json.loads((Path(__file__).parent / "la_foto_de_las_alarmas_0512.json").read_text(encoding="utf-8"))
STATUS_0512 = FOTO["status"]
CALENDARIO_0512 = FOTO["calendario"]

ENV = A.ENV

# Los que podrian tocar lo que mide el panel encendido y no son de esta
# guardia: se quitan en sus vueltas encendidas (doctrina 104). Las
# alarmas no los leen; es blindaje por si algun dia lo hacen.
AJENOS = {
    "BORDALAS_EL_ADELANTO_JP": None,
    "BORDALAS_EL_ONCE_NO_SE_TOCA_EN_JUEGO": None,
    "BORDALAS_LA_VEDA_DEL_APLAZADO": None,
    "BORDALAS_LA_ORDEN_DEL_GESTOR": None,
    "BORDALAS_MODO_SEGURO": None,
}


class _Entorno:
    """Pone (o quita, con None) variables de entorno y las deja como
    estaban."""

    def __init__(self, **valores):
        self.valores = valores
        self.antes = {}

    def __enter__(self):
        for k, v in self.valores.items():
            self.antes[k] = os.environ.get(k)
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        return self

    def __exit__(self, *exc):
        for k, v in self.antes.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        return False


@contextlib.contextmanager
def _en_la_zona(zona):
    """Pone `TZ` y llama a `time.tzset()`; al salir, deja la de antes (como
    test_el_once_se_apunta_despues_v1). Con None, o sin `time.tzset` (no
    esta en Windows: ahi se prueba solo la zona en la que corre), no toca
    nada."""
    if zona is None or not hasattr(time, "tzset"):
        yield
        return
    antes = os.environ.get("TZ")
    os.environ["TZ"] = zona
    time.tzset()
    try:
        yield
    finally:
        if antes is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = antes
        time.tzset()


def _de(parte, tipo=None, jugador_id=None):
    return [a for a in parte["alarmas"]
            if (tipo is None or a["tipo"] == tipo)
            and (jugador_id is None or a["jugador_id"] == jugador_id)]


# ============================================================
# 1. LA FOTO REAL DEL 05/12
# ============================================================

def test_la_foto_real_del_0512():
    p = A.el_parte(STATUS_0512, calendario=CALENDARIO_0512)
    assert p["ok"] and p["at"] == "2026-12-05T08:12+01:00", p["at"]
    for a in p["alarmas"]:
        for k in ("tipo", "gravedad", "jugador_id", "nombre", "texto", "desde"):
            assert k in a, (k, a)
        assert a["gravedad"] in (A.URGENTE, A.AVISO) and a["texto"] and a["desde"]

    # Ramon, en el once guardado (4-4-2) al 40 % para la J16: urgente.
    (ramon,) = _de(p, A.TOCADO, 41411)
    assert ramon["gravedad"] == A.URGENTE and "40 %" in ramon["texto"] and "J16" in ramon["texto"]
    assert ramon["desde"] == "2026-12-05T08:12+01:00"

    # Yamal, lesionado y fuera del once: aviso, desde el parte del 02/12.
    (yamal,) = _de(p, A.TOCADO, 26271)
    assert yamal["gravedad"] == A.AVISO and "lesionado" in yamal["texto"]
    assert yamal["desde"] == "2026-12-02"

    # Boye y Roberto: ok en Biwenger (FF los da DUDA y TOCADO). Boye al 50 %
    # no es «menos de 50». Ninguna alarma suya.
    for pid in (12494, 35678):
        assert not [a for a in p["alarmas"] if a["jugador_id"] == pid], pid

    # Ni huecos, ni pujas por tocados (Barrios esta ok), ni caja (84 h), ni
    # candidatos.
    for tipo in (A.HUECO, A.PUJA, A.CAJA, A.CANDIDATO):
        assert not _de(p, tipo), tipo

    # 12 sanos de 13 y la porteria sin recambio (solo Remiro).
    (corta,) = _de(p, A.CORTA)
    assert corta["gravedad"] == A.AVISO and corta["datos"]["sanos"] == 12
    assert corta["datos"]["fichas"] == 13 and not corta["datos"]["once_justo"]
    lineas = _de(p, A.LINEA)
    assert [a["datos"]["linea"] for a in lineas] == ["portero"] and "Remiro" in lineas[0]["texto"]

    assert p["urgentes"] == 1 and p["avisos"] == 3 and p["n"] == 4
    assert p["alarmas"][0] is ramon

    # Sin `fitness` en la foto se dice.
    assert any("fitness" in nota for nota in p["sin_mirar"]), p["sin_mirar"]


def test_la_foto_real_sin_portero_en_el_mercado():
    """Ni con 9 puntos en cada uno de sus ultimos partidos: el unico
    portero del mercado (Lunin) va al 5 % de FF, Barrios al 70 %."""
    mercado = A.el_mercado_del_computer(STATUS_0512)
    assert len(mercado) == 20
    porteros = [f for f in mercado if f.get("position") == 1]
    assert [f["name"] for f in porteros] == ["Lunin"]
    catalogo = {str(f["id"]): {"id": f["id"], "status": f.get("status"),
                               "fitness": [9, 9, 9, 9, 9]} for f in mercado}
    p = A.el_parte(STATUS_0512, calendario=CALENDARIO_0512, catalogo=catalogo)
    assert not _de(p, A.CANDIDATO), _de(p, A.CANDIDATO)
    assert not any("fitness" in nota for nota in p["sin_mirar"]), p["sin_mirar"]


def test_las_piezas_del_0512():
    assert A.el_once(STATUS_0512) == {
        "ids": [7003, 12403, 12494, 23840, 28115, 29661, 33839, 35678, 41411, 41418, 42277],
        "formacion": "4-4-2", "fuente": "guardado"}
    assert A.las_pujas_vivas(STATUS_0512) == {29184: 8_759_900}
    assert A.la_caja(STATUS_0512) == {"caja_peor": -2_601_651, "saldo": 6_158_249,
                                      "pujas": 8_759_900}
    assert A.la_jornada(STATUS_0512) == 16
    plazos = A.los_plazos(STATUS_0512, CALENDARIO_0512)
    ahora = A.la_hora_de_la_foto(STATUS_0512)
    futuros = [(p["jornada"], A.cuando(p["inicio"])) for p in plazos if p["inicio"] > ahora][:3]
    assert futuros == [(8, "mié 09/12 20:00"), (16, "vie 11/12 21:00"), (17, "sáb 19/12 14:00")], futuros
    # Sin las fases con control, el Rayo-Athletic no es plazo (E56).
    sin_fases = [p["jornada"] for p in A.los_plazos(STATUS_0512, CALENDARIO_0512, fases_con_control=False)
                 if p["inicio"] > ahora][:2]
    assert sin_fases == [16, 17], sin_fases
    # Sin calendario, el primer partido de `solvency_clock`.
    (solo,) = A.los_plazos(STATUS_0512)
    assert A.cuando(solo["inicio"]) == "vie 11/12 21:00"


# ============================================================
# 2. LA CAJA DE ESA FOTO, A MENOS DE 64 H
# ============================================================

def test_la_caja_del_0512_a_menos_de_64_h():
    # Lun 07/12 05:00: el Rayo-Athletic (fase de la J8) esta a 63 h.
    p = A.el_parte(STATUS_0512, calendario=CALENDARIO_0512, ahora="2026-12-07T05:00:00+01:00")
    (caja,) = _de(p, A.CAJA)
    assert caja["gravedad"] == A.URGENTE
    assert caja["datos"]["plazo"] == "2026-12-09T20:00+01:00" and caja["datos"]["horas"] == 63.0
    assert caja["datos"]["caja_peor"] == -2_601_651 and caja["datos"]["falta"] == 3_601_651
    assert "J8" in caja["texto"] and "-2.601.651 €" in caja["texto"] and "mié 09/12 20:00" in caja["texto"]
    assert p["alarmas"][0] is caja

    # Lun 07/12 04:00: 64 h justas, todavia no.
    p = A.el_parte(STATUS_0512, calendario=CALENDARIO_0512, ahora="2026-12-07T04:00:00+01:00")
    assert not _de(p, A.CAJA)

    # Sin calendario el plazo es el de la J16: a 112 h, nada.
    p = A.el_parte(STATUS_0512, ahora="2026-12-07T05:00:00+01:00")
    assert not _de(p, A.CAJA)

    # Pasado el Rayo-Athletic, la J16 a 48 h.
    p = A.el_parte(STATUS_0512, calendario=CALENDARIO_0512, ahora="2026-12-09T21:00:00+01:00")
    (caja,) = _de(p, A.CAJA)
    assert caja["datos"]["plazo"] == "2026-12-11T21:00+01:00" and caja["datos"]["horas"] == 48.0

    # Con la caja peor en 1 M justo, no hay alarma; un euro menos, si.
    s = copy.deepcopy(STATUS_0512)
    s["solvency_clock"]["effective_balance"] = 1_000_000
    assert not _de(A.el_parte(s, calendario=CALENDARIO_0512, ahora="2026-12-09T21:00:00+01:00"), A.CAJA)
    s["solvency_clock"]["effective_balance"] = 999_999
    assert _de(A.el_parte(s, calendario=CALENDARIO_0512, ahora="2026-12-09T21:00:00+01:00"), A.CAJA)

    # Sin `effective_balance`: saldo menos pujas.
    s = copy.deepcopy(STATUS_0512)
    del s["solvency_clock"]["effective_balance"]
    assert A.la_caja(s)["caja_peor"] == -2_601_651


# ============================================================
# 3. CASOS FABRICADOS
# ============================================================

def _jug(pid, nombre, pos, estado="ok", prob=90.0, **extra):
    return {"id": pid, "name": nombre, "position": pos, "status": estado,
            "starter_probability": prob, "team_name": "Equipo", **extra}


def _plantilla():
    return [
        _jug(1, "Portero Uno", 1), _jug(15, "Portero Dos", 1, prob=0.0),
        _jug(2, "Def Uno", 2), _jug(3, "Def Dos", 2), _jug(4, "Def Tres", 2),
        _jug(5, "Def Cuatro", 2), _jug(6, "Def Cinco", 2, prob=40.0),
        _jug(7, "Med Uno", 3), _jug(8, "Med Dos", 3), _jug(9, "Med Tres", 3),
        _jug(10, "Med Cuatro", 3), _jug(11, "Med Cinco", 3, prob=30.0),
        _jug(12, "Del Uno", 4), _jug(13, "Del Dos", 4), _jug(14, "Del Tres", 4, prob=20.0),
    ]


ONCE = [1, 2, 3, 4, 5, 7, 8, 9, 10, 12, 13]


def _foto(plantilla=None, once=ONCE, saldo=10_000_000, pujas=0, operaciones=(), mercado=(),
          primer_partido="2026-12-11T21:00:00+01:00"):
    return {
        "meta": {"generated_at": "2026-12-05T08:12:43"},
        "summary": {"balance": saldo, "target_matchday": 16},
        "roster": {"players": plantilla if plantilla is not None else _plantilla()},
        "lineup": {"formation": "4-4-2", "starter_board_matchday": 16,
                   "live": {"known": once is not None, "live_formation": "4-4-2",
                            "live_player_ids": list(once or [])}},
        "solvency_clock": {"balance": saldo, "committed_bids": pujas,
                           "effective_balance": saldo - pujas, "first_kickoff": primer_partido},
        "exposure": {"committed_total": pujas, "operations": list(operaciones)},
        "acquisition": {"targets": list(mercado)},
    }


def _con(plantilla, pid, **cambios):
    for f in plantilla:
        if f["id"] == pid:
            f.update(cambios)
    return plantilla


def test_sin_nada_no_hay_alarmas():
    p = A.el_parte(_foto())
    assert p["ok"] and p["n"] == 0 and p["alarmas"] == [], p["alarmas"]
    # Los suplentes por debajo del 50 % no son alarma.
    assert A.el_once(_foto())["fuente"] == "guardado"


def test_el_hueco_en_el_once():
    # Lesionado en el once: hueco urgente, y no ademas «tocado».
    p = A.el_parte(_foto(_con(_plantilla(), 12, status="injured",
                              absence={"detail": "Rotura", "since": "03/12"})))
    (h,) = _de(p, A.HUECO)
    assert h["gravedad"] == A.URGENTE and h["jugador_id"] == 12 and "lesionado: Rotura" in h["texto"]
    assert h["desde"] == "2026-12-03" and not _de(p, A.TOCADO, 12)

    # Sancionado.
    p = A.el_parte(_foto(_con(_plantilla(), 2, status="sanctioned")))
    assert [a["jugador_id"] for a in _de(p, A.HUECO)] == [2]

    # FF al 0 % y al 10 %: no va a jugar. Al 20 %: tocado urgente, no hueco.
    for prob, tipo in ((0.0, A.HUECO), (10.0, A.HUECO), (20.0, A.TOCADO)):
        p = A.el_parte(_foto(_con(_plantilla(), 7, starter_probability=prob)))
        (a,) = _de(p, jugador_id=7)
        assert a["tipo"] == tipo and a["gravedad"] == A.URGENTE, (prob, a)

    # Sin dato de FF (None) no es un 0.
    p = A.el_parte(_foto(_con(_plantilla(), 7, starter_probability=None)))
    assert not _de(p, jugador_id=7)

    # Uno que ya no es nuestro, en el once guardado.
    p = A.el_parte(_foto(once=ONCE[:-1] + [99]))
    (h,) = _de(p, A.HUECO)
    assert h["jugador_id"] == 99 and "ya no es nuestro" in h["texto"]

    # Un once de 10.
    p = A.el_parte(_foto(once=ONCE[:-1]))
    (h,) = _de(p, A.HUECO)
    assert h["clave"] == "hueco_en_el_once:faltan" and "10 jugadores" in h["texto"]


def test_el_tocado():
    # En el once y en duda: urgente.
    p = A.el_parte(_foto(_con(_plantilla(), 12, status="doubt")))
    (a,) = _de(p, A.TOCADO, 12)
    assert a["gravedad"] == A.URGENTE and "en duda" in a["texto"] and "once guardado" in a["texto"]

    # Fuera del once y en duda (o lesionado): aviso.
    for estado in ("doubt", "injured", "sanctioned"):
        p = A.el_parte(_foto(_con(_plantilla(), 14, status=estado)))
        (a,) = _de(p, A.TOCADO, 14)
        assert a["gravedad"] == A.AVISO and "No está en el once" in a["texto"], estado

    # Apercibido (warned) juega: nada.
    assert A.el_parte(_foto(_con(_plantilla(), 12, status="warned")))["n"] == 0

    # El 50 % justo no es «menos de 50»; el 49,9 si.
    assert A.el_parte(_foto(_con(_plantilla(), 12, starter_probability=50.0)))["n"] == 0
    p = A.el_parte(_foto(_con(_plantilla(), 12, starter_probability=49.9)))
    (a,) = _de(p, A.TOCADO, 12)
    assert a["gravedad"] == A.URGENTE and "50 %" in a["texto"] and "J16" in a["texto"]

    # El estado del catalogo (mas reciente) manda sobre el de la foto.
    catalogo = {"data": {"players": {"13": {"id": 13, "status": "doubt", "statusInfo": "Molestias.",
                                            "statusChange": 1796464805}}}}
    p = A.el_parte(_foto(), catalogo=catalogo)
    (a,) = _de(p, A.TOCADO, 13)
    assert "en duda: Molestias" in a["texto"] and a["desde"] == "2026-12-05T11:00+01:00", a

    # Sin once guardado se mira el recomendado.
    s = _foto(_con(_plantilla(), 12, starter_probability=30.0), once=None)
    s["lineup"]["players"] = [{"id": x} for x in ONCE]
    p = A.el_parte(s)
    (a,) = _de(p, A.TOCADO, 12)
    assert "once recomendado" in a["texto"] and a["datos"]["once"] == "recomendado"


def _mercado(*fichas):
    return [{"seller_kind": "COMPUTER", "team": "Rival", **f} for f in fichas]


def test_la_puja_por_un_tocado():
    for estado, hay in (("doubt", True), ("injured", True), ("sanctioned", True),
                        ("raro", True), ("warned", False), ("ok", False)):
        s = _foto(pujas=3_000_000,
                  operaciones=[{"offer_id": 1, "amount": 3_000_000, "player_ids": [50]}],
                  mercado=_mercado({"id": 50, "name": "Fichaje", "position": 3, "status": estado,
                                    "starter_probability": 60.0, "live_bid": 3_000_000,
                                    "has_live_bid": True}))
        p = A.el_parte(s)
        pujas = _de(p, A.PUJA)
        assert bool(pujas) is hay, (estado, pujas)
        if hay:
            assert pujas[0]["gravedad"] == A.URGENTE and "3.000.000 €" in pujas[0]["texto"]
    # Sin puja viva, nada aunque este lesionado.
    s = _foto(mercado=_mercado({"id": 50, "name": "Fichaje", "position": 3, "status": "injured"}))
    assert not _de(A.el_parte(s), A.PUJA)


def _cat(**fitness):
    return {str(pid[1:]): {"id": int(pid[1:]), "fitness": f} for pid, f in fitness.items()}


def test_el_criterio_del_portero():
    base = {"position": 1, "status": "ok", "starter_probability": 90.0, "asking_price": 4_180_000,
            "points": 70, "played": 14}
    mercado = _mercado(
        {**base, "id": 60, "name": "Soria"},                                   # 6,75: si
        {**base, "id": 61, "name": "Caro", "asking_price": 4_600_000},          # precio
        {**base, "id": 62, "name": "Media", "points": 63, "played": 12},         # 5,25 y 4,25: si
        {**base, "id": 63, "name": "Corto", "points": 60, "played": 12},         # 5,0 y 4,25: no
        {**base, "id": 64, "name": "Suplente", "starter_probability": 75.0},     # FF
        {**base, "id": 65, "name": "Tocado", "status": "doubt"},                 # parte
        {**base, "id": 66, "name": "Poco", "points": 90},                        # 2 jugados
        {**base, "id": 67, "name": "Justo"},                                     # 5,25 sin temporada
    )
    catalogo = _cat(p60=[6, None, 7, 8, 6], p61=[6, 7, 8, 6], p62=[4, 5, 4, 4, 9], p63=[4, 5, 4, 4],
                    p64=[9, 9, 9, 9], p65=[9, 9, 9, 9], p66=[6, None, None, "injured", 7],
                    p67=[5, 5, 6, 5])
    p = A.el_parte(_foto(mercado=mercado), catalogo=catalogo)
    candidatos = {a["jugador_id"]: a for a in _de(p, A.CANDIDATO)}
    assert sorted(candidatos) == [60, 62], sorted(candidatos)
    soria = candidatos[60]
    assert soria["gravedad"] == A.URGENTE and soria["datos"]["ultimos"] == [6, 7, 8, 6]
    assert "6,75 pts/partido" in soria["texto"] and "4,18 M" in soria["texto"] and "07:00" in soria["texto"]
    assert "media en la temporada" in candidatos[62]["texto"]
    # «Justo» hace 5,25 en sus ultimos 4 (< 5,3) y 5,0 de temporada: no.
    assert 67 not in candidatos

    # Con puja viva nuestra por el: aviso, y lo dice.
    s = _foto(mercado=[{**m, "live_bid": 4_200_000} if m["id"] == 60 else m for m in mercado],
              pujas=4_200_000)
    (soria,) = [a for a in _de(A.el_parte(s, catalogo=catalogo), A.CANDIDATO) if a["jugador_id"] == 60]
    assert soria["gravedad"] == A.AVISO and "Ya hay puja viva nuestra de 4.200.000 €" in soria["texto"]

    # Los de un manager no son del Computer.
    s = _foto(mercado=[{**m, "seller_kind": "USER"} for m in mercado])
    assert not _de(A.el_parte(s, catalogo=catalogo), A.CANDIDATO)


def test_el_criterio_del_medio_y_de_las_lineas():
    base = {"status": "ok", "starter_probability": 85.0, "asking_price": 9_000_000,
            "points": 50, "played": 14}
    mercado = _mercado(
        {**base, "id": 70, "name": "Medio Bueno", "position": 3},
        {**base, "id": 71, "name": "Medio Flojo", "position": 3},
        {**base, "id": 80, "name": "Delantero", "position": 4},
        {**base, "id": 81, "name": "Defensa", "position": 2},
    )
    catalogo = _cat(p70=[4, 4, 5, 3, 9], p71=[4, 4, 4, 3], p80=[5, 5, 5, 5], p81=[5, 5, 5, 5])

    # Con recambio en todas las lineas: solo el medio (sin tope de precio).
    p = A.el_parte(_foto(mercado=mercado), catalogo=catalogo)
    assert [a["jugador_id"] for a in _de(p, A.CANDIDATO)] == [70]

    # La delantera sin recambio sano (dos delanteros lesionados): entra el
    # delantero, no el defensa.
    plantilla = _con(_con(_plantilla(), 13, status="injured"), 14, status="injured")
    plantilla.append(_jug(16, "Med Seis", 3))
    plantilla.append(_jug(17, "Def Seis", 2))
    p = A.el_parte(_foto(plantilla, once=[1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12], mercado=mercado),
                   catalogo=catalogo)
    assert [a["datos"]["linea"] for a in _de(p, A.LINEA)] == ["delantero"]
    assert sorted(a["jugador_id"] for a in _de(p, A.CANDIDATO)) == [70, 80]
    (d,) = _de(p, A.CANDIDATO, 80)
    assert "la delantera se queda sin recambio sano" in d["texto"]


def test_sin_fitness_se_dice_a_quien_falta():
    s = _foto(mercado=_mercado({"id": 60, "name": "Soria", "position": 1, "status": "ok",
                                "starter_probability": 90.0, "asking_price": 4_180_000}))
    p = A.el_parte(s)
    assert not _de(p, A.CANDIDATO)
    assert any("Soria" in nota and "fitness" in nota for nota in p["sin_mirar"]), p["sin_mirar"]
    # Con `fitness` en la propia ficha del mercado, sin catalogo, si se mira.
    s["acquisition"]["targets"][0]["fitness"] = [6, 6, 6, 6]
    assert [a["jugador_id"] for a in _de(A.el_parte(s), A.CANDIDATO)] == [60]


def test_la_plantilla():
    # Un solo portero: la porteria sin recambio (aviso); 14 sanos, no corta.
    p = A.el_parte(_foto([f for f in _plantilla() if f["id"] != 15]))
    assert [a["datos"]["linea"] for a in _de(p, A.LINEA)] == ["portero"] and not _de(p, A.CORTA)

    # 13 fichas: corta.
    p = A.el_parte(_foto([f for f in _plantilla() if f["id"] not in (15, 14)]))
    (c,) = _de(p, A.CORTA)
    assert c["gravedad"] == A.AVISO and c["datos"]["sanos"] == 13

    # 11 sanos: once justo, una sola alarma y ninguna por linea.
    plantilla = [f for f in _plantilla() if f["id"] not in (15, 6, 11, 14)]
    p = A.el_parte(_foto(plantilla))
    (c,) = _de(p, A.CORTA)
    assert c["datos"]["once_justo"] and "once justo" in c["texto"] and not _de(p, A.LINEA)

    # Sin portero sano no sale un once: urgente.
    p = A.el_parte(_foto(_con(_con(_plantilla(), 1, status="injured"), 15, status="doubt")))
    (c,) = [a for a in _de(p, A.CORTA) if a["clave"] == "plantilla_corta:sin_once"]
    assert c["gravedad"] == A.URGENTE and "porteros 0" in c["texto"]


def test_las_formaciones_son_las_del_once():
    from src.analysis.lineup_engine import FORMATIONS

    assert A.FORMACIONES == FORMATIONS
    assert A.hay_once({1: 1, 2: 5, 3: 4, 4: 1}) and not A.hay_once({1: 1, 2: 5, 3: 4, 4: 0})
    assert A.las_lineas_sin_recambio({1: 1, 2: 5, 3: 4, 4: 2}) == [1]


# ============================================================
# 4. DESDE
# ============================================================

def test_desde():
    # El dia del parte, con el año de la foto (o el anterior).
    assert A._el_dia_del_parte("02/12", A._hora("2026-12-05T08:00")) == "2026-12-02"
    assert A._el_dia_del_parte("30/12", A._hora("2027-01-03T08:00")) == "2026-12-30"
    assert A._el_dia_del_parte("raro", A._hora("2027-01-03T08:00")) is None

    # Lo que no trae fecha la hereda de la foto anterior.
    s = _foto(_con(_plantilla(), 12, starter_probability=30.0))
    antes = A.el_parte(s, ahora="2026-12-05T08:00:00+01:00")
    (a,) = antes["alarmas"]
    assert a["desde"] == "2026-12-05T08:00+01:00"
    despues = A.el_parte(s, ahora="2026-12-05T12:00:00+01:00", previas=antes["alarmas"])
    assert despues["alarmas"][0]["desde"] == "2026-12-05T08:00+01:00"
    # Una alarma nueva no hereda la de otro.
    s2 = _foto(_con(_plantilla(), 13, starter_probability=30.0))
    otra = A.el_parte(s2, ahora="2026-12-05T12:00:00+01:00", previas=antes["alarmas"])
    assert otra["alarmas"][0]["desde"] == "2026-12-05T12:00+01:00"


# ============================================================
# 5. NUNCA LANZA
# ============================================================

def test_nunca_lanza():
    basuras = [None, "x", 3, [], {}, {"roster": "x", "lineup": 5, "solvency_clock": []},
               {"roster": {"players": [None, 3, {"id": "x"}, {"id": 1, "position": "x"}]},
                "lineup": {"live": {"known": True, "live_player_ids": ["a", None, 1]}},
                "acquisition": {"targets": [None, {"id": 2, "position": 1}]},
                "exposure": {"operations": [None, {"player_ids": "x"}]},
                "solvency_clock": {"balance": "x", "first_kickoff": "nunca"},
                "meta": {"generated_at": 7}}]
    for basura in basuras:
        for extra in ({}, {"catalogo": "x"}, {"catalogo": {"data": 3}}, {"calendario": [1, 2]},
                      {"ahora": "no es hora"}, {"previas": "x"}, {"previas": [None, {"clave": 1}]}):
            p = A.el_parte(basura, **extra)
            assert isinstance(p, dict) and "alarmas" in p and isinstance(p["alarmas"], list)
            assert isinstance(A.las_alarmas(basura, **extra), list)
            assert isinstance(A.en_texto(p), str)
    assert A.el_parte(None)["ok"] is False
    assert A.euros(None) == "?" and A.cuando(None) == "?" and A.millones("x") == "?"


# ============================================================
# 6. EL INTERRUPTOR, EL PANEL Y LA VERJA
# ============================================================

def test_el_interruptor():
    for valor, activa in ((None, False), ("", False), ("0", False), ("no", False),
                          ("1", True), ("si", True), (" YES ", True), ("true", True)):
        with _Entorno(**{ENV: valor}):
            assert A.activa() is activa, valor

    from src.telemetry.el_tablon import QUE_HACE

    assert ENV in QUE_HACE and len(QUE_HACE[ENV]) > 40


class _Espia:
    """Una ruta que apunta cuando alguien la mira."""

    def __init__(self, ruta, vistas):
        self.ruta = str(ruta)
        self.vistas = vistas

    def __fspath__(self):
        self.vistas.append(self.ruta)
        return self.ruta


def test_el_panel_publica_solo_encendido():
    """Con el proceso en Madrid, como el job (`TZ: Europe/Madrid`). Desde la
    V3.1 el panel lee su `generado_en` sin zona en la zona local del
    proceso, y el «2026-12-05T08:12:43» de la prueba es hora de Madrid: en
    Kiritimati (UTC+14) caeria el 04/12 a las 19:12 de Madrid, antes del
    saque de la J15, y el parte seria otro. Asi no depende de la zona en
    la que corran las pruebas."""
    with _en_la_zona("Europe/Madrid"):
        _el_panel_publica_solo_encendido()


def _el_panel_publica_solo_encendido():
    from src.telemetry import dashboard_state as D

    with tempfile.TemporaryDirectory() as carpeta:
        previa = Path(carpeta) / "status.json"
        previa.write_text(json.dumps({"alarmas": {"alarmas": [
            {"clave": "jugador_tocado:41411", "desde": "2026-12-04T22:10+01:00"}]}}), encoding="utf-8")
        calendario = Path(carpeta) / "calendario.json"
        calendario.write_text(json.dumps(CALENDARIO_0512), encoding="utf-8")
        # V3 (09/12): el panel lee ademas la cache de JP, la orden y el libro
        # del `desde`, y escribe el libro. En la prueba, todo en la carpeta.
        orden = Path(carpeta) / "orden.json"
        orden.write_text(json.dumps({"fichar": []}), encoding="utf-8")
        jp = Path(carpeta) / "jp_mercado.json"
        libro = Path(carpeta) / "telemetry" / "las_alarmas_desde.json"
        vistas = []
        foto = {"catalog": {"data": {"players": {"29184": {"id": 29184, "status": "ok",
                                                           "fitness": [5, 3, 6, 6, 7]}}}}}
        rutas = dict(previa=previa, calendario_ruta=calendario, libro_desde=libro,
                     jp_ruta=jp, orden_ruta=orden)

        # APAGADO (ausente, vacio o «0»): el mismo dict, sin la clave, y sin
        # leer ni la foto anterior, ni el calendario, ni JP, ni la orden, ni
        # el libro; y sin escribir el libro.
        for apagado in (None, "", "0"):
            with _Entorno(**{ENV: apagado}):
                tablero = copy.deepcopy(STATUS_0512)
                antes = json.dumps(tablero, sort_keys=True)
                salida = D._publicar_las_alarmas(
                    tablero, foto, "2026-12-05T08:12:43",
                    **{k: _Espia(v, vistas) for k, v in rutas.items()})
                assert salida is tablero and "alarmas" not in salida
                assert json.dumps(salida, sort_keys=True) == antes
        assert vistas == [], vistas
        assert not libro.exists() and not libro.parent.exists()

        # ENCENDIDO: el parte de la foto CON LOS ARREGLOS DE LA V3 (la
        # J15 esta en juego: Ramon sale como INFO), con el `desde` de la
        # anterior (aun no hay libro), y el libro escrito.
        with _Entorno(**{**AJENOS, ENV: "1"}):
            tablero = copy.deepcopy(STATUS_0512)
            salida = D._publicar_las_alarmas(tablero, foto, "2026-12-05T08:12:43", **rutas)
        parte = salida["alarmas"]
        assert parte["ok"] and parte["version"] == 2, parte
        assert (parte["urgentes"], parte["avisos"], parte["infos"]) == (0, 4, 1), parte
        (ramon,) = [a for a in parte["alarmas"] if a["jugador_id"] == 41411]
        assert ramon["desde"] == "2026-12-04T22:10+01:00" and ramon["gravedad"] == A.INFO
        assert [a["clave"] for a in parte["alarmas"] if a["tipo"] == A.NO_MIRADO] == [
            "no_se_pudo_mirar:jp"], parte["alarmas"]
        # Es, letra por letra, `el_parte` con los arreglos sobre lo mismo que
        # lee el panel (sin JP en la cache: «no hay lectura»). La hora es la
        # que lee el panel desde la V3.1: su `generado_en` sin zona, en la
        # zona local del proceso (`la_hora_local`; en el job, Madrid).
        hora = "2026-12-05T08:12:43"
        ahora_del_panel = A.la_hora_local(hora)
        jp_leido, _ = A.la_lectura_de_jp(A.la_hora_de_la_foto(STATUS_0512, ahora_del_panel), jp)
        igual = A.el_parte(STATUS_0512, calendario=CALENDARIO_0512,
                           catalogo=foto["catalog"]["data"]["players"], ahora=ahora_del_panel,
                           previas=[{"clave": "jugador_tocado:41411",
                                     "desde": "2026-12-04T22:10+01:00"}],
                           arreglos=True, jp=jp_leido, orden={"fichar": []})
        assert json.dumps(parte, sort_keys=True) == json.dumps(igual, sort_keys=True)
        # Y lo de la V2 esta entero: las mismas claves, y ademas lo que no se
        # pudo mirar (JP).
        sin_previa = A.el_parte(STATUS_0512, calendario=CALENDARIO_0512,
                                catalogo=foto["catalog"]["data"]["players"])
        assert set(a["clave"] for a in parte["alarmas"]) == (
            set(a["clave"] for a in sin_previa["alarmas"]) | {"no_se_pudo_mirar:jp"})
        assert json.loads(libro.read_text(encoding="utf-8"))["alarmas"]["jugador_tocado:41411"][
            "desde"] == "2026-12-04T22:10+01:00"
        json.dumps(parte)

        # Una foto de Biwenger que no es un dict solo deja sin catalogo: el
        # parte es el mismo que con una foto sin catalogo, no «No se pudo
        # mirar las alarmas».
        with _Entorno(**{**AJENOS, ENV: "1"}):
            sin_catalogo = D._publicar_las_alarmas(copy.deepcopy(STATUS_0512), {}, hora,
                                                   **rutas)["alarmas"]
            for rara in ("foto rota", [1, 2], 3, {"catalog": "x"}, {"catalog": {"data": [1]}}):
                otra = D._publicar_las_alarmas(copy.deepcopy(STATUS_0512), rara, hora,
                                               **rutas)["alarmas"]
                assert json.dumps(otra, sort_keys=True) == json.dumps(sin_catalogo, sort_keys=True), rara

        # Encendido y con todo roto: la clave sale con ok False o con la
        # alarma de lo que no se pudo mirar; no lanza.
        with _Entorno(**{**AJENOS, ENV: "1"}):
            salida = D._publicar_las_alarmas({"roster": 3}, "foto rota", None,
                                             previa=Path(carpeta) / "no.json",
                                             calendario_ruta=Path(carpeta) / "no.json",
                                             libro_desde=libro, jp_ruta=jp, orden_ruta=orden)
        assert isinstance(salida.get("alarmas"), dict) and salida["alarmas"]["alarmas"]
        assert "no_se_pudo_mirar:todo" not in [a["clave"] for a in salida["alarmas"]["alarmas"]]

    # El panel llama a esta funcion, al final.
    import inspect

    fuente = inspect.getsource(D.build_dashboard_state)
    assert "_publicar_las_alarmas(dashboard, snapshot, generado_en)" in fuente
    assert fuente.index("_publicar_las_alarmas(") > fuente.index('dashboard["consistency"]')


def test_la_cadena_hasta_inicio():
    web = RAIZ / "dashboard-v8" / "src"
    normalizador = (web / "lib" / "status.js").read_text(encoding="utf-8")
    assert "alarmas: raw.alarmas ?? null" in normalizador

    panel = (web / "components" / "AlarmasPanel.jsx").read_text(encoding="utf-8")
    assert "data.alarmas" in panel and "return null" in panel
    assert "if (!lista.length) return null;" in panel

    inicio = (web / "pages" / "HomePage.jsx").read_text(encoding="utf-8")
    assert 'import AlarmasPanel from "../components/AlarmasPanel";' in inicio
    for despues in ("<ElGestorPanel", "<TablonPanel", "<PitchXI"):
        assert inicio.index("<AlarmasPanel") < inicio.index(despues), despues


def test_en_la_verja():
    from scripts.run_validation_gate import TESTS

    assert "src.telemetry.test_las_alarmas_v1" in TESTS


# ============================================================
# 7. LA HERRAMIENTA DE LOS AGENTES
# ============================================================

def test_el_script():
    from scripts import las_alarmas as S

    # Lo de la V2: sin `--arreglos` y con el interruptor QUITADO, que desde
    # la V3 el script lo mira (doctrina 104: `--con` lo pondria).
    with tempfile.TemporaryDirectory() as carpeta, _Entorno(**{ENV: None}):
        ruta = Path(carpeta) / "status.json"
        ruta.write_text(json.dumps(STATUS_0512), encoding="utf-8")
        cal = Path(carpeta) / "cal.json"
        cal.write_text(json.dumps(CALENDARIO_0512), encoding="utf-8")

        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            codigo = S.main(["--status", str(ruta), "--calendario", str(cal),
                             "--ahora", "2026-12-07T05:00:00+01:00"])
        texto = salida.getvalue()
        assert codigo == 0
        assert texto.startswith("LAS ALARMAS (lun 07/12 05:00): 2 urgente(s), 3 aviso(s).")
        assert "[URGENTE] Caja justa" in texto
        parte = json.loads(texto[texto.index("\n{") + 1:])
        assert parte["n"] == 5 and parte["leido"]["calendario"] == str(cal)

        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            codigo = S.main(["--status", str(ruta), "--calendario", str(cal), "--json",
                             "--catalogo", str(Path(carpeta) / "no_existe.json")])
        parte = json.loads(salida.getvalue())
        assert codigo == 0 and parte["n"] == 4 and parte["leido"]["avisos"]

        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            assert S.main(["--status", str(Path(carpeta) / "no_existe.json")]) == 2


if __name__ == "__main__":
    pruebas = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for prueba in pruebas:
        prueba()
        print(f"ok  {prueba.__name__}")
    print(f"{len(pruebas)} pruebas en verde")
