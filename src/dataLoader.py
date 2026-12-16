import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def loadJson(relativePath):
    with open(DATA_DIR / relativePath, encoding="utf-8") as file:
        return json.load(file)


def loadHazards():
    return loadJson("hazards.json")


def loadSettings():
    return loadJson("settings.json")


def loadCatalogue():
    return loadJson("catalogue.json")


def loadBuilding(name):
    return loadJson(f"buildings/{name}.json")