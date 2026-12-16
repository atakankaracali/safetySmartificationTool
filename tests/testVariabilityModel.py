from src.dataLoader import loadCatalogue, loadBuilding
from src.variabilityModel import removeExcludedOptions, brokenRules, validSelections


def emptySelection(**changes):
    selection = {
        "fire": None, "gas": None, "co": None, "water": None,
        "electrical": None, "structural": None, "gasValve": None,
        "waterValve": None, "connectivity": None, "platform": None,
        "notification": (),
    }
    selection.update(changes)
    return selection


def testBaseBuildingKeepsAllOptions():
    allowed, removed = removeExcludedOptions(loadCatalogue(), loadBuilding("t0"))
    assert len(allowed) == 19
    assert removed == {}


def testNoGasRemovesGasOptions():
    building = loadBuilding("t0") | {"gasSupply": False}
    allowed, removed = removeExcludedOptions(loadCatalogue(), building)
    assert {"O4", "O5", "O16"}.isdisjoint(allowed)
    assert removed["O16"] == "CT9: no gas supply"


def testNoInternetRemovesCloudOptions():
    building = loadBuilding("t0") | {"availableNetworks": ["wifi", "zigbee"]}
    allowed, _ = removeExcludedOptions(loadCatalogue(), building)
    assert {"O14", "O15", "O18", "O19"}.isdisjoint(allowed)


def testGasValveWithoutSmartGasSensorBreaksCT6():
    selection = emptySelection(fire="O1", gasValve="O16", gas="O4")
    assert "CT6" in brokenRules(selection)


def testSmartSensorWithoutConnectivityBreaksCT1():
    selection = emptySelection(fire="O3")
    assert "CT1" in brokenRules(selection)


def testSimpleSelectionIsValid():
    selection = emptySelection(fire="O2", electrical="O10")
    assert brokenRules(selection) == []


def testBaseBuildingHasValidSelections():
    valid, stats = validSelections(loadCatalogue(), loadBuilding("t0"))
    print(stats["generated"], stats["valid"])
    assert stats["valid"] > 0
    assert stats["valid"] < stats["generated"]