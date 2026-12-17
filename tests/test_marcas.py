"""Valida brands/<marca>/brand.json contra el esquema y contra los archivos empaquetados."""
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from PIL import Image, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
BRANDS = RAIZ / "brands"
MARCAS = ["riwi", "blackbird-latam", "blackbird-usa"]
ESQUEMA = json.loads((BRANDS / "brand.schema.json").read_text(encoding="utf-8"))


def cargar(marca):
    return json.loads((BRANDS / marca / "brand.json").read_text(encoding="utf-8"))


def test_esquema_valido():
    Draft202012Validator.check_schema(ESQUEMA)


@pytest.mark.parametrize("marca", MARCAS)
def test_cumple_esquema(marca):
    errores = [e.message for e in Draft202012Validator(ESQUEMA).iter_errors(cargar(marca))]
    assert not errores


@pytest.mark.parametrize("marca", MARCAS)
def test_id_coincide_con_carpeta(marca):
    assert cargar(marca)["id"] == marca


@pytest.mark.parametrize("marca", MARCAS)
def test_colores_coherentes(marca):
    colores = cargar(marca)["colores"]
    ids = [c["id"] for c in colores]
    assert len(ids) == len(set(ids))
    for c in colores:
        assert tuple(int(c["hex"][i:i + 2], 16) for i in (1, 3, 5)) == tuple(c["rgb"]), c["id"]
    roles = {r for c in colores for r in c["roles"]}
    assert {"primario", "fondo-claro", "fondo-oscuro", "texto"} <= roles


@pytest.mark.parametrize("marca", MARCAS)
def test_fuentes_existen_y_cargan(marca):
    tipo = cargar(marca)["tipografia"]
    for peso, ruta in tipo["archivos"].items():
        fuente = ImageFont.truetype(str(BRANDS / marca / ruta), 20)
        assert fuente.getname()[0] == tipo["familia"]
    for nivel, estilo in tipo["jerarquia"].items():
        assert estilo["peso"] in tipo["archivos"], f"{nivel}: peso sin archivo"


@pytest.mark.parametrize("marca", MARCAS)
def test_logos_existen(marca):
    logos = cargar(marca)["logos"]
    assert len({l["id"] for l in logos}) == len(logos)
    for logo in logos:
        im = Image.open(BRANDS / marca / logo["archivo"])
        if logo["fondo"] != "incluido":
            assert im.mode == "RGBA", f"{logo['id']} sin transparencia"


def test_blackbird_latam_y_usa_solo_difieren_en_idioma():
    latam, usa = cargar("blackbird-latam"), cargar("blackbird-usa")
    assert (latam["idioma"], usa["idioma"]) == ("es", "en")
    for clave in ("colores", "tipografia", "logos", "reglas"):
        assert latam[clave] == usa[clave]
