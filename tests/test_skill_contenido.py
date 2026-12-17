"""Empaquetado de content-studio: el zip trae motor, marcas y conocimiento, y funciona extraído."""
import json
import subprocess
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def test_zip_autocontenido_y_funcional(tmp_path):
    subprocess.run([sys.executable, RAIZ / "tools" / "build_skills.py", "content-studio"], check=True,
                   capture_output=True)
    zip_claude = RAIZ / "dist" / "claude" / "content-studio.skill"
    with zipfile.ZipFile(zip_claude) as z:
        nombres = z.namelist()
        z.extractall(tmp_path)
    for marca in ("riwi", "blackbird-latam", "blackbird-usa"):
        assert f"content-studio/brands/{marca}/brand.json" in nombres
    assert "content-studio/scripts/generar.py" in nombres
    assert "content-studio/knowledge/tone-of-voice/blackbird.md" in nombres
    assert not any("originales" in n or n.endswith((".pdf", ".pyc")) for n in nombres)

    with zipfile.ZipFile(RAIZ / "dist" / "chatgpt" / "content-studio.zip") as z:
        assert "skills/content-studio/brands/riwi/brand.json" in z.namelist()

    skill = tmp_path / "content-studio"
    salida = tmp_path / "salida"
    r = subprocess.run([sys.executable, "-I", "scripts/generar.py", "--entrada",
                        "scripts/ejemplos/riwi-historia.json", "--salida", salida],
                       cwd=skill, capture_output=True, text=True, encoding="utf-8")
    assert json.loads(r.stdout)["ok"], r.stdout + r.stderr
    assert not (skill / "scripts" / "__pycache__").exists()
