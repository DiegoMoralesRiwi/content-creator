"""Genera los logos normalizados de cada marca a partir de brands/<marca>/originales/.

- Renombra cada variante con el nombre estándar (ver docs/fase2-recursos-requeridos.md).
- Recorta el margen transparente sobrante y limita el ancho a ANCHO_MAX px.
- Recorta el isotipo de Blackbird (el ave) del logo completo.

Uso: py tools/preparar_recursos.py
"""
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
ANCHO_MAX = 2400

RIWI = {
    "Logo con marca registrada-04.png": "logo-principal-color",
    "Logo con marca registrada-05.png": "logo-negativo",
    "Logo con marca registrada-06.png": "logo-monocromo-blanco",
    "Logo con marca registrada-07.png": "logo-monocromo-azul",
    "Logo con marca registrada-08.png": "logo-eslogan-empresas-color",
    "Logo con marca registrada-09.png": "logo-eslogan-empresas-negativo",
    "Logo con marca registrada-10.png": "logo-eslogan-coders-color",
    "Logo con marca registrada-11.png": "logo-eslogan-coders-negativo",
    "Logo con marca registrada-12.png": "logo-cobranding-alcaldia-color",
    "Logo con marca registrada-13.png": "logo-cobranding-alcaldia-negativo",
}

BLACKBIRD = {
    "BBLabs by Riwi Negro.png": "logo-principal-negro",
    "BBLabs by Riwi Blanco.png": "logo-negativo",
    "Icono Blackbirdlabs slogan (2).png": "icono-endorsement-fondo-blanco",
    "Icono Blackbirdlabs slogan (1).png": "icono-endorsement-fondo-negro",
}

MARCAS = {"riwi": RIWI, "blackbird-latam": BLACKBIRD, "blackbird-usa": BLACKBIRD}


def recortar(im: Image.Image) -> Image.Image:
    caja = im.getchannel("A").getbbox()
    return im.crop(caja) if caja else im


def limitar(im: Image.Image) -> Image.Image:
    if im.width > ANCHO_MAX:
        im = im.resize((ANCHO_MAX, round(im.height * ANCHO_MAX / im.width)), Image.LANCZOS)
    return im


def isotipo_blackbird(logo: Image.Image) -> Image.Image:
    """El ave es el primer bloque de columnas con contenido, separado del texto por un hueco."""
    alfa = logo.getchannel("A").point(lambda a: 255 if a > 10 else 0)
    ancho, alto = alfa.size
    columnas = [alfa.crop((x, 0, x + 1, alto)).getbbox() is not None for x in range(ancho)]
    fin, hueco = 0, 0
    for x, ocupada in enumerate(columnas):
        if ocupada:
            fin, hueco = x, 0
        else:
            hueco += 1
            if fin and hueco > ancho * 0.02:
                break
    return recortar(logo.crop((0, 0, fin + 1, alto)))


def guardar(im: Image.Image, ruta: Path) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    im.save(ruta, optimize=True)
    print(f"  {ruta.relative_to(RAIZ)}  {im.width}x{im.height}")


def main() -> None:
    for marca, mapa in MARCAS.items():
        print(marca)
        base = RAIZ / "brands" / marca
        for origen, nombre in mapa.items():
            im = recortar(Image.open(base / "originales" / origen).convert("RGBA"))
            guardar(limitar(im), base / "logos" / f"{nombre}.png")
            if mapa is BLACKBIRD and nombre in ("logo-principal-negro", "logo-negativo"):
                sufijo = "negro" if nombre.endswith("negro") else "blanco"
                guardar(isotipo_blackbird(im), base / "logos" / f"isotipo-{sufijo}.png")


if __name__ == "__main__":
    main()
