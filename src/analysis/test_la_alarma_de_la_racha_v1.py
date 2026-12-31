"""
LA ALARMA DE LA RACHA (31/12/2026, V8). Guardias de
`BORDALAS_LA_ALARMA_DE_LA_RACHA` (`src/telemetry/la_alarma_de_la_racha.py`),
de su sitio en `las_alarmas` y de sus dos cables: el panel de cada vuelta
(`dashboard_state._publicar_la_alarma_de_la_racha`) y el panel que se sube
cuando la vuelta se cae (`el_panel_si_cae_la_vuelta.correr`, V7).

QUE SE COMPRUEBA

    1. Nace apagado, se lee en un solo sitio con el patron de la casa, al
       llamarse; tiene frase en el tablon, esta en la verja y NO va en el
       YAML. Sus rutas son las de los libros de sus dueños, y el modulo ni
       mira el reloj, ni escribe, ni sabe pedir nada a Biwenger.
    2. Sin entrar, con libros de mentira y reloj fijo: 17 h, nada; 18 h y
       19 h, la alarma «Pepe lleva N h sin entrar en Biwenger», con el dia
       que hay que entrar para no perder la racha (o que ya se habra
       perdido). Lo posterior a la hora de referencia no cuenta.
    3. El cobro: debido y no hecho, alarma («de hoy», pasada la hora de
       margen; «del dd/mm» si tocaba otro dia); hecho (tablon o la ultima
       vuelta de V10), nada; la racha leida manda si da un dia posterior
       al del ultimo cobro, y con 5 y Biwenger rechazando el canje, alarma.
    4. Libros vacios, que faltan o rotos, y entradas de cualquier forma:
       no lanza, lo dice en `sin_mirar` y no inventa alarmas.
    5. APAGADO = BASE. Los dos cables devuelven el mismo objeto sin abrir
       ningun fichero (gancho de auditoria sobre `open`). El panel caido,
       con la V7 encendida y esta apagada, sale byte a byte igual que en
       la base (3fc9ab97): huella de 300 estados de mentira, con libros de
       la racha que dispararian las dos alarmas, sacada antes de tocar
       nada y vuelta a sacar sobre una copia limpia de la base (`git
       archive 3fc9ab97`, con este modulo y esta prueba al lado).
    6. Encendido, en el panel de cada vuelta: con las alarmas de
       `las_alarmas`, las de la racha delante y la cuenta rehecha; sin
       ellas, un parte con solo estas. En el panel caido: justo detras del
       aviso de la vuelta caida, sin apilar las de otra vuelta, y el estado
       en `alarmas.racha`. Ni en un sitio ni en otro escribe nada en disco.
    7. El caso del 30/12: con la bitacora y el tablon de entonces (de
       mentira, con las mismas horas), a las 19:07 de Madrid salta «Pepe
       lleva 18 h sin entrar en Biwenger ... antes de que acabe el 31/12»;
       a las 22:20, despues de la vuelta de las 22:14, nada. Y el cobro
       siguiente, el 04/01.
    8. Nunca lanza: con lo que reviente dentro, el panel sale como entro.

    Sin red, sin credenciales y sin tocar los libros de verdad: todo en
    carpetas temporales.
"""

import contextlib
import copy
import hashlib
import io
import json
import os
import random
import shutil
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).parents[2]
sys.path.insert(0, str(RAIZ))

from src.telemetry import el_panel_si_cae_la_vuelta as V7   # noqa: E402
from src.telemetry import la_alarma_de_la_racha as R         # noqa: E402

ENV = "BORDALAS_LA_ALARMA_DE_LA_RACHA"
YAML = RAIZ / ".github" / "workflows" / "bordalas-live.yml"
ESTE = "src.analysis.test_la_alarma_de_la_racha_v1"
NOSOTROS = 14175949
OTRO = 14145555

# Los que tocan lo que se mira aqui: fuera de Actions y sin las alarmas ni
# el panel caido, salvo que la prueba los ponga.
LIMPIO = {ENV: None, V7.ENV: None, "BORDALAS_LAS_ALARMAS": None,
          "GITHUB_RUN_ID": None, "GITHUB_RUN_ATTEMPT": None}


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
        return self

    def __exit__(self, *a):
        for k, v in self.antes.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v


# Lo que se abre mientras mira (gancho de auditoria: `open` de Python, el
# de `Path.read_text` incluido). Un gancho no se quita; se enciende y se
# apaga con la lista.
_ABIERTOS = []
_MIRANDO = [False]


def _gancho(evento, args):
    if _MIRANDO[0] and evento == "open" and args:
        try:
            _ABIERTOS.append((str(args[0]), str(args[1]) if len(args) > 1 else "r"))
        except Exception:                               # noqa: BLE001
            pass


sys.addaudithook(_gancho)


@contextlib.contextmanager
def _lo_que_abre():
    _ABIERTOS.clear()
    _MIRANDO[0] = True
    try:
        yield _ABIERTOS
    finally:
        _MIRANDO[0] = False


@contextlib.contextmanager
def _el_proceso_en_madrid():
    """Pone `TZ` en Madrid y llama a `time.tzset()`; al salir, deja la de
    antes (como test_el_adelanto_jp_v1). Sin `tzset` (Windows), como este."""
    antes = os.environ.get("TZ")
    os.environ["TZ"] = "Europe/Madrid"
    if hasattr(time, "tzset"):
        time.tzset()
    try:
        yield
    finally:
        if antes is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = antes
        if hasattr(time, "tzset"):
            time.tzset()


def _utc(*a):
    return datetime(*a, tzinfo=timezone.utc)


def _madrid(*a):
    return datetime(*a, tzinfo=R.MADRID)


def _foto(carpeta) -> dict:
    """Lo que hay en una carpeta: ruta relativa -> sha256."""
    salida = {}
    for f in sorted(Path(carpeta).rglob("*")):
        if f.is_file():
            salida[f.relative_to(carpeta).as_posix()] = hashlib.sha256(f.read_bytes()).hexdigest()
    return salida


# ------------------------------------------------------------------
# LIBROS DE MENTIRA (bajo una raiz temporal, con las rutas del modulo)
# ------------------------------------------------------------------

def _escribir(ruta, texto):
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")


def la_bitacora(raiz, horas):
    """Una fila por vuelta, como `bitacora_del_saldo.apuntar_lectura`."""
    _escribir(Path(raiz) / R.BITACORA, "".join(
        json.dumps({"at": h.astimezone(timezone.utc).isoformat(), "balance": 1_922_449,
                    "maximum_bid": 22_012_449, "roster_value": 80_360_000,
                    "hours_to_reset": 7.7, "committed": 0, "source": "TABLON"}) + "\n"
        for h in horas))


def un_cobro(hora, quien=NOSOTROS):
    return {"event_id": f"c{int(hora.timestamp())}{quien}", "date": int(hora.timestamp()),
            "type": "bonus", "fixed": False, "title": "", "author": None,
            "content": [{"user": {"id": quien, "name": "x"}, "amount": 250_000,
                         "reason": "dailyStreak"}]}


def el_tablon(raiz, cobros=(), de_otros=()):
    eventos = [un_cobro(h) for h in cobros] + [un_cobro(h, OTRO) for h in de_otros]
    eventos.append({"event_id": "r", "date": 1786278446, "type": "leagueReset",
                    "content": {"type": "full"}})
    _escribir(Path(raiz) / R.TABLON, json.dumps(eventos))


def la_v10(raiz, hora, racha=None, cobrada=False, motivo=None):
    datos = {"version": "V10.13.1", "timestamp": hora.astimezone(timezone.utc).isoformat()}
    if racha is not None or cobrada:
        datos["racha"] = {"activa": True, "racha": racha, "pasos": 5,
                          "intentado": racha == 5, "cobrada": cobrada,
                          "motivo": motivo or ("COBRADA" if cobrada else "AUN_NO_TOCA"),
                          "resultado": None}
    _escribir(Path(raiz) / R.LA_ULTIMA_V10, json.dumps(datos))


def _de(parte, tipo):
    return [a for a in parte["alarmas"] if a["tipo"] == tipo]


def _de_los_libros(raiz, ahora):
    """Lo que el panel caido leeria en `raiz` (bitacora, V10 y tablon), en
    el parte puro."""
    entradas, motivo = R.las_entradas_de_la_bitacora(Path(raiz) / R.BITACORA)
    e, c, lec, _ = R.la_ultima_vuelta(Path(raiz) / R.LA_ULTIMA_V10)
    cobros, _ = R.los_cobros_del_tablon(Path(raiz) / R.TABLON, NOSOTROS)
    return R.el_parte(ahora=ahora, entradas=entradas + e, cobros=cobros + c, lecturas=lec)


# El ultimo cobro de Pepe en el tablon de verdad: mie 30/12 a las 00:17:22
# de Madrid (23:17:22 UTC del 29/12). El siguiente, el lun 04/01.
ULTIMO_COBRO = _madrid(2026, 12, 30, 0, 17, 22)
COBROS = [ULTIMO_COBRO - timedelta(days=5 * k) for k in range(6)]


# ------------------------------------------------------------------
# 1. UN LECTOR, SU FRASE, LA VERJA, NO EL YAML; RUTAS, RELOJ Y RED
# ------------------------------------------------------------------

def test_un_lector_su_frase_y_la_verja():
    assert R.ENV == ENV
    with _Entorno(**{ENV: None}):
        assert R.activa() is False
    for v in ("", "0", "no", "false", "off", "2", "apagado"):
        with _Entorno(**{ENV: v}):
            assert R.activa() is False, v
    for v in ("1", "true", "si", "sí", "yes", "on", " TRUE ", "Si", "ON"):
        with _Entorno(**{ENV: v}):
            assert R.activa() is True, v
    from src.telemetry.el_tablon import QUE_HACE
    frase = QUE_HACE.get(ENV) or ""
    assert "Pepe lleva N h sin entrar en Biwenger" in frase, frase
    assert "El cobro de la racha de hoy no se ha hecho" in frase, frase
    assert "no pide nada a Biwenger" in frase and "no toca el once" in frase, frase
    # Un solo lector, el modulo, y al llamarse (como `inventario()` de
    # scripts/los_interruptores.py, solo con los ficheros que lo nombran).
    from scripts.los_interruptores import es_guardia, ficheros, lectores, literales
    ruta = RAIZ / "src" / "telemetry" / "la_alarma_de_la_racha.py"
    assert ENV in literales(ruta), "no entra en el inventario"
    leen = sorted(
        (f.relative_to(RAIZ).as_posix(), lectores(f)[ENV]) for f in ficheros()
        if not es_guardia(f) and ENV in f.read_text(encoding="utf-8", errors="ignore")
        and ENV in lectores(f))
    assert leen == [("src/telemetry/la_alarma_de_la_racha.py", "AL_LLAMARSE")], leen
    for cable in (RAIZ / "src" / "telemetry" / "dashboard_state.py",
                  RAIZ / "src" / "telemetry" / "el_panel_si_cae_la_vuelta.py"):
        assert ENV not in lectores(cable), cable
    verja = (RAIZ / "scripts" / "run_validation_gate.py").read_text(encoding="utf-8")
    assert f'"{ESTE}"' in verja
    import inspect
    fuente = inspect.getsource(R.activa)
    assert 'str(os.environ.get(ENV, "")).strip().lower() in {' in fuente, fuente
    assert '"1", "true", "yes", "si", "sí", "on"}' in fuente, fuente
    nota = inspect.getsource(R)
    assert "AL ENCENDERLO" in nota and "test_encendido_va_en_el_yaml" in nota
    assert "--paso-0" in nota


def test_nace_apagado_no_va_en_el_yaml():
    """
    NACE APAGADO. El YAML no lo nombra (ni en el env ni en un comentario).
    Al encenderlo, esta prueba se da la vuelta (`test_encendido_va_en_el_yaml`)
    en el mismo commit.
    """
    yaml = YAML.read_text(encoding="utf-8")
    assert ENV not in yaml, "nace apagado: no va en el YAML"
    from src.analysis.el_paso_0 import interruptores_encendidos_en
    assert ENV not in interruptores_encendidos_en(yaml)


def test_las_rutas_son_las_de_sus_libros_y_los_tipos_los_de_las_alarmas():
    from src.collectors import board_history_collector as T
    from src.intelligence import bitacora_del_saldo as B
    from src.telemetry import dashboard_state as D
    from src.telemetry import las_alarmas as A
    assert R.BITACORA == B.BITACORA
    assert R.TABLON == T.BOARD_FILE
    assert R.LA_VUELTA_CAIDA == V7.LA_VUELTA_CAIDA
    assert R.LA_ULTIMA_V10 == V7.LA_ULTIMA_V10 == Path(D.FULL_AUTONOMOUS_STATUS)
    from src.estado.los_libros import rutas
    for libro in (R.BITACORA, R.TABLON, R.LA_VUELTA_CAIDA):
        assert libro.as_posix() in rutas(), libro
    from src.actions import la_racha
    assert R.PASOS == la_racha.PASOS
    from src.gestor.puja import NOSOTROS as DE_LA_PUJA
    assert R.NOSOTROS == DE_LA_PUJA == NOSOTROS
    assert (R.RACHA_SIN_ENTRAR, R.RACHA_SIN_COBRAR) == (A.RACHA_SIN_ENTRAR, A.RACHA_SIN_COBRAR)
    assert A.ORDEN[:2] == (A.RACHA_SIN_ENTRAR, A.RACHA_SIN_COBRAR)
    # Los de siempre, en el orden de siempre, detras.
    assert A.ORDEN[2:] == (A.HUECO, A.CAJA, A.PUJA, A.ADELANTO, A.CANDIDATO, A.TOCADO,
                           A.CORTA, A.LINEA, A.NO_MIRADO)


def test_no_mira_el_reloj_no_escribe_ni_pide_nada_a_biwenger():
    import ast
    import inspect
    fuente = inspect.getsource(R)
    arbol = ast.parse(fuente)
    llamadas = {n.func.attr for n in ast.walk(arbol)
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
    assert not llamadas & {"now", "utcnow", "today", "time"}, llamadas & {"now", "utcnow"}
    # (`replace` no: es el de las horas y los textos; `Path.replace` no sale.)
    assert not llamadas & {"write_text", "write_bytes", "mkdir", "unlink", "rename",
                           "touch", "rmdir", "dump"}, llamadas & {"write_text", "mkdir"}
    nombres = {n.id for n in ast.walk(arbol) if isinstance(n, ast.Name)}
    assert "open" not in nombres
    importados = {(n.module or "") for n in ast.walk(arbol) if isinstance(n, ast.ImportFrom)}
    importados |= {a.name for n in ast.walk(arbol) if isinstance(n, ast.Import) for a in n.names}
    for prohibido in ("requests", "urllib", "socket", "http", "src.biwenger"):
        assert not any(m == prohibido or m.startswith(prohibido + ".") for m in importados), (
            prohibido, importados)


# ------------------------------------------------------------------
# 2. SIN ENTRAR: 17 H NADA, 18 Y 19 H LA ALARMA
# ------------------------------------------------------------------

def test_sin_entrar_17_h_nada_19_h_alarma():
    ultima = _utc(2026, 12, 29, 23, 17, 35)            # 30/12 00:17 de Madrid
    with tempfile.TemporaryDirectory() as d:
        la_bitacora(d, [ultima - timedelta(hours=h) for h in range(30, -1, -1)])
        el_tablon(d, COBROS)
        # 17 h: nada (y el estado lo cuenta).
        p = _de_los_libros(d, ultima + timedelta(hours=17))
        assert not _de(p, R.RACHA_SIN_ENTRAR), p["alarmas"]
        assert p["estado"]["horas_sin_entrar"] == 17.0
        assert p["estado"]["ultima_entrada"] == "2026-12-30T00:17:35+01:00"
        assert p["estado"]["fuente_de_la_entrada"] == "bitacora"
        assert p["estado"]["se_pierde_si_no_entra_antes_de"] == "2027-01-01T00:00:00+01:00"
        # 17 h 59 min: nada todavia.
        assert not _de(_de_los_libros(d, ultima + timedelta(hours=17, minutes=59)),
                       R.RACHA_SIN_ENTRAR)
        # 18 h justas: la alarma.
        (a,) = _de(_de_los_libros(d, ultima + timedelta(hours=18)), R.RACHA_SIN_ENTRAR)
        assert a["texto"].startswith("Pepe lleva 18 h sin entrar en Biwenger"), a["texto"]
        # 19 h: la alarma, URGENTE, con la vuelta y el dia que hay que entrar.
        p = _de_los_libros(d, ultima + timedelta(hours=19, minutes=40))
        (a,) = _de(p, R.RACHA_SIN_ENTRAR)
        assert a["gravedad"] == "urgente" and a["clave"] == "racha_sin_entrar:"
        assert a["texto"] == (
            "Pepe lleva 19 h sin entrar en Biwenger: la última vuelta que entró fue a las "
            "00:17. Si no entra antes de que acabe el 31/12, se pierde la racha diaria "
            "(250.000 € cada 5 días)."), a["texto"]
        assert a["desde"] == "2026-12-30T00:17:35+01:00"
        assert a["datos"]["se_pierde_si_no_entra_antes_de"] == "2027-01-01T00:00:00+01:00"
        # Otro dia: «el 30/12 a las 00:17».
        (a,) = _de(_de_los_libros(d, _madrid(2026, 12, 31, 9, 0)), R.RACHA_SIN_ENTRAR)
        assert a["texto"].startswith("Pepe lleva 32 h sin entrar en Biwenger: la última vuelta "
                                     "que entró fue el 30/12 a las 00:17."), a["texto"]
        # Pasado el 31/12 entero: ya se habra perdido.
        (a,) = _de(_de_los_libros(d, _madrid(2027, 1, 1, 0, 30)), R.RACHA_SIN_ENTRAR)
        assert a["texto"].endswith("Ya ha pasado el 31/12 entero sin entrar: la racha diaria "
                                   "se habrá perdido."), a["texto"]


def test_la_entrada_mas_nueva_de_cualquier_fuente_manda():
    """La bitacora vieja no gana a una vuelta de V10, a la foto ni a la
    vuelta caida en `ok`; y lo que viene del futuro no cuenta."""
    ahora = _madrid(2026, 12, 30, 21, 0)
    vieja = [(_madrid(2026, 12, 30, 0, 17), "bitacora")]
    p = R.el_parte(ahora=ahora, entradas=vieja)
    assert _de(p, R.RACHA_SIN_ENTRAR)
    for fuente in ("vuelta", "foto", "vuelta_caida", "panel"):
        p = R.el_parte(ahora=ahora, entradas=vieja + [(_madrid(2026, 12, 30, 20, 14), fuente)])
        assert not _de(p, R.RACHA_SIN_ENTRAR), fuente
        assert p["estado"]["fuente_de_la_entrada"] == fuente
    # Una fila de dentro de una hora no es de esta vuelta; una de dentro de
    # 3 minutos, si (relojes de dos procesos).
    p = R.el_parte(ahora=ahora, entradas=vieja + [(ahora + timedelta(hours=1), "bitacora")])
    assert _de(p, R.RACHA_SIN_ENTRAR)
    p = R.el_parte(ahora=ahora, entradas=vieja + [(ahora + timedelta(minutes=3), "foto")])
    assert not _de(p, R.RACHA_SIN_ENTRAR) and p["estado"]["horas_sin_entrar"] == 0.0
    # La vuelta caida en `caida` no es una entrada; en `ok`, si.
    assert R.la_entrada_de_la_vuelta_caida({"estado": "caida", "hora_utc": "2026-12-30T19:07:05Z"}) == []
    assert R.la_entrada_de_la_vuelta_caida(
        {"estado": "ok", "hora_utc": "2026-12-30T21:14:00Z"}) == [(_utc(2026, 12, 30, 21, 14),
                                                                  "vuelta_caida")]


# ------------------------------------------------------------------
# 3. EL COBRO
# ------------------------------------------------------------------

def test_cobro_debido_y_no_hecho_alarma():
    with tempfile.TemporaryDirectory() as d:
        el_tablon(d, COBROS, de_otros=[_madrid(2027, 1, 4, 0, 20)])
        # El 03/01, nada: toca el 04/01.
        p = _de_los_libros(d, _madrid(2027, 1, 3, 23, 30))
        assert not _de(p, R.RACHA_SIN_COBRAR)
        assert p["estado"]["siguiente_cobro"] == "2027-01-04"
        assert p["estado"]["como_se_sabe"] == "por_el_ultimo_cobro"
        assert p["estado"]["ultimo_cobro"] == "2026-12-30T00:17:22+01:00"
        assert p["estado"]["cobros_que_constan"] == 6 and p["estado"]["toca_hoy"] is False
        # El mismo cobro en el tablon y en la vuelta cuenta una vez.
        la_v10(d, ULTIMO_COBRO - timedelta(minutes=4), racha=5, cobrada=True)
        assert _de_los_libros(d, _madrid(2027, 1, 3, 23, 30))["estado"]["cobros_que_constan"] == 6
        (Path(d) / R.LA_ULTIMA_V10).unlink()
        # El 04/01 a las 00:30 (la vuelta de las 00:07 aun puede estar
        # cobrando): toca hoy, sin alarma todavia.
        p = _de_los_libros(d, _madrid(2027, 1, 4, 0, 30))
        assert p["estado"]["toca_hoy"] is True and not _de(p, R.RACHA_SIN_COBRAR)
        # A la 01:15 no consta (el cobro de otro manager no cuenta): alarma.
        p = _de_los_libros(d, _madrid(2027, 1, 4, 1, 15))
        (a,) = _de(p, R.RACHA_SIN_COBRAR)
        assert a["gravedad"] == "urgente" and a["clave"] == "racha_sin_cobrar:2027-01-04"
        assert a["texto"] == (
            "El cobro de la racha de hoy no se ha hecho: tocaban 250.000 € y no constan ni "
            "en el tablón ni en la última vuelta de Pepe. Último cobro: el 30/12 a las 00:17. "
            "Se puede canjear a mano en la app de Biwenger («Canjear»)."), a["texto"]
        assert a["desde"] == "2027-01-04T00:00:00+01:00"
        assert p["estado"]["cobro_pendiente"] is True
        # Al dia siguiente sigue sin constar: «del 04/01».
        (a,) = _de(_de_los_libros(d, _madrid(2027, 1, 5, 12, 0)), R.RACHA_SIN_COBRAR)
        assert a["texto"].startswith("El cobro de la racha del 04/01 no se ha hecho"), a["texto"]


def test_cobro_hecho_nada():
    with tempfile.TemporaryDirectory() as d:
        # En el tablon.
        el_tablon(d, COBROS + [_madrid(2027, 1, 4, 0, 15, 40)])
        p = _de_los_libros(d, _madrid(2027, 1, 4, 9, 0))
        assert not p["alarmas"], p["alarmas"]
        assert p["estado"]["siguiente_cobro"] == "2027-01-09"
        assert p["estado"]["cobro_pendiente"] is False
        # Solo en la ultima vuelta de V10 (el tablon aun no lo trae).
        el_tablon(d, COBROS)
        la_v10(d, _madrid(2027, 1, 4, 0, 13), racha=5, cobrada=True)
        p = _de_los_libros(d, _madrid(2027, 1, 4, 1, 15))
        assert not _de(p, R.RACHA_SIN_COBRAR), p["alarmas"]
        assert p["estado"]["fuente_del_cobro"] == "vuelta"
        assert p["estado"]["siguiente_cobro"] == "2027-01-09"


def test_la_racha_leida_manda():
    ahora = _madrid(2027, 1, 4, 9, 0)
    cobros = [(t, "tablon") for t in COBROS]
    # La racha se reinicio (2 el 03/01): el siguiente, el 06/01; nada hoy.
    p = R.el_parte(ahora=ahora, cobros=cobros, lecturas=[(2, _madrid(2027, 1, 3, 0, 9), "foto")])
    assert not p["alarmas"] and p["estado"]["siguiente_cobro"] == "2027-01-06"
    assert p["estado"]["como_se_sabe"] == "por_la_racha_leida"
    # Una lectura de antes del ultimo cobro no cambia nada.
    p = R.el_parte(ahora=ahora, cobros=cobros, lecturas=[(4, _madrid(2026, 12, 29, 0, 9), "panel")])
    assert p["estado"]["como_se_sabe"] == "por_el_ultimo_cobro"
    # 0 el mismo dia del canje (la foto del 05/12): el siguiente, a 5 dias.
    p = R.el_parte(ahora=_madrid(2026, 12, 30, 8, 0), cobros=cobros,
                   lecturas=[(0, _madrid(2026, 12, 30, 8, 0), "foto")])
    assert p["estado"]["siguiente_cobro"] == "2027-01-04" and not p["alarmas"]
    # Con 5 y Biwenger rechazando el canje: alarma (tambien sin tablon).
    with tempfile.TemporaryDirectory() as d:
        la_v10(d, _madrid(2027, 1, 4, 1, 14), racha=5, motivo="BIWENGER_LA_RECHAZO")
        p = _de_los_libros(d, _madrid(2027, 1, 4, 1, 20))
        (a,) = _de(p, R.RACHA_SIN_COBRAR)
        assert "Racha leída: 5 de 5 (a las 01:14)." in a["texto"], a["texto"]
        assert "Último cobro" not in a["texto"]
    # Una racha que no es un numero no se lee; mas de 5 cuenta como 5.
    for rara in (None, True, "5", -1, 2.5, [], {}):
        p = R.el_parte(ahora=ahora, lecturas=[(rara, ahora, "foto")])
        assert p["estado"]["racha_leida"] is None, rara
    p = R.el_parte(ahora=ahora, lecturas=[(7, ahora, "foto")])
    assert p["estado"]["racha_leida"] == 5 and p["estado"]["siguiente_cobro"] == "2027-01-04"


# ------------------------------------------------------------------
# 4. LIBROS VACIOS O ROTOS: NO LANZA
# ------------------------------------------------------------------

def test_libros_vacios_o_rotos_no_lanza():
    ahora = _madrid(2027, 1, 4, 9, 0)
    with tempfile.TemporaryDirectory() as d:
        # Sin nada.
        p = _de_los_libros(d, ahora)
        assert p["alarmas"] == [] and p["estado"]["siguiente_cobro"] is None
        assert any("ninguna vuelta" in m for m in p["estado"]["sin_mirar"])
        # Rotos, vacios o con otra forma.
        for bitacora, tablon, v10 in (
                ("", "", ""),
                ("no es json\n{\n[1,2]\n", "{", "[]"),
                ('{"at": "ayer"}\n{"at": null}\n', '{"events": "no"}', '{"timestamp": "x"}'),
                ('"texto"\n', "[1, null, {\"type\": \"bonus\", \"content\": 7}]",
                 '{"timestamp": "2027-01-04T00:00:00Z", "racha": "no"}'),
                ('{"at": 1e400}\n', '[{"type": "bonus", "date": "hoy", "content": '
                 '[{"user": {"id": "x"}, "reason": "dailyStreak"}]}]', "null"),
        ):
            _escribir(Path(d) / R.BITACORA, bitacora)
            _escribir(Path(d) / R.TABLON, tablon)
            _escribir(Path(d) / R.LA_ULTIMA_V10, v10)
            p = _de_los_libros(d, ahora)
            assert isinstance(p["estado"], dict) and isinstance(p["alarmas"], list)
            assert not _de(p, R.RACHA_SIN_COBRAR), (bitacora, tablon, v10)
        # Un directorio donde va un fichero.
        (Path(d) / "otra").mkdir()
        for lector in (R.las_entradas_de_la_bitacora, R.los_cobros_del_tablon,
                       R.la_ultima_vuelta):
            salida = lector(Path(d) / "otra")
            assert salida[-1], lector
    # El parte con lo que sea.
    for raro in (None, "", "ayer", 7, [], {}, [(None,)], [("x", "y")], [[]], "abc",
                 [(ahora,)], [(1e400, "x")]):
        p = R.el_parte(ahora=ahora, entradas=raro, cobros=raro, lecturas=raro)
        assert isinstance(p["alarmas"], list), raro
    p = R.el_parte(ahora=None, entradas=[(ahora, "foto")])
    assert p["alarmas"] == [] and p["estado"]["sin_mirar"]
    p = R.el_parte(ahora="no es una hora")
    assert p["alarmas"] == []
    assert R.la_entrada_de_la_vuelta_caida("x") == [] and R.la_entrada_de_la_vuelta_caida(None) == []


# ------------------------------------------------------------------
# 5. APAGADO = BASE
# ------------------------------------------------------------------

def _un_dashboard():
    return {"meta": {"generated_at": "2027-01-04T09:12:00", "current_user_id": NOSOTROS,
                     "daily_streak": 4},
            "summary": {"balance": 1}, "alarmas": {"ok": True, "n": 0, "alarmas": []}}


def test_apagado_el_panel_de_la_vuelta_es_el_de_siempre():
    from src.telemetry import dashboard_state as D
    with tempfile.TemporaryDirectory() as d:
        la_bitacora(d, [_madrid(2026, 12, 30, 0, 17)])
        el_tablon(d, COBROS)
        la_v10(d, _madrid(2026, 12, 30, 0, 17), racha=5)
        foto = {"timestamp": "2026-12-30T00:10:00", "daily_streak": 5}
        for apagado in (None, "", "0", "off", "2"):
            with _Entorno(**{**LIMPIO, ENV: apagado, "BORDALAS_LAS_ALARMAS": "1"}):
                for dash in (_un_dashboard(), {}, {"alarmas": None}, None, "x"):
                    antes = copy.deepcopy(dash)
                    with _lo_que_abre() as abiertos:
                        salida = D._publicar_la_alarma_de_la_racha(
                            dash, foto, "2027-01-04T09:12:00+01:00", raiz=d)
                        tambien = R.en_el_panel_de_la_vuelta(
                            dash, foto, "2027-01-04T09:12:00+01:00", raiz=d)
                    assert salida is dash and tambien is dash and dash == antes, apagado
                    assert not abiertos, abiertos
    import inspect
    fuente = inspect.getsource(D.build_dashboard_state)
    assert "_publicar_la_alarma_de_la_racha(dashboard, snapshot, generado_en)" in fuente
    assert (fuente.index("_publicar_la_alarma_de_la_racha(")
            > fuente.index("_publicar_las_alarmas(dashboard, snapshot, generado_en)"))


def test_apagado_el_panel_caido_no_lee_nada_nuevo():
    with tempfile.TemporaryDirectory() as d:
        la_bitacora(d, [_madrid(2026, 12, 30, 0, 17)])
        el_tablon(d, COBROS)
        status = {"meta": {}, "alarmas": {"alarmas": [{"tipo": "la_vuelta_caida"}]}}
        for apagado in (None, "", "0", "off"):
            with _Entorno(**{**LIMPIO, ENV: apagado, V7.ENV: "1"}):
                antes = copy.deepcopy(status)
                with _lo_que_abre() as abiertos:
                    salida = R.en_el_panel_caido(status, base=None, ahora=_madrid(2027, 1, 4, 9),
                                                 caida=None, caida_ruta=Path(d) / R.LA_VUELTA_CAIDA)
                assert salida is status and status == antes and not abiertos, abiertos


# LA HUELLA DEL PANEL CAIDO, APAGADO
#
#     300 estados de mentira de la vuelta caida (panel en el arbol, de
#     Cloudflare, minimo o sin Cloudflare; caida de esta vuelta, de otra,
#     en ok o sin libro; la ultima vuelta de V10 con o sin racha; panel del
#     gestor o no; dentro y fuera de Actions; la base con o sin alarmas de
#     la racha de otra vuelta) y, en todos, una bitacora y un tablon que
#     dispararian las dos alarmas. De cada uno: lo que devuelve `correr`, el
#     panel escrito (bytes), la bandera de subir y lo que habia en la
#     carpeta. Con la V7 encendida y esta apagada. Sacada de la base
#     (3fc9ab97) antes de tocar `el_panel_si_cae_la_vuelta.py`, y otra vez
#     sobre una copia limpia de la base: la misma, con TZ Madrid y UTC.

HUELLA_DE_LA_BASE = "37a489e99a46d939"
ESTADOS_DE_LA_HUELLA = 300


def _un_estado_del_panel_caido(g, d):
    rutas = {
        "arbol": d / V7.EL_PANEL, "de_kv": d / V7.LA_DE_KV, "pide": d / V7.PIDE,
        "sube": d / V7.SUBE, "caida_ruta": d / V7.LA_VUELTA_CAIDA,
        "ultima_v10": d / V7.LA_ULTIMA_V10,
        "gestor_ruta": d / "docs" / "EL-PANEL-DEL-GESTOR.json",
    }
    ahora = _utc(2026, 12, 29, 12) + timedelta(minutes=g.randrange(0, 60 * 24 * 8))
    buena = ahora - timedelta(minutes=g.randrange(30, 60 * 60))
    base = {"meta": {"generated_at": buena.astimezone(R.MADRID).replace(tzinfo=None).isoformat(
                         timespec="seconds"), "mode": "LIVE", "current_user_id": NOSOTROS},
            "summary": {"balance": g.randrange(10 ** 7)}}
    if g.random() < 0.5:
        base["meta"]["daily_streak"] = g.randrange(0, 6)
    if g.random() < 0.6:
        alarmas = [{"tipo": "jugador_tocado", "gravedad": "aviso", "texto": "x",
                    "clave": "jugador_tocado:7"}]
        if g.random() < 0.5:
            alarmas.insert(0, {"tipo": "racha_sin_entrar", "gravedad": "urgente", "texto": "y",
                               "clave": "racha_sin_entrar:"})
        if g.random() < 0.3:
            alarmas.insert(0, {"tipo": "la_vuelta_caida", "gravedad": "urgente", "texto": "z",
                               "clave": "la_vuelta_caida:"})
        base["alarmas"] = {"ok": True, "n": len(alarmas), "alarmas": alarmas,
                           "racha": {"vieja": True} if g.random() < 0.3 else None}
    donde = g.randrange(4)
    if donde == 0:
        _escribir(rutas["arbol"], json.dumps(base))
    elif donde == 1:
        _escribir(rutas["de_kv"], " letrero\n" + json.dumps(base))
    elif donde == 2:
        _escribir(rutas["de_kv"], "Value not found\n")
    if g.random() < 0.7:
        hora = ahora - timedelta(minutes=g.randrange(0, 60 * 9))
        _escribir(rutas["caida_ruta"], json.dumps({
            "version": 1, "estado": g.choice(("caida", "caida", "ok")), "paso": "login",
            "codigo": g.choice((403, 401, None)), "mensaje": "Not allowed",
            "hora_utc": V7._iso_utc(hora), "desde_utc": V7._iso_utc(hora - timedelta(hours=3)),
            "seguidas": g.randrange(1, 30), "vuelta": g.choice(("1.1", "2.1", None))}))
    if g.random() < 0.7:
        datos = {"timestamp": (buena - timedelta(minutes=g.randrange(0, 20))).isoformat()}
        if g.random() < 0.5:
            datos["racha"] = {"racha": g.randrange(0, 6), "cobrada": g.random() < 0.3}
        _escribir(rutas["ultima_v10"], json.dumps(datos))
    if g.random() < 0.7:
        _escribir(rutas["gestor_ruta"], json.dumps({"entradas": [
            {"fecha": "2026-12-30T08:24+01:00", "tipo": "urgente", "titulo": "t", "texto": "x"}]}))
    # Los libros de la racha: vuelta buena de hace 2 dias y cobro de hace 6.
    la_bitacora(d, [ahora - timedelta(hours=48 + h) for h in range(5)])
    el_tablon(d, [ahora - timedelta(days=6, hours=k) for k in range(3)])
    entorno = {"GITHUB_RUN_ID": g.choice(("1", "2", None)), "GITHUB_RUN_ATTEMPT": None}
    return rutas, ahora, entorno


def la_huella_del_panel_caido(n=ESTADOS_DE_LA_HUELLA, encendida=None) -> str:
    """La huella de `V7.correr` en `n` estados, con la V7 encendida y esta
    como diga `encendida` (None = sin la variable)."""
    h = hashlib.sha256()
    # Una sola carpeta, vaciada entre estado y estado: la verja apunta cada
    # ruta que se lee con la carpeta de estado dentro, y 300 carpetas son
    # miles de lineas en su salida.
    with tempfile.TemporaryDirectory() as carpeta:
        d = Path(carpeta)
        for i in range(n):
            for hijo in list(d.iterdir()):
                shutil.rmtree(hijo) if hijo.is_dir() else hijo.unlink()
            g = random.Random(f"racha-{i}")
            rutas, ahora, entorno = _un_estado_del_panel_caido(g, d)
            with _Entorno(**{**LIMPIO, V7.ENV: "1", ENV: encendida, **entorno}):
                with contextlib.redirect_stdout(io.StringIO()):
                    codigo = V7.correr(antes=False, ahora=ahora, **rutas)
            panel = rutas["arbol"].read_bytes() if rutas["arbol"].exists() else b"-"
            # La carpeta temporal sale en algun mensaje (el gestor que no
            # existe): se cambia por su nombre fijo.
            panel = panel.replace(str(d).encode(), b"<carpeta>")
            h.update(f"{i}|{codigo}|{rutas['sube'].exists()}|".encode())
            h.update(panel)
            # El resto de la carpeta (el panel ya va arriba, sin la carpeta).
            resto = {k: v for k, v in _foto(d).items() if k != V7.EL_PANEL.as_posix()}
            h.update(json.dumps(sorted(resto.items())).encode())
    return h.hexdigest()[:16]


def test_apagado_el_panel_caido_es_el_de_la_base():
    for apagado in (None, "0", "off"):
        assert la_huella_del_panel_caido(encendida=apagado) == HUELLA_DE_LA_BASE, apagado


def test_encendido_la_huella_cambia():
    """Que la huella mira lo que hay que mirar: encendida, cambia."""
    assert la_huella_del_panel_caido(n=40, encendida="1") != la_huella_del_panel_caido(n=40)


# ------------------------------------------------------------------
# 6. ENCENDIDO: EN LOS DOS PANELES, SIN ESCRIBIR NADA
# ------------------------------------------------------------------

def _con_alarmas():
    """Un dashboard con el parte de `las_alarmas` (V2) ya puesto."""
    dash = _un_dashboard()
    dash["alarmas"] = {
        "ok": True, "version": 2, "at": "2027-01-04T09:12:00+01:00", "n": 2, "urgentes": 1,
        "avisos": 1, "infos": 0, "ronda_en_juego": None,
        "alarmas": [
            {"tipo": "hueco_en_el_once", "gravedad": "urgente", "jugador_id": 7, "nombre": "X",
             "texto": "hueco", "desde": None, "clave": "hueco_en_el_once:7", "datos": {}},
            {"tipo": "jugador_tocado", "gravedad": "aviso", "jugador_id": 8, "nombre": "Y",
             "texto": "tocado", "desde": None, "clave": "jugador_tocado:8", "datos": {}}],
        "sin_mirar": []}
    return dash


def test_encendido_el_panel_de_la_vuelta():
    from src.telemetry import dashboard_state as D
    with tempfile.TemporaryDirectory() as d:
        el_tablon(d, COBROS)
        la_v10(d, _madrid(2026, 12, 30, 0, 17), racha=5)
        # La foto de esta vuelta es de hace 33 h (el panel se monta con una
        # foto vieja) y el cobro del 04/01 no consta.
        foto = {"timestamp": "2027-01-03T00:10:00", "daily_streak": 4}
        antes = _foto(d)
        # La foto y la hora del panel van sin zona (la del proceso, que en el
        # job es Madrid).
        with _Entorno(**{**LIMPIO, ENV: "1"}), _el_proceso_en_madrid():
            dash = D._publicar_la_alarma_de_la_racha(
                _con_alarmas(), foto, "2027-01-04T09:12:00", raiz=d)
            claves = [a["clave"] for a in dash["alarmas"]["alarmas"]]
            assert claves == ["racha_sin_entrar:", "racha_sin_cobrar:2027-01-04",
                              "hueco_en_el_once:7", "jugador_tocado:8"], claves
            p = dash["alarmas"]
            assert (p["n"], p["urgentes"], p["avisos"], p["infos"]) == (4, 3, 1, 0), p
            assert p["racha"]["siguiente_cobro"] == "2027-01-04"
            assert p["racha"]["fuente_de_la_entrada"] == "foto"
            assert p["racha"]["ultima_entrada"] == "2027-01-03T00:10:00+01:00"
            assert "solo_la_racha" not in p
            # Otra vez sobre el mismo: no se apilan.
            otra = D._publicar_la_alarma_de_la_racha(dash, foto, "2027-01-04T09:12:00", raiz=d)
            assert [a["clave"] for a in otra["alarmas"]["alarmas"]] == claves
            # Sin las alarmas de la V2: un parte con solo estas.
            sola = D._publicar_la_alarma_de_la_racha(
                _un_dashboard() | {"alarmas": None}, foto, "2027-01-04T09:12:00", raiz=d)
            assert sola["alarmas"]["solo_la_racha"] is True
            assert [a["tipo"] for a in sola["alarmas"]["alarmas"]] == [
                "racha_sin_entrar", "racha_sin_cobrar"]
            assert sola["alarmas"]["n"] == 2 and sola["alarmas"]["version"] == 2
            # Una foto de ahora, cobrada en el tablon: nada que decir, y el
            # estado sigue en `alarmas.racha`.
            el_tablon(d, COBROS + [_madrid(2027, 1, 4, 0, 15)])
            bien = D._publicar_la_alarma_de_la_racha(
                _con_alarmas(), {"timestamp": "2027-01-04T09:07:40", "daily_streak": 0},
                "2027-01-04T09:12:00", raiz=d)
            assert [a["clave"] for a in bien["alarmas"]["alarmas"]] == [
                "hueco_en_el_once:7", "jugador_tocado:8"]
            assert bien["alarmas"]["racha"]["siguiente_cobro"] == "2027-01-09"
            assert bien["alarmas"]["racha"]["horas_sin_entrar"] == 0.1
        el_tablon(d, COBROS)
        # Solo lee: lo unico que cambio en la carpeta es el tablon que se
        # reescribio aqui mismo.
        assert _foto(d) == antes


def test_encendido_el_panel_caido():
    with tempfile.TemporaryDirectory() as carpeta:
        d = Path(carpeta)
        rutas = {
            "arbol": d / V7.EL_PANEL, "de_kv": d / V7.LA_DE_KV, "pide": d / V7.PIDE,
            "sube": d / V7.SUBE, "caida_ruta": d / V7.LA_VUELTA_CAIDA,
            "ultima_v10": d / V7.LA_ULTIMA_V10,
            "gestor_ruta": d / "docs" / "EL-PANEL-DEL-GESTOR.json"}
        base = {"meta": {"generated_at": "2027-01-03T00:17:35", "mode": "LIVE",
                         "current_user_id": NOSOTROS, "daily_streak": 4},
                "alarmas": {"ok": True, "n": 2, "alarmas": [
                    {"tipo": "racha_sin_entrar", "gravedad": "urgente", "texto": "vieja",
                     "clave": "racha_sin_entrar:"},
                    {"tipo": "jugador_tocado", "gravedad": "aviso", "texto": "x",
                     "clave": "jugador_tocado:7"}]}}
        ahora = _utc(2027, 1, 4, 1, 7, 30)                # 04/01 02:07 de Madrid
        la_bitacora(d, [_madrid(2027, 1, 3, 0, 17, 35) - timedelta(hours=h) for h in range(5)])
        el_tablon(d, COBROS)

        def una_vez(encendida):
            for f in (rutas["arbol"], rutas["sube"], rutas["caida_ruta"]):
                if f.exists():
                    f.unlink()
            _escribir(rutas["arbol"], json.dumps(base))
            _escribir(rutas["caida_ruta"], json.dumps({
                "version": 1, "estado": "caida", "paso": "login", "codigo": 403,
                "mensaje": "Not allowed", "hora_utc": V7._iso_utc(ahora),
                "desde_utc": "2027-01-03T00:07:05Z", "seguidas": 25, "vuelta": "1.1"}))
            salida = io.StringIO()
            with _Entorno(**{**LIMPIO, V7.ENV: "1", ENV: encendida}):
                with contextlib.redirect_stdout(salida):
                    codigo = V7.correr(antes=False, ahora=ahora, **rutas)
            assert codigo == 0
            return json.loads(rutas["arbol"].read_text(encoding="utf-8")), _foto(d), salida.getvalue()

        apagada, carpeta_apagada, log_apagado = una_vez(None)
        s, carpeta_encendida, log = una_vez("1")
        claves = [a["clave"] for a in s["alarmas"]["alarmas"]]
        assert claves == ["la_vuelta_caida:", "racha_sin_entrar:", "racha_sin_cobrar:2027-01-04",
                          "jugador_tocado:7"], claves
        assert [a["clave"] for a in apagada["alarmas"]["alarmas"]] == [
            "la_vuelta_caida:", "racha_sin_entrar:", "jugador_tocado:7"]
        (sin_entrar,) = [a for a in s["alarmas"]["alarmas"] if a["tipo"] == "racha_sin_entrar"]
        assert sin_entrar["texto"].startswith(
            "Pepe lleva 25 h sin entrar en Biwenger: la última vuelta que entró fue el 03/01 a "
            "las 00:17. Si no entra antes de que acabe el 04/01, se pierde la racha diaria"), (
            sin_entrar["texto"])
        assert (s["alarmas"]["n"], s["alarmas"]["urgentes"], s["alarmas"]["avisos"]) == (4, 3, 1)
        assert s["alarmas"]["racha"]["fuente_de_la_entrada"] in ("bitacora", "panel")
        assert "racha" not in apagada["alarmas"]
        assert "LA ALARMA DE LA RACHA: Pepe lleva 25 h" in log and "LA ALARMA" not in log_apagado
        # Fuera del panel, la carpeta es la misma: no escribe nada mas.
        panel = V7.EL_PANEL.as_posix()
        assert ({k: v for k, v in carpeta_encendida.items() if k != panel}
                == {k: v for k, v in carpeta_apagada.items() if k != panel})
        # Fuera de las alarmas, el panel es el mismo.
        assert {k: v for k, v in s.items() if k != "alarmas"} == {
            k: v for k, v in apagada.items() if k != "alarmas"}


def test_la_raiz_de_los_libros():
    assert R.la_raiz_de(None) == Path()
    assert R.la_raiz_de(R.LA_VUELTA_CAIDA) == Path()
    assert R.la_raiz_de(Path("/x/y") / R.LA_VUELTA_CAIDA) == Path("/x/y")
    assert R.la_raiz_de("/x/y/otro.json") == Path("/x/y")
    assert R.la_raiz_de(7) == Path()


# ------------------------------------------------------------------
# 7. EL CASO DEL 30/12
# ------------------------------------------------------------------

def test_el_caso_del_30_12():
    """La bitacora del saldo del 29-30/12 (horas de verdad, filas de
    mentira): la ultima vuelta que entro antes de la caida fue a las
    00:17:35 de Madrid y la siguiente a las 22:14:39. El ultimo cobro, a las
    00:17:22."""
    filas = [_utc(2026, 12, 29, 23, 17, 35) - timedelta(hours=h) for h in range(24, -1, -1)]
    filas.append(_utc(2026, 12, 30, 21, 14, 39))
    with tempfile.TemporaryDirectory() as d:
        la_bitacora(d, filas)
        el_tablon(d, COBROS)
        # 18:17 de Madrid: 18 h, salta.
        (a,) = _de(_de_los_libros(d, _madrid(2026, 12, 30, 18, 17, 40)), R.RACHA_SIN_ENTRAR)
        assert a["texto"].startswith("Pepe lleva 18 h"), a["texto"]
        # 19:07 de Madrid (la vuelta de las 18:07 UTC).
        p = _de_los_libros(d, _madrid(2026, 12, 30, 19, 7))
        (a,) = _de(p, R.RACHA_SIN_ENTRAR)
        assert a["texto"] == (
            "Pepe lleva 18 h sin entrar en Biwenger: la última vuelta que entró fue a las "
            "00:17. Si no entra antes de que acabe el 31/12, se pierde la racha diaria "
            "(250.000 € cada 5 días)."), a["texto"]
        assert not _de(p, R.RACHA_SIN_COBRAR)
        assert p["estado"]["siguiente_cobro"] == "2027-01-04"
        # 22:20, despues de la vuelta de las 22:14: nada.
        p = _de_los_libros(d, _madrid(2026, 12, 30, 22, 20))
        assert p["alarmas"] == [] and p["estado"]["horas_sin_entrar"] == 0.1


# ------------------------------------------------------------------
# 8. NUNCA LANZA
# ------------------------------------------------------------------

@contextlib.contextmanager
def _en_una_carpeta_vacia():
    """Corre en una carpeta temporal: lo que se lea con la ruta relativa
    de un libro (sin raiz) no es el libro de verdad."""
    antes = os.getcwd()
    with tempfile.TemporaryDirectory() as carpeta:
        os.chdir(carpeta)
        try:
            yield Path(carpeta)
        finally:
            os.chdir(antes)


def test_nunca_lanza():
    from src.telemetry import dashboard_state as D
    with _Entorno(**{**LIMPIO, ENV: "1"}), _en_una_carpeta_vacia() as vacia:
        for dash in (None, "x", 7, [], {}, {"alarmas": "x"}, {"alarmas": {"alarmas": "x"}},
                     {"meta": "x", "alarmas": {"alarmas": [None, 3]}}):
            for foto in (None, "x", {}, {"timestamp": 7, "daily_streak": "x"}):
                for generado in (None, "", "ayer", 7):
                    with tempfile.TemporaryDirectory() as d:
                        D._publicar_la_alarma_de_la_racha(dash, foto, generado, raiz=d)
                        R.en_el_panel_de_la_vuelta(dash, foto, generado, raiz=Path(d) / "no")
        for status in (None, "x", {}, {"alarmas": None}, {"alarmas": {"alarmas": "x"}},
                       {"alarmas": {"alarmas": [None, {"tipo": "la_vuelta_caida"}]}}):
            for base in (None, "x", {"meta": "x"}, {"meta": {"generated_at": "ayer"}}):
                R.en_el_panel_caido(status, base=base, ahora=None, caida="x", caida_ruta=7)
                R.en_el_panel_caido(status, base=base, ahora=_utc(2027, 1, 4), caida=None,
                                    caida_ruta="/no/existe/la_vuelta_caida.json",
                                    ultima_v10="/no/existe")
        # Con lo que reviente dentro, el panel sale como entro.
        viejo = R.el_parte

        def revienta(**_):
            raise RuntimeError("dentro")

        R.el_parte = revienta
        try:
            dash = _con_alarmas()
            copia = copy.deepcopy(dash)
            with contextlib.redirect_stdout(io.StringIO()) as salida:
                assert D._publicar_la_alarma_de_la_racha(dash, {}, "2027-01-04T09:00:00") is dash
            assert dash == copia and "no se pudo" in salida.getvalue()
            status = {"alarmas": {"alarmas": [{"tipo": "la_vuelta_caida"}]}}
            copia = copy.deepcopy(status)
            with contextlib.redirect_stdout(io.StringIO()):
                assert R.en_el_panel_caido(status, ahora=_utc(2027, 1, 4)) is status
            assert status == copia
        finally:
            R.el_parte = viejo
        # Y no ha escrito nada.
        assert not any(vacia.iterdir()), list(vacia.iterdir())


TESTS = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]


def main() -> None:
    if "--huella" in sys.argv:
        print(la_huella_del_panel_caido())
        return
    fallos = 0
    for test in TESTS:
        try:
            test()
            print(f"OK   {test.__name__}")
        except AssertionError as error:
            fallos += 1
            print(f"FALLA {test.__name__}: {error}")
        except Exception as error:                      # noqa: BLE001
            fallos += 1
            print(f"FALLA {test.__name__}: {type(error).__name__}: {error}")
    print("=" * 60)
    print(f"{len(TESTS) - fallos}/{len(TESTS)} en verde")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
