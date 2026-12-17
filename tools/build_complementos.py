"""Empaqueta los complementos de ChatGPT definidos en tools/complementos.json.

Cada complemento es de una sola marca (o familia de marca) y una sola función:

  dist/chatgpt/<complemento>.zip
    plugin.json
    .codex-plugin/plugin.json
    skills/<complemento>/SKILL.md      (plantilla de skills/<skill>/SKILL.md con los datos de la marca)
    skills/<complemento>/scripts/...   (motor)
    skills/<complemento>/brands/...    (solo las marcas del complemento)
    skills/<complemento>/knowledge/... (solo el conocimiento de esas marcas)

Uso: py tools/build_complementos.py [complemento ...]
"""
import json
import sys
import zipfile
from pathlib import Path
from string import Template

RAIZ = Path(__file__).resolve().parent.parent
CONFIG = RAIZ / "tools" / "complementos.json"
LIMITE = 700 * 1024 * 1024  # ChatGPT admite hasta 780 MB por zip; dejamos margen
IGNORAR = {".gitkeep", "__pycache__", ".DS_Store", "README.md", "originales"}

# Motor que se copia en scripts/ según la Skill base.
MOTORES = {"contenido": "engines/content"}


def cargar_config() -> dict:
    return {k: v for k, v in json.loads(CONFIG.read_text(encoding="utf-8")).items() if not k.startswith("_")}


def _recorrer(carpeta: Path):
    for f in sorted(carpeta.rglob("*")):
        partes = f.relative_to(carpeta).parts
        if f.is_file() and not IGNORAR.intersection(partes) and f.suffix != ".pyc":
            yield f, Path(*partes)


def _ejemplo_de_marcas(f: Path, marcas: list) -> bool:
    if f.suffix != ".json" or f.parent.name != "ejemplos":
        return True
    return json.loads(f.read_text(encoding="utf-8")).get("marca") in marcas


def archivos(nombre: str, conf: dict):
    """(archivo, ruta dentro de la Skill) del complemento. SKILL.md se arma aparte."""
    base = RAIZ / "skills" / conf["skill"]
    for f, rel in _recorrer(base):
        if rel != Path("SKILL.md") and not rel.parts[0].startswith("_"):
            yield f, rel
    motor = MOTORES.get(conf["skill"])
    if motor:
        for f, rel in _recorrer(RAIZ / motor):
            if _ejemplo_de_marcas(f, conf["marcas"]):
                yield f, Path("scripts") / rel
    for marca in conf["marcas"]:
        for f, rel in _recorrer(RAIZ / "brands" / marca):
            yield f, Path("brands") / marca / rel
        info = RAIZ / "knowledge" / "company-information" / f"{marca}.json"
        if info.exists():
            yield info, Path("knowledge/company-information") / info.name
    for tono in conf["tono"]:
        yield RAIZ / "knowledge" / "tone-of-voice" / tono, Path("knowledge/tone-of-voice") / tono


def skill_md(nombre: str, conf: dict) -> str:
    """SKILL.md de la Skill base. Si existe _marca-<complemento>.md, se inserta como ${marca}."""
    base = RAIZ / "skills" / conf["skill"]
    texto = (base / "SKILL.md").read_text(encoding="utf-8")
    fragmento = base / f"_marca-{nombre}.md"
    if not fragmento.exists():
        return texto
    # Primera línea del fragmento: <!-- descripcion: ... --> (frontmatter de la Skill).
    primera, _, resto = fragmento.read_text(encoding="utf-8").partition("\n")
    descripcion = primera.removeprefix("<!-- descripcion: ").removesuffix(" -->").strip()
    return Template(texto).substitute(nombre=nombre, descripcion=descripcion, marca=resto.strip())


def manifiestos(nombre: str, conf: dict, autor: dict):
    interfaz = {
        "defaultPrompt": conf["defaultPrompt"],
        "developerName": autor["name"],
        "displayName": conf["displayName"],
        "shortDescription": conf["shortDescription"],
    }
    codex = {
        "author": autor,
        "description": conf["description"],
        "interface": {
            "capabilities": [],
            "category": conf.get("category", "Other"),
            **interfaz,
            "longDescription": conf.get("longDescription", conf["description"]),
        },
        "keywords": conf.get("keywords", []),
        "name": nombre,
        "skills": "./skills",
        "version": conf["version"],
    }
    plugin = {
        "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
        "author": autor,
        "description": conf["description"],
        "extensions": {"com.openai": {"interface": interfaz}},
        "name": nombre,
        "version": conf["version"],
    }
    return codex, plugin


def empaquetar(nombre: str, conf: dict) -> Path:
    autor = json.loads((RAIZ / "tools" / "build_config.json").read_text(encoding="utf-8"))["author"]
    lista = list(archivos(nombre, conf))
    total = sum(f.stat().st_size for f, _ in lista)
    if total > LIMITE:
        raise SystemExit(f"{nombre}: {total / 1e6:.1f} MB; supera el límite de {LIMITE / 1e6:.0f} MB")
    destino = RAIZ / "dist" / "chatgpt" / f"{nombre}.zip"
    destino.parent.mkdir(parents=True, exist_ok=True)
    codex, plugin = manifiestos(nombre, conf, autor)
    skill = Path("skills") / nombre
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("plugin.json", json.dumps(plugin, indent=2, ensure_ascii=False) + "\n")
        z.writestr(".codex-plugin/plugin.json", json.dumps(codex, indent=2, ensure_ascii=False))
        z.writestr(str(skill / "SKILL.md"), skill_md(nombre, conf))
        for f, rel in lista:
            z.write(f, skill / rel)
    print(f"{destino.relative_to(RAIZ)}  v{conf['version']}  ({destino.stat().st_size / 1024:.1f} KB)")
    return destino


if __name__ == "__main__":
    config = cargar_config()
    nombres = sys.argv[1:] or list(config)
    for n in nombres:
        if n not in config:
            raise SystemExit(f"Complemento desconocido: {n}. Opciones: {', '.join(config)}")
        empaquetar(n, config[n])
