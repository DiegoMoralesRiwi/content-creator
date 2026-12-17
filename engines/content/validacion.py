"""Validación del pedido de una pieza de redes, en Python puro (sin jsonschema).

Formato de entrada (JSON):

{
  "marca": "riwi" | "blackbird-latam" | "blackbird-usa",
  "formato": ver FORMATOS,
  "tema": "oscuro" | "claro",            (opcional, por defecto "oscuro")
  "salida": "png" | "jpg" | "pdf",       (opcional, por defecto "png"; "pdf" solo en flyers)
  "nombre": "texto-sin-espacios",        (opcional, base del nombre de archivo)
  "laminas": [ { "plantilla": ver PLANTILLAS, ...campos de texto } ]
}

En los títulos, el texto entre *asteriscos* se resalta con el color de acento de la marca.
"""
import re

FORMATOS = {
    "post-cuadrado": (1080, 1080),
    "post-vertical": (1080, 1350),
    "carrusel": (1080, 1350),
    "historia": (1080, 1920),
    "post-horizontal": (1200, 627),
    "banner-linkedin-empresa": (1128, 191),
    "banner-linkedin-personal": (1584, 396),
    # Flyers para imprimir o compartir, a 300 ppp.
    "flyer-carta": (2550, 3300),
    "flyer-a4": (2480, 3508),
}
BANNERS = {"banner-linkedin-empresa", "banner-linkedin-personal"}
FLYERS = {"flyer-carta", "flyer-a4"}
PPP_FLYER = 300

# Campos obligatorios y permitidos por plantilla.
PLANTILLAS = {
    "titular": ({"titulo"}, {"etiqueta", "titulo", "texto", "cta"}),
    "dato": ({"cifra", "titulo"}, {"etiqueta", "cifra", "titulo", "texto"}),
    "cita": ({"texto"}, {"etiqueta", "texto", "autor"}),
    "cierre": ({"titulo"}, {"titulo", "texto", "cta"}),
    "flyer": ({"titulo"}, {"etiqueta", "titulo", "texto", "puntos", "cta", "contacto"}),
}
PLANTILLAS_FLYER = {"flyer", "titular"}

LIMITES = {"etiqueta": 32, "titulo": 90, "texto": 240, "cifra": 12, "autor": 60, "cta": 40,
           "contacto": 80, "punto": 80}
LIMITES_FLYER = dict(LIMITES, texto=400)
PUNTOS_MAX = 6
LIMITES_BANNER = {"titulo": 60, "etiqueta": 32}

CARRUSEL_MIN, CARRUSEL_MAX = 2, 10


def validar(pedido) -> list:
    """Devuelve la lista de errores (vacía si el pedido es válido)."""
    from marca import MARCAS  # import local: el módulo vive junto a este archivo

    if not isinstance(pedido, dict):
        return ["El pedido debe ser un objeto JSON."]
    errores = []
    desconocidos = set(pedido) - {"marca", "formato", "tema", "salida", "nombre", "laminas"}
    if desconocidos:
        errores.append(f"Campos desconocidos: {', '.join(sorted(desconocidos))}.")
    if pedido.get("marca") not in MARCAS:
        errores.append(f"«marca» debe ser una de: {', '.join(MARCAS)}.")
    formato = pedido.get("formato")
    if formato not in FORMATOS:
        errores.append(f"«formato» debe ser uno de: {', '.join(FORMATOS)}.")
    if pedido.get("tema", "oscuro") not in ("oscuro", "claro"):
        errores.append("«tema» debe ser «oscuro» o «claro».")
    if pedido.get("salida", "png") not in ("png", "jpg", "pdf"):
        errores.append("«salida» debe ser «png», «jpg» o «pdf».")
    elif pedido.get("salida") == "pdf" and formato not in FLYERS:
        errores.append("La salida «pdf» solo está disponible para flyers.")
    nombre = pedido.get("nombre")
    if nombre is not None and not (isinstance(nombre, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,60}", nombre)):
        errores.append("«nombre» solo admite minúsculas, números y guiones (máx. 60).")

    laminas = pedido.get("laminas")
    if not isinstance(laminas, list) or not laminas:
        errores.append("«laminas» debe ser una lista con al menos una lámina.")
        return errores
    if formato == "carrusel" and not CARRUSEL_MIN <= len(laminas) <= CARRUSEL_MAX:
        errores.append(f"Un carrusel lleva entre {CARRUSEL_MIN} y {CARRUSEL_MAX} láminas.")
    if formato in FORMATOS and formato != "carrusel" and len(laminas) != 1:
        errores.append(f"El formato «{formato}» lleva exactamente una lámina.")

    for i, lamina in enumerate(laminas, 1):
        errores += [f"Lámina {i}: {e}" for e in _validar_lamina(lamina, formato)]
    return errores


def _validar_lamina(lamina, formato) -> list:
    if not isinstance(lamina, dict):
        return ["debe ser un objeto."]
    plantilla = lamina.get("plantilla")
    if plantilla not in PLANTILLAS:
        return [f"«plantilla» debe ser una de: {', '.join(PLANTILLAS)}."]
    errores = []
    obligatorios, permitidos = PLANTILLAS[plantilla]
    if formato in BANNERS:
        if plantilla != "titular":
            errores.append("los banners solo admiten la plantilla «titular».")
        permitidos = set(LIMITES_BANNER)
    elif formato in FLYERS and plantilla not in PLANTILLAS_FLYER:
        errores.append("los flyers admiten las plantillas «flyer» o «titular».")
    elif formato not in FLYERS and plantilla == "flyer":
        errores.append("la plantilla «flyer» solo se usa con los formatos flyer-carta y flyer-a4.")
    campos = set(lamina) - {"plantilla"}
    if campos - permitidos:
        errores.append(f"campos no admitidos en «{plantilla}»{' (banner)' if formato in BANNERS else ''}: "
                       f"{', '.join(sorted(campos - permitidos))}.")
    for campo in sorted(obligatorios - campos):
        errores.append(f"falta «{campo}».")
    limites = LIMITES_BANNER if formato in BANNERS else LIMITES_FLYER if formato in FLYERS else LIMITES
    for campo in sorted(campos & permitidos):
        valor = lamina[campo]
        if campo == "puntos":
            errores += _validar_puntos(valor)
            continue
        if not isinstance(valor, str) or not valor.strip():
            errores.append(f"«{campo}» debe ser un texto no vacío.")
            continue
        largo = len(valor.replace("*", ""))
        if largo > limites[campo]:
            errores.append(f"«{campo}» tiene {largo} caracteres; el máximo es {limites[campo]}.")
        if valor.count("*") % 2:
            errores.append(f"«{campo}» tiene un asterisco sin cerrar.")
    return errores


def _validar_puntos(puntos) -> list:
    if not isinstance(puntos, list) or not 1 <= len(puntos) <= PUNTOS_MAX:
        return [f"«puntos» debe ser una lista de 1 a {PUNTOS_MAX} textos."]
    errores = []
    for i, punto in enumerate(puntos, 1):
        if not isinstance(punto, str) or not punto.strip():
            errores.append(f"el punto {i} debe ser un texto no vacío.")
        elif len(punto.replace("*", "")) > LIMITES["punto"]:
            errores.append(f"el punto {i} tiene {len(punto)} caracteres; el máximo es {LIMITES['punto']}.")
    return errores
