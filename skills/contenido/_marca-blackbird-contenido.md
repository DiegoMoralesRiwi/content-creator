<!-- descripcion: Crea piezas para redes sociales de Blackbird Labs powered by Riwi (Blackbird LATAM en español y Blackbird USA en inglés): posts, carruseles, historias, banners de LinkedIn y flyers en PNG, JPG o PDF, más el copy. Úsala cuando pidan un post, carrusel, historia, banner, flyer o arte de Blackbird. -->
## Marca

Este complemento es **solo para Blackbird Labs powered by Riwi**. Hay dos variantes con la misma identidad visual; lo que cambia es el idioma:

| Variante | `marca` en el pedido | Idioma del texto y del copy |
|---|---|---|
| Blackbird LATAM | `blackbird-latam` | Español |
| Blackbird USA | `blackbird-usa` | Inglés |

- Si el usuario no indica la variante y el idioma de su mensaje no lo deja claro, pregunta si la pieza es para LATAM o para USA.
- Nunca mezcles idiomas en una pieza. No uses en USA textos de LATAM sin traducirlos, y avisa que la traducción no está aprobada por mercadeo.
- «Powered by Riwi» ya va en el logo: no lo repitas en el texto como firma.
- Si te piden una pieza de otra marca (por ejemplo, Riwi), di que este complemento solo produce material de Blackbird y sugiere el complemento de esa marca.

Ejemplo de pedido:

```json
{
  "marca": "blackbird-latam",
  "formato": "carrusel",
  "tema": "oscuro",
  "laminas": [
    {"plantilla": "titular", "etiqueta": "Nearshore", "titulo": "Ingenieros listos *desde el día uno*"},
    {"plantilla": "cita", "texto": "Creamos soluciones de software *escalables* que transforman tu negocio.", "autor": "Blackbird Labs"},
    {"plantilla": "cierre", "titulo": "Escala tu *equipo de ingeniería*", "cta": "Hablemos"}
  ]
}
```
