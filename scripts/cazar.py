#!/usr/bin/env python3
"""El Cazaclientes: abre Chrome y recoge datos reales de negocios (o de agencias de la competencia).

Uso:
  python cazar.py <carpeta>/ficha.json              # Encargo 1: cazar negocios → negocios.json
  python cazar.py <carpeta>/ficha.json --solo-lista # solo la lista de Google Maps
  python cazar.py <carpeta>/ficha.json --espiar     # Encargo 2: agencias de la competencia → competencia.json
  Opciones: --modelo <id>  --cuantos <n>  --capturas (imágenes de cada paso + vídeo, para grabar contenido)
            --ventanas <n>  revisa n negocios a la vez, cada uno en su ventana, en cuadrícula, con el panel
                            «Control del sistema» (registro en directo y contadores). Para grabar: --ventanas 8
            --esperar       con --ventanas, no arranca hasta pulsar «Iniciar sistema» en el panel

Necesita una clave en ~/.cazaclientes/.env (ANTHROPIC_API_KEY, OPENAI_API_KEY u OPENROUTER_API_KEY).
Guarda después de cada negocio: si se corta, al relanzar sigue por donde iba.
"""
import argparse
import asyncio
import json
import math
import os
import subprocess
import sys
import tempfile
import threading
import urllib.parse
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv(Path.home() / ".cazaclientes" / ".env")
load_dotenv()

from browser_use import Agent, Browser  # noqa: E402

REGLAS = """
Reglas:
- Copia los datos tal y como aparecen. Si un dato no aparece, déjalo vacío. No inventes nada.
- Si sale un aviso de cookies, recházalo o acéptalo y sigue.
- No inicies sesión en ningún sitio, no rellenes formularios y no envíes mensajes.
- Si una página no carga en 2 intentos, sigue con lo siguiente.
"""


# ---------- Formatos de salida ----------
class FichaMaps(BaseModel):
    nombre: str
    categoria: str = ""
    valoracion: str = ""
    num_resenas: str = ""
    direccion: str = ""
    url_maps: str = ""


class ListaMaps(BaseModel):
    negocios: list[FichaMaps]


class Detalle(BaseModel):
    telefono: str = ""
    web: str = ""
    horario: str = ""
    resenas_con_queja: list[str] = Field(default_factory=list, description="citas literales y cortas de reseñas con quejas")
    fecha_resenas: list[str] = Field(default_factory=list, description="cuándo se escribió cada reseña citada")
    responde_resenas: str = Field("", description="si el negocio contesta a las reseñas: sí / no / a veces")
    reserva_online: str = Field("", description="sí / no y cómo (botón, plataforma, solo teléfono…)")
    whatsapp_o_chat: str = Field("", description="sí / no y cuál")
    formulario: str = ""
    precios_visibles: str = ""
    ultima_novedad_web: str = Field("", description="fecha de la última noticia, blog o publicación visible")
    redes: list[str] = Field(default_factory=list)
    senales_vistas: list[str] = Field(default_factory=list, description="señales de la ficha que se han visto, con la prueba")
    notas: str = ""


class Agencia(BaseModel):
    nombre: str
    web: str = ""
    que_venden: str = ""
    nicho: str = Field("", description="a quién se dirigen; 'general' si no se dirigen a nadie en concreto")
    precio: str = Field("", description="precio si lo muestran; vacío si no")
    promesa: str = Field("", description="la frase principal de su web, copiada")
    casos: str = Field("", description="casos o clientes que enseñan")


class ListaAgencias(BaseModel):
    agencias: list[Agencia]


# ---------- Utilidades ----------
def elegir_modelo(forzado: str | None):
    if os.getenv("ANTHROPIC_API_KEY"):
        from browser_use import ChatAnthropic
        ws = os.getenv("ANTHROPIC_WORKSPACE_ID")  # claves sin workspace: hay que decir cuál usar
        extra = {"default_headers": {"anthropic-workspace-id": ws}} if ws else {}
        # los modelos 5.x no aceptan tool_choice forzado; con thinking adaptive browser-use usa «auto»
        return ChatAnthropic(model=forzado or "claude-sonnet-5-5", thinking={"type": "adaptive"}, **extra), "Anthropic"
    if os.getenv("OPENAI_API_KEY"):
        from browser_use import ChatOpenAI
        return ChatOpenAI(model=forzado or "gpt-5.6-luna"), "OpenAI"
    if os.getenv("OPENROUTER_API_KEY"):
        from browser_use import ChatOpenRouter
        return ChatOpenRouter(model=forzado or "anthropic/claude-sonnet-5.5"), "OpenRouter"
    sys.exit("✗ Falta la clave. Pega UNA en ~/.cazaclientes/.env (ANTHROPIC_API_KEY=..., OPENAI_API_KEY=... u OPENROUTER_API_KEY=...)")


def guardar(ruta: Path, datos: dict):
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text(json.dumps(datos, ensure_ascii=False, indent=2))
    tmp.replace(ruta)


def coste(h) -> float:
    try:
        return float(h.usage.total_cost or 0) if h.usage else 0.0
    except Exception:
        return 0.0


CAPTURAS: Path | None = None  # si se activa --capturas, aquí se guardan las imágenes de cada paso


def guardar_capturas(h, etiqueta: str):
    if not CAPTURAS:
        return
    import base64
    CAPTURAS.mkdir(parents=True, exist_ok=True)
    try:
        imgs = h.screenshots(return_none_if_not_screenshot=False)
    except Exception:
        return
    for i, b64 in enumerate(imgs, 1):
        if b64:
            (CAPTURAS / f"{etiqueta}-{i:02d}.png").write_bytes(base64.b64decode(b64))


async def lanzar(tarea, llm, browser, esquema, pasos, etiqueta="paso", panel=None, v=0):
    extra = {}
    if panel:
        def al_paso(_estado, salida, _n):
            meta = getattr(salida, "next_goal", "") or ""
            if meta:
                panel.log(meta[:110], v=v)
        async def parar():
            return panel.parar
        extra = {"register_new_step_callback": al_paso, "register_should_stop_callback": parar}
    ag = Agent(task=tarea, llm=llm, browser=browser, output_model_schema=esquema,
               use_judge=False, calculate_cost=True, demo_mode=True, **extra)
    h = await ag.run(max_steps=pasos)
    guardar_capturas(h, etiqueta)
    try:
        res = h.get_structured_output(esquema)
    except Exception:
        res = None
    return res, coste(h)


def nuevo_navegador(caja=None, video="video"):
    """caja = (x, y, ancho, alto) en la pantalla; sin caja, una ventana grande."""
    extra = {"record_video_dir": str(CAPTURAS.parent / video)} if CAPTURAS else {}
    if caja:
        x, y, w, h = caja
        extra["window_position"] = {"width": x, "height": y}  # browser-use usa ViewportSize para la posición
        tam = {"width": w, "height": h}
    else:
        tam = {"width": 1400, "height": 900}
    # --test-type y sin --extensions-on-chrome-urls: Chrome no enseña la barra de «indicador no admitido»
    return Browser(headless=False, keep_alive=True, window_size=tam,
                   ignore_default_args=["--enable-automation", "--extensions-on-chrome-urls"], args=["--test-type"], **extra)


# ---------- Panel «Control del sistema» (modo --ventanas) ----------
def pantalla():
    """Zona útil de la pantalla (x, y, ancho, alto): sin la barra de menús ni el Dock."""
    jxa = ("ObjC.import('AppKit'); var s=$.NSScreen.mainScreen, f=s.frame, v=s.visibleFrame;"
           "[v.origin.x, f.size.height-v.origin.y-v.size.height, v.size.width, v.size.height].map(Math.round).join(',')")
    try:
        b = subprocess.run(["osascript", "-l", "JavaScript", "-e", jxa], capture_output=True, text=True, timeout=5).stdout
        x, y, w, h = (int(n) for n in b.strip().split(","))
        return x, y, w, h
    except Exception:
        return 0, 25, 1440, 800


def cuadricula(n):
    """n + 1 cajas (la 0 es el panel) que llenan la zona útil de la pantalla."""
    X, Y, W, H = pantalla()
    cols = math.ceil(math.sqrt(n + 1))
    filas = math.ceil((n + 1) / cols)
    w, h = W // cols, H // filas
    return [(X + (k % cols) * w, Y + (k // cols) * h, w, h) for k in range(n + 1)]


class Panel:
    def __init__(self, ficha, n, modelo, esperar):
        self.parar = False
        self.arranque = threading.Event()
        if not esperar:
            self.arranque.set()
        self.estado = {"fase": "esperando" if esperar else "trabajando", "ventanas": n, "modelo": modelo,
                       "ficha": f"{ficha['negocio']} · {ficha['zona']}", "negocios": [], "log": [],
                       "kpi": {"revisados": 0, "quejas": 0, "sin_reserva": 0, "coste": 0.0}}
        panel = self
        html = (Path(__file__).parent / "panel.html").read_bytes()

        class Manejador(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def responder(self, cuerpo, tipo):
                self.send_response(200)
                self.send_header("Content-Type", tipo)
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(cuerpo)

            def do_GET(self):
                if self.path.startswith("/estado.json"):
                    self.responder(json.dumps(panel.estado, ensure_ascii=False).encode(), "application/json")
                else:
                    self.responder(html, "text/html; charset=utf-8")

            def do_POST(self):
                if self.path == "/iniciar":
                    panel.fase("trabajando")
                    panel.arranque.set()
                elif self.path == "/parar":
                    panel.parar = True
                    panel.fase("parando")
                    panel.log("Finalizando procesos: cada ventana termina el paso que está haciendo", "mal")
                    panel.arranque.set()
                self.responder(b"ok", "text/plain")

        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), Manejador)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.srv.server_address[1]}/"

    def fase(self, f):
        self.estado["fase"] = f

    def log(self, texto, tipo="", v=0):
        self.estado["log"].append({"h": datetime.now().strftime("%H:%M:%S"), "texto": texto, "tipo": tipo, "v": v})

    def abrir(self, caja):
        x, y, w, h = caja
        chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        self.proc = subprocess.Popen(
            [chrome, f"--app={self.url}", f"--window-position={x},{y}", f"--window-size={w},{h}",
             f"--user-data-dir={tempfile.mkdtemp(prefix='cazaclientes-panel-')}",
             "--no-first-run", "--no-default-browser-check"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def cerrar(self):
        self.srv.shutdown()


# ---------- Encargo 1: cazar ----------
def tarea_negocio(m, ficha):
    senales = "\n".join(f"- {s}" for s in ficha.get("senales", []))
    destino = m["url_maps"] or "https://www.google.com/maps/search/" + urllib.parse.quote_plus(
        f"{m['nombre']} {m.get('direccion') or ficha['zona']}")
    return f"""Investiga este negocio: «{m['nombre']}».
1. Abre {destino} y apunta teléfono, web y horario de su ficha de Google Maps.
2. Abre la pestaña de reseñas y ordénalas por «Puntuación más baja» (si no se puede, «Más recientes»).
   Lee unas 10 y copia literalmente (máximo 25 palabras cada una) hasta 3 que se quejen de algo relacionado con
   atención, teléfono, esperas, reservas, respuestas o seguimiento. Apunta cuándo se escribió cada una y si el
   negocio contesta a las reseñas.
3. Si tiene web, entra y mira: ¿se puede reservar o pedir cita online? ¿Hay WhatsApp o chat? ¿Formulario?
   ¿Precios visibles? ¿Cuál es la fecha de la última noticia o publicación? ¿Qué redes enlaza?
4. Comprueba si se ve alguna de estas señales y, si se ve, apunta la prueba exacta:
{senales or '- (sin señales concretas)'}
Sé rápido: no entres en más de 4 páginas de su web.
{REGLAS}"""


def contar(panel, datos):
    """Rellena la lista y los contadores del panel a partir de negocios.json."""
    if not panel:
        return
    k = panel.estado["kpi"]
    k["coste"] = datos["coste"]
    k["revisados"] = k["quejas"] = k["sin_reserva"] = 0
    for neg, fila in zip(datos["negocios"], panel.estado["negocios"]):
        d = neg["detalle"]
        if d is None:
            continue
        k["revisados"] += 1
        k["quejas"] += len(d.get("resenas_con_queja") or [])
        k["sin_reserva"] += (d.get("reserva_online") or "").strip().lower().startswith("no")
        if fila["estado"] != "revisando":
            fila["estado"] = "error" if d.get("notas") == "no se pudo revisar" else "hecho"


async def cazar(ficha, carpeta: Path, llm, solo_lista: bool, ventanas: int = 1, panel: Panel | None = None):
    ruta = carpeta / "negocios.json"
    datos = json.loads(ruta.read_text()) if ruta.exists() else {
        "ficha": ficha, "empezado": datetime.now().isoformat(timespec="minutes"), "coste": 0.0, "negocios": []}
    n = int(ficha.get("cuantos", 10))
    cajas = cuadricula(ventanas) if panel else None
    if panel:
        panel.abrir(cajas[0])
        panel.log(f"Panel listo · {ventanas} ventanas", "info")
        if not panel.arranque.is_set():
            print(f"→ Esperando a que pulses «Iniciar sistema» en el panel ({panel.url})")
            await asyncio.to_thread(panel.arranque.wait)
        panel.log(f"Iniciando sistema · {ficha['negocio']} en {ficha['zona']}", "ok")
    try:
        if not datos["negocios"]:
            q = urllib.parse.quote_plus(f"{ficha['negocio']} en {ficha['zona']}")
            print(f"→ Fase 1: buscando {n} × «{ficha['negocio']}» en {ficha['zona']} (Google Maps)")
            if panel:
                panel.log(f"Fase 1 · buscando {n} negocios en Google Maps", "info", v=1)
            X, Y, W, H = pantalla()
            browser = nuevo_navegador((cajas[1][0], cajas[1][1], X + W - cajas[1][0], Y + H - cajas[1][1]) if panel else None)
            try:
                tarea = f"""Abre https://www.google.com/maps/search/{q}
Recorre la lista de resultados (haz scroll en el panel de la izquierda) hasta tener {n} negocios distintos.
Ignora los anuncios patrocinados. De cada uno apunta lo que se ve en la lista: nombre, categoría, valoración,
número de reseñas y dirección. Para url_maps, haz clic en el negocio y copia la URL de la barra de direcciones
(o el enlace de su ficha). Devuelve exactamente {n} negocios (o los que haya si son menos).
{REGLAS}"""
                res, c = await lanzar(tarea, llm, browser, ListaMaps, 60, "1-maps", panel, 1)
            finally:
                await browser.kill()
            datos["coste"] += c
            if not res or not res.negocios:
                sys.exit("✗ No he podido sacar la lista de Google Maps. Vuelve a lanzarlo (a veces Maps tarda en cargar).")
            datos["negocios"] = [{"maps": f.model_dump(), "detalle": None} for f in res.negocios[:n]]
            guardar(ruta, datos)
            print(f"✓ {len(datos['negocios'])} negocios en la lista")
        if panel:
            panel.estado["negocios"] = [{"nombre": x["maps"]["nombre"], "estado": "", "ventana": 0} for x in datos["negocios"]]
            contar(panel, datos)
            panel.log(f"{len(datos['negocios'])} negocios en la lista", "ok")
        if solo_lista:
            return
        pendientes = [i for i, x in enumerate(datos["negocios"]) if x["detalle"] is None]
        cola = asyncio.Queue()
        for i in pendientes:
            cola.put_nowait(i)
        total = len(datos["negocios"])

        async def trabajador(v):
            await asyncio.sleep((v - 1) * 0.7)  # las ventanas aparecen una detrás de otra
            if cola.empty() or (panel and panel.parar):
                return
            browser = nuevo_navegador(cajas[v] if panel else None, f"video-v{v}")
            try:
                while not cola.empty() and not (panel and panel.parar):
                    i = cola.get_nowait()
                    m = datos["negocios"][i]["maps"]
                    print(f"→ Fase 2 · {i + 1}/{total}: {m['nombre']}" + (f" (ventana {v})" if panel else ""))
                    if panel:
                        panel.estado["negocios"][i].update(estado="revisando", ventana=v)
                        panel.log(f"Abriendo {m['nombre']}", "info", v=v)
                    res, c = await lanzar(tarea_negocio(m, ficha), llm, browser, Detalle, 30, f"2-negocio{i + 1:02d}", panel, v)
                    datos["coste"] += c
                    if res is None and panel and panel.parar:
                        panel.estado["negocios"][i]["estado"] = ""
                        break  # se ha parado a mitad: se queda pendiente para la próxima vez
                    datos["negocios"][i]["detalle"] = res.model_dump() if res else {"notas": "no se pudo revisar"}
                    guardar(ruta, datos)
                    if panel:
                        panel.estado["negocios"][i]["estado"] = ""
                        contar(panel, datos)
                        d = datos["negocios"][i]["detalle"]
                        q = len(d.get("resenas_con_queja") or [])
                        panel.log(f"{m['nombre']}: saltada, no se pudo revisar" if not res else
                                  f"{m['nombre']}: {q} quejas · reserva online: {d.get('reserva_online') or '¿?'}",
                                  "mal" if not res else ("oro" if q else "ok"), v=v)
            finally:
                await browser.kill()

        await asyncio.gather(*(trabajador(v) for v in range(1, ventanas + 1)))
        if panel and panel.parar:
            print(f"■ Parado desde el panel. Lo revisado está guardado en {ruta}; al relanzar sigue por donde iba.")
            return
        datos["terminado"] = datetime.now().isoformat(timespec="minutes")
        guardar(ruta, datos)
        print(f"✓ Hecho: {len(datos['negocios'])} negocios revisados · coste aproximado {datos['coste']:.2f} $ → {ruta}")
        if panel:
            panel.log(f"Hecho: {len(datos['negocios'])} negocios revisados · {datos['coste']:.2f} $", "ok")
    finally:
        if panel:
            panel.fase("terminado")
            await asyncio.sleep(1.5)  # que el panel pinte el último estado


# ---------- Encargo 2: espiar ----------
async def espiar(ficha, carpeta: Path, llm, n: int):
    ruta = carpeta / "competencia.json"
    browser = nuevo_navegador()
    try:
        q = urllib.parse.quote_plus(f"agencia {ficha.get('vendo', 'inteligencia artificial')} {ficha['zona']}")
        print(f"→ Espiando a {n} agencias de {ficha['zona']}")
        tarea = f"""Busca en https://www.google.com/search?q={q} agencias que vendan servicios parecidos a
«{ficha.get('vendo', '')}» en {ficha['zona']}. Prueba también la búsqueda «agencia de inteligencia artificial {ficha['zona']}».
Quédate con {n} agencias distintas (no directorios ni artículos). Entra en la web de cada una (máximo 2 páginas por
web) y apunta: qué venden, a qué nicho se dirigen, si muestran precio, su frase principal y los casos o clientes que
enseñan.
{REGLAS}"""
        res, c = await lanzar(tarea, llm, browser, ListaAgencias, 80, "3-espiar")
        datos = {"ficha": ficha, "fecha": datetime.now().isoformat(timespec="minutes"), "coste": c,
                 "agencias": [a.model_dump() for a in (res.agencias if res else [])]}
        guardar(ruta, datos)
        print(f"✓ {len(datos['agencias'])} agencias · coste aproximado {c:.2f} $ → {ruta}")
    finally:
        await browser.kill()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ficha")
    ap.add_argument("--espiar", action="store_true")
    ap.add_argument("--solo-lista", action="store_true")
    ap.add_argument("--modelo")
    ap.add_argument("--cuantos", type=int)
    ap.add_argument("--capturas", action="store_true", help="guarda una imagen de cada paso y un vídeo del navegador")
    ap.add_argument("--ventanas", type=int, default=1, help="negocios a la vez, cada uno en su ventana, con panel")
    ap.add_argument("--esperar", action="store_true", help="con --ventanas, arranca al pulsar «Iniciar sistema»")
    a = ap.parse_args()
    fp = Path(a.ficha)
    ficha = json.loads(fp.read_text())
    for k in ("negocio", "zona"):
        if not ficha.get(k):
            sys.exit(f"✗ La ficha necesita «{k}»")
    if a.cuantos:
        ficha["cuantos"] = a.cuantos
    if a.capturas:
        global CAPTURAS
        CAPTURAS = fp.parent / "capturas"
    llm, prov = elegir_modelo(a.modelo)
    print(f"Cazaclientes · modelo: {prov} · no toques la ventana de Chrome mientras trabaja")
    if a.espiar:
        asyncio.run(espiar(ficha, fp.parent, llm, a.cuantos or 8))
    else:
        v = max(1, min(a.ventanas, 12))
        panel = Panel(ficha, v, prov, a.esperar) if v > 1 else None
        try:
            asyncio.run(cazar(ficha, fp.parent, llm, a.solo_lista, v, panel))
        finally:
            if panel:
                panel.cerrar()


if __name__ == "__main__":
    main()
