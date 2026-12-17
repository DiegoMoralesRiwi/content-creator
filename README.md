# Brand Studio

Herramienta corporativa para que los equipos comerciales y de mercadeo de **Riwi**, **Blackbird LATAM** y **Blackbird USA** generen contenido para redes y material comercial desde **ChatGPT**, respetando la identidad de cada marca.

Se distribuye como complementos de ChatGPT, uno por marca y función:

- **Riwi Contenido** y **Blackbird Contenido**: posts, carruseles, historias y banners en PNG o JPG.
- **Riwi Presentaciones** y **Blackbird Presentaciones** (pendientes): PPTX, DOCX y PDF.

Empaquetar: `.venv/Scripts/python tools/build_complementos.py` → `dist/chatgpt/`.

Plan completo: [docs/plan-de-trabajo.md](docs/plan-de-trabajo.md).

## Desarrollo

```powershell
py -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt
.venv/Scripts/python -m pytest
```
