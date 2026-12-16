"""Step 2 of the method: hazard importance.

Formula 3.1: R_h = L_h * C_h  (adapted from ISO 31000 and IEC 31010)
Formula 3.2: w_h = R_h / sum of all R_k
Table 3.4:   rules that change the default L and C values for a building
"""

MIN_VALUE = 1
MAX_VALUE = 5


def clamp(value):
    return max(MIN_VALUE, min(MAX_VALUE, value))


def applyBuildingRules(hazards, building):
    """Apply Table 3.4 and remember which rule changed which value."""
    adjusted = {}
    for hazardId, hazard in hazards.items():
        adjusted[hazardId] = {
            "name": hazard["name"],
            "L": hazard["L"],
            "C": hazard["C"],
            "removed": False,
            "rules": [],
        }

    def change(hazardId, field, delta, ruleText):
        item = adjusted[hazardId]
        item[field] = clamp(item[field] + delta)
        item["rules"].append(ruleText)

    def remove(hazardId, ruleText):
        adjusted[hazardId]["removed"] = True
        adjusted[hazardId]["rules"].append(ruleText)

    construction = building.get("constructionType")
    if construction == "wood":
        change("fire", "C", 1, "Wood construction: C + 1")
        change("water", "C", 1, "Wood construction: C + 1")
    elif construction == "masonry":
        change("structural", "C", 1, "Unreinforced masonry: C + 1")

    if not building.get("gasSupply", True):
        remove("gas", "No gas supply: hazard removed")

    if not building.get("fuelBurningAppliances", True):
        remove("co", "No fuel-burning appliances: hazard removed")

    if building.get("wiringOlderThan30Years", False):
        change("electrical", "L", 1, "Wiring older than 30 years: L + 1")

    if building.get("floors", 0) >= 5:
        change("fire", "C", 1, "Five or more floors: C + 1")

    seismicZone = building.get("seismicZone", "low")
    if seismicZone == "moderate":
        change("structural", "L", 1, "Moderate seismic zone: L + 1")
    elif seismicZone == "high":
        change("structural", "L", 2, "High seismic zone: L + 2")

    if building.get("basementOrFloodProne", False):
        change("water", "L", 1, "Basement or flood-prone location: L + 1")

    if building.get("fuelBurningHeating", False):
        change("co", "L", 1, "Fuel-burning heating: L + 1")

    return adjusted


def calculateHazardImportance(hazards, building):
    """Formulas 3.1 and 3.2. Returns L, C, R, w and the applied rules per hazard."""
    adjusted = applyBuildingRules(hazards, building)

    total = 0
    for item in adjusted.values():
        item["R"] = 0 if item["removed"] else item["L"] * item["C"]  # Formula 3.1
        total += item["R"]

    for item in adjusted.values():
        item["w"] = item["R"] / total if total > 0 else 0  # Formula 3.2

    return adjusted