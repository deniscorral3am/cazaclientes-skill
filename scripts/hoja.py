#!/usr/bin/env python3
"""Junta negocios.json + analisis.json y crea hoja.csv y hoja.html.

Uso: python hoja.py <carpeta de la tanda>
"""
import csv
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

ORDEN = {"alta": 0, "media": 1, "baja": 2}


def clave(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", s)


def slug(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s)).strip("-")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    d = Path(sys.argv[1])
    neg = json.loads((d / "negocios.json").read_text())
    an_path = d / "analisis.json"
    analisis = json.loads(an_path.read_text()) if an_path.exists() else []
    por_nombre = {clave(a.get("nombre", "")): a for a in analisis}

    filas = []
    for n in neg["negocios"]:
        m, det = n["maps"], n.get("detalle") or {}
        a = por_nombre.get(clave(m["nombre"]), {})
        filas.append({
            "prioridad": a.get("prioridad", "[revisar]"),
            "nombre": m["nombre"],
            "telefono": det.get("telefono", ""),
            "web": det.get("web", ""),
            "valoracion": (m.get("valoracion", "") + (f" ({m['num_resenas']} reseñas)" if m.get("num_resenas") else "")).strip(),
            "fallo": a.get("fallo", "[revisar]"),
            "prueba": a.get("prueba", ""),
            "servicio": a.get("servicio", "[revisar]"),
            "mensaje": a.get("mensaje", "[revisar]"),
            "maps": m.get("url_maps", ""),
            "decisor": " · ".join(x for x in [a.get("decisor", ""), a.get("cargo", "")] if x),
            "email_decisor": a.get("email_decisor", ""),
            "movil_decisor": a.get("movil_decisor", ""),
            "propuesta": next((str(q.relative_to(d)) for q in [d / "propuestas" / slug(m["nombre"]) / "propuesta.html"] if q.exists()), ""),
        })
    filas.sort(key=lambda f: ORDEN.get(f["prioridad"], 3))

    with open(d / "hoja.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()) if filas else ["nombre"])
        w.writeheader()
        w.writerows(filas)

    e = html.escape
    ficha = neg.get("ficha", {})
    altas = sum(1 for f in filas if f["prioridad"] == "alta")
    tarjetas = []

    def dueno(f):
        if not (f["decisor"] or f["email_decisor"] or f["movil_decisor"] or f["propuesta"]):
            return ""
        partes = [e(f["decisor"])] if f["decisor"] else []
        if f["email_decisor"]:
            partes.append(f'<a href="mailto:{e(f["email_decisor"])}">{e(f["email_decisor"])}</a>')
        if f["movil_decisor"]:
            partes.append(f'<a href="tel:{e(re.sub(r"[^0-9+]", "", f["movil_decisor"]))}">{e(f["movil_decisor"])}</a>')
        if f["propuesta"]:
            partes.append(f'<a href="{e(f["propuesta"])}" target="_blank"><b>Ver la propuesta</b></a>')
        return f'<h3>El dueño</h3><p>{" · ".join(partes)}</p>'
    for i, f in enumerate(filas, 1):
        tel = re.sub(r"[^0-9+]", "", f["telefono"])
        enlaces = []
        if f["web"]:
            enlaces.append(f'<a href="{e(f["web"] if f["web"].startswith("http") else "https://" + f["web"])}" target="_blank">Web</a>')
        if f["maps"]:
            enlaces.append(f'<a href="{e(f["maps"])}" target="_blank">Maps</a>')
        if tel:
            enlaces.append(f'<a href="tel:{e(tel)}">{e(f["telefono"])}</a>')
        tarjetas.append(f"""<article class="c p-{e(f['prioridad'])}">
  <header><span class="n">{i:02d}</span><h2>{e(f['nombre'])}</h2><span class="pr">{e(f['prioridad'])}</span></header>
  <div class="meta">⭐ {' · '.join([e(f['valoracion'])] + enlaces)}</div>
  <div class="g"><div><h3>Qué le falla</h3><p>{e(f['fallo'])}</p><p class="pb">{e(f['prueba'])}</p></div>
  <div><h3>Qué venderle</h3><p class="sv">{e(f['servicio'])}</p></div></div>
  {dueno(f)}
  <h3>Primer mensaje</h3><div class="msg" id="m{i}">{e(f['mensaje'])}</div>
  <button onclick="navigator.clipboard.writeText(document.getElementById('m{i}').innerText);this.textContent='Copiado ✓'">Copiar mensaje</button>
</article>""")

    pagina = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cazaclientes · {e(ficha.get('negocio', ''))} en {e(ficha.get('zona', ''))}</title><style>
:root{{--ac:#D4B06A;--bg:#0b0b0c;--card:#151517;--tx:#f4f4f5;--mu:#a1a1aa}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--tx);font:16px/1.5 -apple-system,Inter,system-ui,sans-serif;padding:32px 16px}}
.w{{max-width:980px;margin:auto}} .eb{{color:var(--ac);font-weight:800;letter-spacing:.18em;font-size:12px;text-transform:uppercase}}
h1{{font-size:clamp(28px,5vw,44px);margin:6px 0 4px;letter-spacing:-.02em}} .sub{{color:var(--mu)}}
.kp{{display:flex;gap:12px;margin:22px 0 28px;flex-wrap:wrap}} .kp div{{background:var(--card);border:1px solid #ffffff14;border-radius:14px;padding:12px 18px}}
.kp b{{display:block;font-size:26px;color:var(--ac)}}
.c{{background:var(--card);border:1px solid #ffffff14;border-left:4px solid #555;border-radius:16px;padding:20px 22px;margin:14px 0}}
.p-alta{{border-left-color:var(--ac)}} .p-media{{border-left-color:#8a7650}}
header{{display:flex;align-items:center;gap:12px}} .n{{color:var(--ac);font-weight:800}} h2{{margin:0;font-size:20px;flex:1}}
.pr{{font-size:12px;text-transform:uppercase;font-weight:800;padding:4px 10px;border-radius:99px;background:#ffffff10}}
.p-alta .pr{{background:var(--ac);color:#1a1406}} .meta{{color:var(--mu);font-size:14px;margin:4px 0 12px}} a{{color:var(--ac)}}
.g{{display:grid;grid-template-columns:1.4fr 1fr;gap:18px}} @media(max-width:640px){{.g{{grid-template-columns:1fr}}}}
h3{{font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:var(--mu);margin:10px 0 4px}} p{{margin:0}}
.pb{{color:var(--mu);font-style:italic;font-size:14px;margin-top:4px}} .sv{{color:var(--ac);font-weight:700}}
.msg{{background:#0e0e10;border:1px dashed #D4B06A88;border-radius:12px;padding:12px 14px;white-space:pre-wrap}}
button{{margin-top:10px;background:var(--ac);color:#1a1406;border:0;border-radius:10px;padding:8px 14px;font-weight:800;cursor:pointer}}
</style></head><body><div class="w">
<div class="eb">El Cazaclientes</div><h1>{e(ficha.get('negocio', '').capitalize())} en {e(ficha.get('zona', ''))}</h1>
<div class="sub">Vendes: {e(ficha.get('vendo', ''))}</div>
<div class="kp"><div><b>{len(filas)}</b>negocios revisados</div><div><b>{altas}</b>prioridad alta</div><div><b>{neg.get('coste', 0):.2f} $</b>coste de la tanda</div></div>
{''.join(tarjetas)}
<p class="sub" style="margin-top:30px">Revisa cada mensaje antes de enviarlo. Datos sacados de Google Maps y de la web de cada negocio.</p>
</div></body></html>"""
    (d / "hoja.html").write_text(pagina, encoding="utf-8")
    print(f"✓ {d / 'hoja.csv'}\n✓ {d / 'hoja.html'}  ({len(filas)} negocios, {altas} de prioridad alta)")


if __name__ == "__main__":
    main()
