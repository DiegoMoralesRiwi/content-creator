"""Empaquetado de los complementos de ChatGPT: uno por marca y función, autocontenidos y sin mezclar marcas."""
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
CONFIG = {k: v for k, v in json.loads((RAIZ / "tools" / "complementos.json").read_text(encoding="utf-8")).items()
          if not k.startswith("_")}
CONTENIDO = [n for n, c in CONFIG.items() if c["skill"] == "contenido"]
TODAS = {"riwi", "blackbird-latam", "blackbird-usa"}


def construir(nombre):
    subprocess.run([sys.executable, RAIZ / "tools" / "build_complementos.py", nombre], check=True,
                   capture_output=True)
    return RAIZ / "dist" / "chatgpt" / f"{nombre}.zip"


@pytest.mark.parametrize("nombre", CONTENIDO)
def test_complemento_de_contenido(nombre, tmp_path):
    conf = CONFIG[nombre]
    with zipfile.ZipFile(construir(nombre)) as z:
        nombres = z.namelist()
        z.extractall(tmp_path)
    skill = Path("skills") / nombre
    plugin = json.loads((tmp_path / "plugin.json").read_text(encoding="utf-8"))
    codex = json.loads((tmp_path / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert plugin["name"] == codex["name"] == nombre
    assert plugin["version"] == codex["version"] == conf["version"]

    # SKILL.md armado desde la plantilla, con el nombre del complemento
    md = (tmp_path / skill / "SKILL.md").read_text(encoding="utf-8")
    assert md.startswith(f"---\nname: {nombre}\ndescription: ")
    assert "${" not in md
    assert not any(Path(n).name.startswith("_marca") for n in nombres)

    # Solo las marcas del complemento: nada de las demás
    incluidas = {p.name for p in (tmp_path / skill / "brands").iterdir()}
    assert incluidas == set(conf["marcas"])
    for ajena in TODAS - set(conf["marcas"]):
        assert not any(ajena in n for n in nombres), ajena
    assert not any("originales" in n or n.endswith((".pdf", ".pyc")) for n in nombres)

    # Funciona extraído, sin escribir en la carpeta de la Skill
    carpeta = tmp_path / skill
    ejemplo = next((carpeta / "scripts" / "ejemplos").glob("*.json"))
    r = subprocess.run([sys.executable, "-I", "scripts/generar.py", "--entrada", ejemplo,
                        "--salida", tmp_path / "salida"], cwd=carpeta, capture_output=True, text=True,
                       encoding="utf-8")
    assert json.loads(r.stdout)["ok"], r.stdout + r.stderr
    assert not (carpeta / "scripts" / "__pycache__").exists()

    # Pedir una marca ajena devuelve un error claro
    ajena = sorted(TODAS - set(conf["marcas"]))[0]
    pedido = tmp_path / "ajena.json"
    pedido.write_text(json.dumps({"marca": ajena, "formato": "post-cuadrado",
                                  "laminas": [{"plantilla": "titular", "titulo": "Hola"}]}), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "scripts/generar.py", "--entrada", pedido, "--salida", tmp_path],
                       cwd=carpeta, capture_output=True, text=True, encoding="utf-8")
    salida = json.loads(r.stdout)
    assert not salida["ok"] and "no incluye la marca" in salida["errores"][0]
