"""Pruebas del motor de contenido para redes (engines/content)."""
import json
import sys
from pathlib import Path

import pytest
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
MOTOR = RAIZ / "engines" / "content"
sys.path.insert(0, str(MOTOR))

import generar  # noqa: E402
from estilos import ESTILOS, contraste, estilo  # noqa: E402
from marca import cargar  # noqa: E402
from validacion import FORMATOS, validar  # noqa: E402

BRANDS = RAIZ / "brands"
EJEMPLOS = sorted((MOTOR / "ejemplos").glob("*.json"))


def pedido(**cambios):
    base = {"marca": "riwi", "formato": "post-cuadrado",
            "laminas": [{"plantilla": "titular", "titulo": "Hola *mundo*"}]}
    base.update(cambios)
    return base


@pytest.mark.parametrize("ruta", EJEMPLOS, ids=lambda p: p.stem)
def test_ejemplos_validos_y_generan(ruta, tmp_path):
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    assert validar(datos) == []
    archivos = generar.generar(datos, tmp_path, BRANDS)
    assert len(archivos) == len(datos["laminas"])
    for archivo in archivos:
        if archivo.endswith(".pdf"):
            assert Path(archivo).read_bytes().startswith(b"%PDF")
        else:
            assert Image.open(archivo).size == FORMATOS[datos["formato"]]


@pytest.mark.parametrize("marca", ["riwi", "blackbird-latam", "blackbird-usa"])
@pytest.mark.parametrize("tema", ["oscuro", "claro"])
@pytest.mark.parametrize("formato", list(FORMATOS))
def test_todas_las_combinaciones(marca, tema, formato, tmp_path):
    laminas = [{"plantilla": "titular", "etiqueta": "Etiqueta", "titulo": "Un titular *destacado* de prueba"}]
    if formato.startswith("flyer"):
        laminas = [{"plantilla": "flyer", "etiqueta": "Etiqueta", "titulo": "Un titular *destacado*",
                    "texto": "Texto de apoyo", "puntos": ["Uno *dos*", "Tres"], "cta": "Contacto",
                    "contacto": "correo@ejemplo.com"}]
    if formato == "carrusel":
        laminas += [{"plantilla": "dato", "cifra": "100%", "titulo": "Texto"},
                    {"plantilla": "cita", "texto": "Una cita", "autor": "Autor"},
                    {"plantilla": "cierre", "titulo": "Cierre", "cta": "Contacto"}]
    datos = {"marca": marca, "formato": formato, "tema": tema, "salida": "jpg", "laminas": laminas}
    assert validar(datos) == []
    archivos = generar.generar(datos, tmp_path, BRANDS)
    assert all(Path(a).suffix == ".jpg" for a in archivos)


@pytest.mark.parametrize("marca", list(ESTILOS))
@pytest.mark.parametrize("tema", ["oscuro", "claro"])
def test_estilos_usan_la_paleta_y_tienen_contraste(marca, tema):
    m = cargar(str(BRANDS), marca)
    est = estilo(marca, tema)
    for clave in ("fondo", "texto", "acento", "texto_resaltado", "boton", "texto_boton"):
        m.color(est[clave])  # KeyError si el color no es de la marca
    assert m.fondo_logo(est["logo"]) == ("oscuro" if tema == "oscuro" else "claro")
    assert contraste(m.color(est["texto"]), m.color(est["fondo"])) >= 4.5


def test_texto_largo_se_ajusta_sin_salirse(tmp_path):
    datos = pedido(laminas=[{"plantilla": "titular", "titulo": "Palabra " * 11, "texto": "texto " * 40}])
    assert validar(datos) == []
    generar.generar(datos, tmp_path, BRANDS)


@pytest.mark.parametrize("cambio, mensaje", [
    ({"marca": "otra"}, "«marca»"),
    ({"formato": "a4"}, "«formato»"),
    ({"tema": "gris"}, "«tema»"),
    ({"nombre": "Con Espacios"}, "«nombre»"),
    ({"extra": 1}, "Campos desconocidos"),
    ({"laminas": []}, "«laminas»"),
    ({"laminas": [{"plantilla": "titular"}]}, "falta «titulo»"),
    ({"laminas": [{"plantilla": "otra"}]}, "«plantilla»"),
    ({"laminas": [{"plantilla": "titular", "titulo": "x" * 91}]}, "máximo es 90"),
    ({"laminas": [{"plantilla": "titular", "titulo": "*abierto"}]}, "asterisco"),
    ({"laminas": [{"plantilla": "titular", "titulo": "a", "cifra": "1"}]}, "no admitidos"),
    ({"formato": "carrusel"}, "entre 2 y 10"),
    ({"laminas": [{"plantilla": "titular", "titulo": "a"}] * 2}, "exactamente una"),
    ({"formato": "banner-linkedin-empresa", "laminas": [{"plantilla": "dato", "cifra": "1", "titulo": "a"}]},
     "solo admiten"),
    ({"salida": "pdf"}, "solo está disponible para flyers"),
    ({"laminas": [{"plantilla": "flyer", "titulo": "a"}]}, "solo se usa con los formatos flyer"),
    ({"formato": "flyer-a4", "laminas": [{"plantilla": "cita", "texto": "a"}]}, "admiten las plantillas"),
    ({"formato": "flyer-a4", "laminas": [{"plantilla": "flyer", "titulo": "a", "puntos": ["x"] * 7}]},
     "lista de 1 a 6"),
    ({"formato": "flyer-a4", "laminas": [{"plantilla": "flyer", "titulo": "a", "puntos": ["x" * 81]}]},
     "el máximo es 80"),
])
def test_validacion_rechaza(cambio, mensaje):
    errores = validar(pedido(**cambio))
    assert any(mensaje in e for e in errores), errores


def test_cli_devuelve_errores(tmp_path, capsys, monkeypatch):
    entrada = tmp_path / "pedido.json"
    entrada.write_text(json.dumps(pedido(marca="otra")), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["generar.py", "--entrada", str(entrada), "--salida", str(tmp_path)])
    assert generar.main() == 1
    assert json.loads(capsys.readouterr().out)["ok"] is False


def test_flyer_pdf_y_resolucion(tmp_path):
    datos = {"marca": "riwi", "formato": "flyer-carta", "salida": "pdf",
             "laminas": [{"plantilla": "flyer", "titulo": "Hola", "puntos": ["a", "b"]}]}
    assert validar(datos) == []
    (pdf,) = generar.generar(datos, tmp_path, BRANDS)
    assert Path(pdf).read_bytes().startswith(b"%PDF")
    datos["salida"] = "png"
    (png,) = generar.generar(datos, tmp_path, BRANDS)
    assert round(Image.open(png).info["dpi"][0]) == 300
