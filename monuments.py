import csv
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))

def file_name(name):
    """'Gol-Gumbaz, Vijayapura' becomes 'gol-gumbaz-vijayapura'."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")

def get_image(name):
    for ending in (".jpg", ".jpeg", ".png", ".webp"):
        file = file_name(name) + ending
        if os.path.exists(os.path.join(BASE, "static", "images", file)):
            return "/static/images/" + file
    return None

def load_monuments():
    with open(os.path.join(BASE, "monuments.csv"), encoding="utf-8") as f:
        return list(csv.DictReader(f))