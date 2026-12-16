from src.dataLoader import loadCatalogue, loadBuilding, loadSettings, loadHazards
from src.riskModel import calculateHazardImportance
from src.generator import costOf
from src.evaluator import evaluateCombination


def setUp(optionIds):
    catalogue = loadCatalogue()
    catalogueById = {o["id"]: o for o in catalogue}
    building = loadBuilding("t0")
    settings = loadSettings()
    weights = calculateHazardImportance(loadHazards(), building)
    quantities, installCost, yearlyCost = costOf(optionIds, catalogueById, building, settings)
    combination = {"options": optionIds, "network": None, "quantities": quantities,
                   "installCost": installCost, "yearlyCost": yearlyCost}
    return evaluateCombination(combination, weights, building, catalogueById, settings)


def testExistingLevelAddsNothing():
    result = setUp(["O1"])
    assert result["levels"]["fire"] == 1
    assert result["C1"] == 0


def testInterconnectedAlarmAndAfddByHand():
    result = setUp(["O2", "O10"])
    # C1: fire (2-1)/(5-1) * 15/59 + electrical (4-0)/5 * 12/59
    expectedC1 = 0.25 * 15 / 59 + 0.8 * 12 / 59
    assert abs(result["C1"] - expectedC1) < 1e-9
    # C2: install 60*2 + 60*8 = 600, yearly 60*0.5 = 30, so 600 + 5*30
    assert result["C2"] == 750
    # C3: highest sensitivity is 0.5 in every category, weights sum to 1
    assert abs(result["C3"] - 0.5) < 1e-9
    # C4: (5 + 5) / 2
    assert result["C4"] == 5


def testPlatformRaisesSmartSensorToLevelFive():
    result = setUp(["O3", "O12", "O14", "O18"])
    assert result["levels"]["fire"] == 5