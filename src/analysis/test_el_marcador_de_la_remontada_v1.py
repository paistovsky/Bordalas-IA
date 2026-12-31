"""
EL MARCADOR DE LA REMONTADA (31/12/2026, V8). Guardias de
`src/analysis/el_marcador_de_la_remontada.py` y de su tarjeta en el panel.

QUE SE VIGILA

    1. El interruptor nace apagado, se lee al llamarse con el patron de la
       casa, en un solo fichero, tiene su frase en el tablon, esta en la
       verja y no en el YAML.
    2. Las cuentas cuadran con un marcador de mentira: lo de cada jornada
       es la resta de dos entradas, la suma da el acumulado, la media de
       las ultimas 8 deja fuera la adelantada (la J23 del 02/12), las
       partes aplazadas y la ronda en juego. Con los numeros de verdad de
       la J10 a la J17 salen las medias de LA-ESTRATEGIA (57,5 / 61,75 /
       61,1).
    3. Las jornadas que quedan, con un calendario de mentira: las de
       despues de la ultima, la J23 aparte y la parte de un aplazado.
    4. La parte 2 de la J23: el once del 02/12 puntua (los vendidos
       tambien), solo los clubes que juegan, y los rivales van como
       estimacion.
    5. El Monte Carlo es sembrado: con los mismos datos, lo mismo siempre.
    6. Los bordes de la tabla de hitos (84/85, 119/120, 45, 90, 25, 60)
       caen del lado que dice LA-ESTRATEGIA.
    7. Con datos rotos, nunca lanza.
    8. Apagado, el status.json es identico (ni una lectura mas) y
       encendido lleva el bloque, que el panel recoge.

Sin red, sin Biwenger y sin `data/`: todo sale de ficheros temporales.
"""

from __future__ import annotations

import copy
import inspect
import json
import math
import os
import statistics
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).parents[2]

if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

import src.analysis.el_marcador_de_la_remontada as M     # noqa: E402


ENV = "BORDALAS_EL_MARCADOR_DE_LA_REMONTADA"

# Los de la verja que no se tocan (los pone ella).
DE_LA_VERJA = {"BORDALAS_VIGILA_DATA"}

YO, POLLO, LUISMI, OTRO = M.YO, M.POLLO, M.LUISMI, 99_000_001


class _Interruptores:
    """Quita TODOS los `BORDALAS_*` (menos los de la verja) y
    `GITHUB_RUN_ID` y pone los que se pidan."""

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
# EL MARCADOR DE MENTIRA
# ------------------------------------------------------------------

NOMBRES = {YO: "Pepe Bordalás", POLLO: "Pollo17", LUISMI: "Luismi_Haz", OTRO: "Otro"}
AHORA = datetime(2026, 12, 31, 9, 0, tzinfo=timezone.utc)


def _ronda(numero):
    return M.PRIMERA_RONDA + numero - 1


def _hora_de_la_entrada(rid):
    """Cuando se escribio por ultima vez la entrada, coherente con el
    calendario de mentira (`_calendario`): la Jornada N se juega el
    AHORA - 7 x (18 - N) dias y su entrada se cierra 2 dias despues. La
    J23 del adelanto, el 06/12 (entre la J14 y la J15); la J8 parte 2
    (5202), un dia despues de la J15."""
    if rid == M.RONDA_DEL_ONCE_DE_LA_FASE:
        return AHORA - timedelta(days=25)
    if rid == 5202:
        return AHORA - timedelta(days=7 * 3 - 3)
    if M.PRIMERA_RONDA <= rid <= M.ULTIMA_RONDA:
        n = rid - M.PRIMERA_RONDA + 1
        if n == 18:
            return AHORA - timedelta(hours=1)
        return AHORA - timedelta(days=7 * (18 - n) - 2)
    return None


def _marcador(pasos, *, once=None):
    """
    `pasos`: [(round_id, {uid: puntos de esa ronda})] en orden de tiempo.
    Devuelve el marcador (acumulado, como lo guarda Biwenger). Una ronda
    con {} es la ronda en juego (sin puntos). Cada entrada lleva la hora de
    `_hora_de_la_entrada`, nunca antes que la anterior.
    """
    acumulado = {uid: 0 for uid in NOMBRES}
    jornadas = {}
    anterior = None
    for rid, puntos in pasos:
        for uid in acumulado:
            acumulado[uid] += puntos.get(uid, 0)
        hora = _hora_de_la_entrada(rid) or (anterior + timedelta(hours=1))
        if anterior is not None and hora <= anterior:
            hora = anterior + timedelta(hours=1)
        anterior = hora
        entrada = {
            "round_id": rid,
            "datos_de": hora.isoformat(),
            "clasificacion": [
                {"user_id": uid, "name": NOMBRES[uid], "points": acumulado[uid]}
                for uid in sorted(acumulado, key=lambda u: -acumulado[u])
            ],
            "mi_user_id": YO,
        }
        jornadas[str(rid)] = entrada
    if once is not None:
        rid, jugadores = once
        jornadas[str(rid)]["mi_once"] = {"formation": "4-3-3", "players": list(jugadores)}
        jornadas[str(rid)]["nombres"] = {str(p): f"Jugador {p}" for p in jugadores}
    return {"version": 1, "jornadas": jornadas}


# Los de verdad de la J10 a la J17 (LA-ESTRATEGIA y board_events.json del
# 31/12), y lo de la J23 parte 1 (02/12) y la J8 parte 2 (5202).
VERDAD = {
    YO: [39, 73, 49, 83, 53, 48, 45, 70],
    POLLO: [44, 69, 48, 59, 69, 68, 66, 71],
    LUISMI: [35, 66, 62, 93, 72, 32, 59, 70],
    OTRO: [50, 50, 50, 50, 50, 50, 50, 50],
}
J23_PARTE_1 = {YO: 17, POLLO: 46, LUISMI: 57, OTRO: 30}
J8_PARTE_2 = {YO: 47, POLLO: 20, LUISMI: 10, OTRO: 5}


def _la_temporada(con_ronda_en_juego=True, once=None):
    """J1..J9 con 40 cada uno, J10..J14, la J23 adelantada, la J15, la J8
    parte 2 (5202), la J16, la J17 y la J18 en juego (sin puntos)."""
    pasos = [(_ronda(n), {uid: 40 for uid in NOMBRES}) for n in range(1, 10)]
    for k, n in enumerate(range(10, 15)):
        pasos.append((_ronda(n), {uid: VERDAD[uid][k] for uid in NOMBRES}))
    pasos.append((M.RONDA_DEL_ONCE_DE_LA_FASE, J23_PARTE_1))
    pasos.append((_ronda(15), {uid: VERDAD[uid][5] for uid in NOMBRES}))
    pasos.append((5202, J8_PARTE_2))
    pasos.append((_ronda(16), {uid: VERDAD[uid][6] for uid in NOMBRES}))
    pasos.append((_ronda(17), {uid: VERDAD[uid][7] for uid in NOMBRES}))
    if con_ronda_en_juego:
        pasos.append((_ronda(18), {}))
    return _marcador(pasos, once=once), pasos


# ------------------------------------------------------------------
# EL CALENDARIO DE MENTIRA
# ------------------------------------------------------------------

CLUBES_DE_LALIGA = [
    "Real Madrid", "FC Barcelona", "Atlético de Madrid", "Real Sociedad",
    "Athletic Club", "Villarreal", "Real Betis", "Sevilla", "Valencia",
    "Girona", "Osasuna", "Celta", "Rayo Vallecano", "Mallorca", "Getafe",
    "Deportivo Alavés", "RCD Espanyol de Barcelona", "Elche", "Levante",
    "Real Oviedo",
]


def _calendario(ahora=AHORA):
    """38 jornadas de 10 partidos. Las 1-17, jugadas; de la 18 en adelante,
    por jugar. La J23: dos partidos jugados (el 02/12, los del adelanto) y
    ocho el 07/02. La J17 con un partido aplazado al 20/01."""
    jornadas = []
    for n in range(1, 39):
        partidos = []
        for k in range(10):
            casa, fuera = CLUBES_DE_LALIGA[2 * k], CLUBES_DE_LALIGA[2 * k + 1]
            if n <= 17:
                hora = ahora - timedelta(days=7 * (18 - n))
            else:
                hora = ahora + timedelta(days=7 * (n - 17))
            if n == 23:
                hora = (datetime(2026, 12, 2, 20, 0, tzinfo=timezone.utc) if k < 2
                        else datetime(2027, 2, 7, 16, 0, tzinfo=timezone.utc))
            if n == 17 and k == 9:
                hora = datetime(2027, 1, 20, 20, 0, tzinfo=timezone.utc)
            partidos.append({"home": casa, "away": fuera, "kickoff": hora.isoformat()})
        jornadas.append({"matchday": n, "matches": partidos})
    return {"matchdays": jornadas}


def _clubes_de_la_fase():
    return sorted({M._clave_de_equipo(c) for c in CLUBES_DE_LALIGA[4:]})


# ------------------------------------------------------------------
# 1. EL INTERRUPTOR
# ------------------------------------------------------------------


def test_el_interruptor_se_lee_como_en_la_casa():
    with _Interruptores():
        assert M.activo() is False
    for v in ("", "0", "no", "false", "off", "2", "nunca"):
        with _Interruptores(**{ENV: v}):
            assert M.activo() is False, v
    for v in ("1", "true", "yes", "si", "sí", "on", " TRUE ", "Si", "ON"):
        with _Interruptores(**{ENV: v}):
            assert M.activo() is True, v
    assert M.ENV == ENV
    from src.telemetry.el_tablon import QUE_HACE
    frase = QUE_HACE.get(ENV) or ""
    assert len(frase) > 40, frase
    assert "Pollo" in frase and "P(1.º)" in frase and "P(top 2)" in frase, frase
    assert "J23" in frase and "estimación" in frase and "semilla" in frase, frase
    assert "no llama a Biwenger" in frase, frase
    lectores = []
    for camino in sorted(list((RAIZ / "src").rglob("*.py")) + list((RAIZ / "scripts").rglob("*.py"))):
        if camino.name.startswith("test_") or "PRE_" in camino.name or "BACKUP" in camino.name:
            continue
        if camino.name != "el_tablon.py" and ENV in camino.read_text(errors="ignore"):
            lectores.append(camino.relative_to(RAIZ).as_posix())
    assert lectores == ["src/analysis/el_marcador_de_la_remontada.py"], lectores
    from scripts.los_interruptores import ficheros, lectores as cuando_se_lee
    ruta = RAIZ / "src" / "analysis" / "el_marcador_de_la_remontada.py"
    assert cuando_se_lee(ruta).get(ENV) == "AL_LLAMARSE", cuando_se_lee(ruta)
    assert ruta.resolve() in {f.resolve() for f in ficheros()}
    verja = (RAIZ / "scripts" / "run_validation_gate.py").read_text(encoding="utf-8")
    assert '"src.analysis.test_el_marcador_de_la_remontada_v1"' in verja
    fuente = inspect.getsource(M.activo)
    assert 'str(os.environ.get(ENV, "")).strip().lower() in {' in fuente, fuente
    assert '"1", "true", "yes", "si", "sí", "on"}' in fuente, fuente


def test_nace_apagado_no_va_en_el_yaml():
    yaml = (RAIZ / ".github" / "workflows" / "bordalas-live.yml").read_text(encoding="utf-8")
    assert ENV not in yaml, "nace apagado: ni la linea ni un comentario que lo nombre"
    assert "EL_MARCADOR_DE_LA_REMONTADA" not in yaml


def test_no_sale_a_la_red_ni_escribe():
    fuente = (RAIZ / "src" / "analysis" / "el_marcador_de_la_remontada.py").read_text(encoding="utf-8")
    for prohibido in ("import requests", "urllib", "BiwengerClient", "write_text(",
                      "write_bytes(", '"w"', "'w'", "socket", "http.client"):
        assert prohibido not in fuente, prohibido
    script = (RAIZ / "scripts" / "el_marcador_de_la_remontada.py").read_text(encoding="utf-8")
    for prohibido in ("import requests", "urllib", "BiwengerClient", "write_text(",
                      "os.environ"):
        assert prohibido not in script, prohibido


# ------------------------------------------------------------------
# 2. LAS CUENTAS CUADRAN
# ------------------------------------------------------------------


def test_lo_de_cada_jornada_suma_el_acumulado():
    marcador, pasos = _la_temporada()
    rondas = M.las_rondas(marcador)
    assert [f["round_id"] for f in rondas] == [rid for rid, _ in pasos]
    for f, (rid, puntos) in zip(rondas, pasos):
        assert f["medible"], rid
        for uid in NOMBRES:
            assert f["puntos"][uid] == puntos.get(uid, 0), (rid, uid)
    final = rondas[-1]["acumulado"]
    for uid in NOMBRES:
        assert sum(f["puntos"][uid] for f in rondas) == final[uid], uid
    marcas = {f["round_id"]: f for f in rondas}
    assert marcas[M.RONDA_DEL_ONCE_DE_LA_FASE]["adelantada"] is True
    assert marcas[M.RONDA_DEL_ONCE_DE_LA_FASE]["numero"] == 23
    assert marcas[5202]["aparte"] is True
    assert marcas[_ronda(18)]["vacia"] is True
    assert sum(1 for f in rondas if f["adelantada"]) == 1
    assert M.la_ultima_jugada(rondas) == 17


def test_las_medias_de_las_ultimas_8_son_las_de_la_estrategia():
    marcador, _ = _la_temporada()
    medias = M.las_medias(M.las_rondas(marcador))
    assert medias["jornadas"] == list(range(10, 18)), medias["jornadas"]
    pm = medias["por_manager"]
    assert pm[YO]["media"] == 57.5, pm[YO]
    assert pm[POLLO]["media"] == 61.75, pm[POLLO]
    assert pm[LUISMI]["media"] == 61.125, pm[LUISMI]
    for uid in NOMBRES:
        assert pm[uid]["valores"] == VERDAD[uid], uid
        assert math.isclose(pm[uid]["desviacion"], statistics.stdev(VERDAD[uid])), uid
    # Con otra ventana, las ultimas N.
    tres = M.las_medias(M.las_rondas(marcador), ventana=3)
    assert tres["jornadas"] == [15, 16, 17]
    assert tres["por_manager"][YO]["media"] == (48 + 45 + 70) / 3


def test_las_distancias_al_primero_y_al_segundo():
    marcador, _ = _la_temporada()
    bloque = M.el_marcador_de_la_remontada(marcador, ahora=AHORA, simulaciones=500)
    final = M.las_rondas(marcador)[-1]["acumulado"]
    tabla = sorted(final, key=lambda u: -final[u])
    assert bloque["ok"] is True, bloque["falta"]
    assert bloque["nosotros"]["puntos"] == final[YO]
    assert bloque["al_primero"]["user_id"] == tabla[0]
    assert bloque["al_primero"]["distancia"] == final[tabla[0]] - final[YO]
    assert bloque["al_segundo"]["user_id"] == tabla[1]
    assert bloque["al_segundo"]["distancia"] == final[tabla[1]] - final[YO]
    otros = sorted((u for u in final if u != YO), key=lambda u: -final[u])
    assert bloque["lider"]["user_id"] == otros[0]
    assert bloque["distancia"] == final[otros[0]] - final[YO]
    assert bloque["sobre_el_tercero"] == final[YO] - final[otros[1]]
    assert bloque["nosotros"]["puesto"] == 1 + sum(1 for u in otros if final[u] > final[YO])
    for fila in bloque["clasificacion"]:
        assert fila["distancia"] == fila["puntos"] - final[YO]
    # Si vamos primeros, la distancia es negativa y la frase lo dice.
    d = M.las_distancias({YO: 100, POLLO: 90, LUISMI: 80})
    assert d["distancia"] == -10 and d["sobre_el_tercero"] == 20 and d["puesto"] == 1
    assert d["al_primero"]["user_id"] == YO and d["al_segundo"]["distancia"] == -10
    texto, _ = M.la_frase({"lider": {"nombre": "Pollo"}, "distancia": -10,
                           "probabilidades": {"primero": 0.7, "top2": 0.95},
                           "modo": {"texto": "seguimos"}})
    assert texto.startswith("Primeros, 10 por delante de Pollo"), texto


def test_la_frase_de_la_tarjeta():
    marcador, _ = _la_temporada()
    bloque = M.el_marcador_de_la_remontada(marcador, ahora=AHORA, simulaciones=500)
    texto = bloque["texto"]
    lider = bloque["lider"]["nombre"]
    assert texto.startswith(f"A {bloque['distancia']} de {lider} · P(1.º) "), texto
    assert " · P(top 2) " in texto and texto.endswith("Modo: remontada"), texto
    assert "%" in texto
    assert M._por_ciento(0.0) == "0 %" and M._por_ciento(1.0) == "100 %"
    assert M._por_ciento(0.001) == "<1 %" and M._por_ciento(0.999) == ">99 %"
    assert M._por_ciento(0.0649) == "6 %" and M._por_ciento(0.455) in ("45 %", "46 %")
    assert M._coma(61.75, 1) in ("61,8", "61,7") and M._coma(1002, 0) == "1.002"


# ------------------------------------------------------------------
# 3. LAS JORNADAS QUE QUEDAN
# ------------------------------------------------------------------


def test_las_que_quedan_con_calendario():
    marcador, _ = _la_temporada()
    partidos = M.los_partidos(_calendario())
    assert len(partidos) == 380
    rondas = M.las_rondas(marcador, None, partidos)
    # Con el calendario, solo la J23 del adelanto va como adelantada.
    assert [f["round_id"] for f in rondas if f["adelantada"]] == [M.RONDA_DEL_ONCE_DE_LA_FASE]
    quedan = M.las_que_quedan(rondas, partidos, AHORA)
    assert quedan["de_donde"] == "CALENDARIO"
    assert quedan["ultima"] == 17
    assert quedan["enteras"] == [n for n in range(18, 39) if n != 23], quedan["enteras"]
    assert len(quedan["enteras"]) == 20
    assert quedan["partes"] == {17: 0.1}, quedan["partes"]
    assert math.isclose(quedan["equivalentes"], 20.1)
    fase = quedan["fase"]
    assert fase["jornada"] == 23 and fase["ronda"] == M.RONDA_DEL_ONCE_DE_LA_FASE
    assert len(fase["partidos"]) == 8
    assert fase["clubes"] == _clubes_de_la_fase(), fase["clubes"]
    assert fase["fecha"].startswith("2027-02-07")
    # Pasado el 07/02, ya no queda fase.
    despues = datetime(2027, 2, 8, 9, 0, tzinfo=timezone.utc)
    assert M.las_que_quedan(rondas, partidos, despues)["fase"] is None
    # Sin `ahora` mira la hora de la ultima entrada, no el reloj.
    sin_ahora = M.las_que_quedan(rondas, partidos)
    assert sin_ahora["de_donde"] == "CALENDARIO" and sin_ahora["fase"] is not None


def test_las_que_quedan_con_las_filas_de_cambios():
    """`calendar_changes.jsonl`: cada partido con su ultima hora."""
    filas = []
    for n in range(1, 39):
        for k in range(10):
            hora = AHORA + timedelta(days=7 * (n - 17)) if n > 17 else AHORA - timedelta(days=30)
            filas.append({"type": "MATCH_ADDED", "matchday": n,
                          "home": CLUBES_DE_LALIGA[2 * k], "away": CLUBES_DE_LALIGA[2 * k + 1],
                          "new_kickoff": hora.isoformat()})
    # La J23: dos partidos movidos al 02/12 (los del adelanto).
    for k in range(10):
        filas.append({"type": "KICKOFF_CHANGED", "matchday": 23,
                      "home": CLUBES_DE_LALIGA[2 * k], "away": CLUBES_DE_LALIGA[2 * k + 1],
                      "old_kickoff": "x",
                      "new_kickoff": ("2026-12-02T21:00:00+01:00" if k < 2
                                      else "2027-02-07T17:00:00+01:00")})
    filas.append({"type": "OTRA_COSA", "matchday": 5})
    filas.append("basura")
    partidos = M.los_partidos(filas)
    assert len(partidos) == 380
    marcador, _ = _la_temporada()
    quedan = M.las_que_quedan(M.las_rondas(marcador, None, partidos), partidos, AHORA)
    assert len(quedan["enteras"]) == 20 and quedan["partes"] == {}
    assert len(quedan["fase"]["partidos"]) == 8


def test_las_que_quedan_sin_calendario():
    marcador, _ = _la_temporada()
    quedan = M.las_que_quedan(M.las_rondas(marcador), None, AHORA)
    assert quedan["de_donde"] == "SIN_CALENDARIO"
    assert quedan["enteras"] == [n for n in range(18, 39) if n != 23]
    assert quedan["fase"]["jornada"] == 23 and quedan["fase"]["clubes"] is None


def test_la_adelantada_se_ve_tambien_por_el_salto_y_por_el_calendario():
    # La J23 justo detras de la J14, sin tablon ni calendario: salta.
    pasos = [(_ronda(n), {uid: 40 for uid in NOMBRES}) for n in range(1, 15)]
    pasos.append((M.RONDA_DEL_ONCE_DE_LA_FASE, J23_PARTE_1))
    rondas = M.las_rondas(_marcador(pasos))
    assert rondas[-1]["adelantada"] is True
    assert M.la_ultima_jugada(rondas) == 14
    # Con el calendario: la J23 tiene la mediana el 07/02.
    rondas = M.las_rondas(_marcador(pasos), None, M.los_partidos(_calendario()))
    assert rondas[-1]["adelantada"] is True
    # Una J7 detras de una J4 (J5 y J6 sin puntos propios) no es adelantada.
    pasos = [(_ronda(n), {uid: 40 for uid in NOMBRES}) for n in (1, 2, 3, 4)]
    pasos += [(_ronda(6), {}), (_ronda(5), {}), (_ronda(7), {uid: 50 for uid in NOMBRES})]
    rondas = M.las_rondas(_marcador(pasos))
    assert not any(f["adelantada"] for f in rondas)
    assert M.la_ultima_jugada(rondas) == 7


def test_el_tablon_pone_el_nombre_de_la_ronda():
    marcador, _ = _la_temporada()
    eventos = [{"type": "roundFinished", "date": 1_700_000_000,
                "content": {"round": {"id": 5202, "name": "Jornada 8 (aplazada)",
                                      "part": 2}, "results": []}}]
    rondas = M.las_rondas(marcador, eventos)
    f = next(x for x in rondas if x["round_id"] == 5202)
    assert f["aparte"] is True
    # Si el tablon esta roto, sale lo mismo (por el numero de ronda).
    assert len(M.las_rondas(marcador, ["basura", None, 3])) == len(rondas)


# ------------------------------------------------------------------
# 4. LA PARTE 2 DE LA J23
# ------------------------------------------------------------------

ONCE = [101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111]


def test_la_fase_puntua_el_once_guardado_y_los_vendidos_tambien():
    marcador, _ = _la_temporada(once=(M.RONDA_DEL_ONCE_DE_LA_FASE, ONCE))
    partidos = M.los_partidos(_calendario())
    rondas = M.las_rondas(marcador, None, partidos)
    fase = M.las_que_quedan(rondas, partidos, AHORA)["fase"]
    # 101-106 en clubes que juegan el 07/02; 107-108 en los del adelanto
    # (Real Madrid, FC Barcelona: ya jugaron); 109 sin club (fuera de
    # LaLiga); 110 y 111 sin saber (no estan en el catalogo).
    clubes = {101: "Girona", 102: "Athletic Club", 103: "Villarreal",
              104: "Sevilla", 105: "Valencia", 106: "Real Oviedo",
              107: "Real Madrid", 108: "FC Barcelona", 109: None}
    medias = {101: 4.0, 102: 6.0, 103: 3.0, 104: 5.0, 105: 2.0, 106: 7.0,
              107: 10.0, 108: 9.0, 109: 8.0, 110: 5.0}
    r = M.la_fase(marcador, fase, clubes=clubes, puntos_por_jugador=medias,
                  managers=sorted(NOMBRES))
    parte = 16 / 20
    esperado = (4 + 6 + 3 + 5 + 2 + 7) + parte * 5.0 + parte * M.PUNTOS_POR_JUGADOR
    assert math.isclose(r["puntos"][YO], round(esperado, 2)), (r["puntos"][YO], esperado)
    assert r["por_jugar"] == 6 and r["sin_saber"] == 2
    assert r["estimacion"][YO] is True          # 110 y 111 sin club; 111 sin media
    por_id = {j["id"]: j for j in r["nuestros"]}
    assert por_id[107]["juega"] == 0.0 and por_id[109]["juega"] == 0.0
    assert por_id[111]["de_donde"] == "ESTIMACION"
    # Los vendidos SI puntuan: el once no se cruza con la plantilla de hoy.
    marcador_con_plantilla = copy.deepcopy(marcador)
    marcador_con_plantilla["jornadas"][str(M.RONDA_DEL_ONCE_DE_LA_FASE)]["plantilla"] = [101]
    r2 = M.la_fase(marcador_con_plantilla, fase, clubes=clubes, puntos_por_jugador=medias,
                   managers=sorted(NOMBRES))
    assert r2["puntos"] == r["puntos"]
    # Los rivales: el parametro, marcado estimacion.
    assert r["puntos"][POLLO] == M.ESTIMACION_DE_LA_FASE[POLLO] == 15.0
    assert r["puntos"][LUISMI] == M.ESTIMACION_DE_LA_FASE[LUISMI] == 10.0
    assert r["puntos"][OTRO] == round(11 * parte * 5.0, 2)
    assert r["estimacion"][POLLO] is True and r["estimacion"][OTRO] is True
    otro = M.la_fase(marcador, fase, clubes=clubes, puntos_por_jugador=medias,
                     managers=sorted(NOMBRES), estimaciones={POLLO: 30})
    assert otro["puntos"][POLLO] == 30.0


def test_la_fase_entra_en_el_bloque_y_en_las_probabilidades():
    marcador, _ = _la_temporada(once=(M.RONDA_DEL_ONCE_DE_LA_FASE, ONCE))
    partidos = M.los_partidos(_calendario())
    clubes = {p: "Girona" for p in ONCE}
    medias = {p: 5.0 for p in ONCE}
    b = M.el_marcador_de_la_remontada(marcador, partidos=partidos, clubes=clubes,
                                      puntos_por_jugador=medias, ahora=AHORA,
                                      simulaciones=2_000)
    assert b["fase"]["puntos"][YO] == 55.0
    lider = b["lider"]["user_id"]
    ventaja = 55.0 - b["fase"]["puntos"][lider]
    assert b["fase"]["ventaja"] == ventaja
    assert math.isclose(b["distancia_con_la_fase"], round(b["distancia"] - ventaja, 1))
    assert any("estimación" in e for e in b["estimaciones"])
    assert "con la J23-2 (estimación)" in (b["detalle"] or "")
    # Con la fase, mejor que sin ella (mismos numeros al azar).
    sin = M.las_probabilidades(
        M.las_rondas(marcador)[-1]["acumulado"],
        M.las_medias(M.las_rondas(marcador))["por_manager"], 20.1, None,
        simulaciones=2_000)
    assert b["probabilidades"]["top2"] >= sin["top2"]


# ------------------------------------------------------------------
# 5. EL MONTE CARLO SEMBRADO
# ------------------------------------------------------------------


def test_el_monte_carlo_sembrado_da_siempre_lo_mismo():
    marcador, _ = _la_temporada(once=(M.RONDA_DEL_ONCE_DE_LA_FASE, ONCE))
    partidos = M.los_partidos(_calendario())
    a = M.el_marcador_de_la_remontada(marcador, partidos=partidos, ahora=AHORA,
                                      simulaciones=3_000)
    b = M.el_marcador_de_la_remontada(copy.deepcopy(marcador), partidos=partidos,
                                      ahora=AHORA, simulaciones=3_000)
    assert json.dumps(a, sort_keys=True, default=str) == json.dumps(b, sort_keys=True, default=str)
    p = a["probabilidades"]
    assert p["semilla"] == M.SEMILLA and p["simulaciones"] == 3_000
    assert 0.0 <= p["primero"] <= p["top2"] <= 1.0
    # Mismos numeros al azar: con +4 y con +7 nunca peor.
    c4, c7 = p["con_mejora"]
    assert c4["mas_por_jornada"] == 4 and c7["mas_por_jornada"] == 7
    assert p["primero"] <= c4["primero"] <= c7["primero"]
    assert p["top2"] <= c4["top2"] <= c7["top2"]
    # Otra semilla, otra tirada (pero tambien fija).
    x = M.las_probabilidades({YO: 0, POLLO: 0, LUISMI: 0},
                             {u: {"media": 50, "desviacion": 15} for u in (YO, POLLO, LUISMI)},
                             10, semilla=1, simulaciones=2_000)
    y = M.las_probabilidades({YO: 0, POLLO: 0, LUISMI: 0},
                             {u: {"media": 50, "desviacion": 15} for u in (YO, POLLO, LUISMI)},
                             10, semilla=1, simulaciones=2_000)
    assert x == y
    # Tres iguales: un tercio cada uno, mas o menos.
    assert 0.28 < x["primero"] < 0.39 and 0.6 < x["top2"] < 0.73, x


def test_el_monte_carlo_en_los_extremos():
    medias = {u: {"media": 60, "desviacion": 15} for u in (YO, POLLO, LUISMI)}
    lejos = M.las_probabilidades({YO: 2000, POLLO: 900, LUISMI: 800}, medias, 5,
                                 simulaciones=1_000)
    assert lejos["primero"] == 1.0 and lejos["top2"] == 1.0
    perdido = M.las_probabilidades({YO: 0, POLLO: 900, LUISMI: 800}, medias, 5,
                                   simulaciones=1_000)
    assert perdido["primero"] == 0.0 and perdido["top2"] == 0.0
    # Sin jornadas por jugar, sin azar: lo que hay.
    quieto = M.las_probabilidades({YO: 10, POLLO: 20, LUISMI: 5}, medias, 0,
                                  simulaciones=100)
    assert quieto["primero"] == 0.0 and quieto["top2"] == 1.0
    # La fase cuenta: 15 de ventaja en la J23-2 dan la vuelta a 10 abajo.
    con_fase = M.las_probabilidades({YO: 10, POLLO: 20, LUISMI: 5}, medias, 0,
                                    {YO: 25, POLLO: 0}, simulaciones=100)
    assert con_fase["primero"] == 1.0
    # Sin media de alguien, lleva la de los demas y se dice.
    relleno = M.las_probabilidades({YO: 10, POLLO: 20, LUISMI: 5},
                                   {YO: medias[YO], POLLO: medias[POLLO]}, 3,
                                   simulaciones=200)
    assert relleno["rellenos"] == [LUISMI]


# ------------------------------------------------------------------
# 6. LOS BORDES DE LOS HITOS
# ------------------------------------------------------------------


def test_los_bordes_de_la_j22():
    casos = {-30: M.SEGUIMOS, 0: M.SEGUIMOS, 84: M.SEGUIMOS, 84.5: M.ULTIMO_EMPUJON,
             85: M.ULTIMO_EMPUJON, 119: M.ULTIMO_EMPUJON, 119.5: M.ULTIMO_EMPUJON,
             120: M.PLATA, 200: M.PLATA}
    for d, modo in casos.items():
        assert M.el_modo(22, d)["modo"] == modo, (d, M.el_modo(22, d))
    assert "6 %" in M.el_modo(22, 120)["texto"]


def test_los_bordes_de_la_j28():
    casos = [((44, None), M.NORMAL), ((44.9, 0), M.NORMAL), ((45, 20), M.ASALTO),
             ((45, 19), M.PLATA), ((45, 19.9), M.PLATA), ((60, 25), M.ASALTO),
             ((90, 20), M.ASALTO), ((90, 19), M.PLATA), ((90.5, 50), M.PLATA),
             ((91, 50), M.PLATA), ((-10, -5), M.NORMAL)]
    for (d, s), modo in casos:
        assert M.el_modo(28, d, s)["modo"] == modo, (d, s, M.el_modo(28, d, s))
    sin_margen = M.el_modo(28, 50, None)
    assert sin_margen["modo"] == M.PLATA and sin_margen.get("falta")


def test_los_bordes_de_la_j33():
    casos = {-5: M.NORMAL, 24: M.NORMAL, 24.9: M.NORMAL, 25: M.ASALTO, 60: M.ASALTO,
             60.5: M.PLATA, 61: M.PLATA}
    for d, modo in casos.items():
        assert M.el_modo(33, d)["modo"] == modo, (d, M.el_modo(33, d))
    assert M.el_modo(33, None)["modo"] is None
    assert M.el_modo(21, 10)["modo"] is None


def test_el_modo_que_toca_por_hito():
    def temporada(hasta, pollo_extra):
        pasos = []
        for n in range(1, hasta + 1):
            pasos.append((_ronda(n), {YO: 50, POLLO: 50 + pollo_extra.get(n, 0),
                                      LUISMI: 40, OTRO: 30}))
        return M.las_rondas(_marcador(pasos))

    # Antes de la J22: remontada, y la vista de la J22 con la de hoy.
    rondas = temporada(21, {5: 100})
    d = M.las_distancias(rondas[-1]["acumulado"])
    m = M.el_modo_que_toca(rondas, d, 21, ventaja_de_la_fase=30)
    assert m["modo"] == M.REMONTADA and m["hito"] is None
    assert m["vista"]["hito"] == 22 and m["vista"]["modo"] == M.ULTIMO_EMPUJON
    assert m["vista_con_la_fase"]["modo"] == M.SEGUIMOS
    # Tras la J22 a 85: ultimo empujon, aunque hoy (J24) este a 60.
    rondas = temporada(24, {5: 85, 23: -10, 24: -15})
    d = M.las_distancias(rondas[-1]["acumulado"])
    assert d["distancia"] == 60
    m = M.el_modo_que_toca(rondas, d, 24)
    assert m["hito"] == 22 and m["modo"] == M.ULTIMO_EMPUJON and m["distancia"] == 85
    assert m["vista"]["hito"] == 28
    # Tras la J28 a 90 con 20 sobre el 3.º (Luismi 10 por jornada menos).
    rondas = temporada(28, {5: 90})
    d = M.las_distancias(rondas[-1]["acumulado"])
    assert d["sobre_el_tercero"] == 280
    m = M.el_modo_que_toca(rondas, d, 28)
    assert m["hito"] == 28 and m["modo"] == M.ASALTO
    # Tras la J33 a 61: plata.
    rondas = temporada(33, {5: 61})
    m = M.el_modo_que_toca(rondas, M.las_distancias(rondas[-1]["acumulado"]), 33)
    assert m["hito"] == 33 and m["modo"] == M.PLATA and m["vista"] is None


# ------------------------------------------------------------------
# 7. CON DATOS ROTOS, NUNCA LANZA
# ------------------------------------------------------------------


def test_con_datos_rotos_no_lanza():
    rotos = [None, {}, [], "basura", 3, {"jornadas": None}, {"jornadas": []},
             {"jornadas": {"x": "basura"}},
             {"jornadas": {"4899": {"clasificacion": "no"}}},
             {"jornadas": {"4899": {"clasificacion": [{"user_id": "a", "points": "b"}]}}},
             {"jornadas": {"4899": {"clasificacion": [{"user_id": YO, "points": float("nan")}]}}},
             {"jornadas": {"4899": {"clasificacion": [{"user_id": YO, "points": 10}]}}},
             {"jornadas": {"4899": {"clasificacion": [{"user_id": POLLO, "points": 10},
                                                       {"user_id": True, "points": 3}]}}},
             {"jornadas": {"9": {"round_id": "x", "datos_de": "ayer",
                                 "clasificacion": [{"user_id": YO, "points": float("inf")},
                                                   {"user_id": POLLO, "points": 5}]}}}]
    calendarios = [None, "x", [], [1, 2], {"matchdays": "no"}, {"matchdays": [{"matches": [1]}]},
                   {"matches": [{"matchday": "x", "kickoff": "nunca"}]}]
    for marcador in rotos:
        for calendario in calendarios:
            b = M.el_marcador_de_la_remontada(
                marcador, eventos="basura", partidos=M.los_partidos(calendario),
                clubes="no", puntos_por_jugador=[1], ahora=datetime(2027, 1, 1),
                simulaciones=50)
            assert isinstance(b, dict) and isinstance(b["falta"], list), b
            assert b["texto"], b
            json.dumps(b, default=str)
            assert isinstance(M.en_texto(b), str)
    assert M.el_marcador_de_la_remontada(None)["ok"] is False
    # El nuestro, sin once ni puntos por jugador: estimacion, no un fallo.
    marcador, _ = _la_temporada()
    b = M.el_marcador_de_la_remontada(marcador, ahora=AHORA, simulaciones=100,
                                      estimaciones="no")
    assert b["ok"] is True
    assert any("once medio" in e for e in b["estimaciones"]), b["estimaciones"]
    # Las piezas sueltas, con basura.
    assert M.las_rondas("x") == [] and M.las_medias(None)["jornadas"] == []
    assert M.las_distancias(None) is None and M.las_distancias({YO: 3}) is None
    assert M.las_probabilidades(None, None, None)["primero"] is None
    assert M.las_probabilidades({YO: 1, POLLO: 2}, "x", "y", "z", simulaciones=10)["primero"] is not None
    assert M.la_fase(None, None) is None
    assert isinstance(M.la_fase("x", {"ronda": "y", "clubes": "z"}), dict)
    assert M.el_modo("x", "y")["modo"] is None
    assert M.los_clubes_de_la_foto("x") is None and M.los_puntos_por_jugador(3) is None
    assert M.la_frase("x") == (None, None)
    assert isinstance(M.en_texto("x"), str)


def test_las_fuentes_rotas_o_que_no_estan_no_lanzan():
    with tempfile.TemporaryDirectory(prefix="remontada_") as carpeta:
        c = Path(carpeta)
        nada = {"marcador": c / "no.json", "tablon": c / "no2.json",
                "calendario": c / "no3.json", "cambios": c / "no4.jsonl",
                "puntos": c / "no5.jsonl"}
        f = M.las_fuentes(**nada)
        assert f["marcador"] is None and f["partidos"] is None
        assert any("marcador" in x for x in f["falta"])
        b = M.calcular(ahora=AHORA, simulaciones=50, **nada)
        assert b["ok"] is False and b["texto"]
        for nombre in ("m.json", "t.json", "c.json", "x.jsonl", "p.jsonl"):
            (c / nombre).write_text("{roto", encoding="utf-8")
        rotos = {"marcador": c / "m.json", "tablon": c / "t.json",
                 "calendario": c / "c.json", "cambios": c / "x.jsonl",
                 "puntos": c / "p.jsonl"}
        b = M.calcular(ahora=AHORA, simulaciones=50, snapshot="basura", **rotos)
        assert b["ok"] is False and b["falta"]


# ------------------------------------------------------------------
# 8. EL PANEL: APAGADO IDENTICO, ENCENDIDO CON EL BLOQUE
# ------------------------------------------------------------------


def _ficheros_de_mentira(c: Path):
    marcador, _ = _la_temporada(once=(M.RONDA_DEL_ONCE_DE_LA_FASE, ONCE))
    (c / "marcador.json").write_text(json.dumps(marcador), encoding="utf-8")
    (c / "calendario.json").write_text(json.dumps(_calendario()), encoding="utf-8")
    filas = [{"jornada": 17, "players": {str(p): [85, 17, 1_000_000] for p in ONCE}}]
    (c / "puntos.jsonl").write_text("\n".join(json.dumps(x) for x in filas) + "\n",
                                    encoding="utf-8")
    return {"marcador": c / "marcador.json", "tablon": c / "no_hay_tablon.json",
            "calendario": c / "calendario.json", "cambios": c / "no_hay_cambios.jsonl",
            "puntos": c / "puntos.jsonl"}


def _foto():
    jugadores = {str(p): {"id": p, "teamID": 4} for p in ONCE}
    jugadores["111"] = {"id": 111, "teamID": None}
    jugadores["110"] = {"id": 110, "teamID": 77}       # equipo sin nombre
    return {"catalog": {"data": {"players": jugadores,
                                 "teams": {"4": {"id": 4, "name": "Girona"}}}}}


def test_apagado_el_status_es_identico_y_no_lee_nada():
    import src.telemetry.dashboard_state as tablero

    llamadas = []

    def espia(nombre):
        def _f(*a, **k):
            llamadas.append(nombre)
            raise AssertionError(f"apagado no se llama a {nombre}")
        return _f

    base = {"meta": {"generado_en": "2026-12-31T09:00:00+00:00"},
            "summary": {"x": 1}, "lineup": [1, 2, 3]}
    with tempfile.TemporaryDirectory(prefix="remontada_") as carpeta:
        c = Path(carpeta)
        rutas = _ficheros_de_mentira(c)
        antes = tablero.save_dashboard_state(copy.deepcopy(base), c / "antes.json").read_bytes()
        with _Interruptores(), _Sustituye(M, calcular=espia("calcular"),
                                          las_fuentes=espia("las_fuentes"),
                                          el_marcador_de_la_remontada=espia("cuenta")):
            estado = copy.deepcopy(base)
            salida = tablero._publicar_el_marcador_de_la_remontada(
                estado, _foto(), [], ahora=AHORA, rutas=rutas)
        assert salida is estado and salida == base and llamadas == []
        despues = tablero.save_dashboard_state(salida, c / "despues.json").read_bytes()
        assert antes == despues
    # Y el montaje entero la llama con el tablon que ya trae la vuelta.
    fuente = inspect.getsource(tablero.build_dashboard_state)
    assert "_publicar_el_marcador_de_la_remontada(" in fuente
    assert 'board.get("events")' in fuente
    publicar = inspect.getsource(tablero._publicar_el_marcador_de_la_remontada)
    assert "activo()" in publicar and ENV not in publicar


def test_encendido_el_status_lleva_el_bloque():
    import src.telemetry.dashboard_state as tablero

    with tempfile.TemporaryDirectory(prefix="remontada_") as carpeta:
        c = Path(carpeta)
        rutas = _ficheros_de_mentira(c)
        with _Interruptores(**{ENV: "1"}):
            estado = tablero._publicar_el_marcador_de_la_remontada(
                {"meta": {}}, _foto(), [], ahora=AHORA, rutas=rutas)
            otra = tablero._publicar_el_marcador_de_la_remontada(
                {"meta": {}}, _foto(), [], ahora=AHORA, rutas=rutas)
        b = estado["marcador_de_la_remontada"]
        assert b["ok"] is True, b["falta"]
        assert b == otra["marcador_de_la_remontada"]
        assert b["texto"].startswith("A ") and "P(1.º)" in b["texto"], b["texto"]
        assert b["jornadas"]["quedan"] == 20 and b["fase"]["jornada"] == 23
        # 85 puntos en 17 jornadas = 5 por jugador. Nueve del Girona (juega
        # el 07/02): 9 x 5; el 111, sin equipo: 0; el 110, con un equipo que
        # el catalogo no nombra: no se sabe, 16 de 20 x 5 = 4.
        assert b["fase"]["puntos"][YO] == 49.0, b["fase"]
        assert b["fase"]["sin_saber"] == 1 and b["fase"]["por_jugar"] == 9
        guardado = tablero.save_dashboard_state(estado, c / "status.json")
        assert "marcador_de_la_remontada" in json.loads(guardado.read_text(encoding="utf-8"))
        # Si la cuenta revienta, el bloque lo dice y el panel sigue.
        def revienta(**_):
            raise RuntimeError("boom")
        with _Interruptores(**{ENV: "1"}), _Sustituye(M, calcular=revienta):
            roto = tablero._publicar_el_marcador_de_la_remontada({}, None, None, rutas=rutas)
        assert roto["marcador_de_la_remontada"]["ok"] is False


def test_la_tarjeta_del_panel_lo_recoge():
    status = (RAIZ / "dashboard-v8" / "src" / "lib" / "status.js").read_text(encoding="utf-8")
    assert "remontada: raw.marcador_de_la_remontada ?? null" in status
    panel = (RAIZ / "dashboard-v8" / "src" / "components" / "RemontadaPanel.jsx").read_text(
        encoding="utf-8")
    assert "if (!r || !r.texto) return null;" in panel
    assert "r.texto" in panel and "r.detalle" in panel and "r.falta" in panel
    inicio = (RAIZ / "dashboard-v8" / "src" / "pages" / "HomePage.jsx").read_text(encoding="utf-8")
    assert 'import RemontadaPanel from "../components/RemontadaPanel";' in inicio
    assert "<RemontadaPanel data={data} />" in inicio


def test_el_script_imprime_sin_red():
    import io
    from contextlib import redirect_stderr, redirect_stdout

    import importlib

    script = importlib.import_module("scripts.el_marcador_de_la_remontada")
    with tempfile.TemporaryDirectory(prefix="remontada_") as carpeta:
        c = Path(carpeta)
        rutas = _ficheros_de_mentira(c)
        (c / "foto.json").write_text(json.dumps(_foto()), encoding="utf-8")

        original = M.calcular

        def calcular(**k):
            return original(**{**k, **rutas})

        with _Interruptores(), _Sustituye(script.M, calcular=calcular):
            salida = io.StringIO()
            with redirect_stdout(salida):
                codigo = script.main(["--ahora", "2026-12-31T09:00:00",
                                      "--foto", str(c / "foto.json"),
                                      "--simulaciones", "500"])
            texto = salida.getvalue()
            assert codigo == 0, texto
            assert "EL MARCADOR DE LA REMONTADA" in texto and "P(1.º)" in texto, texto
            assert "Modo:" in texto and "J23-2" in texto, texto
            salida = io.StringIO()
            with redirect_stdout(salida):
                codigo = script.main(["--json", "--ahora", "2026-12-31T09:00:00",
                                      "--foto", str(c / "foto.json"),
                                      "--simulaciones", "500"])
            assert json.loads(salida.getvalue())["ok"] is True
            with redirect_stderr(io.StringIO()):
                assert script.main(["--ahora", "no es una hora"]) == 2


# ------------------------------------------------------------------

TESTS = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]


def main() -> None:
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
