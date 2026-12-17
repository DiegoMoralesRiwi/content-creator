"""Estilo visual de las piezas de redes por marca y tema.

Todos los colores se referencian por id de la paleta de brand.json, así que una pieza
no puede usar un color que no sea de la marca. Los pesos son los de la jerarquía del manual.
"""
RIWI = {
    "oscuro": {
        "fondo": "space-cadet", "texto": "clear-white", "acento": "slate-blue",
        "resaltado": "caja", "texto_resaltado": "clear-white",
        "logo": "negativo", "decoracion": "codigo",
    },
    "claro": {
        "fondo": "seasalt", "texto": "space-cadet", "acento": "slate-blue",
        "resaltado": "caja", "texto_resaltado": "clear-white",
        "logo": "principal-color", "decoracion": "codigo",
    },
    "pesos": {"titulo": "bold", "texto": "regular", "etiqueta": "regular", "cita": "medium"},
}

BLACKBIRD = {
    "oscuro": {
        "fondo": "negro", "texto": "white", "acento": "neon-lime",
        "resaltado": "color", "texto_resaltado": "neon-lime",
        "logo": "negativo", "decoracion": "reticula",
    },
    "claro": {
        "fondo": "white", "texto": "negro", "acento": "neon-lime",
        "resaltado": "caja", "texto_resaltado": "negro",
        "logo": "principal-negro", "decoracion": "reticula",
    },
    "pesos": {"titulo": "bold", "texto": "medium", "etiqueta": "medium", "cita": "medium"},
}

ESTILOS = {"riwi": RIWI, "blackbird-latam": BLACKBIRD, "blackbird-usa": BLACKBIRD}

# Botón de llamada a la acción: color de fondo y de texto según el tema.
BOTON = {
    "riwi": {"oscuro": ("slate-blue", "clear-white"), "claro": ("slate-blue", "clear-white")},
    "blackbird": {"oscuro": ("neon-lime", "negro"), "claro": ("negro", "white")},
}


def estilo(id_marca: str, tema: str) -> dict:
    base = ESTILOS[id_marca]
    familia = "riwi" if id_marca == "riwi" else "blackbird"
    datos = dict(base[tema], pesos=base["pesos"])
    datos["boton"], datos["texto_boton"] = BOTON[familia][tema]
    return datos


def luminancia(rgb) -> float:
    def canal(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (canal(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(a, b) -> float:
    la, lb = sorted((luminancia(a), luminancia(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)
