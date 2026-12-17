"""Empaqueta cada Skill de skills/ en dos formatos:

  dist/claude/<skill>.skill -> <skill>/SKILL.md ...            (subir como Skill en Claude; es un zip
                               con extensión .skill, el mismo formato que Claude descarga)
  dist/chatgpt/<skill>.zip  -> plugin.json, .codex-plugin/plugin.json,
                               skills/<skill>/SKILL.md ...     (subir como complemento en ChatGPT)

Los metadatos del complemento de ChatGPT salen de skills/<skill>/chatgpt.json
(displayName, shortDescription, description, defaultPrompt, category) y de
tools/build_config.json (autor). La versión sale del archivo VERSION.

Uso: py tools/build_skills.py [nombre-skill ...]
"""
import json
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LIMITE_CLAUDE = 30 * 1024 * 1024
IGNORAR = {".gitkeep", "__pycache__", ".DS_Store", "chatgpt.json"}


# Carpetas del repositorio que se copian dentro de cada Skill: (origen, destino en la Skill).
EXTRAS = {
    "content-studio": [
        ("engines/content", "scripts"),
        ("brands", "brands"),
        ("knowledge", "knowledge"),
    ],
}
IGNORAR_EXTRAS = {"originales", "README.md"}


def _recorrer(carpeta: Path, ignorar: set):
    for f in sorted(carpeta.rglob("*")):
        partes = f.relative_to(carpeta).parts
        if f.is_file() and not ignorar.intersection(partes) and f.suffix != ".pyc":
            yield f, Path(*partes)


def archivos(skill_dir: Path):
    """(archivo, ruta dentro de la Skill) de la Skill y de sus carpetas extra."""
    yield from _recorrer(skill_dir, IGNORAR)
    for origen, destino in EXTRAS.get(skill_dir.name, []):
        for f, rel in _recorrer(RAIZ / origen, IGNORAR | IGNORAR_EXTRAS):
            yield f, Path(destino) / rel


def manifiestos_chatgpt(nombre: str, meta: dict, autor: dict, version: str):
    descripcion = meta["description"]
    codex = {
        "author": autor,
        "description": descripcion,
        "interface": {
            "capabilities": [],
            "category": meta.get("category", "Other"),
            "defaultPrompt": meta["defaultPrompt"],
            "developerName": autor["name"],
            "displayName": meta["displayName"],
            "longDescription": meta.get("longDescription", descripcion),
            "shortDescription": meta["shortDescription"],
        },
        "keywords": meta.get("keywords", []),
        "name": nombre,
        "skills": "./skills",
        "version": version,
    }
    plugin = {
        "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
        "author": autor,
        "description": descripcion,
        "extensions": {
            "com.openai": {
                "interface": {
                    "defaultPrompt": meta["defaultPrompt"],
                    "developerName": autor["name"],
                    "displayName": meta["displayName"],
                    "shortDescription": meta["shortDescription"],
                }
            }
        },
        "name": nombre,
        "version": version,
    }
    return codex, plugin


def empaquetar(skill_dir: Path) -> list[Path]:
    nombre = skill_dir.name
    if not (skill_dir / "SKILL.md").exists():
        raise SystemExit(f"{nombre}: falta SKILL.md")
    meta_path = skill_dir / "chatgpt.json"
    if not meta_path.exists():
        raise SystemExit(f"{nombre}: falta chatgpt.json (metadatos del complemento de ChatGPT)")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    autor = json.loads((RAIZ / "tools" / "build_config.json").read_text(encoding="utf-8"))["author"]
    version = (RAIZ / "VERSION").read_text(encoding="utf-8").strip()

    # Claude limita cada Skill a 30 MB sin comprimir (docs de Anthropic)
    total = sum(f.stat().st_size for f, _ in archivos(skill_dir))
    if total > LIMITE_CLAUDE:
        raise SystemExit(f"{nombre}: {total / 1e6:.1f} MB sin comprimir; Claude admite máximo 30 MB")

    salidas = []
    # Claude
    claude = RAIZ / "dist" / "claude" / f"{nombre}.skill"
    claude.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(claude, "w", zipfile.ZIP_DEFLATED) as z:
        # SKILL.md primero, como en los .skill que descarga Claude
        for f, rel in sorted(archivos(skill_dir), key=lambda a: a[1] != Path("SKILL.md")):
            z.write(f, Path(nombre) / rel)
    salidas.append(claude)

    # ChatGPT
    chatgpt = RAIZ / "dist" / "chatgpt" / f"{nombre}.zip"
    chatgpt.parent.mkdir(parents=True, exist_ok=True)
    codex, plugin = manifiestos_chatgpt(nombre, meta, autor, version)
    with zipfile.ZipFile(chatgpt, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(".codex-plugin/plugin.json", json.dumps(codex, indent=2, ensure_ascii=False))
        z.writestr("plugin.json", json.dumps(plugin, indent=2, ensure_ascii=False) + "\n")
        for f, rel in archivos(skill_dir):
            z.write(f, Path("skills") / nombre / rel)
    salidas.append(chatgpt)

    for s in salidas:
        print(f"{s.relative_to(RAIZ)}  ({s.stat().st_size / 1024:.1f} KB)")
    return salidas


if __name__ == "__main__":
    nombres = sys.argv[1:] or sorted(
        p.name for p in (RAIZ / "skills").iterdir() if (p / "chatgpt.json").exists()
    )
    for n in nombres:
        empaquetar(RAIZ / "skills" / n)
