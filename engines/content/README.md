# Motor de contenido (Content Studio)

Genera piezas de redes en PNG o JPG con Pillow, a partir de un pedido JSON. Solo usa Pillow y la biblioteca estándar, así que corre en los sandboxes de Claude y ChatGPT.

```
py engines/content/generar.py --entrada engines/content/ejemplos/riwi-historia.json --salida build/muestras-redes
```

| Archivo | Qué hace |
|---|---|
| `generar.py` | CLI. Valida, genera e imprime un JSON con `ok` y los `archivos`, o los `errores` |
| `validacion.py` | Validador en Python puro: formatos, plantillas, campos y límites de caracteres |
| `estilos.py` | Estilo por marca y tema (colores por id de la paleta, pesos y logo) y verificación de contraste WCAG |
| `render.py` | Dibujo: fondos de marca, texto con ajuste automático, resaltados, botones y logo |
| `marca.py` | Carga `brands/<marca>/brand.json`, fuentes y logos |
| `ejemplos/` | Pedidos de muestra, con textos tomados de los manuales |

## Pedido

```json
{
  "marca": "blackbird-latam",
  "formato": "carrusel",
  "tema": "oscuro",
  "salida": "png",
  "nombre": "lanzamiento",
  "laminas": [
    {"plantilla": "titular", "etiqueta": "Novedad", "titulo": "Talento *listo*", "texto": "...", "cta": "bblabs.io"},
    {"plantilla": "dato", "cifra": "Día 1", "titulo": "...", "texto": "..."},
    {"plantilla": "cita", "texto": "...", "autor": "..."},
    {"plantilla": "cierre", "titulo": "...", "texto": "...", "cta": "Hablemos"}
  ]
}
```

- **Formatos:** `post-cuadrado` 1080×1080 · `post-vertical` 1080×1350 · `carrusel` 1080×1350, de 2 a 10 láminas · `historia` 1080×1920, con zonas seguras arriba y abajo · `post-horizontal` 1200×627 · `banner-linkedin-empresa` 1128×191 · `banner-linkedin-personal` 1584×396 · `flyer-carta` 2550×3300 y `flyer-a4` 2480×3508, a 300 ppp, también en PDF (`"salida": "pdf"`).
- **Plantillas:** `titular`, `dato`, `cita`, `cierre` y `flyer` (solo en flyers: título, texto, lista de `puntos`, CTA y `contacto`; el sitio web va al pie). `cierre` agrega el sitio web de la marca. Los banners solo admiten `titular`, con `titulo` y `etiqueta`.
- **Resaltado:** el texto entre `*asteriscos*` toma el acento de la marca. En Riwi es una caja Slate blue, como en el logo con eslogan. En Blackbird es texto Neon Lime sobre oscuro y caja sobre claro.
- **Límites de caracteres:** etiqueta 32, título 90, texto 240, cifra 12, autor 60, CTA 40. En banners, el título admite 60.
- **Datos:** las cifras deben salir de `knowledge/`; el motor no las inventa ni las verifica.
