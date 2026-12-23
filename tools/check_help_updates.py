#!/usr/bin/env python3
"""Comprueba cambios en los temas de ayuda de Video Studio."""
import argparse
import hashlib
import json
from pathlib import Path


CATALOG = Path(__file__).resolve().parents[1] / "video_studio/help_topics.json"


def topic_hashes(catalog):
    items = json.loads(catalog.read_text(encoding="utf-8"))
    if not isinstance(items, list) or not items:
        raise ValueError("Catálogo de ayuda inválido")
    hashes = {}
    for item in items:
        key = item["id"]
        if not isinstance(key, str) or not key or key in hashes:
            raise ValueError("Identificador de ayuda inválido o repetido")
        hashes[key] = hashlib.sha256(json.dumps(item, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return hashes


def snapshot(catalog, baseline):
    data = {"topics": topic_hashes(catalog)}
    with baseline.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2, sort_keys=True)
        stream.write("\n")


def check(catalog, baseline, topics):
    before = json.loads(baseline.read_text(encoding="utf-8"))["topics"]
    after = topic_hashes(catalog)
    if not topics:
        raise ValueError("Indica al menos un tema afectado")
    return [key for key in topics if key not in after or before.get(key) == after[key]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    save = commands.add_parser("snapshot")
    save.add_argument("--baseline", type=Path, required=True)
    verify = commands.add_parser("check")
    verify.add_argument("--baseline", type=Path, required=True)
    verify.add_argument("--topic", action="append", required=True)
    args = parser.parse_args()
    try:
        if args.command == "snapshot":
            snapshot(CATALOG, args.baseline)
            print("Referencia guardada")
        else:
            missing = check(CATALOG, args.baseline, args.topic)
            if missing:
                parser.exit(1, "Temas sin actualizar o inexistentes: " + ", ".join(missing) + "\n")
            print("Temas actualizados: " + ", ".join(args.topic))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, str(exc) + "\n")


if __name__ == "__main__":
    main()
