#!/usr/bin/env python3
"""Propuesta del Cazaclientes (adaptada de la skill /propuesta): JSON -> página lista para mandar al dueño.

  Con "previa": true es una propuesta previa a la llamada: sin frases del dueño (aún no habéis hablado),
  con lo que se ha visto desde fuera y el coste marcado como estimación a confirmar.

  python3 propuesta.py cazador/<tanda>/propuestas/<negocio>/propuesta.json   -> propuesta.html al lado

Orden de la página (las 5 partes): sus palabras · lo que le cuesta no hacer nada · la solución ·
tres opciones con la recomendada · plazos y garantía.

Campos (los que falten no salen): cliente, contacto, fecha, validez_dias, agencia{nombre,persona,contacto,acento},
situacion[] (frases literales de la llamada), coste{total_mes, partidas[{concepto,calculo,eur}]}, objetivo,
solucion[{titulo,detalle}], plazos[{cuando,hito}], opciones[{nombre,setup,mes,incluye[],recomendada}],
garantia, siguiente_paso{texto,enlace,boton}.
"""
import json, sys
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estilo import esc, eur, pagina  # noqa: E402


def generar(ruta):
    ruta = Path(ruta).expanduser()
    p = json.loads(ruta.read_text(encoding='utf-8'))
    ag = p.get('agencia', {})
    f = p.get('fecha') or date.today().isoformat()
    vence = (datetime.strptime(f, '%Y-%m-%d') + timedelta(days=int(p.get('validez_dias', 7)))).strftime('%d/%m/%Y')
    previa = bool(p.get('previa'))
    intro = ('he estado mirando vuestro negocio desde fuera (la ficha de Google, las reseñas y la web) y os dejo por escrito '
             'lo que he visto, lo que creo que os está costando y cómo lo resolvería.' if previa else
             'aquí tienes todo lo que vimos en la llamada: dónde estáis, lo que os está costando y cómo lo resolvemos.')
    h = [f'<div class="eyebrow">Propuesta para {esc(p["cliente"])}</div>',
         f'<h1>{esc(p.get("titular") or "Lo que hablamos, por escrito.")}</h1>',
         f'<p class="sub">{esc(p.get("contacto", ""))}{", " if p.get("contacto") else ""}{intro}</p>']

    if p.get('situacion'):
        h.append('<div class="sec"><div class="eyebrow">Dónde estáis hoy</div><h2>'
                 + ('Lo que he visto.' if previa else 'Lo que me contaste.') + '</h2>')
        h += [f'<div class="card"><p>{esc(s) if previa else "«" + esc(s) + "»"}</p></div>' for s in p['situacion']]
        h.append('</div>')

    c = p.get('coste')
    if c:
        filas = ''.join(f'<tr><td>{esc(x["concepto"])}<div class="mut3">{esc(x.get("calculo", ""))}</div></td>'
                        f'<td class="n">{eur(x["eur"])}</td></tr>' for x in c.get('partidas', []))
        h.append(f'<div class="sec"><div class="eyebrow">Lo que cuesta no hacer nada</div>'
                 f'<h2><span class="oro">≈ {eur(c["total_mes"])} al mes</span> que se quedan por el camino{" (estimación)" if previa else ""}.</h2>'
                 f'<div class="card"><table><tr><th>Dónde se pierde</th><th style="text-align:right">€/mes</th></tr>{filas}'
                 f'</table><p class="mut3" style="margin-top:12px">'
                 + ('Estimación por lo bajo con medias del sector y lo que se ve desde fuera. En una llamada de 15 minutos '
                    'lo calculamos con vuestros números reales.' if previa else
                    'Cálculo por lo bajo con los datos que me diste. Si alguno no cuadra, se corrige y se recalcula.')
                 + '</p></div></div>')

    if p.get('objetivo'):
        h.append(f'<div class="sec"><div class="eyebrow">El objetivo</div><div class="card dest"><h3>{esc(p["objetivo"])}</h3></div></div>')

    if p.get('solucion'):
        h.append('<div class="sec"><div class="eyebrow">Qué montamos</div><h2>La solución.</h2><div class="card">')
        h += [f'<div class="row"><span class="tag ac">{i:02d}</span><div><h3>{esc(s["titulo"])}</h3>'
              f'<p class="mut">{esc(s.get("detalle", ""))}</p></div></div>' for i, s in enumerate(p['solucion'], 1)]
        h.append('</div></div>')

    if p.get('opciones'):
        h.append('<div class="sec"><div class="eyebrow">Inversión</div><h2>Elige cómo empezamos.</h2>'
                 '<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(240px,1fr))">')
        for o in p['opciones']:
            inc = ''.join(f'<div class="row" style="padding:8px 0"><span style="color:var(--ok)">✓</span><span>{esc(i)}</span></div>'
                          for i in o.get('incluye', []))
            precio = ' + '.join(x for x in [f'{eur(o["setup"])} de puesta en marcha' if o.get('setup') else '',
                                            f'{eur(o["mes"])}/mes' if o.get('mes') else ''] if x)
            rec = '<span class="tag ac">Recomendada</span>' if o.get('recomendada') else ''
            h.append(f'<div class="card{" dest" if o.get("recomendada") else ""}" style="margin-top:0">{rec}'
                     f'<h3 style="margin-top:10px">{esc(o["nombre"])}</h3><p class="mut" style="margin:4px 0 10px">{precio}</p>{inc}</div>')
        h.append('</div></div>')

    if p.get('plazos'):
        h.append('<div class="sec"><div class="eyebrow">Plazos</div><div class="card">')
        h += [f'<div class="row"><span class="tag">{esc(x["cuando"])}</span><p>{esc(x["hito"])}</p></div>' for x in p['plazos']]
        h.append('</div></div>')

    if p.get('garantia'):
        h.append(f'<div class="sec"><div class="eyebrow">Garantía</div><div class="card"><p>{esc(p["garantia"])}</p></div></div>')

    sp = p.get('siguiente_paso', {})
    h.append(f'<div class="sec card dest" style="text-align:center"><div class="eyebrow">Siguiente paso</div>'
             f'<h2 style="margin-top:8px">{esc(sp.get("texto", "Respóndeme y lo ponemos en marcha esta semana."))}</h2>'
             + (f'<a class="btn" href="{esc(sp["enlace"])}">{esc(sp.get("boton", "Empezamos"))}</a>' if sp.get('enlace') else '')
             + f'<p class="mut3" style="margin-top:14px">Propuesta válida hasta el {vence}.</p></div>')
    h.append(f'<p class="pie">{esc(ag.get("nombre", ""))}{" · " + esc(ag["persona"]) if ag.get("persona") else ""}'
             f'{" · " + esc(ag["contacto"]) if ag.get("contacto") else ""}</p>')

    out = ruta.with_suffix('.html')
    out.write_text(pagina(f'Propuesta · {p["cliente"]}', ''.join(h), ag.get('acento') or '#C9A35A'), encoding='utf-8')
    print(out)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    generar(sys.argv[1])
