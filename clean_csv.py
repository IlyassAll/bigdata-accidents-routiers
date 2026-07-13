#!/usr/bin/env python3
"""
Nettoie les CSV générés par Beeline en gardant uniquement les lignes de données réelles.
"""

import re

FILES = [
    "weather_severity.csv",
    "road_cond_severity.csv",
    "alcohol_severity.csv",
    "time_cause.csv",
]

def clean_file(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()

    data_lines = []
    header_found = False

    for line in lines:
        stripped = line.strip()

        if not stripped:
            continue

        # Ignorer les lignes de logs connues
        if (stripped.startswith("SLF4J:") or
            stripped.startswith("Connecting to") or
            stripped.startswith("Connected to:") or
            stripped.startswith("Driver:") or
            stripped.startswith("Transaction isolation:") or
            stripped.startswith("WARNING:") or
            stripped.startswith("Beeline version") or
            stripped.startswith("Closing:") or
            re.match(r"^\d+ rows? selected", stripped)):
            continue

        # Ligne de donnée valide (contient au moins une virgule)
        if "," in stripped:
            data_lines.append(stripped)
            header_found = True

    if not header_found:
        print(f"⚠️  {path}: aucune ligne de donnée trouvée !")
        return

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(data_lines) + "\n")

    print(f"✅ {path}: {len(data_lines)-1} lignes de données conservées (+1 header)")


if __name__ == "__main__":
    for f in FILES:
        try:
            clean_file(f)
        except FileNotFoundError:
            print(f"❌ {f}: fichier introuvable")