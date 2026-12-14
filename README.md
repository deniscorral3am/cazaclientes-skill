# El Cazaclientes · skill de Claude Code

Un navegador que busca clientes para tu agencia mientras tú haces otra cosa. Le dices qué vendes, a quién y dónde, y
te devuelve una hoja con cada negocio (teléfono y web de su ficha de Google Maps), lo que le falla con la prueba
(reseñas, web, reservas), qué servicio venderle, una prioridad y el primer mensaje escrito con su dolor.
Después te explica cómo sacar el correo y el móvil del dueño con Apollo o MasLeads (pasos, plan y lo que
cuesta cada dato) y te prepara la propuesta de cada negocio con su página y el correo para mandarla: tú la apruebas y
la mandas. También espía a las agencias de tu zona para encontrar el nicho que nadie trabaja.

Hecha por [Denis Corral · Sell Your AI](https://sellyourai.io).

## Qué necesitas
- [Claude Code](https://claude.com/claude-code) y Google Chrome
- Una clave de API (Anthropic, OpenAI u OpenRouter): cada tanda gasta saldo de esa cuenta y al final te dice cuánto

## Instalación
```bash
git clone https://github.com/deniscorral3am/cazaclientes-skill.git ~/.claude/skills/cazaclientes
```
En Claude Code escribe «Caza clientes». La primera vez instala lo que falta en `~/.cazaclientes` (1-3 minutos) y te pide la clave.

## Qué hay dentro
- `SKILL.md`: las instrucciones que sigue Claude.
- `scripts/instalar.sh`: prepara todo en `~/.cazaclientes`.
- `scripts/cazar.py`: el navegador (Encargo 1: cazar · Encargo 2: espiar a la competencia).
- `scripts/hoja.py`: la hoja final (CSV + versión visual), con el dueño y el enlace a su propuesta.
- `scripts/propuesta/`: la página de la propuesta (adaptada de la skill /propuesta).
- `references/`: 10 nichos con sus señales, del dato al mensaje, el dueño con Apollo y MasLeads (`decisor.md`),
  la propuesta (`propuesta.md`, `fugas.md`), cómo espiar, ejemplo y soluciones.

No envía nada: los mensajes y las propuestas los apruebas y los mandas tú. Solo usa Google Maps y webs públicas.

Usa [browser-use](https://github.com/browser-use/browser-use), proyecto de código abierto con licencia MIT.
