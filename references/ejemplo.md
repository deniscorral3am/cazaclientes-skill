# Ejemplo de una tanda

Los datos entre [corchetes] los rellena la prueba real; aquí solo se ve la forma.

## El mensaje
> Caza clientes. Vendo: una recepción por WhatsApp que coge citas y contesta dudas a cualquier hora.
> A quién: clínicas dentales. Dónde: Madrid. Señales: reseñas de que no cogen el teléfono o cuesta pedir cita,
> sin reserva online, no contestan reseñas. Cuántos: 10.

## La ficha que se guarda
```json
{
  "vendo": "recepción por WhatsApp que coge citas y contesta dudas a cualquier hora",
  "negocio": "clínicas dentales",
  "zona": "Madrid",
  "senales": ["reseñas de que no cogen el teléfono o cuesta pedir cita", "sin reserva online", "no contestan reseñas"],
  "cuantos": 10
}
```

## Lo que hace el navegador
1. Abre Google Maps con «clínicas dentales en Madrid» y recorre la lista hasta tener 10.
2. Entra en la primera: copia teléfono y web, ordena las reseñas por la puntuación más baja y copia las quejas.
3. Entra en su web: busca el botón de pedir cita, WhatsApp o chat y la fecha de la última novedad.
4. Lo apunta y pasa a la siguiente. Al final: «✓ Hecho: 10 negocios revisados · coste aproximado [X] $».

## Una fila del análisis
```json
{
  "nombre": "[Clínica Dental X]",
  "fallo": "Pierde pacientes que llaman y nadie les atiende",
  "prueba": "Reseña de [fecha]: «[cita literal de la reseña]». No hay reserva online: solo teléfono.",
  "servicio": "Recepción por WhatsApp que coge citas a cualquier hora",
  "prioridad": "alta",
  "mensaje": "Hola, [nombre]. He estado mirando [Clínica Dental X] y he visto que en las últimas reseñas varias personas dicen que cuesta mucho pedir cita por teléfono. Normalmente son pacientes que acaban en la clínica de al lado sin que lo sepáis. Ayudo a clínicas a que nadie se quede sin cita aunque el teléfono esté ocupado. ¿Te enseño en 10 minutos cómo lo haría con la vuestra?"
}
```

## El resumen final en el chat
> 10 clínicas revisadas · [X] de prioridad alta · coste [X] $.
> Las 3 mejores: [nombre] ([motivo]), [nombre] ([motivo]), [nombre] ([motivo]).
> La hoja está abierta en el navegador; el CSV, listo para Google Sheets.

## Encargo 2 (espiar)
> Espía a las agencias de Madrid que venden lo mismo que yo.
Resultado: tabla de [X] agencias, lo que se repite y el hueco (por ejemplo: «[X] de [X] son generalistas y ninguna
habla de [nicho]»). Propuesta: lanzar el Encargo 1 en ese nicho.
