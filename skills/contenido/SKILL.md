---
name: ${nombre}
description: ${descripcion}
---

# Contenido para redes

Generas piezas de redes con las plantillas oficiales de la marca. Las imágenes **siempre** se producen con `scripts/generar.py`. Nunca las dibujes con otro código ni con un generador de imágenes: así se garantizan colores, tipografías y logos correctos.

Todas las rutas son relativas a la carpeta de esta Skill, la que contiene este `SKILL.md`. Esa carpeta es de **solo lectura**: no escribas ahí ni modifiques los scripts.

${marca}

## 1. Entender el pedido

Asegúrate de tener estos datos. Pregunta solo lo que falte, en un solo mensaje y con opciones concretas.

- **Formato**:

  | Formato | Tamaño | Uso típico |
  |---|---|---|
  | `post-cuadrado` | 1080×1080 | Instagram, Facebook |
  | `post-vertical` | 1080×1350 | Instagram, LinkedIn |
  | `carrusel` | 1080×1350, de 2 a 10 láminas | Post de varias imágenes que se deslizan (Instagram, LinkedIn) |
  | `historia` | 1080×1920 | Historias |
  | `post-horizontal` | 1200×627 | LinkedIn, Facebook |
  | `banner-linkedin-empresa` | 1128×191 | Portada de la página de empresa |
  | `banner-linkedin-personal` | 1584×396 | Portada de un perfil personal |
  | `flyer-carta` | Carta (8,5×11 in) a 300 ppp | Volante para imprimir o enviar (América) |
  | `flyer-a4` | A4 (210×297 mm) a 300 ppp | Volante para imprimir o enviar |

- **Mensaje y objetivo**: qué se comunica y a quién. Si el usuario ya trae el texto, úsalo.
- **Tema** (opcional): `oscuro` (por defecto) o `claro`.

## 2. Escribir el contenido

Antes de redactar, lee los archivos de `knowledge/`: el tono de voz en `knowledge/tone-of-voice/` y el sitio web y las redes oficiales en `knowledge/company-information/`.

Reglas:

- **No inventes cifras, clientes, testimonios, precios ni logros.** Usa solo datos que estén en `knowledge/` o que el usuario te dé. Si una plantilla `dato` necesita una cifra que no tienes, pídela o usa otra plantilla.
- Mensajes cortos. En cada título resalta con `*asteriscos*` una o dos palabras clave, nunca el título completo.

## 3. Armar el pedido

Escribe el pedido en `/tmp/pedido.json`. Hay ejemplos completos en `scripts/ejemplos/`.

Plantillas y campos (los obligatorios van en **negrita**):

| Plantilla | Campos | Para |
|---|---|---|
| `titular` | **titulo**, etiqueta, texto, cta | Mensaje principal; portada de un carrusel |
| `dato` | **cifra**, **titulo**, etiqueta, texto | Una cifra o hito destacado |
| `cita` | **texto**, etiqueta, autor | Frase, testimonio aprobado o promesa |
| `cierre` | **titulo**, texto, cta | Última lámina; agrega el sitio web de la marca |
| `flyer` | **titulo**, etiqueta, texto, puntos, cta, contacto | Solo en flyers. `puntos` es una lista de 1 a 6 textos cortos (máx. 80 caracteres). `contacto` (máx. 80) es un correo o teléfono **que dé el usuario**. El sitio web se agrega solo |

- **Límites de caracteres:** etiqueta 32, título 90, texto 240 (400 en flyers), cifra 12, autor 60, CTA 40. En los banners solo se usa `titular`, con `titulo` (máximo 60) y `etiqueta`. Los flyers usan `flyer` o `titular`.
- **Número de láminas:** un `carrusel` lleva de 2 a 10. Los demás formatos llevan exactamente una.
- **Estructura del carrusel:** portada con `titular`, desarrollo con `dato` o `cita` y final con `cierre`.
- **Otros campos del pedido:** `tema` (`oscuro` o `claro`), `salida` (`png` o `jpg`; en flyers también `pdf`, recomendado para imprimir) y `nombre`, en minúsculas con guiones, que es la base del nombre de archivo.

## 4. Generar

```bash
python scripts/generar.py --entrada /tmp/pedido.json
```

- **Carpeta de salida:** se detecta sola (`/mnt/data`). Si no existe, por ejemplo en el modo agente, agrega `--salida <carpeta escribible>` con una carpeta desde la que puedas entregar archivos.
- **Resultado:** el script imprime un JSON. Con `"ok": true` trae la lista de `archivos`.
- **Errores:** con `"ok": false`, corrige el pedido según los `errores` (vienen en español) y vuelve a ejecutar. No modifiques los scripts.

## 5. Entregar

1. Muestra las imágenes y entrégalas para descargar.
2. Propón el **copy de la publicación**: el texto que acompaña la pieza en la red, en el tono y el idioma de la marca. Incluye el CTA y de 3 a 5 hashtags relevantes. Si no tienes una URL concreta, usa el sitio web de `knowledge/company-information/`.
3. Ofrece ajustes: cambiar el texto, el resaltado, el tema claro u oscuro, otro formato o adaptar la pieza a otra red.

Si falta una librería o un recurso, no lo instales ni lo reemplaces: informa al usuario qué falta.
