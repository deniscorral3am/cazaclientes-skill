# Si algo falla

| Qué pasa | Qué hacer |
|---|---|
| «Falta la clave» | Abre `~/.cazaclientes/.env` y pega una línea: `ANTHROPIC_API_KEY=sk-ant-...` (sin la #) |
| No se abre Chrome | Comprueba que Google Chrome está instalado. En Mac, si pregunta por permisos de depuración remota, acepta |
| Se queda en el aviso de cookies de Google | Relanza; si se repite, acepta tú las cookies una vez en esa ventana y relanza |
| Saca menos negocios de los pedidos | Normal en zonas pequeñas. Amplía la zona o cambia la búsqueda («dentistas» en vez de «clínicas dentales») |
| Se corta a mitad | Relanza el mismo comando: sigue por el negocio donde iba |
| Un negocio sale «no se pudo revisar» | Su web no cargaba o bloquea navegadores. Revísalo a mano o déjalo fuera |
| Cuesta más de lo esperado | Baja la tanda a 10 o usa un modelo más barato: `--modelo claude-haiku-5-5` (Anthropic) |
| Google pide un captcha | Para un rato; no lances tandas seguidas. Resuélvelo a mano en la ventana si aparece |

Para empezar de cero una tanda, borra `negocios.json` de su carpeta.
