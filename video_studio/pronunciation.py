"""Sustituciones literales para la voz, independientes del guion visible."""
import hashlib
import re


def validate_map(entries):
    if not isinstance(entries, dict):
        raise ValueError("El diccionario de pronunciación no es válido")
    for term, reading in entries.items():
        if (not isinstance(term, str) or not term.strip() or term != term.strip()
                or not isinstance(reading, str) or not reading.strip() or reading != reading.strip()):
            raise ValueError("Cada término necesita una lectura sin espacios al principio o al final")
    return entries


def from_rows(rows):
    entries = {}
    for row in rows:
        term = (row.get("term") or "").strip()
        reading = (row.get("reading") or "").strip()
        if not term or not reading:
            raise ValueError("Completa el término y su lectura en cada fila")
        if term in entries:
            raise ValueError(f"Término repetido: {term}")
        entries[term] = reading
    return validate_map(entries)


def spoken_text(text, entries=None):
    entries = validate_map({} if entries is None else entries)
    if not entries:
        return text
    terms = sorted(entries, key=lambda term: (-len(term), term))
    pattern = r"(?<!\w)(?:" + "|".join(re.escape(term) for term in terms) + r")(?!\w)"
    return re.sub(pattern, lambda match: entries[match.group()], text)


def text_hash(text):
    return hashlib.sha256(text.encode()).hexdigest()
