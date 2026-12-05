"""
La verja de humo, la verja en CI y la verja que manda (hito 3).

QUE SE PRUEBA (05/12/2026)

    1. LA LISTA `HUMO` de `scripts/run_validation_gate.py`: subconjunto de
       `TESTS`, sin repetidas, de 15 a 25 guardias, ninguna retirada,
       ninguna del censo de las que leen `data/`, ninguna que llame al
       reloj del sistema ni nombre el calendario en su fichero, y
       `--humo` corre exactamente esas y da verde.
    2. `.github/workflows/verja.yml`: push a main con los paths de codigo y
       a mano, Python 3.11 y 3.13, las dependencias como la vuelta, la
       verja ENTERA (sin `--humo`), la zona horaria de produccion, sin
       secretos y sin encender ningun interruptor.
    3. `bordalas-live.yml`, LO QUE NO SE ENCIENDE SOLO: los pasos nuevos
       son inertes (ni `BORDALAS_LA_VERJA_MANDA` ni
       `BORDALAS_LA_VERJA_EN_CI` ni `BORDALAS_MODO_SEGURO` en el `env`),
       «La verja manda» solo corre con su variable y nunca tumba la
       vuelta, la verja sigue entera sin la suya, Cloudflare no tumba el
       job y la falta de API_FOOTBALL_KEY es un aviso. Y lo que NO se toca:
       solo `workflow_dispatch` y el mismo grupo de concurrencia.
    4. `scripts/la_verja_manda.py` con una API de mentira: verde, roja, en
       curso que acaba, en curso que no acaba, sin corrida, el bot fuera,
       un push de varios commits, la API caida, y apagado sin una sola
       peticion.

    Sin red, sin reloj (el de la espera es de mentira) y sin `data/`.
"""

from __future__ import annotations

import ast
import os
import subprocess
import sys
import tempfile

from pathlib import Path


RAIZ = Path(__file__).resolve().parents[2]

if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))


VERJA = RAIZ / "scripts" / "run_validation_gate.py"
VERJA_YML = RAIZ / ".github" / "workflows" / "verja.yml"
VUELTA_YML = RAIZ / ".github" / "workflows" / "bordalas-live.yml"


def _gate():
    import importlib.util

    spec = importlib.util.spec_from_file_location("run_validation_gate", VERJA)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def _ruta(modulo: str) -> Path:
    return RAIZ / (modulo.replace(".", "/") + ".py")


# ============================================================
# 1. LA LISTA DE HUMO
# ============================================================


def test_el_humo_es_un_subconjunto_de_la_verja() -> None:
    g = _gate()
    assert isinstance(g.HUMO, list)
    assert 15 <= len(g.HUMO) <= 25, len(g.HUMO)
    assert len(g.HUMO) == len(set(g.HUMO)), "hay repetidas en HUMO"
    fuera = [m for m in g.HUMO if m not in g.TESTS]
    assert not fuera, f"en HUMO y no en TESTS: {fuera}"
    retiradas = [m for m in g.HUMO if m in g.RETIRADAS]
    assert not retiradas, retiradas
    for m in g.HUMO:
        assert _ruta(m).exists(), m


def test_ninguna_del_humo_lee_el_estado() -> None:
    from src.analysis.test_verja_determinista_v1 import DEUDA, LEEN_DATA_HOY

    g = _gate()
    leen = [m for m in g.HUMO if m in LEEN_DATA_HOY or m in DEUDA]
    assert not leen, f"en HUMO y en el censo de las que leen el estado: {leen}"


# Llamadas al reloj del sistema, como CODIGO (no en comentarios).
RELOJ = {("datetime", "now"), ("datetime", "utcnow"), ("datetime", "today"),
         ("date", "today"), ("time", "time"), ("time", "time_ns")}


def _llamadas_al_reloj(texto: str) -> list:
    salida = []
    for nodo in ast.walk(ast.parse(texto)):
        if not isinstance(nodo, ast.Call):
            continue
        f = nodo.func
        if isinstance(f, ast.Attribute):
            base = f.value
            nombre = (
                base.id if isinstance(base, ast.Name)
                else base.attr if isinstance(base, ast.Attribute)
                else None
            )
            if (nombre, f.attr) in RELOJ:
                salida.append(f"{nombre}.{f.attr}() linea {nodo.lineno}")
    return salida


def test_ninguna_del_humo_mira_el_reloj_ni_el_calendario() -> None:
    g = _gate()
    malas = {}
    for m in g.HUMO:
        texto = _ruta(m).read_text(encoding="utf-8")
        reloj = _llamadas_al_reloj(texto)
        if reloj:
            malas[m] = reloj
        if "laliga_calendar" in texto:
            malas.setdefault(m, []).append("nombra laliga_calendar")
    assert not malas, f"guardias de humo con reloj o calendario: {malas}"


def test_el_detector_de_reloj_caza_lo_que_debe() -> None:
    """Sin esto, la guardia de arriba podria estar ciega."""

    assert _llamadas_al_reloj("from datetime import datetime\nx = datetime.now()")
    assert _llamadas_al_reloj("import datetime\nx = datetime.datetime.now(tz)")
    assert _llamadas_al_reloj("import time\nx = time.time()")
    assert _llamadas_al_reloj("from datetime import date\nx = date.today()")
    assert not _llamadas_al_reloj("# datetime.now()\nx = 1")
    assert not _llamadas_al_reloj("x = 'datetime.now()'")


def test_la_verja_de_humo_corre_esas_y_da_verde() -> None:
    g = _gate()
    entorno = dict(os.environ)
    entorno["VERJA_ANIDADA"] = "1"
    proceso = subprocess.run(
        [sys.executable, str(VERJA), "--humo"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        cwd=str(RAIZ), env=entorno, timeout=600,
    )
    salida = proceso.stdout or ""
    assert proceso.returncode == 0, salida[-1500:] + (proceso.stderr or "")[-500:]
    assert f"Puerta de validacion: {len(g.HUMO)} tests" in salida, salida[:500]
    for m in g.HUMO:
        assert m.rsplit(".", 1)[-1] in salida, m
    # Y es un veredicto parcial: no presume de la verja entera.
    assert "LA VERJA DE HUMO" in salida


def test_el_interruptor_de_la_verja_en_ci_esta_inventariado() -> None:
    """Lo lee el YAML; el inventario solo ve Python: se nombra en la verja."""

    from scripts.los_interruptores import inventario

    g = _gate()
    assert g.VERJA_EN_CI == "BORDALAS_LA_VERJA_EN_CI"
    nombres = inventario()
    assert "BORDALAS_LA_VERJA_EN_CI" in nombres
    assert "BORDALAS_LA_VERJA_MANDA" in nombres
    assert "BORDALAS_MODO_SEGURO" in nombres


# ============================================================
# 2. LA VERJA EN CI
# ============================================================


def _bloque(texto: str, cabecera: str) -> str:
    """Las lineas de un bloque YAML de primer nivel (sin parser)."""

    lineas = texto.splitlines()
    dentro, salida = False, []
    for linea in lineas:
        if linea.rstrip() == cabecera:
            dentro = True
            continue
        if dentro and linea and not linea.startswith((" ", "#")):
            break
        if dentro:
            salida.append(linea)
    return "\n".join(salida)


def test_verja_yml_se_lanza_al_empujar_codigo_y_a_mano() -> None:
    texto = VERJA_YML.read_text(encoding="utf-8")
    on = _bloque(texto, "on:")
    assert "push:" in on and "workflow_dispatch:" in on, on
    assert "- main" in on, on
    for ruta in ('"src/**"', '"scripts/**"', '"config/**"', '".github/**"'):
        assert ruta in on, (ruta, on)
    assert "schedule" not in on, "la verja de CI no lleva cron"


def test_verja_yml_corre_la_entera_en_las_dos_versiones() -> None:
    texto = VERJA_YML.read_text(encoding="utf-8")
    assert '- "3.11"' in texto and '- "3.13"' in texto
    assert "fail-fast: false" in texto
    assert "python -m pip install --disable-pip-version-check -r requirements.txt" in texto
    assert "python scripts/run_validation_gate.py" in texto
    assert "--humo" not in texto.replace("# ", ""), "en CI va la verja ENTERA"
    assert "TZ: Europe/Madrid" in texto
    # Doctrina 52: el codigo de salida de la verja es el del paso.
    assert "| tail" not in texto
    assert "exit $codigo" in texto


def test_verja_yml_no_lee_secretos_ni_enciende_nada() -> None:
    from src.analysis.el_paso_0 import interruptores_encendidos_en

    texto = VERJA_YML.read_text(encoding="utf-8")
    assert "secrets." not in texto
    assert interruptores_encendidos_en(texto) == set()
    assert "contents: read" in _bloque(texto, "permissions:")
    assert "write" not in _bloque(texto, "permissions:")


# ============================================================
# 3. EL WORKFLOW DE LA VUELTA: INERTE Y MAS ROBUSTO
# ============================================================


def _paso(texto: str, nombre: str) -> str:
    """El texto de un paso `- name: <nombre>` hasta el siguiente paso."""

    lineas = texto.splitlines()
    for i, linea in enumerate(lineas):
        if linea.strip() == f"- name: {nombre}":
            fin = i + 1
            while fin < len(lineas) and not lineas[fin].strip().startswith("- name:"):
                fin += 1
            return "\n".join(lineas[i:fin])
    raise AssertionError(f"no hay paso «{nombre}»")


def test_los_pasos_nuevos_no_se_encienden_solos() -> None:
    from src.analysis.el_paso_0 import interruptores_encendidos_en

    texto = VUELTA_YML.read_text(encoding="utf-8")
    encendidos = interruptores_encendidos_en(texto)
    for nombre in ("BORDALAS_LA_VERJA_MANDA", "BORDALAS_LA_VERJA_EN_CI",
                   "BORDALAS_MODO_SEGURO"):
        assert nombre not in encendidos, f"{nombre} encendido en el env"


def test_la_verja_manda_solo_con_su_variable_y_sin_tumbar() -> None:
    texto = VUELTA_YML.read_text(encoding="utf-8")
    paso = _paso(texto, "La verja manda")
    assert "if: ${{ env.BORDALAS_LA_VERJA_MANDA }}" in paso, paso
    assert "continue-on-error: true" in paso, paso
    assert "timeout-minutes: 7" in paso, paso
    assert "python scripts/la_verja_manda.py" in paso, paso
    assert "GITHUB_TOKEN: ${{ github.token }}" in paso, paso
    # Antes de la verja de la vuelta y de V10: el modo seguro tiene que
    # estar en GITHUB_ENV cuando escriben.
    assert texto.index("- name: La verja manda") < texto.index(
        "- name: Validate optimized production cycle"
    ) < texto.index("- name: Run Bordalas V10 PRODUCTION")


def test_la_verja_de_la_vuelta_sigue_entera_sin_su_variable() -> None:
    texto = VUELTA_YML.read_text(encoding="utf-8")
    paso = _paso(texto, "Validate optimized production cycle")
    assert 'BORDALAS_LA_VERJA_EN_CI:-' in paso, paso
    assert "python scripts/run_validation_gate.py --humo" in paso, paso
    lineas = [l.strip() for l in paso.splitlines()]
    assert "python scripts/run_validation_gate.py" in lineas, paso
    # La rama por defecto (*) es la entera.
    resto = paso[paso.index("*)"):]
    assert "python scripts/run_validation_gate.py\n" in resto + "\n", resto
    assert "--humo" not in resto, resto


def _rama_del_case(valor: str) -> str:
    """Corre el `case` del paso con bash y dice que verja eligio."""

    texto = VUELTA_YML.read_text(encoding="utf-8")
    paso = _paso(texto, "Validate optimized production cycle")
    cuerpo = paso[paso.index('case "$('):paso.index("esac") + 4]
    cuerpo = cuerpo.replace(
        "python scripts/run_validation_gate.py --humo", "echo HUMO"
    ).replace("python scripts/run_validation_gate.py", "echo ENTERA")
    entorno = {k: v for k, v in os.environ.items() if k != "BORDALAS_LA_VERJA_EN_CI"}
    if valor is not None:
        entorno["BORDALAS_LA_VERJA_EN_CI"] = valor
    proceso = subprocess.run(["bash", "-c", cuerpo], capture_output=True,
                             text=True, env=entorno, timeout=30)
    return proceso.stdout.strip()


def test_el_case_de_la_verja_con_el_patron_de_la_casa() -> None:
    """
    El `case` del paso, ejecutado con bash (el del runner): solo los
    valores de la casa eligen la de humo. Sin bash en la maquina (el
    portatil con Windows), se comprueba el texto y se dice.
    """

    import shutil

    paso = _paso(VUELTA_YML.read_text(encoding="utf-8"),
                 "Validate optimized production cycle")
    assert "1|true|si|yes)" in paso, paso
    assert "tr '[:upper:]' '[:lower:]'" in paso and "tr -d '[:space:]'" in paso

    hay_bash = bool(shutil.which("bash"))
    if not hay_bash:
        print("     (sin bash en esta maquina: el case se comprueba por su texto)")

    casos = {None: "ENTERA", "": "ENTERA", "0": "ENTERA", "no": "ENTERA",
             "1": "HUMO", "true": "HUMO", "si": "HUMO", "yes": "HUMO",
             " TRUE ": "HUMO", "Yes": "HUMO"}
    for valor, esperado in casos.items():
        assert not hay_bash or _rama_del_case(valor) == esperado, (valor, esperado)


def test_cloudflare_y_la_clave_no_tumban_la_vuelta() -> None:
    texto = VUELTA_YML.read_text(encoding="utf-8")
    assert "continue-on-error: true" in _paso(texto, "Update Cloudflare dashboard")
    secretos = _paso(texto, "Validate secrets")
    linea = next(l for l in secretos.splitlines() if '"$API_FOOTBALL_KEY"' in l)
    assert "exit 1" not in linea and "::warning::" in linea, linea
    # Las demas siguen siendo error.
    for otra in ("BIWENGER_USERNAME", "BIWENGER_PASSWORD",
                 "CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID"):
        l = next(x for x in secretos.splitlines() if f'"${otra}"' in x)
        assert "exit 1" in l, l


def test_lo_que_no_se_toca() -> None:
    texto = VUELTA_YML.read_text(encoding="utf-8")
    on = _bloque(texto, "on:")
    assert "workflow_dispatch:" in on and "schedule" not in on, on
    concurrencia = _bloque(texto, "concurrency:")
    assert "group: bordalas-autopilot" in concurrencia, concurrencia
    assert "cancel-in-progress: false" in concurrencia, concurrencia
    permisos = _bloque(texto, "permissions:")
    assert "contents: write" in permisos and "actions: read" in permisos


# ============================================================
# 4. LA VERJA MANDA, CON UNA API DE MENTIRA
# ============================================================


API = "https://api.invalid"
REPO = "dueno/pepe"
C = "c" * 40           # el ultimo commit de codigo
B = "b" * 40           # un commit del bot, mas nuevo
D = "d" * 40           # un commit posterior que incluye a C


def _commit(sha, cuando, nombre="dueno"):
    return {"sha": sha, "commit": {
        "author": {"name": nombre, "date": cuando},
        "committer": {"name": nombre, "date": cuando}}}


class _Api:
    """Contesta por prefijo de URL y apunta lo que le piden."""

    def __init__(self, corridas, por_id=None, compara=None, commits=None, falla=False):
        self.corridas = corridas
        self.por_id = list(por_id or [])
        self.compara = compara or {}
        self.commits = commits
        self.falla = falla
        self.pedidas = []

    def __call__(self, url):
        self.pedidas.append(url)
        if self.falla:
            raise OSError("la API no contesta")
        if "/commits?" in url:
            if self.commits is not None:
                return self.commits
            return [_commit(B, "2026-12-05T10:00:00Z", "bordalas-ciclo"),
                    _commit(C, "2026-12-05T09:00:00Z")]
        if "/actions/workflows/verja.yml/runs" in url:
            return {"workflow_runs": self.corridas}
        if "/actions/runs/" in url:
            return self.por_id.pop(0)
        if "/compare/" in url:
            return {"status": self.compara.get(url.rsplit("...", 1)[-1], "diverged")}
        raise AssertionError(f"URL inesperada: {url}")


def _corrida(sha, status="completed", conclusion="success", id_=1, creada="2026-12-05T09:01:00Z"):
    return {"id": id_, "head_sha": sha, "status": status,
            "conclusion": conclusion, "created_at": creada}


class _Reloj:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t

    def dormir(self, s):
        self.t += s


def _decidir(api):
    from scripts.la_verja_manda import decidir

    reloj = _Reloj()
    return decidir(api, API, REPO, "main", dormir=reloj.dormir, reloj=reloj)


def test_verde_no_hay_modo_seguro() -> None:
    v = _decidir(_Api([_corrida(C)]))
    assert v["seguro"] is False and v["motivo"].startswith("VERDE"), v
    assert v["sha"] == C, v


def test_roja_modo_seguro() -> None:
    v = _decidir(_Api([_corrida(C, conclusion="failure")]))
    assert v["seguro"] is True and v["motivo"].startswith("ROJA"), v


def test_cancelada_tambien_es_no_verde() -> None:
    v = _decidir(_Api([_corrida(C, conclusion="cancelled")]))
    assert v["seguro"] is True, v


def test_sin_corrida_modo_seguro() -> None:
    v = _decidir(_Api([]))
    assert v["seguro"] is True and v["motivo"].startswith("NO_HAY_VERJA"), v


def test_en_curso_que_acaba_en_verde_se_espera() -> None:
    api = _Api([_corrida(C, status="in_progress", conclusion=None, id_=7)],
               por_id=[_corrida(C, status="in_progress", conclusion=None, id_=7),
                       _corrida(C, id_=7)])
    v = _decidir(api)
    assert v["seguro"] is False, v
    assert sum("/actions/runs/7" in u for u in api.pedidas) == 2, api.pedidas


def test_en_curso_mas_de_5_minutos_modo_seguro() -> None:
    en_curso = _corrida(C, status="in_progress", conclusion=None, id_=7)
    api = _Api([en_curso], por_id=[dict(en_curso) for _ in range(100)])
    v = _decidir(api)
    assert v["seguro"] is True and v["motivo"].startswith("EN_CURSO"), v
    # 300 s cada 20 s: 15 consultas como mucho, no un bucle sin fin.
    assert sum("/actions/runs/7" in u for u in api.pedidas) <= 15, len(api.pedidas)


def test_el_bot_no_cuenta_y_un_push_de_varios_commits_si() -> None:
    """
    El commit de codigo es C (el del bot B es mas nuevo y no cuenta). La
    corrida es de D, un push posterior que CONTIENE a C: vale.
    """

    api = _Api([_corrida(D)], compara={D: "ahead"})
    v = _decidir(api)
    assert v["sha"] == C, v
    assert v["seguro"] is False, v
    assert any(f"/compare/{C}...{D}" in u for u in api.pedidas), api.pedidas


def test_una_corrida_que_no_incluye_el_commit_no_vale() -> None:
    v = _decidir(_Api([_corrida(D)], compara={D: "behind"}))
    assert v["seguro"] is True and v["motivo"].startswith("NO_HAY_VERJA"), v


def test_la_mas_reciente_manda() -> None:
    api = _Api([
        _corrida(C, conclusion="success", id_=1, creada="2026-12-05T09:01:00Z"),
        _corrida(C, conclusion="failure", id_=2, creada="2026-12-05T09:30:00Z"),
    ])
    v = _decidir(api)
    assert v["seguro"] is True and v["corrida"] == 2, v


def test_api_caida_es_modo_seguro() -> None:
    v = _decidir(_Api([], falla=True))
    assert v["seguro"] is True and v["motivo"].startswith("NO_SE_SABE"), v


def test_sin_commits_de_codigo_modo_seguro() -> None:
    v = _decidir(_Api([], commits=[_commit(B, "2026-12-05T10:00:00Z", "bordalas-ciclo")]))
    assert v["seguro"] is True and v["motivo"].startswith("NO_HAY_COMMIT"), v


def test_main_apagado_no_pide_nada_ni_escribe() -> None:
    from scripts import la_verja_manda as M

    with tempfile.TemporaryDirectory() as tmp:
        env_file = Path(tmp) / "github_env"
        env_file.write_text("", encoding="utf-8")
        api = _Api([], falla=True)
        for valor in (None, "", "0", "no"):
            entorno = {"GITHUB_ENV": str(env_file), "GITHUB_REPOSITORY": REPO}
            if valor is not None:
                entorno[M.INTERRUPTOR] = valor
            assert M.main(entorno=entorno, pedir=api) == 0
        assert api.pedidas == [], api.pedidas
        assert env_file.read_text(encoding="utf-8") == ""


def test_main_encendido_apunta_el_modo_seguro_solo_si_no_es_verde() -> None:
    from scripts import la_verja_manda as M

    reloj = _Reloj()
    with tempfile.TemporaryDirectory() as tmp:
        env_file = Path(tmp) / "github_env"

        env_file.write_text("", encoding="utf-8")
        entorno = {"GITHUB_ENV": str(env_file), "GITHUB_REPOSITORY": REPO,
                   "GITHUB_API_URL": API, M.INTERRUPTOR: "1"}
        assert M.main(entorno=entorno, pedir=_Api([_corrida(C)]),
                      dormir=reloj.dormir, reloj=reloj) == 0
        assert env_file.read_text(encoding="utf-8") == ""

        assert M.main(entorno=entorno, pedir=_Api([_corrida(C, conclusion="failure")]),
                      dormir=reloj.dormir, reloj=reloj) == 0
        assert env_file.read_text(encoding="utf-8") == "BORDALAS_MODO_SEGURO=1\n"

        # Con la API caida tambien, y main no lanza.
        env_file.write_text("", encoding="utf-8")
        assert M.main(entorno=entorno, pedir=_Api([], falla=True),
                      dormir=reloj.dormir, reloj=reloj) == 0
        assert env_file.read_text(encoding="utf-8") == "BORDALAS_MODO_SEGURO=1\n"


TESTS = [
    test_el_humo_es_un_subconjunto_de_la_verja,
    test_ninguna_del_humo_lee_el_estado,
    test_ninguna_del_humo_mira_el_reloj_ni_el_calendario,
    test_el_detector_de_reloj_caza_lo_que_debe,
    test_la_verja_de_humo_corre_esas_y_da_verde,
    test_el_interruptor_de_la_verja_en_ci_esta_inventariado,
    test_verja_yml_se_lanza_al_empujar_codigo_y_a_mano,
    test_verja_yml_corre_la_entera_en_las_dos_versiones,
    test_verja_yml_no_lee_secretos_ni_enciende_nada,
    test_los_pasos_nuevos_no_se_encienden_solos,
    test_la_verja_manda_solo_con_su_variable_y_sin_tumbar,
    test_la_verja_de_la_vuelta_sigue_entera_sin_su_variable,
    test_el_case_de_la_verja_con_el_patron_de_la_casa,
    test_cloudflare_y_la_clave_no_tumban_la_vuelta,
    test_lo_que_no_se_toca,
    test_verde_no_hay_modo_seguro,
    test_roja_modo_seguro,
    test_cancelada_tambien_es_no_verde,
    test_sin_corrida_modo_seguro,
    test_en_curso_que_acaba_en_verde_se_espera,
    test_en_curso_mas_de_5_minutos_modo_seguro,
    test_el_bot_no_cuenta_y_un_push_de_varios_commits_si,
    test_una_corrida_que_no_incluye_el_commit_no_vale,
    test_la_mas_reciente_manda,
    test_api_caida_es_modo_seguro,
    test_sin_commits_de_codigo_modo_seguro,
    test_main_apagado_no_pide_nada_ni_escribe,
    test_main_encendido_apunta_el_modo_seguro_solo_si_no_es_verde,
]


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
