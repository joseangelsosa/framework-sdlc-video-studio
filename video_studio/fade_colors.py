"""Colores RGB de fundido y compatibilidad con los nombres anteriores."""
import re

RGB = re.compile(r"#[0-9a-fA-F]{6}\Z")
LEGACY = {"black": "#000000", "white": "#ffffff"}


def valid_color(value):
    return isinstance(value, str) and (value in LEGACY or bool(RGB.fullmatch(value)))


def picker_color(value):
    if not valid_color(value):
        raise ValueError("Color de fundido inválido")
    return LEGACY.get(value, value).lower()


def stored_color(value):
    rgb = picker_color(value)
    return next((name for name, hex_value in LEGACY.items() if hex_value == rgb), rgb)


def ffmpeg_color(value):
    rgb = picker_color(value)
    return value if value in LEGACY else "0x" + rgb[1:]
