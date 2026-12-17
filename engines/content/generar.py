"""Genera piezas de redes (PNG/JPG) a partir de un pedido JSON.

Uso:
  python generar.py --entrada pedido.json [--salida CARPETA] [--marcas CARPETA]
  python generar.py --entrada - < pedido.json

Imprime un JSON con los archivos generados o los errores de validación (código de salida 1).
El formato del pedido está documentado en validacion.py.
"""
import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # la carpeta de la Skill es de solo lectura: sin __pycache__
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import marca as marcas  # noqa: E402
from render import lamina  # noqa: E402
from validacion import FLYERS, PPP_FLYER, validar  # noqa: E402

SALIDAS = (Path("/mnt/data"), Path("/mnt/user-data/outputs"))


def carpeta_marcas() -> Path:
    # Complemento: scripts/ junto a brands/. Repositorio: engines/content/ -> ../../brands.
    for candidata in (AQUI.parent / "brands", AQUI.parent.parent / "brands"):
        if any(candidata.glob("*/brand.json")):
            return candidata
    raise SystemExit("No se encontró la carpeta brands/.")


def carpeta_salida() -> Path:
    for candidata in SALIDAS:
        if candidata.is_dir():
            return candidata
    return Path.cwd() / "salida"


def generar(pedido: dict, salida: Path, raiz_marcas: Path) -> list:
    errores = validar(pedido)
    if not errores and not (Path(raiz_marcas) / pedido["marca"] / "brand.json").exists():
        incluidas = sorted(p.parent.name for p in Path(raiz_marcas).glob("*/brand.json"))
        errores = [f"Este complemento no incluye la marca «{pedido['marca']}». Marcas disponibles: "
                   f"{', '.join(incluidas)}."]
    if errores:
        raise ValueError(errores)
    m = marcas.cargar(str(raiz_marcas), pedido["marca"])
    tema = pedido.get("tema", "oscuro")
    extension = pedido.get("salida", "png")
    base = pedido.get("nombre") or f"{pedido['marca']}-{pedido['formato']}"
    laminas = pedido["laminas"]
    dpi = (PPP_FLYER, PPP_FLYER) if pedido["formato"] in FLYERS else (72, 72)
    salida.mkdir(parents=True, exist_ok=True)
    archivos = []
    for i, datos in enumerate(laminas, 1):
        im = lamina(m, pedido["formato"], tema, datos, i, len(laminas))
        nombre = f"{base}-{i:02d}.{extension}" if len(laminas) > 1 else f"{base}.{extension}"
        ruta = salida / nombre
        if extension == "pdf":
            im.save(ruta, "PDF", resolution=PPP_FLYER)
        elif extension == "jpg":
            im.save(ruta, quality=92, optimize=True, dpi=dpi)
        else:
            im.save(ruta, optimize=True, dpi=dpi)
        archivos.append(str(ruta))
    return archivos


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # mensajes con tildes y comillas «»
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--entrada", required=True, help="Archivo JSON del pedido, o - para leer de stdin")
    ap.add_argument("--salida", help="Carpeta de salida")
    ap.add_argument("--marcas", help="Carpeta brands/ (se detecta sola)")
    args = ap.parse_args()

    texto = sys.stdin.read() if args.entrada == "-" else Path(args.entrada).read_text(encoding="utf-8")
    try:
        pedido = json.loads(texto)
    except json.JSONDecodeError as e:
        print(json.dumps({"ok": False, "errores": [f"JSON inválido: {e}"]}, ensure_ascii=False))
        return 1
    salida = Path(args.salida) if args.salida else carpeta_salida()
    raiz = Path(args.marcas) if args.marcas else carpeta_marcas()
    try:
        archivos = generar(pedido, salida, raiz)
    except ValueError as e:
        print(json.dumps({"ok": False, "errores": e.args[0]}, ensure_ascii=False, indent=2))
        return 1
    print(json.dumps({"ok": True, "archivos": archivos}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
