"""Dibuja las piezas de redes con Pillow."""
import re

from PIL import Image, ImageDraw, ImageFilter

from estilos import contraste, estilo
from validacion import BANNERS, FLYERS, FORMATOS


# ---------------------------------------------------------------- texto

def tokens(texto: str) -> list:
    """'Hola *mundo* feliz' -> [('Hola', False), ('mundo', True), ('feliz', False)]."""
    salida = []
    for i, trozo in enumerate(re.split(r"\*", texto)):
        salida += [(p, i % 2 == 1) for p in trozo.split()]
    return salida


def partir(toks, fuente, ancho):
    lineas, actual = [], []
    espacio = fuente.getlength(" ")
    largo = 0
    for palabra, marcada in toks:
        w = fuente.getlength(palabra)
        if actual and largo + espacio + w > ancho:
            lineas.append(actual)
            actual, largo = [], 0
        largo += (espacio if actual else 0) + w
        actual.append((palabra, marcada))
    if actual:
        lineas.append(actual)
    return lineas


def ajustar(marca, peso, texto, ancho, alto, maximo, minimo, interlineado):
    """Mayor tamaño de fuente con el que el texto cabe en la caja."""
    toks = tokens(texto)
    tamano = int(maximo)
    while True:
        fuente = marca.fuente(peso, tamano)
        lineas = partir(toks, fuente, ancho)
        palabra_larga = max(fuente.getlength(p) for p, _ in toks) > ancho
        if tamano <= minimo or (len(lineas) * tamano * interlineado <= alto and not palabra_larga):
            return fuente, lineas, tamano
        tamano -= 2


class Lienzo:
    def __init__(self, marca, est, ancho, alto):
        self.marca, self.est = marca, est
        self.c = {k: marca.color(est[k]) for k in ("fondo", "texto", "acento", "texto_resaltado", "boton", "texto_boton")}
        self.im = Image.new("RGB", (ancho, alto), self.c["fondo"])
        self.d = ImageDraw.Draw(self.im)
        self.W, self.H = ancho, alto

    def parrafo(self, x, y, lineas, fuente, tamano, interlineado, color, resaltar=True):
        """Dibuja líneas ya partidas; devuelve la y final."""
        espacio = fuente.getlength(" ")
        caja = self.est["resaltado"] == "caja"
        for linea in lineas:
            cx = x
            # Cajas de resaltado detrás de las palabras marcadas consecutivas.
            if resaltar and caja:
                i = 0
                while i < len(linea):
                    if linea[i][1]:
                        j, ini = i, cx
                        while j < len(linea) and linea[j][1]:
                            cx += fuente.getlength(linea[j][0]) + espacio
                            j += 1
                        fin = cx - espacio
                        pad = tamano * 0.14
                        self.d.rounded_rectangle(
                            (ini - pad, y + tamano * 0.02, fin + pad, y + tamano * 1.12),
                            radius=tamano * 0.14, fill=self.c["acento"])
                        i = j
                    else:
                        cx += fuente.getlength(linea[i][0]) + espacio
                        i += 1
                cx = x
            for palabra, marcada in linea:
                tinta = color
                if resaltar and marcada:
                    tinta = self.c["texto_resaltado"]
                self.d.text((cx, y), palabra, font=fuente, fill=tinta)
                cx += fuente.getlength(palabra) + espacio
            y += tamano * interlineado
        return y

    def pildora(self, x, y, texto, tamano, relleno=None, borde=None, tinta=None, peso="regular"):
        fuente = self.marca.fuente(peso, tamano)
        ancho = fuente.getlength(texto)
        px, py = tamano * 0.9, tamano * 0.45
        caja = (x, y, x + ancho + 2 * px, y + tamano + 2 * py)
        self.d.rounded_rectangle(caja, radius=(caja[3] - caja[1]) / 2, fill=relleno,
                                 outline=borde, width=max(2, round(tamano / 12)))
        self.d.text((x + px, y + py + tamano * 0.5), texto, font=fuente, fill=tinta, anchor="lm")
        return caja

    def logo(self, id_logo, x, y, alto, ancho_max, anclaje="izquierda"):
        logo = self.marca.logo(id_logo)
        escala = min(alto / logo.height, ancho_max / logo.width)
        logo = logo.resize((round(logo.width * escala), round(logo.height * escala)), Image.LANCZOS)
        if anclaje == "derecha":
            x -= logo.width
        self.im.paste(logo, (round(x), round(y)), logo)
        return logo.size


# ---------------------------------------------------------------- fondos

def decorar(lz: Lienzo, tema: str):
    if lz.est["decoracion"] == "reticula":
        _reticula(lz, tema)
    else:
        _codigo(lz, tema)


def _capa(lz):
    return Image.new("RGBA", lz.im.size, (0, 0, 0, 0))


def _reticula(lz, tema):
    """Blackbird: retícula sutil y destellos difusos verdes, como en el brandbook."""
    W, H = lz.W, lz.H
    if tema == "oscuro":
        degradado = Image.new("L", (1, 256))
        for i in range(256):
            t = i / 255
            degradado.putpixel((0, i), round(38 * (t / 0.65) if t < 0.65 else 38 * (1 - (t - 0.65) / 0.35) + 6))
        gris = degradado.resize((W, H))
        lz.im.paste(Image.merge("RGB", (gris, gris, gris)))
    capa = _capa(lz)
    d = ImageDraw.Draw(capa)
    lado = max(min(W, H) / 22, 24)
    linea = (255, 255, 255, 14) if tema == "oscuro" else (0, 0, 0, 12)
    x = 0.0
    while x < W:
        d.line((x, 0, x, H), fill=linea, width=1)
        x += lado
    y = 0.0
    while y < H:
        d.line((0, y, W, y), fill=linea, width=1)
        y += lado
    lz.im.paste(capa, (0, 0), capa)

    brillo = _capa(lz)
    d = ImageDraw.Draw(brillo)
    r = max(W, H) * 0.32
    menta = lz.marca.color("mint-frost")
    lima = lz.marca.color("neon-lime")
    alfa = (110, 170) if tema == "oscuro" else (60, 100)
    d.ellipse((-r * 0.9, -r * 0.9, r * 0.9, r * 0.9), fill=menta + (alfa[0],))
    d.ellipse((W - r * 0.8, H - r * 0.8, W + r * 0.8, H + r * 0.8), fill=lima + (alfa[1],))
    brillo = brillo.filter(ImageFilter.GaussianBlur(r * 0.45))
    lz.im.paste(brillo, (0, 0), brillo)


def _codigo(lz, tema):
    """Riwi: el símbolo de código «</>» grande y translúcido en la esquina."""
    W, H = lz.W, lz.H
    capa = _capa(lz)
    d = ImageDraw.Draw(capa)
    tamano = round(min(W, H) * (0.9 if H > W * 0.5 else 1.4))
    fuente = lz.marca.fuente("bold", tamano)
    alfa = 34 if tema == "oscuro" else 26
    d.text((W + tamano * 0.28, H * (0.5 if H < W * 0.5 else 0.42)), "</>", font=fuente,
           fill=lz.c["acento"] + (alfa,), anchor="rm")
    lz.im.paste(capa, (0, 0), capa)


# ---------------------------------------------------------------- piezas

def lamina(marca, formato, tema, datos, numero=1, total=1) -> Image.Image:
    W, H = FORMATOS[formato]
    est = estilo(marca.id, tema)
    _verificar_contraste(marca, est)
    lz = Lienzo(marca, est, W, H)
    decorar(lz, tema)
    if formato in BANNERS:
        _banner(lz, datos)
    else:
        _vertical(lz, formato, datos, numero, total)
    return lz.im


def _verificar_contraste(marca, est):
    fondo = marca.color(est["fondo"])
    assert contraste(marca.color(est["texto"]), fondo) >= 4.5, "texto sin contraste suficiente"
    if est["resaltado"] == "color":
        assert contraste(marca.color(est["texto_resaltado"]), fondo) >= 3, "resaltado sin contraste"
    else:
        assert contraste(marca.color(est["texto_resaltado"]), marca.color(est["acento"])) >= 3, \
            "texto sobre caja de resaltado sin contraste"
    assert contraste(marca.color(est["texto_boton"]), marca.color(est["boton"])) >= 3, "botón sin contraste"


def _vertical(lz, formato, datos, numero, total):
    W, H = lz.W, lz.H
    base = min(W, H * 1.25)
    m = round(max(base * 0.075, W * 0.05))
    seguro = round(H * 0.12) if formato == "historia" else 0
    arriba, abajo = m + seguro, H - m - seguro
    pesos = lz.est["pesos"]
    tinta = lz.c["texto"]

    # Logo abajo a la izquierda.
    alto_logo = base * 0.068
    logo = lz.marca.logo(lz.est["logo"])
    escala = min(alto_logo / logo.height, W * 0.42 / logo.width)
    h_logo = logo.height * escala
    lz.logo(lz.est["logo"], m, abajo - h_logo, alto_logo, W * 0.42)

    # Paginación del carrusel abajo a la derecha.
    if total > 1:
        f = lz.marca.fuente(pesos["etiqueta"], round(base * 0.03))
        marca_pag = f"{numero:02d} / {total:02d}" + ("  →" if numero < total else "")
        lz.d.text((W - m, abajo - h_logo / 2), marca_pag, font=f, fill=tinta, anchor="rm")

    # Flyer: contacto y sitio web abajo a la derecha, alineados con el logo.
    if formato in FLYERS:
        f = lz.marca.fuente(pesos["etiqueta"], round(base * 0.026))
        sitio = lz.marca.datos["sitio_web"].removeprefix("https://")
        lz.d.text((W - m, abajo), sitio, font=f, fill=tinta, anchor="rd")
        if datos.get("contacto"):
            lz.d.text((W - m, abajo - base * 0.04), datos["contacto"], font=f, fill=tinta, anchor="rd")

    # Etiqueta arriba a la izquierda.
    y = arriba
    if datos.get("etiqueta"):
        caja = lz.pildora(m, y, datos["etiqueta"], round(base * 0.028), borde=tinta, tinta=tinta,
                          peso=pesos["etiqueta"])
        y = caja[3]

    zona_sup, zona_inf = y + base * 0.06, abajo - h_logo - base * 0.08
    ancho = W - 2 * m
    bloques = _bloques(lz, datos, ancho, zona_inf - zona_sup, base)
    alto_total = sum(b[0] for b in bloques)
    y = zona_sup + max(0, (zona_inf - zona_sup - alto_total) / 2)
    for alto, dibujar in bloques:
        dibujar(m, y)
        y += alto


def _bloques(lz, datos, ancho, alto_disp, base):
    """Devuelve [(alto, funcion_dibujo(x, y))] según la plantilla."""
    p = lz.est["pesos"]
    tinta, acento = lz.c["texto"], lz.c["acento"]
    plantilla = datos["plantilla"]
    bloques = []
    sep = base * 0.04

    def texto_bloque(clave, peso, maximo, minimo, interlineado, alto_max, color, resaltar=True):
        fuente, lineas, tam = ajustar(lz.marca, peso, datos[clave], ancho, alto_max, maximo, minimo, interlineado)
        alto = len(lineas) * tam * interlineado
        return (alto + sep, lambda x, y: lz.parrafo(x, y, lineas, fuente, tam, interlineado, color, resaltar))

    if plantilla == "cita":
        tam_com = round(base * 0.2)
        f_com = lz.marca.fuente("bold", tam_com)
        bloques.append((tam_com * 0.62, lambda x, y: lz.d.text((x - tam_com * 0.04, y - tam_com * 0.1), "“",
                                                              font=f_com, fill=acento)))
        bloques.append(texto_bloque("texto", p["cita"], base * 0.065, base * 0.035, 1.3, alto_disp * 0.65, tinta))
        if datos.get("autor"):
            bloques.append(texto_bloque("autor", p["texto"], base * 0.032, base * 0.022, 1.3, base * 0.1,
                                        acento if lz.est["resaltado"] == "color" else tinta, False))
        return bloques

    if plantilla == "dato":
        tam = round(base * 0.24)
        f = lz.marca.fuente("bold", tam)
        while f.getlength(datos["cifra"]) > ancho and tam > 40:
            tam -= 4
            f = lz.marca.fuente("bold", tam)
        color_cifra = acento if lz.est["resaltado"] == "color" or lz.est["fondo"] != "white" else tinta
        bloques.append((f.getbbox(datos["cifra"])[3] + sep, lambda x, y: lz.d.text((x - tam * 0.03, y), datos["cifra"], font=f,
                                                           fill=color_cifra)))
        bloques.append(texto_bloque("titulo", p["titulo"], base * 0.06, base * 0.035, 1.15, alto_disp * 0.3, tinta))
    elif plantilla == "flyer":
        cuerpo = bool(datos.get("texto")) + bool(datos.get("puntos"))
        alto_titulo = alto_disp * (0.75, 0.45, 0.32)[cuerpo]
        bloques.append(texto_bloque("titulo", p["titulo"], base * 0.1, base * 0.045, 1.12, alto_titulo, tinta))
    else:  # titular, cierre
        alto_titulo = alto_disp * (0.6 if datos.get("texto") else 0.8)
        bloques.append(texto_bloque("titulo", p["titulo"], base * 0.1, base * 0.045, 1.12, alto_titulo, tinta))

    if datos.get("texto"):
        alto_texto = alto_disp * (0.22 if datos.get("puntos") else 0.3)
        bloques.append(texto_bloque("texto", p["texto"], base * 0.036, base * 0.026, 1.4, alto_texto, tinta, False))

    if datos.get("puntos"):
        bloques += _puntos(lz, datos["puntos"], ancho, base, sep)

    if plantilla == "cierre":
        sitio = lz.marca.datos["sitio_web"].removeprefix("https://")
        f = lz.marca.fuente(p["etiqueta"], round(base * 0.032))
        bloques.append((base * 0.06, lambda x, y: lz.d.text((x, y), sitio, font=f, fill=tinta)))

    if datos.get("cta"):
        tam = round(base * 0.032)
        bloques.append((tam * 1.9 + sep, lambda x, y: lz.pildora(
            x, y + sep * 0.5, datos["cta"], tam, relleno=lz.c["boton"], tinta=lz.c["texto_boton"], peso="bold")))
    return bloques


def _puntos(lz, puntos, ancho, base, sep):
    """Lista con viñetas cuadradas del color de acento; el texto entre *asteriscos* se resalta."""
    tam = round(base * 0.032)
    fuente = lz.marca.fuente(lz.est["pesos"]["texto"], tam)
    lado, sangria, inter = tam * 0.42, tam * 1.3, 1.35
    bloques = []
    for punto in puntos:
        lineas = partir(tokens(punto), fuente, ancho - sangria)
        alto = len(lineas) * tam * inter + tam * 0.35

        def dibujar(x, y, lineas=lineas):
            cy = y + tam * 0.55
            lz.d.rounded_rectangle((x, cy - lado / 2, x + lado, cy + lado / 2), radius=lado * 0.2,
                                   fill=lz.c["acento"])
            lz.parrafo(x + sangria, y, lineas, fuente, tam, inter, lz.c["texto"])
        bloques.append((alto, dibujar))
    bloques.append((sep * 0.5, lambda x, y: None))
    return bloques


def _banner(lz, datos):
    W, H = lz.W, lz.H
    m = round(H * 0.2)
    tinta = lz.c["texto"]
    ancho_logo, _ = lz.logo(lz.est["logo"], W - m, H * 0.36, H * 0.28, W * 0.28, anclaje="derecha")
    ancho = W - 3 * m - ancho_logo
    y0, alto = H * 0.18, H * 0.64
    p = lz.est["pesos"]
    if datos.get("etiqueta"):
        tam_e = round(H * 0.085)
        lz.pildora(m, y0, datos["etiqueta"], tam_e, borde=tinta, tinta=tinta, peso=p["etiqueta"])
        y0 += tam_e * 2.3
        alto -= tam_e * 2.3
    fuente, lineas, tam = ajustar(lz.marca, p["titulo"], datos["titulo"], ancho, alto, H * 0.26, H * 0.1, 1.12)
    y = y0 + (alto - len(lineas) * tam * 1.12) / 2
    lz.parrafo(m, y, lineas, fuente, tam, 1.12, tinta)
