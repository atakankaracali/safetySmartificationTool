"""Section 3.7.3: sensitivity analysis.

Scenario test: ranking with each weight set of Table 3.11.
One-at-a-time test: each default L and C value of Table 3.3 is changed by +1 and -1 [43].
"""
import copy
from src.dataLoader import loadHazards, loadCatalogue, loadSettings
from src.riskModel import calculateHazardImportance
from src.generator import generateCombinations
from src.evaluator import evaluateAll
from src.ranking import rankCombinations


def firstPlace(hazards, building, combinations, catalogue, settings, scenario, reachable):
    hazardWeights = calculateHazardImportance(hazards, building)
    evaluated = evaluateAll(combinations, hazardWeights, building, catalogue, settings)
    criteriaWeights = settings["weightScenarios"][scenario]
    ranked, _, _ = rankCombinations(evaluated, criteriaWeights, hazardWeights, settings, reachable)
    return tuple(ranked[0]["options"]) if ranked else None

def runSensitivity(building, scenario="balanced", settings=None, hazards=None, catalogue=None):
    hazards = hazards or loadHazards()
    catalogue = catalogue or loadCatalogue()
    settings = settings or loadSettings()

    combinations, generationStats = generateCombinations(catalogue, building, settings)
    reachable = generationStats["achievableLevels"]
    baseFirst = firstPlace(hazards, building, combinations, catalogue, settings, scenario, reachable)
    baseWeights = calculateHazardImportance(hazards, building)

    scenarioResults = {}
    for name in settings["weightScenarios"]:
        first = firstPlace(hazards, building, combinations, catalogue, settings, name, reachable)
        scenarioResults[name] = {"first": first, "same": first == baseFirst}

    oneAtATime = []
    for hazardId in hazards:
        if baseWeights[hazardId]["removed"]:
            continue
        for field in ("L", "C"):
            for delta in (-1, 1):
                newValue = hazards[hazardId][field] + delta
                if newValue < 1 or newValue > 5:
                    continue
                changed = copy.deepcopy(hazards)
                changed[hazardId][field] = newValue
                first = firstPlace(changed, building, combinations, catalogue, settings, scenario, reachable)
                oneAtATime.append({
                    "hazard": hazardId,
                    "field": field,
                    "delta": delta,
                    "first": first,
                    "same": first == baseFirst,
                })

    return {
        "baseFirst": baseFirst,
        "scenarios": scenarioResults,
        "oneAtATime": oneAtATime,
        "stableCount": sum(r["same"] for r in oneAtATime),
        "testCount": len(oneAtATime),
    }