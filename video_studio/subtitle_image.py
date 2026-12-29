"""Capa de texto PNG mediante las bibliotecas de tipografía de macOS."""
import ctypes as c
from ctypes.util import find_library
from functools import lru_cache
import sys


class Point(c.Structure):
    _fields_ = [("x", c.c_double), ("y", c.c_double)]


class Rect(c.Structure):
    _fields_ = [("x", c.c_double), ("y", c.c_double), ("width", c.c_double), ("height", c.c_double)]


@lru_cache(maxsize=1)
def _libraries():
    if sys.platform != "darwin":
        raise RuntimeError("La generación de la capa de subtítulos requiere CoreText de macOS")
    names = ("CoreFoundation", "CoreGraphics", "CoreText", "ImageIO")
    return [c.CDLL(find_library(name)) for name in names]


def _bind(library, name, result, *arguments):
    function = getattr(library, name)
    function.restype = result
    function.argtypes = arguments
    return function


@lru_cache(maxsize=1)
def _api():
    cf, cg, ct, io = _libraries()
    ptr, size, number = c.c_void_p, c.c_size_t, c.c_double
    return {
        "string": _bind(cf, "CFStringCreateWithCString", ptr, ptr, c.c_char_p, c.c_uint32),
        "release": _bind(cf, "CFRelease", None, ptr),
        "dict": _bind(cf, "CFDictionaryCreate", ptr, ptr, c.POINTER(ptr), c.POINTER(ptr), c.c_long, ptr, ptr),
        "attr": _bind(cf, "CFAttributedStringCreate", ptr, ptr, ptr, ptr),
        "url": _bind(cf, "CFURLCreateFromFileSystemRepresentation", ptr, ptr, c.c_char_p, c.c_long, c.c_bool),
        "space": _bind(cg, "CGColorSpaceCreateDeviceRGB", ptr),
        "context": _bind(cg, "CGBitmapContextCreate", ptr, ptr, size, size, size, size, ptr, c.c_uint32),
        "color": _bind(cg, "CGColorCreateGenericRGB", ptr, number, number, number, number),
        "fill": _bind(cg, "CGContextSetRGBFillColor", None, ptr, number, number, number, number),
        "rect": _bind(cg, "CGContextFillRect", None, ptr, Rect),
        "position": _bind(cg, "CGContextSetTextPosition", None, ptr, number, number),
        "image": _bind(cg, "CGBitmapContextCreateImage", ptr, ptr),
        "font": _bind(ct, "CTFontCreateWithName", ptr, ptr, number, ptr),
        "line": _bind(ct, "CTLineCreateWithAttributedString", ptr, ptr),
        "width": _bind(ct, "CTLineGetTypographicBounds", number, ptr, ptr, ptr, ptr),
        "draw": _bind(ct, "CTLineDraw", None, ptr, ptr),
        "destination": _bind(io, "CGImageDestinationCreateWithURL", ptr, ptr, ptr, size, ptr),
        "add": _bind(io, "CGImageDestinationAddImage", None, ptr, ptr, ptr),
        "finish": _bind(io, "CGImageDestinationFinalize", c.c_bool, ptr),
        "font_key": ptr.in_dll(ct, "kCTFontAttributeName").value,
        "color_key": ptr.in_dll(ct, "kCTForegroundColorAttributeName").value,
    }


def render_subtitle(text, width, height, size_percent, destination, text_color="white", opacity=0.68):
    """Dibuja una capa del tamaño del vídeo con fondo transparente."""
    if text_color not in ("white", "black") or not 0 <= opacity <= 1:
        raise ValueError("Estilo de subtítulos inválido")
    if sys.platform != "darwin":
        return _portable_subtitle(text, width, height, size_percent, destination, text_color, opacity)
    api = _api()
    owned = []

    def own(value):
        if not value:
            raise RuntimeError("No se pudo crear la capa de subtítulos")
        owned.append(value)
        return value

    def string(value):
        return own(api["string"](None, value.encode("utf-8"), 0x08000100))

    try:
        space = own(api["space"]())
        context = own(api["context"](None, width, height, 8, width * 4, space, 0x4001))
        foreground = 1 if text_color == "white" else 0
        background = 1 - foreground
        color = own(api["color"](foreground, foreground, foreground, 1))
        font_name = string("Helvetica")
        font_size = height * size_percent / 100
        available = width * .84

        def make_line(value, font):
            keys = (c.c_void_p * 2)(api["font_key"], api["color_key"])
            values = (c.c_void_p * 2)(font, color)
            attributes = own(api["dict"](None, keys, values, 2, None, None))
            attributed = own(api["attr"](None, string(value), attributes))
            return own(api["line"](attributed))

        while True:
            font = own(api["font"](font_name, font_size, None))
            lines = []
            current = ""
            for word in text.split():
                candidate = f"{current} {word}".strip()
                line = make_line(candidate, font)
                if current and api["width"](line, None, None, None) > available:
                    lines.append(make_line(current, font))
                    current = word
                else:
                    current = candidate
            if current:
                lines.append(make_line(current, font))
            if len(lines) <= 3 and all(api["width"](line, None, None, None) <= available for line in lines):
                break
            font_size *= .9
            if font_size < 6:
                raise ValueError("El texto del subtítulo es demasiado largo")
        if lines:
            leading = font_size * 1.25
            padding = font_size * .4
            box_height = leading * len(lines) + 2 * padding
            bottom = height * .05
            api["fill"](context, background, background, background, opacity)
            api["rect"](context, Rect(width * .05, bottom, width * .90, box_height))
            for index, line in enumerate(lines):
                line_width = api["width"](line, None, None, None)
                y = bottom + box_height - padding - font_size - index * leading
                api["position"](context, (width - line_width) / 2, y)
                api["draw"](line, context)
        image = own(api["image"](context))
        path = str(destination).encode()
        url = own(api["url"](None, path, len(path), False))
        output = own(api["destination"](url, string("public.png"), 1, None))
        api["add"](output, image, None)
        if not api["finish"](output):
            raise RuntimeError("No se pudo guardar la capa de subtítulos")
    finally:
        for value in reversed(owned):
            api["release"](value)


def _portable_subtitle(text, width, height, size_percent, destination, text_color, opacity):
    """Genera la misma clase de capa con la fuente incluida en Pillow."""
    from PIL import Image, ImageDraw, ImageFont

    image = Image.new("RGBA", (width, height))
    draw = ImageDraw.Draw(image)
    size = max(6, round(height * size_percent / 100))
    available = width * .84
    while True:
        font = ImageFont.load_default(size=size)
        lines, current = [], ""
        for word in text.split():
            candidate = f"{current} {word}".strip()
            if current and draw.textlength(candidate, font=font) > available:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
        if len(lines) <= 3 and all(draw.textlength(line, font=font) <= available for line in lines):
            break
        size -= 1
        if size < 6:
            raise ValueError("El texto del subtítulo es demasiado largo")
    if lines:
        leading, padding = size * 1.25, size * .4
        bottom = height * .05
        box_height = leading * len(lines) + 2 * padding
        top = height - bottom - box_height
        bg = 0 if text_color == "white" else 255
        fg = 255 - bg
        draw.rectangle((width * .05, top, width * .95, height - bottom),
                       fill=(bg, bg, bg, round(opacity * 255)))
        for index, line in enumerate(lines):
            draw.text((width / 2, top + padding + leading * (index + .5)), line,
                      font=font, anchor="mm", fill=(fg, fg, fg, 255))
    image.save(destination, format="PNG")
