"""Ajustes de los controles del montaje."""


def zoom_scale(scale, direction):
    """Calcula el siguiente nivel de zoom sin alterar el montaje."""
    if direction == "in":
        return min(160, scale * 2)
    if direction == "out":
        return max(1, scale // 2)
    raise ValueError("Dirección de zoom inválida")


def set_track_volume(project, attribute, percentage):
    """Actualiza un nivel independiente y comunica si cambió."""
    if attribute not in ("voice_volume", "music_volume", "video_volume"):
        raise ValueError("Pista de volumen inválida")
    if type(percentage) is not int or not 0 <= percentage <= 100:
        raise ValueError("El volumen debe estar entre 0 y 100 %")
    level = percentage / 100
    if getattr(project, attribute) == level:
        return False
    setattr(project, attribute, level)
    return True
