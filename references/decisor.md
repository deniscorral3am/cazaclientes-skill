# El dueño: su teléfono y su correo con Apollo o con MasLeads

Google Maps da el teléfono **del negocio** (el que coge recepción). Para que la propuesta le llegue a quien decide,
hace falta el nombre, el correo y, si se puede, el móvil **del dueño o del gerente**. Eso no lo saca el navegador: se
saca con una base de datos B2B. Las dos que explicamos aquí son Apollo (global) y MasLeads (española).

Precios y créditos comprobados en sus webs oficiales el 14/12/2026. Cambian a menudo: antes de pagar, míralos en
apollo.io/pricing y masleads.es/planes.

## Qué preparar antes (lo hace Claude)
Con `analisis.json`, escribe `cazador/<tanda>/decisores-buscar.csv` con los negocios de prioridad alta y media:
`nombre,web,dominio,ciudad` (el dominio sin «https://» ni «www.»). Es la lista que la persona va a buscar o subir.
Cargos que buscar: Owner, Founder, CEO, Propietario, Fundador, Gerente, Director General, Socio, Administrador.
En clínicas, también Director médico; en despachos, Socio director.

## Apollo (apollo.io)
**Qué da:** nombre, cargo, LinkedIn, correo (personal o de empresa) y teléfono (móvil, directo u otros) de la persona.
**Lo que cuesta cada dato:** correo = 1 crédito (nunca más de 1 por contacto, y solo cobra los correos que puede
verificar); teléfono = 8 créditos (móvil, directo o extensión: cada número verificado cuesta lo mismo).

| Plan | Precio | Créditos |
|---|---|---|
| Gratis | 0 US$ | 900 al año por asiento, repartidos por meses (unos 75 al mes) |
| Básico | 49 US$ por asiento y mes, pago anual | 30.000 al año, de golpe |
| Profesional | 79 US$ por asiento y mes, pago anual | 48.000 al año, de golpe |
| Organización | a medida | a medida |

Precios sin impuestos. Pagando mes a mes cuesta más (la web dice que el anual ahorra un 24 %). Básico y Profesional
tienen prueba de 14 días. Los créditos que no gastas no pasan al mes siguiente.

**Qué plan hace falta:** para probar con 5-10 negocios, el gratis (unos 75 créditos al mes dan para unos 75 correos,
o unos 9 teléfonos). Para trabajar todas las semanas con teléfonos, Básico.

**Pasos:**
1. Crea la cuenta gratis en apollo.io.
2. Busca personas (People): en empresa pon el nombre o el dominio del negocio; en cargo, los de arriba; en ubicación,
   la ciudad. Si son muchos negocios, sube `decisores-buscar.csv` para enriquecerlo (enriquecimiento por CSV) en vez de
   buscarlos uno a uno.
3. Abre a la persona que decide y pide el correo (1 crédito) y, si lo quieres, el teléfono (8 créditos). Solo los de
   prioridad alta llevan teléfono: así no se te van los créditos.
4. Exporta a CSV (o copia los datos) y deja el archivo en la carpeta de la tanda como `decisores.csv`.
5. Apollo también tiene extensión de Chrome para sacar los datos desde LinkedIn o desde la web del negocio.

## MasLeads (masleads.es)
Empresa de Valencia, centrada en España. **Qué da:** correo corporativo validado, LinkedIn y móvil corporativo del
profesional que buscas, con más de 200 millones de perfiles y filtros por ubicación, sector, cargo (decisor), tamaño
de empresa, tecnologías y palabras clave.

| Plan | Precio | Qué incluye |
|---|---|---|
| Scale | desde 187 € al mes | cargos y correos corporativos validados, +30 filtros, palabras clave |
| Premium | bajo presupuesto | además, **móviles corporativos de decisores clave**, copiloto con IA, hasta 5 usuarios |
| Elite | a medida | integraciones, API, bases de datos bajo demanda, hasta 10 usuarios |

Prueba gratis: 25 créditos, sin tarjeta. No publica cuántos créditos gasta cada correo o cada móvil: pregúntalo en la
demo antes de pagar.

**Qué plan hace falta:** para correos, Scale. Para móviles de dueños, Premium (pide presupuesto). Para probar, los
25 créditos gratis.

**Pasos:**
1. Crea la cuenta en masleads.es (prueba de 25 créditos).
2. Prospector de Profesionales: filtra por ubicación, sector, tamaño de empresa y cargo (los de arriba).
3. Mira la vista previa (perfiles sin datos de contacto) para comprobar que encajan.
4. Solicita la prospección: cuántos contactos y qué dato quieres (móvil o email). Te llega en Excel o CSV.
5. Con la extensión de LinkedIn (gratis de instalar) desbloqueas el email y el móvil de un perfil con un clic.
6. Deja el archivo en la carpeta de la tanda como `decisores.csv`.

## Juntarlo con la hoja (lo hace Claude)
Lee `decisores.csv` (las columnas cambian según la herramienta: busca nombre, apellidos, cargo, empresa, web o
dominio, email y teléfono o móvil) y cruza cada fila con `analisis.json` por dominio y, si no hay, por nombre del
negocio. Añade a cada negocio:
`"decisor": "Nombre Apellido", "cargo": "...", "email_decisor": "...", "movil_decisor": "...", "fuente": "Apollo|MasLeads"`.
Lo que no cruce, dilo en el chat; nunca lo adivines ni lo emparejes «a ojo».

## Antes de llamar o escribir
- Datos de personas = RGPD: úsalos solo para esta propuesta, di de dónde los sacaste si te lo preguntan y borra a quien
  te pida que lo borres.
- En España, la ley de telecomunicaciones limita las llamadas comerciales a particulares sin consentimiento, y la LSSI
  el correo comercial no pedido. Con dueños de negocio también hay riesgo: primer contacto como una pregunta sobre su
  negocio, sin catálogo, y baja inmediata si te la piden. Si vas a hacerlo a escala, que lo mire tu asesor.
