"""Step 6 of the method: evaluation of each combination on C1-C4.

C1 Safety coverage:  Formulas 3.3 and 3.4, levels from Table 3.6
C2 Cost:             Formula 3.5, cost units from Table 4.2
C3 Adoption risk:    Formula 3.6, barrier weights from Table 1.3 [3]
C4 Ease of use:      Formula 3.7, scores from Table 3.9
"""

MAX_LEVEL = 5
SMART_SENSORS = {"O3", "O5", "O7", "O9", "O11"}


def hazardLevels(optionIds, catalogueById, hazardIds):
    """Table 3.6: the highest level that the combination reaches for each hazard."""
    levels = {h: 0 for h in hazardIds}
    hasPlatform = any(catalogueById[o]["role"] == "platform" for o in optionIds)

    for optionId in optionIds:
        option = catalogueById[optionId]
        hazard = option["hazard"]
        if hazard is None:
            continue
        level = option["level"]
        if hasPlatform and optionId in SMART_SENSORS:
            level = MAX_LEVEL
        levels[hazard] = max(levels[hazard], level)

    if hasPlatform:
        for optionId in optionIds:
            if catalogueById[optionId]["role"] == "valve" and optionId in {"O16", "O17"}:
                hazard = catalogueById[optionId]["hazard"]
                levels[hazard] = MAX_LEVEL

    return levels


def safetyCoverage(levels, hazardWeights, currentLevels):
    """Formulas 3.3 and 3.4."""
    total = 0
    gains = {}
    for hazard, item in hazardWeights.items():
        current = currentLevels.get(hazard, 0)
        if current >= MAX_LEVEL:
            gain = 0
        else:
            gain = max(0, levels[hazard] - current) / (MAX_LEVEL - current)  # Formula 3.3
        gains[hazard] = gain
        total += item["w"] * gain  # Formula 3.4
    return total, gains


def totalCost(combination, settings):
    """Formula 3.5: installation cost plus T years of yearly cost."""
    return combination["installCost"] + settings["horizonYears"] * combination["yearlyCost"]


def adoptionRisk(optionIds, catalogueById, settings):
    """Formula 3.6: the weakest product in each barrier category counts."""
    risk = 0
    mainBarrier, mainValue = None, -1
    for barrier, weight in settings["barrierWeights"].items():
        highest = max(catalogueById[o]["barriers"][barrier] for o in optionIds)
        contribution = weight * highest
        risk += contribution
        if contribution > mainValue:
            mainBarrier, mainValue = barrier, contribution
    return risk, mainBarrier


def easeOfUse(optionIds, catalogueById):
    """Formula 3.7: average ease of use of the products."""
    return sum(catalogueById[o]["ease"] for o in optionIds) / len(optionIds)


def evaluateCombination(combination, hazardWeights, building, catalogueById, settings):
    optionIds = combination["options"]
    levels = hazardLevels(optionIds, catalogueById, hazardWeights.keys())
    c1, gains = safetyCoverage(levels, hazardWeights, building.get("currentLevels", {}))
    c3, mainBarrier = adoptionRisk(optionIds, catalogueById, settings)

    return combination | {
        "levels": levels,
        "gains": gains,
        "C1": c1,
        "C2": totalCost(combination, settings),
        "C3": c3,
        "C4": easeOfUse(optionIds, catalogueById),
        "mainBarrier": mainBarrier,
    }


def evaluateAll(combinations, hazardWeights, building, catalogue, settings):
    catalogueById = {option["id"]: option for option in catalogue}
    return [evaluateCombination(c, hazardWeights, building, catalogueById, settings)
            for c in combinations]
