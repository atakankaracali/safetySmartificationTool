"""Runs Steps 2-7 of the method for one building and one weight scenario."""
from src.dataLoader import loadHazards, loadCatalogue, loadSettings
from src.riskModel import calculateHazardImportance
from src.generator import generateCombinations
from src.evaluator import evaluateAll
from src.ranking import rankCombinations
import copy
from src.ranking import applyMinimumSafety


def runMethod(building, scenario="balanced", settings=None, hazards=None, catalogue=None):
    hazards = hazards or loadHazards()
    catalogue = catalogue or loadCatalogue()
    settings = settings or loadSettings()

    hazardWeights = calculateHazardImportance(hazards, building)                         # Step 2
    combinations, generationStats = generateCombinations(catalogue, building, settings)  # Steps 3-5
    evaluated = evaluateAll(combinations, hazardWeights, building, catalogue, settings)  # Step 6
    reachable = generationStats["achievableLevels"]
    criteriaWeights = settings["weightScenarios"][scenario]
    ranked, rankingStats, topsisFirst = rankCombinations(
        evaluated, criteriaWeights, hazardWeights, settings, reachable)  # Step 7

    return {
        "building": building,
        "scenario": scenario,
        "hazardWeights": hazardWeights,
        "generationStats": generationStats,
        "rankingStats": rankingStats,
        "ranked": ranked,
        "topsisFirst": topsisFirst,
    }

def lowestBudget(building, settings=None, hazards=None, catalogue=None):
    """The lowest installation budget with at least one combination that meets the minimum safety."""
    hazards = hazards or loadHazards()
    catalogue = catalogue or loadCatalogue()
    settings = settings or loadSettings()

    unlimited = copy.deepcopy(building)
    unlimited["budget"] = float("inf")
    hazardWeights = calculateHazardImportance(hazards, unlimited)
    combinations, generationStats = generateCombinations(catalogue, unlimited, settings)
    evaluated = evaluateAll(combinations, hazardWeights, unlimited, catalogue, settings)
    kept, _ = applyMinimumSafety(evaluated, hazardWeights, settings, generationStats["achievableLevels"])
    return min((c["installCost"] for c in kept), default=None)