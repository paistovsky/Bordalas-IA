"""
LAS ALARMAS, LOS ARREGLOS DE LA V3 (09/12/2026).

El interruptor es el de la V2, `BORDALAS_LAS_ALARMAS` (apagado). Con el
puesto, el panel pide `el_parte(..., arreglos=True)`; apagado no se
publica nada, y `el_parte` sin `arreglos` da lo de la V2.

QUE SE COMPRUEBA, ENCENDIDO Y APAGADO

    (a) Con la ronda en juego (o la veda del aplazado) lo del once sale
        como INFO y dice «el once no se toca»; al acabar la ronda vuelve a
        URGENTE con el mismo `desde`. Es la misma regla que el once
        (`el_once_no_se_toca_en_juego`), hora a hora sobre el calendario
        real del 05/12. Sin calendario no se rebaja nada y se dice.
    (b) El adelanto de JP: los nuestros, los de `fichar` y las pujas vivas
        que JP da en duda, lesionados o sancionados con Biwenger en ok, con
        la lectura del lector de verdad (de su cache, sin red); una lectura
        vieja, futura o que falta, y una orden que no se lee, se dicen.
        Revision del 09/12: la lectura de la misma vuelta (escrita por el
        lector unos segundos despues de `generado_en`, como el adelanto)
        vale y da la alarma por el panel, vuelta a vuelta; una orden que el
        bot ya no cumple (caducada) no pide nada; quien no tiene ficha o
        estado de Biwenger se dice; y sin la hora de la foto no se mira JP
        (nunca el reloj del sistema).
    (c) El panel no se calla: la foto que falta, una comprobacion que
        falla, todo que falla, el calendario, la orden y el libro rotos
        salen como «No se pudo mirar ...», nunca como una lista vacia.
    (d) El libro del `desde`: puro (entra, sale, lo no mirado se queda),
        leer y guardar (solo si cambia, atomico), entre vueltas del panel,
        registrado en los libros y en el `.gitignore`, y no escrito
        apagado ni por el script.
    Y el script de los agentes, la frase de QUE_HACE, la verja y el YAML
    sin el interruptor.

    No lee `data/` ni `config/` de verdad (todo va a carpetas temporales),
    no sale a la red y no mira el reloj: la hora se pasa. Quita los
    interruptores ajenos mientras corre (doctrina 104).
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

from datetime import datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).parents[2]
sys.path.insert(0, str(RAIZ))

from src.telemetry import las_alarmas as A                    # noqa: E402
from src.telemetry import test_las_alarmas_v1 as V1           # noqa: E402

ENV = A.ENV

# Los que podrian tocar lo que se mide aqui y no son de esta guardia: se
# quitan mientras corre (doctrina 104). Las alarmas no los leen; es
# blindaje por si algun dia lo hacen.
AJENOS = {
    "BORDALAS_EL_ADELANTO_JP": None,
    "BORDALAS_EL_ONCE_NO_SE_TOCA_EN_JUEGO": None,
    "BORDALAS_LA_VEDA_DEL_APLAZADO": None,
    "BORDALAS_LA_ORDEN_DEL_GESTOR": None,
    "BORDALAS_MODO_SEGURO": None,
}

STATUS_0512 = V1.STATUS_0512
CALENDARIO_0512 = V1.CALENDARIO_0512
_Entorno = V1._Entorno
_Espia = V1._Espia
_de = V1._de
_foto = V1._foto
_plantilla = V1._plantilla
_con = V1._con
_jug = V1._jug
ONCE = V1.ONCE

# Sobre el calendario real del 05/12: la J15 en juego (la hora de las
# fotos fabricadas, sab 05/12 08:12), la veda del aplazado de la J8 (mar
# 08/12) y nada (jue 10/12, la J16 empieza el vie 11/12 21:00).
EN_JUEGO = "2026-12-05T08:12:43"
VEDA = "2026-12-08T10:00:00+01:00"
LIBRE = "2026-12-10T10:00:00+01:00"


def _hora(texto):
    return A._hora(texto)


# V3.1: la zona del proceso. Cambiarla necesita `time.tzset` (no esta en
# Windows: ahi se prueba solo la zona en la que corre).
PUEDE_CAMBIAR_LA_ZONA = hasattr(time, "tzset")
ZONAS = ("Europe/Madrid", "UTC", "America/New_York") if PUEDE_CAMBIAR_LA_ZONA else (None,)


@contextlib.contextmanager
def _en_la_zona(zona):
    """Pone `TZ` y llama a `time.tzset()`; al salir, deja la de antes (como
    test_el_once_se_apunta_despues_v1). Con None, no toca nada."""
    if zona is None or not PUEDE_CAMBIAR_LA_ZONA:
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


def _jp(filas=None, ahora=LIBRE, horas_antes=0.5, **mas):
    """Una lectura de JP con la forma de `leer_el_mercado`."""
    leido = _hora(ahora) - timedelta(hours=horas_antes)
    jugadores = {999: {"id": 999, "estado": "check", "desc": "Disponible"}}
    for pid, (estado, desc) in (filas or {}).items():
        jugadores[pid] = {"id": pid, "estado": estado, "desc": desc, "nombre": f"#{pid}"}
    return {"ok": True, "leido_en": leido.isoformat(), "jugadores": jugadores, **mas}


def _parte(status, *, ahora=LIBRE, **kw):
    kw.setdefault("calendario", CALENDARIO_0512)
    kw.setdefault("orden", {"fichar": []})
    if "jp" not in kw:
        kw["jp"] = _jp(ahora=ahora or (status or {}).get("meta", {}).get("generated_at"))
    return A.el_parte(status, ahora=ahora, arreglos=True, **kw)


def _sin(parte, tipo=A.NO_MIRADO):
    return [a for a in parte["alarmas"] if a["tipo"] != tipo]


# ============================================================
# (a) CON LA RONDA EN JUEGO, EL ONCE NO SE TOCA
# ============================================================

def test_a_la_foto_real_con_la_j15_en_juego():
    with _Entorno(**AJENOS):
        # Sab 05/12 08:12, la J15 en juego: Ramon (40 % para la J16, en el
        # once guardado) ya no pide nada.
        p = _parte(STATUS_0512, ahora=None, jp=_jp(ahora="2026-12-05T08:12:43"))
        assert p["ok"] and p["version"] == A.VERSION_CON_ARREGLOS
        assert p["ronda_en_juego"] == "ronda en juego, la J15 (04/12 21:00 - 07/12 21:00)", p
        (ramon,) = _de(p, A.TOCADO, 41411)
        assert ramon["gravedad"] == A.INFO, ramon
        assert ramon["texto"].startswith("Ronda en juego, la J15 (04/12 21:00 - 07/12 21:00): "
                                         "el once no se toca.")
        assert "¿Se mantiene" not in ramon["texto"] and "Se mira al acabar la ronda." in ramon["texto"]
        assert ramon["datos"]["ronda_en_juego"] == p["ronda_en_juego"]
        assert p["urgentes"] == 0 and p["infos"] == 1, p
        # Lo que no es del once, igual que en la V2 (Yamal, la plantilla).
        (yamal,) = _de(p, A.TOCADO, 26271)
        assert yamal["gravedad"] == A.AVISO and yamal["desde"] == "2026-12-02"

        # Mar 08/12 10:00: sin ronda en juego, pero la proxima es el aplazado
        # de la J8 (la veda): tampoco se toca.
        veda = _parte(STATUS_0512, ahora=VEDA, previas=p["alarmas"])
        (ramon_veda,) = _de(veda, A.TOCADO, 41411)
        assert ramon_veda["gravedad"] == A.INFO
        assert ramon_veda["texto"].startswith(
            "Veda del aplazado, la próxima ronda es la J8 aplazada (09/12 20:00): el once no se toca.")

        # Jue 10/12 10:00, sin ronda ni veda: URGENTE otra vez, la misma
        # clave y el mismo `desde`.
        libre = _parte(STATUS_0512, ahora=LIBRE, previas=veda["alarmas"])
        (ramon_libre,) = _de(libre, A.TOCADO, 41411)
        assert ramon_libre["gravedad"] == A.URGENTE and libre["ronda_en_juego"] is None
        assert ramon_libre["texto"].endswith("¿Se mantiene o entra otro?")
        assert ramon_libre["clave"] == ramon["clave"]
        assert ramon_libre["desde"] == ramon["desde"] == "2026-12-05T08:12+01:00"

        # APAGADO (la V2, lo que se arregla): con la J15 en juego pedia
        # cambiar el once.
        v2 = A.el_parte(STATUS_0512, calendario=CALENDARIO_0512)
        (ramon_v2,) = _de(v2, A.TOCADO, 41411)
        assert ramon_v2["gravedad"] == A.URGENTE and "¿Se mantiene o entra otro?" in ramon_v2["texto"]
        assert "infos" not in v2 and "ronda_en_juego" not in v2 and v2["version"] == A.VERSION


def test_a_lo_que_toca_el_once_y_lo_que_no():
    with _Entorno(**AJENOS):
        plantilla = _con(_con(_con(_plantilla(), 12, status="injured"), 7, starter_probability=30.0),
                         14, status="doubt")
        once = [x for x in ONCE if x != 13] + [99]          # 99: vendido
        for ahora, del_once in ((None, A.INFO), (LIBRE, A.URGENTE)):
            p = _parte(_foto(plantilla, once=once), ahora=ahora,
                       jp=_jp(ahora=ahora or EN_JUEGO))
            (h12,) = _de(p, A.HUECO, 12)
            (h99,) = _de(p, A.HUECO, 99)
            (t7,) = _de(p, A.TOCADO, 7)
            (t14,) = _de(p, A.TOCADO, 14)
            for a in (h12, h99, t7):
                assert a["gravedad"] == del_once, (ahora, a)
                if del_once == A.INFO:
                    assert "el once no se toca" in a["texto"] and "Se mira al acabar la ronda." in a["texto"]
                    assert "Hay que" not in a["texto"] and "¿" not in a["texto"], a["texto"]
            # Fuera del once: aviso, con o sin ronda.
            assert t14["gravedad"] == A.AVISO and t14["texto"].endswith("No está en el once.")

        # Un once guardado de 10, con la ronda en juego.
        p = _parte(_foto(once=ONCE[:-1]), ahora=None, jp=_jp(ahora=EN_JUEGO))
        (h,) = _de(p, A.HUECO)
        assert h["gravedad"] == A.INFO and h["clave"] == "hueco_en_el_once:faltan"
        assert "10 jugadores" in h["texto"] and "el once no se toca" in h["texto"]

        # APAGADO: lo mismo con la V2 es urgente aunque la J15 este en juego.
        v2 = A.el_parte(_foto(plantilla, once=once), calendario=CALENDARIO_0512)
        assert {a["gravedad"] for a in v2["alarmas"] if a["tipo"] == A.HUECO} == {A.URGENTE}


def test_a_la_misma_regla_que_el_once():
    """Hora a hora del 01/12 al 22/12: el arreglo rebaja justo cuando el
    once no se guardaria (con sus dos interruptores puestos), y la ronda
    en juego es la de `jornada_en_curso`."""
    from src.analysis import el_once_no_se_toca_en_juego as M
    from src.analysis.la_proxima_jornada import jornada_en_curso

    inicio = _hora("2026-12-01T00:00:00+01:00")
    rebajadas = 0
    with _Entorno(**{**AJENOS, M.ENV: "1", M.ENV_VEDA: "1"}):
        for h in range(0, 22 * 24, 3):
            t = inicio + timedelta(hours=h)
            etiqueta, motivo = A.la_ronda_en_juego(CALENDARIO_0512, t)
            assert motivo is None, (t, motivo)
            assert bool(etiqueta) == bool(M.por_que_no_se_guarda(t, CALENDARIO_0512)), t
            en_juego = bool(etiqueta) and etiqueta.startswith("ronda en juego")
            assert en_juego == jornada_en_curso(t, CALENDARIO_0512), t
            rebajadas += bool(etiqueta)
    assert 20 < rebajadas < 22 * 8, rebajadas


def test_a_sin_calendario_no_se_rebaja_y_se_dice():
    from src.analysis import la_proxima_jornada as P

    with _Entorno(**AJENOS):
        plantilla = _con(_plantilla(), 12, status="injured")
        for calendario, motivo in ((None, "no hay calendario"), ({}, "el calendario no trae ninguna ronda"),
                                   ([1, 2], "no hay calendario")):
            p = _parte(_foto(plantilla), ahora=None, calendario=calendario, jp=_jp(ahora=EN_JUEGO))
            (h,) = _de(p, A.HUECO, 12)
            assert h["gravedad"] == A.URGENTE and p["ronda_en_juego"] is None
            (c,) = [a for a in p["alarmas"] if a["clave"] == "no_se_pudo_mirar:calendario"]
            assert c["texto"].startswith(f"No se pudo mirar el calendario de LaLiga: {motivo}.")
            assert "el once no se toca" in c["texto"] and c["gravedad"] == A.AVISO

        # El motivo de quien no pudo leerlo manda.
        p = _parte(_foto(plantilla), ahora=None, calendario=None, jp=_jp(ahora=EN_JUEGO),
                   motivos={"calendario": "no existe el calendario de produccion"})
        (c,) = [a for a in p["alarmas"] if a["clave"] == "no_se_pudo_mirar:calendario"]
        assert "no existe el calendario de produccion" in c["texto"]

        # Con None NO se lee el calendario de produccion.
        leidos = []
        original = P._leer
        P._leer = lambda cal: leidos.append(cal) or original(cal)
        try:
            assert A.la_ronda_en_juego(None, _hora(LIBRE)) == (None, "no hay calendario")
            assert A.la_ronda_en_juego(CALENDARIO_0512, None) == (None, "sin la hora de la foto")
        finally:
            P._leer = original
        assert leidos == [], leidos


# ============================================================
# (b) EL ADELANTO DE JP
# ============================================================

def _la_foto_del_adelanto():
    """12 y 3 en el once; 14 fuera; puja viva por 50; 60 en `fichar`
    (solo en el catalogo); 70 en el mercado, ni nuestro ni con puja."""
    mercado = [_jug(50, "Con Puja", 3), _jug(70, "Del Mercado", 3)]
    return _foto(operaciones=[{"player_ids": [50], "amount": 2_500_000}], mercado=mercado)


# Con `caduca`, como la de verdad: sin ella el bot no la cumple
# (`la_orden_del_gestor.validar`) y sus `fichar` no se miran.
ORDEN = {"caduca": "2026-12-21T23:59:00+01:00",
         "fichar": [{"player_id": 60, "nombre": "El De Fichar", "puja": 4_519_900}]}
CATALOGO = {"60": {"id": 60, "name": "El De Fichar", "position": 2, "status": "ok"},
            "3": {"id": 3, "name": "Def Dos", "position": 2, "status": "doubt"}}
FILAS = {12: ("doubt", "molestias musculares"), 14: ("injured", "Rotura"),
         50: ("penalized", ""), 60: ("doubt", ""), 70: ("doubt", ""),
         13: ("available", "Golpe en la rodilla"), 2: ("warned", "Apercibido"),
         3: ("doubt", "")}


def _la_cache_de_jp(carpeta, ahora, horas_antes=0.5, filas=FILAS):
    """La cache de `jornada_perfecta_mercado`, como la deja el adelanto."""
    leido = (_hora(ahora) - timedelta(hours=horas_antes)).isoformat()
    ruta = Path(carpeta) / "jp_mercado.json"
    ruta.write_text(json.dumps({
        "version": 1, "leido_en": leido, "pedido_en": leido, "error": None, "n": len(filas),
        "jugadores": [{"id": pid, "estado": e, "desc": d, "nombre": f"#{pid}"}
                      for pid, (e, d) in filas.items()]}), encoding="utf-8")
    return ruta


def _leer_jp(ruta, ahora):
    from src.intelligence import jornada_perfecta_mercado as L

    def _sin_red(url):
        raise AssertionError(f"las alarmas no salen a la red: {url}")

    return L.leer_el_mercado(ahora=_hora(ahora), ruta=ruta, pedir=_sin_red, refrescar=False)


def test_b_el_adelanto_de_jp():
    with _Entorno(**AJENOS), tempfile.TemporaryDirectory() as carpeta:
        jp = _leer_jp(_la_cache_de_jp(carpeta, LIBRE), LIBRE)
        assert jp["ok"] and jp["fuente"] == "cache" and not jp["pidio"]
        p = _parte(_la_foto_del_adelanto(), ahora=LIBRE, jp=jp, orden=ORDEN, catalogo=CATALOGO)
        por_id = {a["jugador_id"]: a for a in _de(p, A.ADELANTO)}
        assert sorted(por_id) == [12, 14, 50, 60], sorted(por_id)

        # Del once, con Biwenger en ok: urgente.
        a = por_id[12]
        assert a["gravedad"] == A.URGENTE and a["clave"] == "jp_lo_da_tocado:12"
        assert a["texto"] == ("Jornada Perfecta da a Del Uno (delantero, Equipo) en duda («molestias "
                              "musculares») y Biwenger aún lo tiene ok: está en el once guardado: "
                              "¿se mantiene o entra otro?"), a["texto"]
        assert a["datos"]["ambitos"] == ["once", "plantilla"] and a["datos"]["estado_biwenger"] == "ok"
        # Nuestro y fuera del once: aviso.
        assert por_id[14]["gravedad"] == A.AVISO and por_id[14]["texto"].endswith("no está en el once.")
        # Puja viva: urgente, «¿se retira?».
        assert por_id[50]["gravedad"] == A.URGENTE and "sancionado" in por_id[50]["texto"]
        assert "hay puja viva nuestra de 2.500.000 €: ¿se retira?" in por_id[50]["texto"]
        # `fichar` de la orden (solo en el catalogo): urgente, «¿se quita?».
        assert por_id[60]["gravedad"] == A.URGENTE and "El De Fichar" in por_id[60]["texto"]
        assert "«fichar» de la orden del gestor (puja 4.519.900 €): ¿se quita?" in por_id[60]["texto"]
        # Ni el del mercado sin puja (70), ni una nota de JP con estado
        # disponible (13), ni un apercibido (2), ni uno que Biwenger ya da
        # en duda (3: lo dice su alarma de siempre).
        assert _de(p, A.TOCADO, 3) and not _de(p, A.ADELANTO, 3)
        assert not [x for x in p["alarmas"] if x["clave"] in (
            "no_se_pudo_mirar:jp", "no_se_pudo_mirar:orden")], p["alarmas"]

        # Con la ronda en juego, el del once es INFO; la puja y `fichar`,
        # urgentes (no son el once).
        jp = _leer_jp(_la_cache_de_jp(carpeta, EN_JUEGO), EN_JUEGO)
        p = _parte(_la_foto_del_adelanto(), ahora=None, jp=jp, orden=ORDEN, catalogo=CATALOGO)
        por_id = {a["jugador_id"]: a for a in _de(p, A.ADELANTO)}
        assert por_id[12]["gravedad"] == A.INFO
        assert por_id[12]["texto"].startswith("Ronda en juego, la J15 (04/12 21:00 - 07/12 21:00): "
                                              "el once no se toca. Jornada Perfecta da a Del Uno")
        assert "¿" not in por_id[12]["texto"]
        assert por_id[50]["gravedad"] == por_id[60]["gravedad"] == A.URGENTE

        # APAGADO: sin `arreglos`, JP y la orden no cuentan (lo de la V2).
        v2 = A.el_parte(_la_foto_del_adelanto(), catalogo=CATALOGO, jp=jp, orden=ORDEN)
        solo = A.el_parte(_la_foto_del_adelanto(), catalogo=CATALOGO)
        assert json.dumps(v2, sort_keys=True) == json.dumps(solo, sort_keys=True)
        assert not _de(v2, A.ADELANTO)


def test_b_lo_que_no_vale_se_dice():
    with _Entorno(**AJENOS), tempfile.TemporaryDirectory() as carpeta:
        foto = _la_foto_del_adelanto()

        def jp_de(p):
            return [a for a in p["alarmas"] if a["clave"] == "no_se_pudo_mirar:jp"]

        # Sin cache (el adelanto apagado): «no hay lectura».
        jp = _leer_jp(Path(carpeta) / "no_existe.json", LIBRE)
        p = _parte(foto, jp=jp, orden=ORDEN, catalogo=CATALOGO)
        (a,) = jp_de(p)
        assert a["texto"].startswith("No se pudo mirar el adelanto de Jornada Perfecta: no hay "
                                     "lectura de JP en la cache") and not _de(p, A.ADELANTO)
        assert A.SECCION_DE[A.ADELANTO] == "jp"
        # De mas de 6 h.
        jp = _leer_jp(_la_cache_de_jp(carpeta, LIBRE, horas_antes=7), LIBRE)
        (a,) = jp_de(_parte(foto, jp=jp, orden=ORDEN, catalogo=CATALOGO))
        assert "de hace 7,0 h (tope 6 h)" in a["texto"], a["texto"]
        # Posterior a la foto, de mas de media hora (otra vuelta): no vale.
        jp = _leer_jp(_la_cache_de_jp(carpeta, LIBRE, horas_antes=-1), LIBRE)
        (a,) = jp_de(_parte(foto, jp=jp, orden=ORDEN, catalogo=CATALOGO))
        assert "posterior a la hora de la foto (en 60 min; se admiten 30" in a["texto"], a["texto"]
        assert not _de(_parte(foto, jp=jp, orden=ORDEN, catalogo=CATALOGO), A.ADELANTO)
        # Posterior de menos de media hora (la de la misma vuelta): vale.
        jp = _leer_jp(_la_cache_de_jp(carpeta, LIBRE, horas_antes=-0.25), LIBRE)
        p = _parte(foto, jp=jp, orden=ORDEN, catalogo=CATALOGO)
        assert not jp_de(p) and sorted(a["jugador_id"] for a in _de(p, A.ADELANTO)) == [12, 14, 50, 60]
        # Un intento fallido sin lectura buena: el error va en el motivo.
        (a,) = jp_de(_parte(foto, jp={"ok": False, "error": "TimeoutError: 20 s"}, orden=ORDEN))
        assert "TimeoutError: 20 s" in a["texto"]
        # Lo que dice quien llama manda.
        (a,) = jp_de(_parte(foto, jp=None, orden=ORDEN, motivos={"jp": "ImportError: x"}))
        assert "ImportError: x" in a["texto"]

        # Sin la orden: se dice, y los de `fichar` no se miran (el resto si).
        jp = _leer_jp(_la_cache_de_jp(carpeta, LIBRE), LIBRE)
        p = _parte(foto, jp=jp, orden=None, catalogo=CATALOGO)
        (o,) = [a for a in p["alarmas"] if a["clave"] == "no_se_pudo_mirar:orden"]
        assert o["texto"].startswith("No se pudo mirar la orden del gestor:")
        assert sorted(a["jugador_id"] for a in _de(p, A.ADELANTO)) == [12, 14, 50]


def test_b_la_puerta_a_jp_no_sale_a_la_red():
    """`la_lectura_de_jp` (la que usan el panel y el script) lee la cache
    aunque toque pedir otra vez (el ultimo intento es de ayer) y no pide
    nunca ni escribe la cache."""
    from src.intelligence import jornada_perfecta_mercado as L

    with tempfile.TemporaryDirectory() as carpeta:
        ruta = _la_cache_de_jp(carpeta, LIBRE, horas_antes=26)
        antes = ruta.read_text(encoding="utf-8")
        pedidas = []
        original = L._pedir
        L._pedir = lambda url, *a, **k: pedidas.append(url) or ""
        try:
            jp, error = A.la_lectura_de_jp(_hora(LIBRE), ruta)
        finally:
            L._pedir = original
        assert error is None and pedidas == [] and jp["ok"] and not jp["pidio"]
        assert ruta.read_text(encoding="utf-8") == antes
        assert sorted(p.name for p in Path(carpeta).iterdir()) == ["jp_mercado.json"]
        # Con basura, una lectura vacia con su error, sin lanzar.
        vacia, _ = A.la_lectura_de_jp("no es hora", ruta)
        assert vacia["ok"] is False and vacia["error"]


def test_b_las_mismas_reglas_que_el_adelanto():
    from src.actions import la_orden_del_gestor as O
    from src.intelligence import el_adelanto_jp as J

    assert tuple(A.JP_TOCADO) == tuple(J.JP_VE_ALGO)
    assert A.HORAS_JP_VALIDA == J.HORAS_JP_VALIDA
    assert A.ORDEN_DEL_GESTOR == Path(O.RUTA) == J.ORDEN
    assert set(A.SANOS) <= set(J.BIW_SANOS)
    assert A.los_de_fichar(ORDEN) == {60: {"nombre": "El De Fichar", "puja": 4_519_900}}
    for basura in (None, "x", {"fichar": "x"}, {"fichar": [None, {"player_id": "no"}]}):
        assert A.los_de_fichar(basura) == {}
    # La orden vale para las alarmas cuando vale para el bot.
    for t in (LIBRE, EN_JUEGO, "2026-12-22T10:00:00+01:00"):
        assert A.la_orden_no_vale(ORDEN, t) == O.validar(ORDEN, _hora(t)), t


def _la_pagina_de_jp(filas):
    """La pagina de mercado de JP, con la forma de la de verdad (lo que
    lee `jornada_perfecta_mercado.extraer`)."""
    crudo = [{"remote_player": str(pid), "name": nombre, "status": estado, "desc": desc,
              "team": "Equipo", "position": "portero"}
             for pid, (nombre, estado, desc) in filas.items()]
    return "<!DOCTYPE HTML><script>const marketCaching=" + json.dumps(crudo) + ";</script>"


def test_b_la_lectura_de_la_misma_vuelta_vale():
    """EL BLOQUEANTE DE LA REVISION (09/12). En produccion el panel fija
    `generado_en` al empezar, y EL ADELANTO DE JP lee JP mas tarde en la
    misma vuelta, con su reloj: su `leido_en` cae unos segundos DESPUES de
    la hora de la foto. Antes, cualquier lectura posterior (+1 s) era «de
    otra vuelta»: con el adelanto encendido no salia ninguna alarma de JP,
    sino siempre el aviso «posterior a la hora de la foto». Aqui la cache la
    escribe el lector de verdad (como el adelanto: con `pedir`, sin red) y
    el panel la lee con el interruptor puesto.

    REVISION DEL 12/12 (V3.1). `generado_en` es la hora LOCAL del proceso
    (`datetime.now()` sin zona) y la del lector, un instante de verdad. La
    prueba de antes construia la lectura desde `generado_en` leido en
    Madrid, igual que el panel, y no podia ver que fuera de Madrid fallaba:
    con TZ=UTC la foto quedaba una hora antes y la lectura de la misma
    vuelta salia «posterior a la hora de la foto (en 60 min)», sin alarma.
    Ahora corre con el proceso en Madrid (el job), en UTC (un build a mano,
    el sandbox) y en Nueva York, y la lectura sale del instante de verdad
    de `generado_en` en esa zona, como en produccion."""
    for zona in ZONAS:
        with _en_la_zona(zona):
            _la_misma_vuelta_en_la_zona(zona)


def _la_misma_vuelta_en_la_zona(zona):
    from src.intelligence import jornada_perfecta_mercado as L
    from src.telemetry import dashboard_state as D

    pagina = _la_pagina_de_jp({1: ("Portero Uno", "injured", "Rotura de fibras")})

    def de_verdad(generado_en):
        """El instante de `generado_en` (sin zona) en el proceso: lo que
        marca el reloj del lector a esa hora. Sin pasar por las alarmas."""
        return datetime.fromisoformat(generado_en).astimezone()

    with _Entorno(**{**AJENOS, ENV: "1"}), tempfile.TemporaryDirectory() as carpeta:
        c = Path(carpeta)
        (c / "orden.json").write_text(json.dumps({**ORDEN, "fichar": []}), encoding="utf-8")
        (c / "cal.json").write_text(json.dumps(CALENDARIO_0512), encoding="utf-8")

        def vuelta(generado_en, segundos_despues, libro):
            """Una vuelta del panel: `generado_en` como lo pone
            `build_dashboard_state` (sin zona, hora local del proceso), JP
            leido `segundos_despues` con el reloj de verdad y las alarmas."""
            jp = c / f"jp_{segundos_despues}.json"
            leida = L.leer_el_mercado(
                ahora=de_verdad(generado_en) + timedelta(seconds=segundos_despues), ruta=jp,
                pedir=lambda url: pagina, refrescar=True)
            assert leida["ok"] and leida["pidio"] and leida["error"] is None, leida
            tablero = _foto()
            tablero["meta"]["generated_at"] = generado_en
            parte = D._publicar_las_alarmas(
                tablero, {}, generado_en, previa=c / "no_hay.json", calendario_ruta=c / "cal.json",
                libro_desde=libro, jp_ruta=jp, orden_ruta=c / "orden.json")["alarmas"]
            return parte, {a["clave"]: a for a in parte["alarmas"]}

        # Jue 10/12 (sin ronda en juego): el portero del once lesionado en JP
        # y ok en Biwenger. Con la lectura de la misma vuelta (0 s a 29 min
        # despues de la foto) sale la alarma URGENTE.
        for segundos in (0, 1, 3, 30, 90, 29 * 60):
            parte, por_clave = vuelta("2026-12-10T10:00:00", segundos, c / f"libro_{segundos}.json")
            assert "no_se_pudo_mirar:jp" not in por_clave, (zona, segundos, por_clave)
            a = por_clave["jp_lo_da_tocado:1"]
            assert a["gravedad"] == A.URGENTE and "lesionado («Rotura de fibras»)" in a["texto"], a
            assert parte["urgentes"] >= 1
            # La hora de la foto es la de verdad, dicha en Madrid.
            assert parte["at"] == de_verdad("2026-12-10T10:00:00").astimezone(A.MADRID).isoformat(
                timespec="minutes"), (zona, parte["at"])
        # De mas de media hora despues es de otra vuelta: no vale, y se dice.
        for segundos in (31 * 60, 3600):
            _, por_clave = vuelta("2026-12-10T10:00:00", segundos, c / f"libro_{segundos}.json")
            assert "jp_lo_da_tocado:1" not in por_clave, zona
            assert "posterior a la hora de la foto" in por_clave["no_se_pudo_mirar:jp"]["texto"]

        # Vuelta a vuelta (09:00 y 10:00, JP leido 90 s despues en cada una):
        # la alarma sigue en el panel con su `desde`, no se va a la segunda.
        libro = c / "telemetry" / "las_alarmas_desde.json"
        _, t9 = vuelta("2026-12-10T09:00:00", 90, libro)
        _, t10 = vuelta("2026-12-10T10:00:00", 90, libro)
        nueve = de_verdad("2026-12-10T09:00:00").astimezone(A.MADRID).isoformat(timespec="minutes")
        assert t9["jp_lo_da_tocado:1"]["desde"] == t10["jp_lo_da_tocado:1"]["desde"] == nueve, zona
        if zona == "Europe/Madrid":
            assert nueve == "2026-12-10T09:00+01:00"
        assert "jp_lo_da_tocado:1" in json.loads(libro.read_text(encoding="utf-8"))["alarmas"]


def test_b_la_hora_local_de_la_foto():
    """`la_hora_local` (V3.1): sin zona, la del proceso (o la que se le da);
    con zona, se respeta; siempre en Madrid; con basura, None. Y el
    status.json leido de disco (el script) se sigue leyendo en Madrid."""
    from datetime import timezone

    utc = timezone.utc
    assert A._iso(A.la_hora_local("2026-12-10T09:00:00", zona=utc)) == "2026-12-10T10:00+01:00"
    assert A._iso(A.la_hora_local("2026-12-10T09:00:00", zona=A.MADRID)) == "2026-12-10T09:00+01:00"
    assert A._iso(A.la_hora_local("2026-12-10T09:00:00+00:00")) == "2026-12-10T10:00+01:00"
    assert A._iso(A.la_hora_local(datetime(2026, 7, 1, 9, 0, tzinfo=utc))) == "2026-07-01T11:00+02:00"
    for basura in (None, "", "no es hora", 3, [1], {"a": 1}):
        assert A.la_hora_local(basura) is None, basura
    for zona in ZONAS:
        with _en_la_zona(zona):
            local = datetime.fromisoformat("2026-12-10T09:00:00").astimezone()
            assert A.la_hora_local("2026-12-10T09:00:00") == local, zona
            # Lo de siempre no cambia: `_hora` (la foto leida de disco)
            # sigue en Madrid, en cualquier zona.
            assert A._iso(A._hora("2026-12-10T09:00:00")) == "2026-12-10T09:00+01:00", zona
    # El panel la usa para su `generado_en` (y no `_hora`).
    import inspect

    from src.telemetry import dashboard_state as D

    fuente = inspect.getsource(D._publicar_las_alarmas)
    assert "_alarmas.la_hora_local(generado_en)" in fuente and "ahora=hora_de_la_foto" in fuente


def test_b_la_orden_que_el_bot_ya_no_cumple():
    """Una orden caducada (o que el bot rechaza) no pide nada: sus
    `fichar` no se miran en JP, y queda una nota (no una alarma). Lo
    demas, igual."""
    from src.actions import la_orden_del_gestor as O

    with _Entorno(**AJENOS), tempfile.TemporaryDirectory() as carpeta:
        foto = _la_foto_del_adelanto()
        despues = "2026-12-22T10:00:00+01:00"
        assert O.validar(ORDEN, _hora(despues)) == "CADUCADA"
        jp = _leer_jp(_la_cache_de_jp(carpeta, despues), despues)
        p = _parte(foto, ahora=despues, jp=jp, orden=ORDEN, catalogo=CATALOGO)
        assert sorted(a["jugador_id"] for a in _de(p, A.ADELANTO)) == [12, 14, 50]
        assert any("orden: el bot no la cumple (CADUCADA)" in n for n in p["sin_mirar"]), p["sin_mirar"]
        assert not [a for a in p["alarmas"] if a["clave"] == "no_se_pudo_mirar:orden"]

        # Sin `caduca` o mal escrita: el bot no la cumple, y aqui tampoco.
        jp = _leer_jp(_la_cache_de_jp(carpeta, LIBRE), LIBRE)
        for orden, motivo in (({"fichar": ORDEN["fichar"]}, "SIN_CADUCIDAD"),
                              ({**ORDEN, "fichar": [{"player_id": 60}]}, "FICHAJE_MAL_ESCRITO")):
            assert O.validar(orden, _hora(LIBRE)) == motivo
            p = _parte(foto, jp=jp, orden=orden, catalogo=CATALOGO)
            assert 60 not in [a["jugador_id"] for a in _de(p, A.ADELANTO)]
            assert any(f"({motivo})" in n for n in p["sin_mirar"]), p["sin_mirar"]
        # Antes de caducar, si (la del 21/12 a las 23:59).
        p = _parte(foto, jp=jp, orden=ORDEN, catalogo=CATALOGO)
        assert 60 in [a["jugador_id"] for a in _de(p, A.ADELANTO)]
        assert not [n for n in p["sin_mirar"] if n.startswith("orden:")]


def test_b_sin_ficha_o_sin_estado_de_biwenger_se_dice():
    """Uno que JP da tocado del que Biwenger no dice nada (ni ficha, ni
    estado) no se da por «ok» ni se calla: sale «No se pudo mirar en
    Biwenger a quien JP da tocado»."""
    with _Entorno(**AJENOS), tempfile.TemporaryDirectory() as carpeta:
        jp = _leer_jp(_la_cache_de_jp(carpeta, LIBRE), LIBRE)
        # El de `fichar` (60) sin catalogo; el 14, nuestro, sin estado.
        foto = _la_foto_del_adelanto()
        foto["roster"]["players"] = _con(foto["roster"]["players"], 14, status=None)
        p = _parte(foto, jp=jp, orden=ORDEN, catalogo=None)
        assert sorted(a["jugador_id"] for a in _de(p, A.ADELANTO)) == [3, 12, 50]
        (a,) = [x for x in p["alarmas"] if x["clave"] == "no_se_pudo_mirar:jp_biwenger"]
        assert a["gravedad"] == A.AVISO and a["texto"].startswith(
            "No se pudo mirar en Biwenger a quien JP da tocado: #14 (nuestro, sin estado); "
            "#60 («fichar», sin ficha)."), a["texto"]
        assert "aún lo tiene ok" not in " ".join(x["texto"] for x in _de(p, A.ADELANTO, 14))
        # Lo de JP de antes no se olvida en el libro (no se pudo mirar).
        antes = A.el_libro_del_desde(None, {"alarmas": [
            _alarma(A.ADELANTO, 60, "2026-12-09T10:00+01:00")]})
        assert "jp_lo_da_tocado:60" in A.el_libro_del_desde(antes, p)["alarmas"]
        # Con su ficha (el catalogo de la foto), como siempre.
        p = _parte(_la_foto_del_adelanto(), jp=jp, orden=ORDEN, catalogo=CATALOGO)
        assert not [x for x in p["alarmas"] if x["clave"] == "no_se_pudo_mirar:jp_biwenger"]
        # V3.1: la alarma lleva a quienes no se pudieron mirar.
        assert a["datos"]["jugadores"] == [14, 60], a["datos"]


def test_b_el_libro_guarda_solo_a_los_que_no_se_miraron():
    """REVISION DEL 12/12 (V3.1). `ARRASTRA["jp_biwenger"] = ("jp",)`
    guardaba en el libro TODAS las `jp_lo_da_tocado` viejas mientras
    hubiera un solo tocado de JP sin ficha o sin estado de Biwenger. Tres
    vueltas, como en la revision:

        1. JP da en duda al 12 (del once) y al 60 (de `fichar`), con su
           ficha: las dos alarmas, `desde` 10:00.
        2. JP ya no da tocado al 12 (se miro: esta bien) y el 60 se queda
           sin ficha de Biwenger (sin catalogo): «no se pudo mirar en
           Biwenger». El libro guarda la del 60 (no se miro) y NO la del 12.
        3. JP vuelve a dar en duda al 12: su `desde` es el de esta vuelta,
           no el de la primera.

    Con el codigo de antes, el libro de la vuelta 2 guardaba la del 12 y en
    la 3 salia con el `desde` de la 1."""
    with _Entorno(**AJENOS):
        foto = _la_foto_del_adelanto()
        t1, t2, t3 = ("2026-12-10T10:00:00+01:00", "2026-12-10T11:00:00+01:00",
                      "2026-12-10T18:00:00+01:00")

        p1 = _parte(foto, ahora=t1, jp=_jp({12: ("doubt", ""), 60: ("doubt", "")}, ahora=t1),
                    orden=ORDEN, catalogo=CATALOGO)
        assert sorted(a["jugador_id"] for a in _de(p1, A.ADELANTO)) == [12, 60]
        libro1 = A.el_libro_del_desde(None, p1)
        assert {"jp_lo_da_tocado:12", "jp_lo_da_tocado:60"} <= set(libro1["alarmas"])

        p2 = _parte(foto, ahora=t2, jp=_jp({60: ("doubt", "")}, ahora=t2), orden=ORDEN,
                    catalogo=None, previas=A.las_previas_del_libro(libro1))
        (nm,) = [a for a in p2["alarmas"] if a["clave"] == "no_se_pudo_mirar:jp_biwenger"]
        assert "#60 («fichar», sin ficha)" in nm["texto"] and not _de(p2, A.ADELANTO), nm
        libro2 = A.el_libro_del_desde(libro1, p2)
        assert "jp_lo_da_tocado:12" not in libro2["alarmas"], libro2
        assert libro2["alarmas"]["jp_lo_da_tocado:60"]["desde"] == "2026-12-10T10:00+01:00"
        assert nm["datos"]["jugadores"] == [60], nm["datos"]

        p3 = _parte(foto, ahora=t3, jp=_jp({12: ("doubt", ""), 60: ("doubt", "")}, ahora=t3),
                    orden=ORDEN, catalogo=None, previas=A.las_previas_del_libro(libro2))
        (doce,) = _de(p3, A.ADELANTO, 12)
        assert doce["desde"] == "2026-12-10T18:00+01:00", doce["desde"]
        libro3 = A.el_libro_del_desde(libro2, p3)
        assert libro3["alarmas"]["jp_lo_da_tocado:12"]["desde"] == "2026-12-10T18:00+01:00"
        assert libro3["alarmas"]["jp_lo_da_tocado:60"]["desde"] == "2026-12-10T10:00+01:00"

        # Lo de siempre no cambia: sin JP (seccion «jp» caida) o sin la
        # orden, se quedan todas las de JP.
        for seccion in ("jp", "orden"):
            nuevo = A.el_libro_del_desde(libro1, {"alarmas": [A.no_mirado(seccion, "x")]})
            assert {"jp_lo_da_tocado:12", "jp_lo_da_tocado:60"} <= set(nuevo["alarmas"]), seccion
        # Y sin ids (una alarma de antes, o con basura), no guarda ninguna de JP.
        for datos in (None, {"jugadores": "x"}, {"jugadores": [None, "no"]}):
            nuevo = A.el_libro_del_desde(libro1, {"alarmas": [
                A.no_mirado(A.JP_SIN_BIWENGER, "x", datos=datos)]})
            assert not [k for k in nuevo["alarmas"] if k.startswith("jp_lo_da_tocado:")], datos
        assert "jp_biwenger" not in A.ARRASTRA


def test_b_sin_biwenger_del_once_con_la_ronda_en_juego():
    """REVISION DEL 12/12 (V3.1, menor). Uno del once que JP da tocado y
    sin estado de Biwenger, con la ronda en juego: «hay que mirarlo a mano»
    no puede pedir tocar el once. Si es el unico, INFO con «el once no se
    toca» delante (como las demas del once); con otro fuera del once,
    AVISO y dice que los del once se miran al acabar la ronda. Sin ronda
    en juego, el AVISO de siempre."""
    with _Entorno(**AJENOS):
        foto = _la_foto_del_adelanto()
        foto["roster"]["players"] = _con(foto["roster"]["players"], 12, status=None)
        assert 12 in A.el_once(foto)["ids"]

        def la_de_biwenger(ahora, filas, catalogo):
            p = _parte(foto, ahora=ahora, jp=_jp(filas, ahora=ahora), orden=ORDEN, catalogo=catalogo)
            (a,) = [x for x in p["alarmas"] if x["clave"] == "no_se_pudo_mirar:jp_biwenger"]
            return a

        # Solo el del once, con la J15 en juego: INFO.
        a = la_de_biwenger(EN_JUEGO, {12: ("doubt", "")}, CATALOGO)
        assert a["gravedad"] == A.INFO, a
        assert a["texto"].startswith(
            "Ronda en juego, la J15 (04/12 21:00 - 07/12 21:00): el once no se toca. No se pudo "
            "mirar en Biwenger a quien JP da tocado: #12 (nuestro, en el once, sin estado)."), a["texto"]
        assert a["texto"].endswith(A.SE_MIRA_AL_ACABAR) and "¿" not in a["texto"], a["texto"]
        assert a["datos"]["jugadores"] == [12] and a["datos"]["en_el_once"] == [12]
        assert a["datos"]["ronda_en_juego"].startswith("ronda en juego, la J15")

        # Con uno de `fichar` sin ficha ademas: AVISO, y lo dice.
        a = la_de_biwenger(EN_JUEGO, {12: ("doubt", ""), 60: ("doubt", "")}, None)
        assert a["gravedad"] == A.AVISO and not a["texto"].startswith("Ronda en juego"), a
        assert "#12 (nuestro, en el once, sin estado); #60 («fichar», sin ficha)" in a["texto"]
        assert a["texto"].endswith("Los del once no se tocan (ronda en juego, la J15 (04/12 21:00 - "
                                   "07/12 21:00)): se miran al acabar la ronda."), a["texto"]
        assert a["datos"]["jugadores"] == [12, 60] and a["datos"]["en_el_once"] == [12]

        # Sin ronda en juego: el AVISO de siempre, sin nada del once.
        a = la_de_biwenger(LIBRE, {12: ("doubt", "")}, CATALOGO)
        assert a["gravedad"] == A.AVISO, a
        assert a["texto"] == ("No se pudo mirar en Biwenger a quien JP da tocado: #12 (nuestro, sin "
                              "estado). " + A.LO_QUE_SE_MIRA["jp_biwenger"][1]), a["texto"]
        assert a["datos"] == {"seccion": "jp_biwenger", "motivo": "#12 (nuestro, sin estado)",
                              "jugadores": [12]}, a["datos"]


def test_b_sin_la_hora_de_la_foto_no_se_mira_jp():
    """La edad de la lectura se mide contra la hora de la foto, nunca
    contra el reloj del sistema: sin ella, no se mira JP (y se dice)."""
    with _Entorno(**AJENOS):
        foto = _la_foto_del_adelanto()
        del foto["meta"]
        jp = {**_jp({12: ("doubt", "x")}), "edad_horas": 0.1}
        alarmas, motivo, _ = A.el_adelanto_de_jp(foto, jp=jp, orden=ORDEN, ahora=None)
        assert alarmas == [] and motivo.startswith("sin la hora de la foto"), motivo
        p = A.el_parte(foto, arreglos=True, jp=jp, orden=ORDEN, calendario=CALENDARIO_0512)
        claves = {a["clave"]: a for a in p["alarmas"]}
        assert "no_se_pudo_mirar:hora" in claves and not _de(p, A.ADELANTO)
        assert "sin la hora de la foto" in claves["no_se_pudo_mirar:jp"]["texto"]


# ============================================================
# (c) EL PANEL NO SE CALLA
# ============================================================

def test_c_lo_que_no_se_pudo_mirar_se_dice():
    with _Entorno(**AJENOS):
        # Sin foto: una alarma URGENTE, no una lista vacia.
        p = A.el_parte(None, arreglos=True)
        assert p["ok"] is False and p["n"] == 1 and p["urgentes"] == 1
        (a,) = p["alarmas"]
        assert a["clave"] == "no_se_pudo_mirar:foto" and a["texto"].startswith("No se pudo mirar la foto")
        # APAGADO (la V2, lo que se arregla): callado.
        assert A.el_parte(None)["alarmas"] == []

        # Una foto vacia: cada cosa que falta, con su nombre.
        p = A.el_parte({}, arreglos=True)
        claves = {a["clave"] for a in p["alarmas"]}
        assert claves == {f"no_se_pudo_mirar:{s}" for s in ("hora", "plantilla", "mercado", "jp", "orden")}, claves
        assert all(a["texto"].startswith("No se pudo mirar ") for a in p["alarmas"])

        # Sin saldo: la caja.
        s = _foto()
        s["solvency_clock"] = {}
        s["summary"] = {}
        s["exposure"] = {}
        p = _parte(s)
        assert [a for a in p["alarmas"] if a["clave"] == "no_se_pudo_mirar:caja"]

        # Un candidato del mercado sin `fitness`: se dice quien.
        candidato = _jug(80, "Medio Nuevo", 3, prob=90.0)
        p = _parte(_foto(mercado=[candidato]))
        (f,) = [a for a in p["alarmas"] if a["clave"] == "no_se_pudo_mirar:fitness"]
        assert "Medio Nuevo" in f["texto"]
        catalogo = {"80": {"id": 80, "status": "ok", "fitness": [5, 5, 5, 5]}}
        p = _parte(_foto(mercado=[candidato]), catalogo=catalogo)
        assert not [a for a in p["alarmas"] if a["clave"] == "no_se_pudo_mirar:fitness"]
        assert _de(p, A.CANDIDATO, 80)


def test_c_una_comprobacion_que_falla_y_todo_que_falla():
    with _Entorno(**AJENOS):
        foto = _foto(_con(_plantilla(), 12, status="injured"))
        original = A.las_pujas

        def _rota(*a, **k):
            raise RuntimeError("pujas rotas")

        A.las_pujas = _rota
        try:
            p = _parte(foto)
        finally:
            A.las_pujas = original
        (a,) = [x for x in p["alarmas"] if x["clave"] == "no_se_pudo_mirar:pujas"]
        assert "RuntimeError" in a["texto"] and _de(p, A.HUECO, 12) and p["ok"]

        original = A._con_desde
        A._con_desde = _rota
        try:
            p = _parte(foto)
        finally:
            A._con_desde = original
        assert p["ok"] is False and p["n"] == 1
        (a,) = p["alarmas"]
        assert a["gravedad"] == A.URGENTE and a["clave"] == "no_se_pudo_mirar:todo"
        assert a["texto"].startswith("No se pudo mirar las alarmas: RuntimeError")

        # Con cualquier basura: nunca lanza y nunca calla un fallo.
        basuras = [None, "x", 3, [], {}, {"roster": "x", "lineup": 5, "solvency_clock": []},
                   {"roster": {"players": [None, 3, {"id": "x"}, {"id": 1, "position": "x"}]},
                    "lineup": {"live": {"known": True, "live_player_ids": ["a", None, 1]}},
                    "acquisition": {"targets": [None, {"id": 2, "position": 1}]},
                    "exposure": {"operations": [None, {"player_ids": "x"}]},
                    "meta": {"generated_at": 7}}]
        for basura in basuras:
            for extra in ({}, {"catalogo": "x"}, {"calendario": [1]}, {"ahora": "no es hora"},
                          {"previas": "x"}, {"jp": "x"}, {"jp": {"ok": True, "jugadores": "x"}},
                          {"orden": [1]}, {"motivos": "x"}, {"motivos": {"x": None, "y": 3}}):
                p = A.el_parte(basura, arreglos=True, **extra)
                assert isinstance(p, dict) and isinstance(p["alarmas"], list)
                assert p["ok"] or p["alarmas"], (basura, extra)
                assert isinstance(A.en_texto(p), str)
                json.dumps(p)


def test_c_el_panel_no_se_calla():
    from src.telemetry import dashboard_state as D

    with _Entorno(**{**AJENOS, ENV: "1"}), tempfile.TemporaryDirectory() as carpeta:
        c = Path(carpeta)
        libro = c / "telemetry" / "las_alarmas_desde.json"
        rutas = dict(previa=c / "status.json", calendario_ruta=c / "no_existe.json",
                     libro_desde=libro, jp_ruta=c / "jp.json", orden_ruta=c / "orden.json")
        (c / "orden.json").write_text("{esto no es json", encoding="utf-8")
        libro.parent.mkdir(parents=True)
        libro.write_text("[1, 2]", encoding="utf-8")

        tablero = _foto(_con(_plantilla(), 12, status="injured"))
        parte = D._publicar_las_alarmas(tablero, {}, LIBRE, **rutas)["alarmas"]
        por_clave = {a["clave"]: a for a in parte["alarmas"]}
        assert "no existe" in por_clave["no_se_pudo_mirar:calendario"]["texto"]
        assert "JSONDecodeError" in por_clave["no_se_pudo_mirar:orden"]["texto"]
        assert "no tiene la forma del libro" in por_clave["no_se_pudo_mirar:libro_del_desde"]["texto"]
        assert "no hay lectura de JP" in por_clave["no_se_pudo_mirar:jp"]["texto"]
        assert _de(parte, A.HUECO, 12)
        # El libro roto se rehace con esta vuelta.
        assert "hueco_en_el_once:12" in json.loads(libro.read_text(encoding="utf-8"))["alarmas"]

        # Si el parte entero falla: la alarma URGENTE, nunca nada.
        original = A.el_parte

        def _roto(*a, **k):
            raise RuntimeError("todo roto")

        A.el_parte = _roto
        try:
            parte = D._publicar_las_alarmas(copy.deepcopy(tablero), {}, LIBRE, **rutas)["alarmas"]
        finally:
            A.el_parte = original
        assert parte["ok"] is False and parte["urgentes"] == 1
        assert parte["alarmas"][0]["texto"].startswith("No se pudo mirar las alarmas: RuntimeError")

        # Si no se puede guardar el libro (su ruta es una carpeta): se dice.
        carpeta_libro = c / "es_una_carpeta.json"
        carpeta_libro.mkdir()
        parte = D._publicar_las_alarmas(copy.deepcopy(tablero), {}, LIBRE,
                                        **{**rutas, "libro_desde": carpeta_libro})["alarmas"]
        assert any(a["clave"] == "no_se_pudo_mirar:libro_del_desde" for a in parte["alarmas"])

    # El panel pinta la INFO en gris.
    panel = (RAIZ / "dashboard-v8" / "src" / "components" / "AlarmasPanel.jsx").read_text(encoding="utf-8")
    assert 'info: "var(--dim)"' in panel and 'info: "INFO"' in panel
    assert "if (!lista.length) return null;" in panel


# ============================================================
# (d) EL LIBRO DEL `desde`
# ============================================================

def _alarma(tipo, pid, desde, gravedad=A.AVISO, datos=None):
    return A._alarma(tipo, gravedad, "x", jugador_id=pid, nombre=f"#{pid}", desde=desde, datos=datos)


def test_d_el_libro_puro():
    t1, t2 = "2026-12-10T10:00+01:00", "2026-12-10T14:00+01:00"
    p1 = {"alarmas": [_alarma(A.TOCADO, 7, t1), _alarma(A.PUJA, 50, t1)]}
    libro = A.el_libro_del_desde(None, p1)
    assert libro == {"v": 1, "alarmas": {
        "jugador_tocado:7": {"desde": t1, "tipo": A.TOCADO, "jugador_id": 7, "nombre": "#7"},
        "puja_por_un_tocado:50": {"desde": t1, "tipo": A.PUJA, "jugador_id": 50, "nombre": "#50"}}}
    assert A.las_previas_del_libro(libro) == [{"clave": "jugador_tocado:7", "desde": t1},
                                               {"clave": "puja_por_un_tocado:50", "desde": t1}]

    # La que se va, sale; la nueva entra.
    p2 = {"alarmas": [_alarma(A.TOCADO, 7, t1), _alarma(A.CAJA, None, t2)]}
    assert set(A.el_libro_del_desde(libro, p2)["alarmas"]) == {"jugador_tocado:7", "caja_justa:"}

    # Lo que no se pudo mirar no se olvida: las pujas no se miraron, la
    # de 50 se queda; los jugadores si, y el 7 se va.
    p3 = {"alarmas": [A.no_mirado("pujas", "rota")]}
    nuevo = A.el_libro_del_desde(libro, p3)
    assert set(nuevo["alarmas"]) == {"puja_por_un_tocado:50", "no_se_pudo_mirar:pujas"}
    # Sin plantilla, ni los jugadores ni la plantilla.
    nuevo = A.el_libro_del_desde(libro, {"alarmas": [A.no_mirado("plantilla", "x")]})
    assert "jugador_tocado:7" in nuevo["alarmas"] and "puja_por_un_tocado:50" not in nuevo["alarmas"]
    # Sin nada mirado, todo se queda.
    for que in ("todo", "foto"):
        nuevo = A.el_libro_del_desde(libro, {"alarmas": [A.no_mirado(que, "x", A.URGENTE)]})
        assert set(libro["alarmas"]) <= set(nuevo["alarmas"])

    # No lleva la hora de la vuelta: el mismo parte, el mismo libro.
    assert A.el_libro_del_desde(libro, p1) == libro
    for basura in (None, "x", {"alarmas": "x"}, {"alarmas": {"a": 3}}):
        assert A.el_libro_del_desde(basura, basura)["v"] == 1
        assert isinstance(A.las_previas_del_libro(basura), list)


def test_d_leer_y_guardar():
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "telemetry" / "las_alarmas_desde.json"
        assert A.leer_el_libro_del_desde(ruta) == (None, None)
        libro = A.el_libro_del_desde(None, {"alarmas": [_alarma(A.TOCADO, 7, "2026-12-10T10:00+01:00")]})

        assert A.guardar_el_libro_del_desde(libro, ruta) == (True, None)
        leido, error = A.leer_el_libro_del_desde(ruta)
        assert error is None and leido == libro
        assert sorted(p.name for p in ruta.parent.iterdir()) == ["las_alarmas_desde.json"]

        # Sin cambios no se escribe (ni se toca la fecha del fichero).
        os.utime(ruta, ns=(1_000_000_000, 1_000_000_000))
        assert A.guardar_el_libro_del_desde(libro, ruta, anterior=leido) == (False, None)
        assert ruta.stat().st_mtime_ns == 1_000_000_000
        otro = A.el_libro_del_desde(leido, {"alarmas": []})
        assert A.guardar_el_libro_del_desde(otro, ruta, anterior=leido) == (True, None)
        assert A.leer_el_libro_del_desde(ruta)[0] == {"v": 1, "alarmas": {}}

        # Roto o con otra forma: se dice.
        ruta.write_text("{roto", encoding="utf-8")
        assert A.leer_el_libro_del_desde(ruta)[0] is None and A.leer_el_libro_del_desde(ruta)[1]
        ruta.write_text('{"alarmas": []}', encoding="utf-8")
        assert "forma del libro" in A.leer_el_libro_del_desde(ruta)[1]
        # Una ruta que no se puede escribir: el error, sin lanzar.
        escrito, error = A.guardar_el_libro_del_desde(libro, Path(carpeta))
        assert escrito is False and error


def test_d_el_desde_sobrevive_entre_vueltas():
    """El panel, vuelta a vuelta, sin la foto anterior (como en el
    runner): el `desde` sale del libro."""
    from src.telemetry import dashboard_state as D

    with _Entorno(**{**AJENOS, ENV: "1"}), tempfile.TemporaryDirectory() as carpeta:
        c = Path(carpeta)
        (c / "orden.json").write_text(json.dumps({"fichar": []}), encoding="utf-8")
        (c / "cal.json").write_text(json.dumps(CALENDARIO_0512), encoding="utf-8")
        libro = c / "telemetry" / "las_alarmas_desde.json"
        rutas = dict(previa=c / "no_hay_foto_anterior.json", calendario_ruta=c / "cal.json",
                     libro_desde=libro, jp_ruta=c / "jp.json", orden_ruta=c / "orden.json")

        def vuelta(hora, prob=30.0, romper=False):
            tablero = _foto(_con(_plantilla(), 7, starter_probability=prob))
            original = A.los_jugadores
            if romper:
                def _roto(*a, **k):
                    raise RuntimeError("roto")
                A.los_jugadores = _roto
            try:
                parte = D._publicar_las_alarmas(tablero, {}, hora, **rutas)["alarmas"]
            finally:
                A.los_jugadores = original
            return {a["clave"]: a for a in parte["alarmas"]}

        t = vuelta("2026-12-10T10:00:00+01:00")
        assert t["jugador_tocado:7"]["desde"] == "2026-12-10T10:00+01:00"
        assert t["jugador_tocado:7"]["gravedad"] == A.URGENTE
        assert json.loads(libro.read_text(encoding="utf-8"))["alarmas"]["jugador_tocado:7"]["desde"] \
            == "2026-12-10T10:00+01:00"

        # Cuatro horas despues, sin foto anterior: el del libro.
        os.utime(libro, ns=(1_000_000_000, 1_000_000_000))
        t = vuelta("2026-12-10T14:00:00+01:00")
        assert t["jugador_tocado:7"]["desde"] == "2026-12-10T10:00+01:00"
        # Nada cambio: el libro no se reescribe (no hay commit por vuelta).
        assert libro.stat().st_mtime_ns == 1_000_000_000

        # Una vuelta en la que no se pueden mirar los jugadores: no se olvida.
        t = vuelta("2026-12-10T15:00:00+01:00", romper=True)
        assert "jugador_tocado:7" not in t and "no_se_pudo_mirar:jugadores" in t
        t = vuelta("2026-12-10T16:00:00+01:00")
        assert t["jugador_tocado:7"]["desde"] == "2026-12-10T10:00+01:00"

        # Se cura y vuelve: un `desde` nuevo.
        t = vuelta("2026-12-10T17:00:00+01:00", prob=90.0)
        assert "jugador_tocado:7" not in t
        assert "jugador_tocado:7" not in json.loads(libro.read_text(encoding="utf-8"))["alarmas"]
        t = vuelta("2026-12-10T18:00:00+01:00")
        assert t["jugador_tocado:7"]["desde"] == "2026-12-10T18:00+01:00"

        # Con la ronda en juego (sab 12/12, la J16) sale INFO y el `desde`
        # sigue.
        t = vuelta("2026-12-12T18:00:00+01:00")
        assert t["jugador_tocado:7"]["gravedad"] == A.INFO
        assert t["jugador_tocado:7"]["desde"] == "2026-12-10T18:00+01:00"


def test_d_apagado_no_lee_ni_escribe_y_esta_registrado():
    from src.estado.los_libros import LIBROS, rutas
    from src.telemetry import dashboard_state as D

    with tempfile.TemporaryDirectory() as carpeta:
        c = Path(carpeta)
        vistas = []
        libro = c / "telemetry" / "las_alarmas_desde.json"
        for apagado in (None, "", "0", "no"):
            with _Entorno(**{**AJENOS, ENV: apagado}):
                tablero = _foto(_con(_plantilla(), 7, starter_probability=30.0))
                antes = json.dumps(tablero, sort_keys=True)
                salida = D._publicar_las_alarmas(
                    tablero, {}, LIBRE,
                    previa=_Espia(c / "s.json", vistas), calendario_ruta=_Espia(c / "c.json", vistas),
                    libro_desde=_Espia(libro, vistas), jp_ruta=_Espia(c / "jp.json", vistas),
                    orden_ruta=_Espia(c / "o.json", vistas))
                assert "alarmas" not in salida and json.dumps(salida, sort_keys=True) == antes
        assert vistas == [] and list(c.iterdir()) == []

    # En la lista de libros (el guardado de la vuelta lo sube a git), con su
    # motivo, y fuera del `.gitignore`. Ruta relativa, como los demas.
    ruta = A.LIBRO_DEL_DESDE.as_posix()
    assert A.LIBRO_DEL_DESDE.parts == ("data", "telemetry", "las_alarmas_desde.json")
    assert ruta in rutas() and not A.LIBRO_DEL_DESDE.is_absolute()
    (suyo,) = [x for x in LIBROS if x["ruta"] == ruta]
    assert "BORDALAS_LAS_ALARMAS" in suyo["que_es"] and suyo["por_que_no_se_reconstruye"]
    ignorar = (RAIZ / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert f"!/{ruta}" in ignorar and f"!/{A.LIBRO_DEL_DESDE.parent.as_posix()}/" in ignorar


# ============================================================
# EL SCRIPT, LA FRASE, LA VERJA Y EL YAML
# ============================================================

def _correr(S, argv):
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida):
        codigo = S.main(argv)
    return codigo, salida.getvalue()


def test_el_script_con_los_arreglos():
    from scripts import las_alarmas as S

    with tempfile.TemporaryDirectory() as carpeta:
        c = Path(carpeta)
        (c / "status.json").write_text(json.dumps(STATUS_0512), encoding="utf-8")
        (c / "cal.json").write_text(json.dumps(CALENDARIO_0512), encoding="utf-8")
        (c / "orden.json").write_text(json.dumps({"fichar": []}), encoding="utf-8")
        libro = c / "libro.json"
        libro.write_text(json.dumps({"v": 1, "alarmas": {"jugador_tocado:41411": {
            "desde": "2026-12-03T09:00+01:00", "tipo": A.TOCADO}}}), encoding="utf-8")
        os.utime(libro, ns=(1_000_000_000, 1_000_000_000))
        base = ["--status", str(c / "status.json"), "--calendario", str(c / "cal.json"),
                "--orden", str(c / "orden.json"), "--jp", str(c / "jp.json"),
                "--libro-desde", str(libro)]
        antes = sorted(p.name for p in c.iterdir())

        with _Entorno(**{**AJENOS, ENV: None}):
            codigo, texto = _correr(S, base + ["--arreglos"])
        assert codigo == 0
        assert texto.startswith("LAS ALARMAS (sáb 05/12 08:12): 0 urgente(s), 4 aviso(s), 1 info.")
        assert "  Ronda en juego, la J15 (04/12 21:00 - 07/12 21:00): el once no se toca." in texto
        parte = json.loads(texto[texto.index("\n{") + 1:])
        (ramon,) = [a for a in parte["alarmas"] if a["jugador_id"] == 41411]
        assert ramon["gravedad"] == A.INFO and ramon["desde"] == "2026-12-03T09:00+01:00"
        assert parte["leido"]["libro_desde"] == str(libro) and parte["leido"]["jp"] is None

        # Con el interruptor puesto en su entorno, lo mismo sin `--arreglos`.
        with _Entorno(**{**AJENOS, ENV: "1"}):
            codigo, texto2 = _correr(S, base)
        assert codigo == 0 and texto2 == texto

        # El script no escribe nada: ni el libro ni ningun fichero nuevo.
        assert libro.stat().st_mtime_ns == 1_000_000_000
        assert sorted(p.name for p in c.iterdir()) == antes

        # Apagado y sin `--arreglos`: lo de la V2, letra por letra.
        with _Entorno(**{**AJENOS, ENV: None}):
            codigo, texto3 = _correr(S, base + ["--json"])
        v2 = json.loads(texto3)
        del v2["leido"]
        assert v2 == json.loads(json.dumps(A.el_parte(STATUS_0512, calendario=CALENDARIO_0512)))


def test_el_interruptor_la_frase_la_verja_y_el_yaml():
    from scripts.run_validation_gate import TESTS
    from src.telemetry.el_tablon import QUE_HACE

    with _Entorno(**{**AJENOS, ENV: None}):
        assert A.activa() is False
    frase = QUE_HACE[ENV]
    assert len(frase) > 40 and "el once no se toca" in frase and "Jornada" in frase
    # Al encender: lo de JP necesita el adelanto encendido a la vez.
    assert "EL ADELANTO DE JP encendido a la vez" in frase
    assert "AL ENCENDER" in A.__doc__ and "BORDALAS_EL_ADELANTO_JP" in A.__doc__
    assert "src.telemetry.test_las_alarmas_v3" in TESTS
    yml = (RAIZ / ".github" / "workflows" / "bordalas-live.yml").read_text(encoding="utf-8")
    assert ENV not in yml, "BORDALAS_LAS_ALARMAS no se enciende en esta pieza"


if __name__ == "__main__":
    pruebas = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for prueba in pruebas:
        prueba()
        print(f"ok  {prueba.__name__}")
    print(f"{len(pruebas)} pruebas en verde")
