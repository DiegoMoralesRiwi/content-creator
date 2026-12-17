"""Carga la identidad de una marca desde <carpeta_marcas>/<marca>/brand.json."""
import json
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageFont

MARCAS = ("riwi", "blackbird-latam", "blackbird-usa")


def hex_a_rgb(valor: str) -> tuple:
    valor = valor.lstrip("#")
    return tuple(int(valor[i:i + 2], 16) for i in (0, 2, 4))


class Marca:
    def __init__(self, carpeta: Path):
        self.carpeta = Path(carpeta)
        self.datos = json.loads((self.carpeta / "brand.json").read_text(encoding="utf-8"))
        self.id = self.datos["id"]
        self.idioma = self.datos["idioma"]
        self._colores = {c["id"]: hex_a_rgb(c["hex"]) for c in self.datos["colores"]}
        self._logos = {l["id"]: l for l in self.datos["logos"]}

    def color(self, id_color: str) -> tuple:
        return self._colores[id_color]

    def colores_permitidos(self) -> set:
        return set(self._colores.values())

    def fuente(self, peso: str, tamano: int) -> ImageFont.FreeTypeFont:
        archivos = self.datos["tipografia"]["archivos"]
        ruta = archivos.get(peso) or archivos["regular"]
        return _fuente(str(self.carpeta / ruta), int(tamano))

    def logo(self, id_logo: str) -> Image.Image:
        return _imagen(str(self.carpeta / self._logos[id_logo]["archivo"]))

    def fondo_logo(self, id_logo: str) -> str:
        return self._logos[id_logo]["fondo"]


@lru_cache(maxsize=64)
def _fuente(ruta: str, tamano: int):
    return ImageFont.truetype(ruta, tamano)


@lru_cache(maxsize=32)
def _imagen(ruta: str):
    return Image.open(ruta).convert("RGBA")


@lru_cache(maxsize=8)
def cargar(carpeta_marcas: str, id_marca: str) -> Marca:
    if id_marca not in MARCAS:
        raise ValueError(f"Marca desconocida: {id_marca}. Opciones: {', '.join(MARCAS)}")
    return Marca(Path(carpeta_marcas) / id_marca)
