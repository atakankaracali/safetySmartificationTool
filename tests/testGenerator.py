from src.dataLoader import loadCatalogue, loadBuilding, loadSettings
from src.generator import generateCombinations, commonNetwork, costOf


def catalogueById():
    return {option["id"]: option for option in loadCatalogue()}


def testZigbeeSensorWithCellularGatewayBreaksCT12():
    building = loadBuilding("t0")
    assert commonNetwork(["O3", "O13", "O14"], catalogueById(), building) is False


def testZigbeeSensorWithLocalGatewayIsCompatible():
    building = loadBuilding("t0")
    assert commonNetwork(["O3", "O12", "O14"], catalogueById(), building) in {"zigbee", "wifi"}


def testCostUsesQuantitiesAndCostUnits():
    building = loadBuilding("t0")
    quantities, installCost, yearlyCost = costOf(["O1"], catalogueById(), building, loadSettings())
    assert quantities["O1"] == 60
    assert installCost == 60
    assert yearlyCost == 30


def testLowerBudgetGivesFewerCombinations():
    building = loadBuilding("t0")
    normal, _ = generateCombinations(loadCatalogue(), building, loadSettings())
    low, _ = generateCombinations(loadCatalogue(), building | {"budget": 300}, loadSettings())
    assert 0 < len(low) < len(normal)


def testBaseBuildingStats():
    _, stats = generateCombinations(loadCatalogue(), loadBuilding("t0"), loadSettings())
    print({k: v for k, v in stats.items() if k != "removedOptions"})
    assert stats["valid"] > 0