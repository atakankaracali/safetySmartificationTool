from src.dataLoader import loadBuilding, loadCatalogue, loadSettings
from src.pipeline import runMethod, lowestBudget
from src.report import buildReport

NAMES = {option["id"]: option["name"] for option in loadCatalogue()}


def testReportShowsFirstPlace():
    settings = loadSettings()
    result = runMethod(loadBuilding("t0"), settings=settings)
    report = buildReport(result, "t0", NAMES, settings)
    assert "### Option 1:" in report
    for optionId in result["ranked"][0]["options"]:
        assert optionId in report
    assert "not an absolute best" in report


def testReportWithoutCombination():
    settings = loadSettings()
    result = runMethod(loadBuilding("t5"), settings=settings)
    report = buildReport(result, "t5", NAMES, settings)
    assert "No combination meets the minimum safety" in report

def testLowestBudgetIsEnough():
    settings = loadSettings()
    building = loadBuilding("t5")
    budget = lowestBudget(building, settings)
    assert budget is not None and budget > building["budget"]

    building["budget"] = budget
    assert runMethod(building, settings=settings)["ranked"]

    building["budget"] = budget - 1
    assert not runMethod(building, settings=settings)["ranked"]