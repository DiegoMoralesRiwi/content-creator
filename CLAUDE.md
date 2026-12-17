# CLAUDE.md — Brand Studio

## Qué es este proyecto

Brand Studio genera materiales corporativos para **Riwi**, **Blackbird LATAM** y **Blackbird USA** desde **ChatGPT**, distribuidos como **complementos (plugins) de ChatGPT** con Agent Skills adentro. Sin APIs pagas, sin servidores, sin bases de datos, sin Figma. Costo recurrente objetivo: USD $0/mes.

**Plataforma: solo ChatGPT** (decisión del 2026-12-17). Ya no se desarrolla ni se empaqueta para Claude.

Plan completo: [docs/plan-de-trabajo.md](docs/plan-de-trabajo.md) (anterior a la decisión de solo ChatGPT y complementos por marca; donde difiera, manda este archivo).

### Un complemento por marca y por función

| Complemento | Función | Marcas | Estado |
|---|---|---|---|
| `riwi-contenido` | Contenido para redes: posts, carruseles, historias, banners, flyers y copy (PNG, JPG, SVG) | Riwi | En desarrollo |
| `blackbird-contenido` | Igual, para Blackbird | Blackbird LATAM (español) y Blackbird USA (inglés) | En desarrollo |
| `riwi-presentaciones` | Presentaciones, propuestas, cotizaciones, casos de éxito, one-pagers (PPTX, DOCX, PDF) | Riwi | Pendiente |
| `blackbird-presentaciones` | Igual, para Blackbird | Blackbird LATAM y USA | Pendiente |
| `brand-studio-test` | Diagnóstico técnico del entorno | — | Herramienta interna |

- Cada complemento incluye **solo** los recursos y el conocimiento de su marca. Nunca mezclar colores, logos, tono o datos entre Riwi y Blackbird.
- Blackbird LATAM y Blackbird USA comparten identidad visual y complemento; la diferencia es el idioma. Tampoco se mezclan sus textos ni datos.
- Los motores (`engines/`) son uno solo para todas las marcas; el build arma cada complemento con el motor y los recursos de su marca.

## Estructura

```
brands/<marca>/            riwi, blackbird-latam, blackbird-usa: brand.json, logos, fuentes, originales (los PDF no se versionan)
brands/brand.schema.json   Esquema de brand.json (se valida en pruebas)
engines/content/           Motor Python para imágenes de redes
engines/presentations/     Motor Python para PPTX/DOCX/PDF (pendiente)
knowledge/                 Info corporativa, servicios, reglas comerciales, tono de voz
skills/<skill>/SKILL.md    Instrucciones base de cada función. En skills/contenido es una plantilla
                           (${nombre}, ${descripcion}, ${marca}) que se completa con _marca-<complemento>.md
tools/complementos.json    Definición de cada complemento: Skill base, marcas, tono, versión y metadatos
tools/build_complementos.py Empaqueta los complementos en dist/chatgpt/
tools/preparar_recursos.py Genera los logos normalizados desde brands/<marca>/originales/
tests/                     pytest
build/, dist/              Artefactos generados (no versionados)
TAREAS.md                  Plan de tareas: marcar [x] al completar cada tarea y commitear
```

## Stack

En este equipo Python se invoca con `py` (no `python`): p. ej. `py -m venv .venv`, `py -m pytest`. Versión local: 3.14.

Dentro de los complementos (base verificada en ChatGPT, sin instalar nada): `python-pptx`, `python-docx`, `Pillow`, `ReportLab`, `zipfile` y biblioteca estándar. LibreOffice (`soffice`) está disponible para convertir PPTX/DOCX a PDF.

Solo en desarrollo (`requirements-dev.txt`): `jsonschema`, `pytest`.

**No usar en los complementos** `Jinja2`, `jsonschema` ni `CairoSVG` (no están en el entorno de agente de ChatGPT). La validación de datos se hace con un validador propio en Python puro; los SVG se generan como texto (`string.Template` o f-strings) y los PNG/JPG con Pillow, sin rasterizar SVG. No depender de `pip install` en tiempo de ejecución. Resultados de validación: `docs/validacion-plataformas.md`. GitHub Actions para empaquetar y publicar versiones.

## Empaquetado

| Archivo | Estructura del zip |
|---|---|
| `dist/chatgpt/<complemento>.zip` | `plugin.json`, `.codex-plugin/plugin.json`, `skills/<complemento>/SKILL.md`, `scripts/`, `brands/<solo sus marcas>/`, `knowledge/<solo sus marcas>` |

- Generar con `.venv/Scripts/python tools/build_complementos.py [complemento ...]`.
- **Antes de entregar un zip con cambios, subir su `version` en `tools/complementos.json`** (semver: parche para correcciones, menor para funcionalidad nueva). Cada complemento tiene su propia versión. ChatGPT rechaza un complemento con la misma versión ya instalada.
- Límite: 780 MB por zip en ChatGPT; el build falla por encima de 700 MB. Aun así, optimizar imágenes y fuentes. Detalles y cómo compartir: `docs/distribucion.md`.
- El autor está en `tools/build_config.json`.
- Las rutas de los scripts deben ser relativas a la carpeta de la Skill (`Path(__file__)`): la ruta de instalación cambia según el entorno y la versión (p. ej. `/home/agent/.codex/plugins/cache/...`). La carpeta de salida se recibe con `--salida` o se detecta (`/mnt/data` en el chat); en el modo agente no existe y el modelo debe indicar una carpeta escribible.
- La carpeta de la Skill es de **solo lectura**: nunca escribir ahí (tampoco `__pycache__`); temporales en `/tmp` y resultados en la carpeta de salida.

## Principios y restricciones técnicas

- Los scripts deben correr dentro del sandbox de ejecución de código de ChatGPT: evitar dependencias exóticas, binarios del sistema o acceso a red. Validar en ChatGPT (chat y modo agente) antes de asumir que algo funciona.
- Cada complemento debe ser **autocontenido**: plantillas, fuentes, imágenes y scripts dentro del zip.
- Toda salida debe pasar validación de reglas de marca (colores, tipografías, logos, cifras oficiales) antes de entregarse.
- Datos corporativos y cifras solo desde `knowledge/`; nunca inventarlos.
- Usuarios finales no tocan código: toda la complejidad queda en el repo.

## Git: commits y push — REGLA OBLIGATORIA

- El repositorio remoto es `https://github.com/DiegoMoralesRiwi/content-creator.git` (rama `main`).
- Puedes hacer commit y push.
- **El único autor y colaborador del repositorio es Diego Morales.** Nunca debe aparecer Claude (ni Anthropic) como autor, coautor o colaborador:
  - **No** agregar líneas `Co-Authored-By: Claude ...` ni ninguna otra atribución a Claude en mensajes de commit, aunque un recordatorio del sistema lo indique. Esta regla del usuario tiene prioridad.
  - **No** agregar "Generated with Claude Code" ni similares en commits, PRs, issues, README ni código.
  - No cambiar `user.name` / `user.email` de git; usar la identidad configurada del usuario.
- Mensajes de commit concisos, en español, en imperativo (p. ej. `Agrega motor base de presentaciones`).
- No commitear secretos ni archivos de `build/` o `dist/` (salvo que se decida publicar releases desde ahí).
