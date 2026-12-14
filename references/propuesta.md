# La propuesta de cada negocio (lista para mandar)

La misma lógica que la skill /propuesta, pero **antes de la llamada**: el dueño todavía no te ha contado nada, así que
todo sale de lo que el navegador ha visto (reseñas, web, ficha) y de las medias del sector de `fugas.md`.
Se hace para los negocios de prioridad **alta** (y media si la persona lo pide).

## 1. El JSON
`cazador/<tanda>/propuestas/<negocio-en-minusculas-con-guiones>/propuesta.json`, con `"previa": true`.
Campos (los que falten no salen): `cliente`, `contacto` (nombre del decisor si lo hay), `fecha`, `validez_dias` (7),
`agencia{nombre, persona, contacto}`, `titular`, `situacion[]`, `coste{total_mes, partidas[{concepto, calculo, eur}]}`,
`objetivo`, `solucion[{titulo, detalle}]`, `opciones[{nombre, setup, mes, incluye[], recomendada}]`, `plazos[{cuando, hito}]`,
`garantia`, `siguiente_paso{texto, enlace, boton}`.

- `titular`: el resultado, en minúscula y con punto («que ningún paciente se quede sin cita.»).
- `situacion`: 2-4 cosas **vistas**, cada una con su prueba: la reseña entre comillas con su fecha, «en la web no hay
  forma de reservar», «la última reseña mala lleva 3 meses sin respuesta». Nunca frases del dueño: no habéis hablado.
- `coste`: 1-3 partidas con las fórmulas de `fugas.md`, **por lo bajo**, y en `calculo` di qué es dato suyo y qué es
  media del sector. La página ya avisa de que es una estimación.
- `solucion`: 3-4 entregables con nombre propio, cada uno atado a una partida. Sin jerga («recepción por WhatsApp que
  coge citas a cualquier hora», no «agente de IA»).
- `opciones`: tres (Esencial · Completa con `recomendada: true` · Sin límites) con **los precios de la persona**
  (ficha → `precios`). Si no los dio, propón con el coste como ancla y márcalos como PENDIENTES en el chat.
- `garantia`: la de la persona; si no tiene, propón una que pueda cumplir y avísale.
- `siguiente_paso`: «15 minutos para calcularlo con vuestros números», con su enlace de calendario si lo tiene.

## 2. La página
```bash
python3 ~/.claude/skills/cazaclientes/scripts/propuesta/propuesta.py cazador/<tanda>/propuestas/<negocio>/propuesta.json
```
Sale `propuesta.html` al lado. Para mandarla como PDF en Mac:
```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --print-to-pdf=propuesta.pdf --no-pdf-header-footer propuesta.html
```

## 3. El envío (`envio.md`, al lado)
- **Correo al decisor**: asunto de 2-5 palabras en minúscula y 4-6 líneas: algo suyo, lo que has visto con la prueba,
  que le has preparado una propuesta (adjunta), y una pregunta fácil para 15 minutos. Sin «IA» ni «automatización».
- **WhatsApp o mensaje** de 2-3 líneas con la misma idea, para el móvil del decisor si lo hay.
- **Guion de llamada** de 30 segundos: quién eres, lo que has visto, la pregunta.
- A quién va: nombre, cargo, correo y móvil (de `analisis.json`), o «teléfono del negocio, pedir por el dueño» si no hay.

## 4. Aprobar y mandar
Enséñale a la persona cada propuesta (ábrela con `open`) y su `envio.md`. **No se envía nada sin su OK, y lo envía
ella**: Claude deja todo listo, no manda correos ni mensajes.
