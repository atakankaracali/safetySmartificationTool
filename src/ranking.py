"""Step 7 of the method: ranking.

Formulas 3.8 and 3.9: min-max normalisation [25]
Formula 3.10:        weighted sum [25]
Dominated combinations are removed before ranking [25].
TOPSIS [25] is used as a second check (Section 3.7.3).
"""
import numpy as np

CRITERIA = ["C1", "C2", "C3", "C4"]
HIGHER_IS_BETTER = {"C1": True, "C2": False, "C3": False, "C4": True}


def applyMinimumSafety(evaluated, hazardWeights, settings, achievableLevels=None):
    """Important hazards must reach a minimum level.
    If the building cannot technically reach this level, the highest achievable level is used."""
    rule = settings.get("minimumSafety", {})
    if not rule.get("enabled"):
        return evaluated, {}

    required = {}
    for hazard, item in hazardWeights.items():
        if item["w"] >= rule["weightThreshold"]:
            achievable = achievableLevels.get(hazard, rule["minLevel"]) if achievableLevels else rule["minLevel"]
            required[hazard] = min(rule["minLevel"], achievable)

    kept = [c for c in evaluated if all(c["levels"][h] >= level for h, level in required.items())]
    return kept, required

def normalise(evaluated):
    """Formulas 3.8 and 3.9. After this step, a higher value is always better."""
    matrix = np.array([[c[k] for k in CRITERIA] for c in evaluated], dtype=float)
    lows, highs = matrix.min(axis=0), matrix.max(axis=0)
    normalised = np.ones_like(matrix)

    for j, criterion in enumerate(CRITERIA):
        span = highs[j] - lows[j]
        if span == 0:
            continue
        if HIGHER_IS_BETTER[criterion]:
            normalised[:, j] = (matrix[:, j] - lows[j]) / span  # Formula 3.8
        else:
            normalised[:, j] = (highs[j] - matrix[:, j]) / span  # Formula 3.9

    return matrix, normalised


def nonDominatedMask(normalised):
    """True for combinations that no other combination dominates."""
    keep = np.ones(len(normalised), dtype=bool)
    for i in range(len(normalised)):
        atLeastAsGood = (normalised >= normalised[i]).all(axis=1)
        betterSomewhere = (normalised > normalised[i]).any(axis=1)
        if (atLeastAsGood & betterSomewhere).any():
            keep[i] = False
    return keep


def topsisScores(matrix, criteriaWeights):
    """TOPSIS closeness to the ideal solution, used as a second check."""
    weights = np.array([criteriaWeights[k] for k in CRITERIA])
    norms = np.sqrt((matrix ** 2).sum(axis=0))
    norms[norms == 0] = 1
    weighted = matrix / norms * weights

    benefit = np.array([HIGHER_IS_BETTER[k] for k in CRITERIA])
    best = np.where(benefit, weighted.max(axis=0), weighted.min(axis=0))
    worst = np.where(benefit, weighted.min(axis=0), weighted.max(axis=0))

    toBest = np.sqrt(((weighted - best) ** 2).sum(axis=1))
    toWorst = np.sqrt(((weighted - worst) ** 2).sum(axis=1))
    total = toBest + toWorst
    total[total == 0] = 1
    return toWorst / total


def rankCombinations(evaluated, criteriaWeights, hazardWeights, settings, achievableLevels=None):
    candidates, requiredLevels = applyMinimumSafety(evaluated, hazardWeights, settings, achievableLevels)
    stats = {"evaluated": len(evaluated), "afterMinimumSafety": len(candidates),
             "requiredLevels": requiredLevels}
    if not candidates:
        return [], stats | {"nonDominated": 0}, None

    matrix, normalised = normalise(candidates)
    keep = nonDominatedMask(normalised)
    weights = np.array([criteriaWeights[k] for k in CRITERIA])
    scores = normalised @ weights  # Formula 3.10
    topsis = topsisScores(matrix[keep], criteriaWeights)

    ranked = []
    for index, combination in enumerate(candidates):
        if keep[index]:
            ranked.append(combination | {
                "normalised": dict(zip(CRITERIA, normalised[index].round(4).tolist())),
                "S": float(scores[index]),
            })
    for combination, closeness in zip(ranked, topsis):
        combination["topsis"] = float(closeness)

    ranked.sort(key=lambda c: (-c["S"], c["C2"]))
    for position, combination in enumerate(ranked, start=1):
        combination["rank"] = position

    topsisFirst = max(ranked, key=lambda c: c["topsis"])
    stats["nonDominated"] = len(ranked)
    return ranked, stats, topsisFirst