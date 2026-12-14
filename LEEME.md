# El Cazaclientes

Un navegador que busca clientes para tu agencia mientras tú haces otra cosa. Le dices qué vendes, a quién y dónde, y
te devuelve una hoja con cada negocio, lo que le falla (con la prueba), qué venderle y el primer mensaje escrito. Luego
te enseña a sacar el correo y el móvil del dueño con Apollo o MasLeads y te deja la propuesta de cada negocio lista
para que la apruebes y la mandes tú.

**Qué necesitas:** Claude Code, Google Chrome y una clave de API (Anthropic, OpenAI u OpenRouter).

**Cómo se usa:** instala la skill en Claude Code y escribe «Caza clientes». La primera vez instala lo que falta (1-3
minutos) y te pide la clave. La página del Baúl (sellyourai.io/baul/caza/) lo explica paso a paso.

**Qué hay dentro:**
- `SKILL.md`: las instrucciones que sigue Claude.
- `scripts/instalar.sh`: prepara todo en `~/.cazaclientes`.
- `scripts/cazar.py`: el navegador (Encargo 1: cazar · Encargo 2: espiar a la competencia).
- `scripts/hoja.py`: la hoja final (CSV + versión visual).
- `scripts/propuesta/`: la página de cada propuesta.
- `references/`: 10 nichos con sus señales, cómo pasar del dato al mensaje, el dueño (`decisor.md`), la propuesta, cómo espiar, ejemplo y soluciones.

**Créditos:** usa browser-use (github.com/browser-use/browser-use), proyecto de código abierto con licencia MIT.
