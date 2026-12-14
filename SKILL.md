---
name: cazaclientes
description: Busca negocios que necesitan los servicios de tu agencia, entra en su web y sus reseñas con un navegador que se maneja solo, detecta qué les falla y te deja una hoja con el fallo, el servicio que venderle y el primer mensaje escrito. Después te explica cómo sacar el correo y el móvil del dueño con Apollo o MasLeads y prepara la propuesta de cada negocio, lista para que la apruebes y la mandes. También espía a las agencias de tu ciudad para encontrar el nicho que nadie trabaja. Úsala cuando pida «caza clientes», «búscame negocios para mi agencia», «encuentra clientes en [ciudad]», «espía a mi competencia», «prepara las propuestas», «saca el teléfono del dueño», o mencione el Cazaclientes.
---

# El Cazaclientes

Un navegador que trabaja solo: busca negocios en Google Maps, entra en la web y en las reseñas de cada uno, y te
devuelve una hoja con lo que les falla, qué servicio venderles y el primer mensaje para escribirles. Luego te ayuda a
llegar al dueño (Apollo o MasLeads) y te deja la propuesta de cada negocio lista para mandar.

Funciona en **Claude Code** (necesita abrir un navegador en el ordenador). Se apoya en **browser-use**, un proyecto
de código abierto con licencia MIT (github.com/browser-use/browser-use).

## Reglas
- **Nada inventado.** Cada fallo sale de algo que el navegador ha visto (una reseña, la web, la ficha). Si no hay
  dato, la celda dice «[revisar]». Nunca inventes cifras, nombres ni citas.
- **Tandas pequeñas:** de 10 a 30 negocios por tanda. Para la primera prueba, 10.
- **Solo Google Maps y webs públicas.** Nunca LinkedIn ni sitios con inicio de sesión.
- **No se envía nada.** La skill prepara mensajes y propuestas; la persona los aprueba y los manda ella.
- **Ni promesas ni porcentajes de éxito.** Nada de «funciona el 90 % de las veces» ni resultados garantizados.
- **El navegador se ve siempre** (para que se vea lo que hace). Avisa de que no toque el ratón dentro de esa ventana.

## Paso 0 · Preparar (solo la primera vez)
1. Comprueba si existe `~/.cazaclientes/.venv`. Si no, ejecuta `bash ~/.claude/skills/cazaclientes/scripts/instalar.sh` (instala uv si falta,
   Python 3.12 y browser-use en `~/.cazaclientes`; tarda 1-3 minutos). Necesita Google Chrome instalado.
2. Comprueba si hay clave en `~/.cazaclientes/.env`. Si no hay, pide UNA de estas y guárdala tú en ese archivo:
   - `ANTHROPIC_API_KEY=...` (console.anthropic.com → API Keys) · recomendada
   - `OPENAI_API_KEY=...` (platform.openai.com/api-keys)
   - `OPENROUTER_API_KEY=...` (openrouter.ai/keys)
   Avisa: la clave es privada y cada tanda gasta saldo de esa cuenta (al final se muestra lo que ha costado).

## Paso 1 · La ficha
Si el mensaje no la trae completa, pregunta solo lo que falte (de una vez, no en varias rondas):
1. **Qué vendes** (el servicio de tu agencia, en una frase).
2. **A quién** (tipo de negocio) y **dónde** (ciudad o barrio).
3. **Señales** de que te necesitan (qué tiene que pasarle a un negocio para que te compre).
4. **Cuántos** (10-30). Por defecto, 10.
5. Para las propuestas (opcional, se puede pedir luego): **nombre de la agencia y de quien firma, precios** (o rango)
   y **garantía** si la tiene, y enlace de calendario.
Si no sabe qué señales poner o duda del nicho, usa `references/nichos.md` (10 nichos con sus señales ya escritas).
Guarda la ficha en `cazador/<nicho>-<fecha>/ficha.json` dentro de la carpeta actual con este formato:
```json
{"vendo": "...", "negocio": "clínicas dentales", "zona": "Madrid", "senales": ["...", "..."], "cuantos": 10,
 "agencia": {"nombre": "...", "persona": "...", "contacto": "..."}, "precios": "...", "garantia": "...", "calendario": "..."}
```

## Paso 2 · Encargo 1: cazar
```bash
~/.cazaclientes/.venv/bin/python ~/.claude/skills/cazaclientes/scripts/cazar.py cazador/<carpeta>/ficha.json
```
Se abre Chrome y trabaja solo, en dos fases: primero saca la lista de Google Maps y luego entra en cada negocio (ficha,
reseñas y web). Guarda el progreso en `negocios.json` después de cada negocio, así que si se corta, al relanzar sigue
por donde iba. Mientras trabaja, cuenta lo que va haciendo («ha encontrado 10 clínicas, ahora entra en la primera…»).
Opciones: `--solo-lista` (solo la fase 1), `--modelo <id>` (cambiar el modelo), `--capturas` (guarda una imagen de cada paso y un vídeo del navegador en la carpeta de la tanda).

**Modo «muchas pantallas» (para grabar contenido):** `--ventanas 8` revisa 8 negocios a la vez, cada uno en su
ventana de Chrome, repartidas en cuadrícula por toda la pantalla, más un panel oscuro «Control del sistema» en la
primera celda (contadores de negocios revisados, quejas, sin reserva online y coste, lista de negocios y registro en
directo de lo que hace cada ventana). Con `--esperar` no arranca hasta pulsar «Iniciar sistema» en el panel, para
grabar ese momento. «Finalizar procesos» lo para: lo revisado queda guardado y al relanzar sigue por donde iba.
Máximo 12 ventanas; con 8 cada tanda va unas 6-8 veces más rápida (el coste es el mismo).

## Paso 3 · Diagnóstico (lo haces tú, Claude)
Lee `negocios.json` y `references/diagnostico.md`. Para cada negocio escribe en `analisis.json`:
```json
[{"nombre": "...", "fallo": "...", "prueba": "...", "servicio": "...", "prioridad": "alta|media|baja", "mensaje": "..."}]
```
- `fallo`: lo que le hace perder clientes, en una frase y en su idioma (no en el tuyo).
- `prueba`: el dato exacto que lo demuestra (cita de reseña entre comillas, «no hay botón de reservar en la web»…).
- `servicio`: lo que la agencia le vendería, sacado de lo que la ficha dice que vende.
- `mensaje`: sigue las reglas de `references/diagnostico.md` (corto, habla de su problema, sin jerga técnica).
Si un negocio no muestra ninguna señal, prioridad «baja» y dilo: también es información.

## Paso 4 · La hoja
```bash
~/.cazaclientes/.venv/bin/python ~/.claude/skills/cazaclientes/scripts/hoja.py cazador/<carpeta>
```
Crea `hoja.csv` (para Google Sheets o Excel) y `hoja.html` (la versión visual). Abre `hoja.html` con `open`.
Termina con un resumen corto: cuántos negocios, cuántos de prioridad alta, los 3 mejores y por qué, y lo que ha
costado la tanda.

## Paso 5 · Llegar al dueño (Apollo o MasLeads)
El teléfono de Maps es el del negocio. Para el correo y el móvil **del dueño o del gerente**, sigue
`references/decisor.md`: escribe `decisores-buscar.csv` con los de prioridad alta y media, explícale a la persona los
pasos de Apollo (gratis para probar) o de MasLeads (España, móviles en el plan Premium) con lo que cuesta cada dato, y
cuando deje `decisores.csv` en la carpeta, crúzalo con `analisis.json` (decisor, cargo, email_decisor, movil_decisor,
fuente). Vuelve a generar la hoja. Si no quiere pagar ninguna, se sigue con el teléfono del negocio pidiendo por el dueño.

## Paso 6 · La propuesta de cada negocio
Sigue `references/propuesta.md` (misma lógica que la skill /propuesta, pero previa a la llamada): para cada negocio de
prioridad alta, `propuestas/<negocio>/propuesta.json` con lo visto, el coste estimado con `references/fugas.md`, la
solución y tres opciones con sus precios; genera la página con `scripts/propuesta/propuesta.py` y escribe `envio.md`
(correo al decisor, WhatsApp y guion de 30 segundos). Vuelve a generar la hoja: cada tarjeta enlaza su propuesta.
Enséñaselas una a una: **la persona las aprueba y las manda ella.**

## Encargo 2 · Espiar a la competencia (opcional, el más útil para elegir nicho)
Cuando pida espiar a la competencia, o no sepa qué nicho atacar:
```bash
~/.cazaclientes/.venv/bin/python ~/.claude/skills/cazaclientes/scripts/cazar.py cazador/<carpeta>/ficha.json --espiar
```
Busca agencias que vendan lo mismo en su zona, entra en sus webs y apunta qué venden, a qué nicho, si muestran precio
y qué prometen. Después lee `references/espiar.md` y escribe en el chat la tabla comparativa y **el hueco**: el nicho
o el servicio que nadie está trabajando. Propón lanzar el Encargo 1 justo en ese hueco.

## Si algo falla
Mira `references/problemas.md`. Ejemplo completo de una tanda en `references/ejemplo.md`.
