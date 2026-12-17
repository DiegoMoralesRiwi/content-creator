# Brand Studio — Plan de tareas

Marcas: **Riwi**, **Blackbird LATAM**, **Blackbird USA**.
Leyenda: `[x]` lista · `[ ]` pendiente. Plan detallado: [docs/plan-de-trabajo.md](docs/plan-de-trabajo.md).

## Fase 0 — Configuración del proyecto

- [x] Analizar el plan de trabajo
- [x] Crear estructura base del repositorio
- [x] Crear `CLAUDE.md` con reglas del proyecto y de commits
- [x] Conectar el repositorio con GitHub (`main`)
- [x] Actualizar el plan a tres empresas (Riwi, Blackbird LATAM, Blackbird USA)
- [x] Python disponible en el equipo de desarrollo (3.14, se invoca con `py`)
- [x] Crear entorno virtual (`.venv`) e instalar `requirements.txt`
- [x] Configurar `pytest` y pruebas de humo del stack (`tests/test_entorno.py`)
- [x] CairoSVG descartado (no está en el sandbox); ya no hace falta cairo en Windows

## Fase 1 — Validación técnica en las plataformas (riesgo principal)

- [x] Crear una Skill mínima de prueba (`skills/brand-studio-test`: diagnóstico del entorno + PPTX)
- [x] Script de empaquetado `tools/build_skills.py` → `dist/claude/` y `dist/chatgpt/` (formatos distintos por plataforma)
- [x] Probar la instalación y ejecución de la Skill en Claude (ver `docs/validacion-plataformas.md`)
- [x] Probar la instalación y ejecución de la Skill en ChatGPT (PPTX generado; sin internet; la carpeta de la Skill no se monta)
- [x] Verificar las librerías disponibles en cada sandbox (base común: pptx, docx, Pillow, ReportLab, LibreOffice; Jinja2 no está en el entorno de agente de ChatGPT)
- [x] Decidir el reemplazo de jsonschema y CairoSVG: validador propio + SVG como texto y Pillow; dependencias separadas en `requirements-dev.txt`
- [x] Verificar que las fuentes, plantillas y logos empaquetados lleguen al entorno — Claude ✅; ChatGPT ✅ en entorno de agente (❌ en la primera prueba de chat)
- [x] Definir el canal de distribución para ChatGPT: **complemento** (`dist/chatgpt/`). Con Plugin Creator los recursos sí llegan (ruta `/home/agent/.codex/plugins/cache/...`)
  - [x] Preparar prueba con GPT personalizado (`dist/gpt/`, guía en `docs/gpt-personalizado.md`)
  - [x] ~~Usar GPT personalizado como canal~~: descartado, ChatGPT retira los GPT el 2026-12-11 y los migra a complementos
  - [x] ~~Crear GPT de prueba~~: ChatGPT ya no permite crear GPT
  - [x] Prueba con Plugin Creator: recursos intactos, PPTX y PNG generados (entorno de agente, sin Jinja2)
  - [x] Confirmar en una conversación nueva que el complemento 0.3.0 carga y ejecuta «Probar Brand Studio»
  - [x] Superficie: la 0.3.0 funcionó en el chat normal (también se invoca con `@` + nombre del complemento)
- [x] Verificar límites: Claude 30 MB sin comprimir por Skill (manda); ChatGPT 780 MB. Ver `docs/distribucion.md`. El build valida el límite
- [x] Investigar cómo se comparte en cada plataforma (`docs/distribucion.md`)
- [ ] Confirmar con IT quién es owner/admin en Claude y ChatGPT y que el uso compartido esté habilitado
- [x] Documentar resultados y ajustar el stack (`docs/validacion-plataformas.md`)

## Fase 2 — Recursos de marca

Por cada marca: manual de identidad, logos, tipografías, colores, iconografía, imágenes y plantillas.

Especificación detallada: `docs/fase2-recursos-requeridos.md`. Los originales se dejan en `brands/<marca>/originales/`.

- [x] Definir la lista de recursos requeridos con formatos y tamaños

- [x] Riwi: recopilar y organizar recursos en `brands/riwi/` (logos PNG, Ubuntu; faltan SVG, isotipo, plantillas y piezas de redes)
- [x] Blackbird LATAM: recopilar y organizar recursos en `brands/blackbird-latam/` (mismo material que USA; faltan SVG, PNG ≥ 2000 px, plantillas y piezas de redes)
- [x] Blackbird USA: recopilar y organizar recursos en `brands/blackbird-usa/` (igual a LATAM, cambia el idioma)
- [x] Script `tools/preparar_recursos.py`: normaliza nombres, recorta y recorta el isotipo de Blackbird
- [ ] Pedir lo que falta: SVG, isotipo de Riwi, plantillas PPTX/DOCX, piezas aprobadas de redes, datos de contacto, eslogan en inglés
- [x] Definir un esquema `brand.json` (`brands/brand.schema.json`) y validarlo en pruebas (`tests/test_marcas.py`)
- [ ] Validador propio en Python puro para usar dentro de las Skills
- [x] Crear `brand.json` de cada marca
- [x] Confirmar licencias de uso de las tipografías (Ubuntu: UFL 1.0; Montserrat: OFL 1.1)
- [ ] Aclarar con mercadeo: negro de la paleta Blackbird y regla de fondos del logo Riwi

## Fase 3 — Conocimiento corporativo

- [ ] Información corporativa de cada empresa (`knowledge/company-information/`)
- [ ] Catálogo de servicios de cada empresa (`knowledge/services/`)
- [ ] Reglas comerciales: precios, cotizaciones, condiciones (`knowledge/commercial-rules/`)
- [x] Tono de voz e idiomas de cada marca (`knowledge/tone-of-voice/`), a partir de los manuales
- [x] Sitios web y redes oficiales (`knowledge/company-information/`)
- [ ] Cifras oficiales y casos de éxito aprobados

## Fase 4 — Motor de presentaciones (Presentation Studio)

- [ ] Diseñar el formato de entrada (JSON de contenido validado con un esquema)
- [ ] Generador de PPTX a partir de plantillas oficiales
- [ ] Generador de DOCX (propuestas y cotizaciones)
- [ ] Generador de PDF (one-pagers)
- [ ] Validador de reglas de marca para los documentos
- [ ] Pruebas automatizadas del motor
- [ ] Plantillas por marca: presentación comercial, propuesta, cotización, caso de éxito, one-pager

## Fase 5 — Motor de contenido (Content Studio)

- [x] Diseñar el formato de entrada para piezas de redes (`engines/content/validacion.py`)
- [x] Generador de posts (PNG/JPG): plantillas titular, dato, cita y cierre; temas oscuro y claro
- [x] Generador de carruseles (2 a 10 láminas, con paginación)
- [x] Generador de historias y banners (LinkedIn de empresa y personal, post horizontal)
- [ ] Exportación SVG
- [x] Validador de reglas de marca para imágenes: solo colores de la paleta, contraste WCAG, logo según el fondo y límites de texto
- [x] Pruebas automatizadas del motor (`tests/test_motor_contenido.py`)
- [ ] Plantillas de diseño aprobadas por marca (hay versiones propias basadas en los manuales; falta la aprobación de mercadeo)
- [ ] Soporte de fotografías de fondo (cuando haya banco de imágenes)

## Fase 6 — Complementos de ChatGPT

Decisión 2026-12-17: **solo ChatGPT** (se deja Claude) y **un complemento por marca y función**.

- [x] content-studio 0.4.0 probado en Claude y ChatGPT: piezas generadas correctamente
- [x] Reestructurar el empaquetado: `tools/complementos.json` + `tools/build_complementos.py`, solo `dist/chatgpt/`
- [x] Skill de contenido como plantilla por marca (`skills/contenido/`)
- [x] Complementos `riwi-contenido` y `blackbird-contenido` (0.5.0), cada uno solo con sus recursos
- [ ] Probar `riwi-contenido` y `blackbird-contenido` en ChatGPT (chat y modo agente)
- [ ] Desinstalar el complemento anterior `content-studio` en ChatGPT
- [x] Agregar formato flyer al motor de contenido (Carta y A4 a 300 ppp, PNG/JPG/PDF, con lista de puntos) — 0.6.0
- [ ] Complementos `riwi-presentaciones` y `blackbird-presentaciones` (flujo conversacional, datos a pedir)
- [ ] Probar los complementos de presentaciones en ChatGPT

## Fase 7 — Automatización y versiones

- [ ] GitHub Action para correr las pruebas
- [ ] GitHub Action para empaquetar los zip y publicar un release por versión
- [ ] Definir la política de versiones (versión por complemento en `tools/complementos.json`, changelog)

## Fase 8 — Despliegue y adopción

- [ ] Publicar las Skills en los espacios de trabajo corporativos de Claude y ChatGPT
- [ ] Guía rápida para comerciales y mercadeo
- [ ] Piloto con usuarios de cada empresa
- [ ] Recoger feedback y ajustar
