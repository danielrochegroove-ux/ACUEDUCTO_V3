"""Web privada de ACUEDUCTO v3 (solo biblioteca estándar).

Abrir el link privado con token (en /, /informe o /actualizar) regenera la cadena
completa en segundo plano (activar.py: ingesta -> panel -> diagnóstico -> informe
-> auditoría) y muestra el informe nuevo cuando termina, sin cambiar la dirección
del navegador. Así el acceso directo del celular vuelve a generar cada vez que se
abre. /ver sirve el último informe generado sin disparar actualización. Sin token
no se muestra nada y no se expone el informe. Si la actualización falla, la página
lo dice y no redirige al informe viejo.

Variables de entorno:
- ACUEDUCTO_TOKEN: obligatoria; es el token privado del link.
- PORT: puerto de escucha (Render lo define; local por defecto 8000).
- FRED_API_KEY: necesaria para actualizar (la lee activar.py de .env o entorno).

Uso local: ACUEDUCTO_TOKEN=mi_clave python3 webapp.py
Render: build `pip install -r requirements.txt`; start `python webapp.py`.
"""
from __future__ import annotations

import html
import json
import os
import secrets
import subprocess
import sys
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
INFORME = ROOT / "outputs" / "informe.html"
LOG_LIMIT = 5000
TIMEOUT_ACTIVACION = 1800

_LOCK = threading.Lock()
_ESTADO = {"corriendo": False, "ultima": None, "exito": None, "log": ""}

CABECERAS_SEGURIDAD = {
    "Cache-Control": "no-store, no-cache, must-revalidate",
    "Pragma": "no-cache",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
}

CSS = """
:root { color-scheme: light; }
body { background: #f7f7f5; color: #1f2328; font-family: system-ui, sans-serif;
       margin: 0; padding: 32px 16px; line-height: 1.55; }
.caja { max-width: 680px; margin: 0 auto; background: #fff; border: 1px solid #d0d7de;
        border-radius: 10px; padding: 24px; }
h1 { font-size: 22px; margin: 0 0 8px; }
.muted { color: #57606a; }
pre { background: #f0f3f6; border: 1px solid #d0d7de; border-radius: 8px; padding: 12px;
      font-size: 12px; white-space: pre-wrap; overflow-x: auto; max-height: 320px; }
.estado { margin: 12px 0; padding: 10px 12px; border-radius: 8px; background: #eef4ff;
          border: 1px solid #b6d0ff; }
.error { background: #fff0f0; border-color: #ffb3b3; }
"""


def token_esperado() -> str:
    return os.environ.get("ACUEDUCTO_TOKEN", "").strip()


def token_valido(token: str | None) -> bool:
    esperado = token_esperado()
    if not esperado or token is None:
        return False
    return secrets.compare_digest(str(token), esperado)


def _js_string(valor: str) -> str:
    return json.dumps(valor).replace("<", "\\u003c").replace(">", "\\u003e")


def _pagina(titulo: str, cuerpo: str, script: str = "", clase_caja: str = "") -> str:
    return (
        "<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<title>{html.escape(titulo)}</title><style>{CSS}</style></head><body>"
        f"<div class='caja {clase_caja}'>{cuerpo}</div>{script}</body></html>"
    )


def pagina_privada() -> str:
    return _pagina(
        "ACUEDUCTO v3 — enlace privado",
        "<h1>ACUEDUCTO v3</h1><p class='muted'>Enlace privado. Usá tu link con token.</p>",
    )


def pagina_sin_configurar() -> str:
    return _pagina(
        "ACUEDUCTO v3 — sin configurar",
        "<h1>ACUEDUCTO v3</h1><p class='muted'>Falta configurar ACUEDUCTO_TOKEN en el servidor.</p>",
    )


def pagina_espera(token: str) -> str:
    script = (
        "<script>"
        f"const token = {_js_string(token)};"
        "const msg = document.getElementById('msg');"
        "const log = document.getElementById('log');"
        "async function poll(){"
        "  try {"
        "    const r = await fetch('/estado?token=' + encodeURIComponent(token), {cache: 'no-store'});"
        "    const e = await r.json();"
        "    if (e.log) { log.textContent = e.log.slice(-3000); }"
        "    if (!e.corriendo) {"
        "      if (e.exito === true) {"
        "        const r = await fetch('/ver?token=' + encodeURIComponent(token), {cache: 'no-store'});"
        "        if (r.ok) {"
        "          const html = await r.text();"
        "          document.open(); document.write(html); document.close(); return;"
        "        }"
        "        msg.textContent = 'No se pudo cargar el informe generado.';"
        "        msg.className = 'estado error';"
        "        return;"
        "      }"
        "      if (e.exito === false) {"
        "        msg.textContent = 'La actualizacion fallo. No se abre un informe viejo. Revisa el registro.';"
        "        msg.className = 'estado error';"
        "        return;"
        "      }"
        "    }"
        "  } catch (err) {}"
        "  setTimeout(poll, 3000);"
        "}"
        "poll();"
        "</script>"
    )
    cuerpo = (
        "<h1>ACUEDUCTO v3 — actualizando</h1>"
        "<p id='msg' class='estado'>Generando el informe nuevo (descarga, panel, diagnostico, "
        "informe y auditoria). No cierres esta pestana: se actualiza sola.</p>"
        "<p class='muted'>Si algo falla, esta pagina avisa y no muestra el informe anterior.</p>"
        "<pre id='log'>Esperando registro...</pre>"
    )
    return _pagina("ACUEDUCTO v3 — actualizando", cuerpo, script)


def _correr_activacion() -> None:
    log = ""
    exito = False
    try:
        env = dict(os.environ)
        env["PYTHONPATH"] = str(SRC)
        resultado = subprocess.run(
            [sys.executable, "-m", "acueducto_v3.activar"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_ACTIVACION,
            env=env,
        )
        log = (resultado.stdout or "") + (resultado.stderr or "")
        exito = resultado.returncode == 0
    except Exception as exc:
        log = f"ERROR INESPERADO: {exc}\n"
        exito = False
    finally:
        with _LOCK:
            _ESTADO["log"] = log[-LOG_LIMIT:]
            _ESTADO["exito"] = exito
            _ESTADO["ultima"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            _ESTADO["corriendo"] = False


def lanzar_activacion() -> bool:
    with _LOCK:
        if _ESTADO["corriendo"]:
            return False
        _ESTADO["corriendo"] = True
        _ESTADO["exito"] = None
        _ESTADO["log"] = "Activacion iniciada; esperando salida...\n"
    hilo = threading.Thread(target=_correr_activacion, daemon=True)
    hilo.start()
    return True


class Manejador(BaseHTTPRequestHandler):
    server_version = "AcueductoV3/1.0"

    def log_message(self, format: str, *args) -> None:
        return

    def _enviar(self, codigo: int, tipo: str, cuerpo: bytes) -> None:
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        for clave, valor in CABECERAS_SEGURIDAD.items():
            self.send_header(clave, valor)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(cuerpo)

    def _html(self, codigo: int, texto: str) -> None:
        self._enviar(codigo, "text/html; charset=utf-8", texto.encode("utf-8"))

    def _json(self, codigo: int, objeto: dict) -> None:
        self._enviar(
            codigo,
            "application/json; charset=utf-8",
            json.dumps(objeto, ensure_ascii=False).encode("utf-8"),
        )

    def _token_de_url(self, query: str) -> str | None:
        valores = parse_qs(query, keep_blank_values=True).get("token")
        return valores[0] if valores else None

    def do_HEAD(self) -> None:
        self.do_GET()

    def do_GET(self) -> None:
        partes = urlparse(self.path)
        ruta = partes.path
        token = self._token_de_url(partes.query)

        if not token_esperado():
            self._html(503, pagina_sin_configurar())
            return

        if ruta == "/" and not token_valido(token):
            self._html(200, pagina_privada())
            return

        if not token_valido(token):
            if ruta in ("/informe", "/ver"):
                self._html(403, _pagina("ACUEDUCTO v3", "<h1>Enlace privado</h1><p class='muted'>Token invalido.</p>"))
            else:
                self._json(403, {"error": "token invalido"})
            return

        if ruta in ("/", "/actualizar", "/informe"):
            lanzar_activacion()
            self._html(200, pagina_espera(str(token)))
            return

        if ruta == "/ver":
            if not INFORME.exists():
                self._html(
                    404,
                    _pagina(
                        "ACUEDUCTO v3",
                        "<h1>ACUEDUCTO v3</h1><p class='muted'>Todavia no hay informe. "
                        "Abrí el link con token para generarlo.</p>",
                    ),
                )
                return
            try:
                contenido = INFORME.read_bytes()
            except OSError:
                self._html(503, _pagina("ACUEDUCTO v3", "<h1>Informe no disponible</h1>"))
                return
            self._enviar(200, "text/html; charset=utf-8", contenido)
            return

        if ruta == "/estado":
            with _LOCK:
                estado = dict(_ESTADO)
            self._json(200, estado)
            return

        self._json(404, {"error": "ruta no encontrada"})


def crear_servidor(host: str = "0.0.0.0", puerto: int | None = None) -> ThreadingHTTPServer:
    if puerto is None:
        puerto = int(os.environ.get("PORT", "8000"))
    servidor = ThreadingHTTPServer((host, puerto), Manejador)
    servidor.daemon_threads = True
    return servidor


def main() -> int:
    if not token_esperado():
        print("  FALLO WEB: falta ACUEDUCTO_TOKEN en el entorno.")
        return 1
    try:
        servidor = crear_servidor()
    except OSError as exc:
        print(f"  FALLO WEB: no se pudo abrir el puerto: {exc}")
        return 1
    host, puerto = servidor.server_address[:2]
    print(f"  OK WEB ACUEDUCTO v3: escuchando en http://{host}:{puerto}/ (enlace privado con token)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
