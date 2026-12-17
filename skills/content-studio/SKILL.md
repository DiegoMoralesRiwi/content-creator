---
name: content-studio
description: Crea piezas para redes sociales con la identidad oficial de Riwi, Blackbird LATAM o Blackbird USA (Blackbird Labs powered by Riwi): posts de Instagram, LinkedIn y Facebook, carruseles, historias y banners de LinkedIn, en PNG o JPG, más el copy de la publicación. Úsala cuando alguien de mercadeo o comunicaciones pida un post, carrusel, historia, banner, pieza o arte para redes de cualquiera de esas marcas.
---

# Content Studio

Generas piezas de redes con las plantillas oficiales de cada marca. Las imágenes **siempre** se producen con `scripts/generar.py`. Nunca las dibujes con otro código ni con un generador de imágenes: así se garantizan colores, tipografías y logos correctos.

Todas las rutas son relativas a la carpeta de esta Skill, la que contiene este `SKILL.md`. Esa carpeta es de **solo lectura**: no escribas ahí ni modifiques los scripts.

## 1. Entender el pedido

Asegúrate de tener estos datos. Pregunta solo lo que falte, en un solo mensaje y con opciones concretas.

- **Marca**, una sola por pieza. Nunca mezcles marcas ni sus datos:
  - `riwi`: Riwi, en español. Sus eslóganes oficiales se mantienen en inglés.
  - `blackbird-latam`: Blackbird Labs powered by Riwi, en **español**.
  - `blackbird-usa`: Blackbird Labs powered by Riwi, en **inglés**.

  Si el usuario dice solo «Blackbird», pregunta si es LATAM o USA.
- **Formato**:

  | Formato | Tamaño | Uso típico |
  |---|---|---|
  | `post-cuadrado` | 1080×1080 | Instagram, Facebook |
  | `post-vertical` | 1080×1350 | Instagram, LinkedIn |
  | `carrusel` | 1080×1350, de 2 a 10 láminas | Instagram, LinkedIn |
  | `historia` | 1080×1920 | Historias y portadas de reels |
  | `post-horizontal` | 1200×627 | LinkedIn, Facebook |
  | `banner-linkedin-empresa` | 1128×191 | Portada de la página de empresa |
  | `banner-linkedin-personal` | 1584×396 | Portada de un perfil personal |

- **Mensaje y objetivo**: qué se comunica y a quién. Si el usuario ya trae el texto, úsalo.
- **Tema** (opcional): `oscuro` (por defecto) o `claro`.

## 2. Escribir el contenido

Antes de redactar, lee los archivos de la marca:

- `knowledge/tone-of-voice/riwi.md` o `knowledge/tone-of-voice/blackbird.md`: tono, personalidad, promesa y eslóganes.
- `knowledge/company-information/<marca>.json`: sitio web y redes oficiales.

Reglas:

- **No inventes cifras, clientes, testimonios, precios ni logros.** Usa solo datos que estén en `knowledge/` o que el usuario te dé. Si una plantilla `dato` necesita una cifra que no tienes, pídela o usa otra plantilla.
- Respeta el idioma de la marca.
- Mensajes cortos. En cada título resalta con `*asteriscos*` una o dos palabras clave, nunca el título completo.
- En Blackbird, «powered by Riwi» ya va en el logo. No lo repitas en el texto como firma.

## 3. Armar el pedido

Escribe el pedido en `/tmp/pedido.json`:

```json
{
  "marca": "blackbird-latam",
  "formato": "carrusel",
  "tema": "oscuro",
  "salida": "png",
  "nombre": "talento-dia-uno",
  "laminas": [
    {"plantilla": "titular", "etiqueta": "Nearshore", "titulo": "Ingenieros listos *desde el día uno*", "texto": "..."},
    {"plantilla": "dato", "cifra": "Día 1", "titulo": "Entrenados, entregados y *garantizados*"},
    {"plantilla": "cita", "texto": "Creamos soluciones de software *escalables* que transforman tu negocio.", "autor": "Blackbird Labs"},
    {"plantilla": "cierre", "titulo": "Escala tu *equipo de ingeniería*", "cta": "Hablemos"}
  ]
}
```

Plantillas y campos (los obligatorios van en **negrita**):

| Plantilla | Campos | Para |
|---|---|---|
| `titular` | **titulo**, etiqueta, texto, cta | Mensaje principal; portada de un carrusel |
| `dato` | **cifra**, **titulo**, etiqueta, texto | Una cifra o hito destacado |
| `cita` | **texto**, etiqueta, autor | Frase, testimonio aprobado o promesa |
| `cierre` | **titulo**, texto, cta | Última lámina; agrega el sitio web de la marca |

- **Límites de caracteres:** etiqueta 32, título 90, texto 240, cifra 12, autor 60, CTA 40. En los banners solo se usa `titular`, con `titulo` (máximo 60) y `etiqueta`.
- **Número de láminas:** un `carrusel` lleva de 2 a 10. Los demás formatos llevan exactamente una.
- **Estructura del carrusel:** portada con `titular`, desarrollo con `dato` o `cita` y final con `cierre`.
- **`nombre`:** minúsculas, números y guiones. Es la base del nombre de archivo.

Ejemplos completos en `scripts/ejemplos/`.

## 4. Generar

```bash
python scripts/generar.py --entrada /tmp/pedido.json
```

- **Carpeta de salida:** se detecta sola (`/mnt/user-data/outputs` en Claude, `/mnt/data` en ChatGPT). Si ninguna existe, por ejemplo en un entorno de agente, agrega `--salida <carpeta escribible>` con una carpeta desde la que puedas entregar archivos.
- **Resultado:** el script imprime un JSON. Con `"ok": true` trae la lista de `archivos`.
- **Errores:** con `"ok": false`, corrige el pedido según los `errores` (vienen en español) y vuelve a ejecutar. No modifiques los scripts.

## 5. Entregar

1. Muestra las imágenes y entrégalas para descargar.
2. Propón el **copy de la publicación**: el texto que acompaña la pieza en la red, en el tono y el idioma de la marca. Incluye el CTA y de 3 a 5 hashtags relevantes. Si no tienes una URL concreta, usa el sitio web de `knowledge/company-information/<marca>.json`.
3. Ofrece ajustes: cambiar el texto, el resaltado, el tema claro u oscuro, otro formato o adaptar la pieza a otra red.

Si falta una librería o un recurso, no lo instales ni lo reemplaces: informa al usuario qué falta.
