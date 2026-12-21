import json
import subprocess
import threading
import time
import urllib.error
import urllib.request

import pytest

import webapp


def _reset():
    with webapp._LOCK:
        webapp._ESTADO.update({"corriendo": False, "ultima": None, "exito": None, "log": ""})


@pytest.fixture(autouse=True)
def estado_limpio():
    _reset()
    yield
    _reset()


def _http_get(url):
    try:
        with urllib.request.urlopen(url, timeout=3) as respuesta:
            return respuesta.status, respuesta.read().decode("utf-8"), dict(respuesta.headers)
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8"), dict(exc.headers)


def _esperar_estado(predicado, timeout=3.0):
    fin = time.time() + timeout
    while time.time() < fin:
        with webapp._LOCK:
            estado = dict(webapp._ESTADO)
        if predicado(estado):
            return estado
        time.sleep(0.02)
    raise AssertionError(f"estado no cumplio a tiempo: {webapp._ESTADO}")


def test_token_valido(monkeypatch):
    monkeypatch.setenv("ACUEDUCTO_TOKEN", "secreto-123")
    assert webapp.token_esperado() == "secreto-123"
    assert webapp.token_valido("secreto-123") is True
    assert webapp.token_valido("otro") is False
    assert webapp.token_valido(None) is False
    monkeypatch.delenv("ACUEDUCTO_TOKEN")
    assert webapp.token_valido("secreto-123") is False


def test_paginas_no_filtran_token_ni_datos(monkeypatch):
    privada = webapp.pagina_privada()
    assert "Enlace privado" in privada and "informe" not in privada.lower()
    espera = webapp.pagina_espera("tok\"</script><img src=x>")
    assert "tok\\\"</script>" not in espera
    assert "Enlace privado" not in espera
    assert "/estado?token=" in espera and "/ver?token=" in espera
    assert "location.replace" not in espera
    assert "document.write" in espera
    assert "La actualizacion fallo" in espera
    assert "Falta configurar ACUEDUCTO_TOKEN" in webapp.pagina_sin_configurar()


def test_lanzar_activacion_no_duplica_hilos(monkeypatch):
    inicio = threading.Event()
    soltar = threading.Event()

    def falso():
        inicio.set()
        soltar.wait(1)
        with webapp._LOCK:
            webapp._ESTADO["corriendo"] = False
            webapp._ESTADO["exito"] = True
            webapp._ESTADO["log"] = "ok"

    monkeypatch.setattr(webapp, "_correr_activacion", falso)
    assert webapp.lanzar_activacion() is True
    assert inicio.wait(1)
    assert webapp.lanzar_activacion() is False
    soltar.set()
    estado = _esperar_estado(lambda e: e["exito"] is True)
    assert estado["corriendo"] is False


def test_correr_activacion_exito_y_fallo(monkeypatch):
    class Resultado:
        def __init__(self, returncode, stdout="", stderr=""):
            self.returncode = returncode
            self.stdout = stdout
            self.stderr = stderr

    monkeypatch.setenv("ACUEDUCTO_TOKEN", "x")
    with webapp._LOCK:
        webapp._ESTADO["corriendo"] = True
    monkeypatch.setattr(webapp.subprocess, "run", lambda *a, **k: Resultado(0, "todo ok\n"))
    webapp._correr_activacion()
    with webapp._LOCK:
        assert webapp._ESTADO["corriendo"] is False
        assert webapp._ESTADO["exito"] is True
        assert "todo ok" in webapp._ESTADO["log"]
        assert webapp._ESTADO["ultima"] is not None

    with webapp._LOCK:
        webapp._ESTADO["corriendo"] = True
    monkeypatch.setattr(webapp.subprocess, "run", lambda *a, **k: Resultado(1, "salida\n", "error feo\n"))
    webapp._correr_activacion()
    with webapp._LOCK:
        assert webapp._ESTADO["exito"] is False
        assert "error feo" in webapp._ESTADO["log"]

    with webapp._LOCK:
        webapp._ESTADO["corriendo"] = True

    def lanzar_timeout(*a, **k):
        raise subprocess.TimeoutExpired(cmd="x", timeout=1)

    monkeypatch.setattr(webapp.subprocess, "run", lanzar_timeout)
    webapp._correr_activacion()
    with webapp._LOCK:
        assert webapp._ESTADO["exito"] is False
        assert "ERROR INESPERADO" in webapp._ESTADO["log"]
        assert webapp._ESTADO["corriendo"] is False


def test_servidor_http_privado_y_flujo_completo(tmp_path, monkeypatch):
    monkeypatch.setenv("ACUEDUCTO_TOKEN", "clave-segura")
    informe = tmp_path / "informe.html"
    informe.write_text("<!DOCTYPE html><html><body>INFORME OK</body></html>", encoding="utf-8")
    monkeypatch.setattr(webapp, "INFORME", informe)
    corridas = []

    def runner_falso():
        corridas.append(1)
        time.sleep(0.02)
        with webapp._LOCK:
            webapp._ESTADO["corriendo"] = False
            webapp._ESTADO["exito"] = True
            webapp._ESTADO["log"] = "activacion ok"
            webapp._ESTADO["ultima"] = "ahora"

    monkeypatch.setattr(webapp, "_correr_activacion", runner_falso)
    servidor = webapp.crear_servidor("127.0.0.1", 0)
    puerto = servidor.server_address[1]
    hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
    hilo.start()
    base = f"http://127.0.0.1:{puerto}"
    try:
        codigo, cuerpo, _ = _http_get(base + "/")
        assert codigo == 200 and "Enlace privado" in cuerpo
        assert "INFORME OK" not in cuerpo
        assert len(corridas) == 0

        codigo, cuerpo, _ = _http_get(base + "/informe?token=malo")
        assert codigo == 403 and "INFORME OK" not in cuerpo
        codigo, cuerpo, _ = _http_get(base + "/ver?token=malo")
        assert codigo == 403 and "INFORME OK" not in cuerpo
        codigo, cuerpo, _ = _http_get(base + "/estado?token=malo")
        assert codigo == 403 and "token invalido" in cuerpo

        codigo, cuerpo, cabeceras = _http_get(base + "/ver?token=clave-segura")
        assert codigo == 200 and "INFORME OK" in cuerpo
        assert cabeceras.get("Cache-Control") == "no-store, no-cache, must-revalidate"
        assert cabeceras.get("X-Frame-Options") == "DENY"
        assert len(corridas) == 0

        codigo, cuerpo, _ = _http_get(base + "/informe?token=clave-segura")
        assert codigo == 200 and "actualizando" in cuerpo.lower()
        estado = _esperar_estado(lambda e: e["exito"] is True and not e["corriendo"])
        assert estado["log"] == "activacion ok"
        assert len(corridas) == 1

        codigo, cuerpo, _ = _http_get(base + "/informe?token=clave-segura")
        assert codigo == 200 and "actualizando" in cuerpo.lower()
        estado = _esperar_estado(lambda e: e["exito"] is True and not e["corriendo"] and len(corridas) == 2)
        assert estado["log"] == "activacion ok"
        assert len(corridas) == 2

        codigo, cuerpo, _ = _http_get(base + "/?token=clave-segura")
        assert codigo == 200 and "actualizando" in cuerpo.lower()
        _esperar_estado(lambda e: e["exito"] is True and not e["corriendo"] and len(corridas) == 3)

        codigo, cuerpo, _ = _http_get(base + "/actualizar?token=clave-segura")
        assert codigo == 200 and "actualizando" in cuerpo.lower()
        _esperar_estado(lambda e: e["exito"] is True and not e["corriendo"] and len(corridas) == 4)

        codigo, cuerpo, _ = _http_get(base + "/otra?token=clave-segura")
        assert codigo == 404

        monkeypatch.setattr(webapp, "INFORME", tmp_path / "no_existe.html")
        codigo, cuerpo, _ = _http_get(base + "/ver?token=clave-segura")
        assert codigo == 404 and "Todavia no hay informe" in cuerpo

        monkeypatch.delenv("ACUEDUCTO_TOKEN")
        codigo, cuerpo, _ = _http_get(base + "/")
        assert codigo == 503 and "Falta configurar ACUEDUCTO_TOKEN" in cuerpo
    finally:
        servidor.shutdown()
        servidor.server_close()
        hilo.join(timeout=3)


def test_main_sin_token_y_arranque(monkeypatch, capsys):
    monkeypatch.delenv("ACUEDUCTO_TOKEN", raising=False)
    assert webapp.main() == 1
    assert "FALLO WEB: falta ACUEDUCTO_TOKEN" in capsys.readouterr().out

    monkeypatch.setenv("ACUEDUCTO_TOKEN", "x")

    class ServidorFalso:
        server_address = ("127.0.0.1", 9999)

        def serve_forever(self):
            raise KeyboardInterrupt

        def server_close(self):
            pass

    monkeypatch.setattr(webapp, "crear_servidor", lambda: ServidorFalso())
    assert webapp.main() == 0
    assert "OK WEB ACUEDUCTO v3" in capsys.readouterr().out
