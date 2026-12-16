from src.dataLoader import loadHazards, loadBuilding
from src.riskModel import calculateHazardImportance


def roundedWeights(result):
    return {hazardId: round(item["w"], 2) for hazardId, item in result.items()}


def testBuildingAMatchesTable35():
    result = calculateHazardImportance(loadHazards(), loadBuilding("t0"))

    assert result["fire"]["R"] == 15
    assert result["gas"]["R"] == 10
    assert result["co"]["R"] == 8
    assert result["water"]["R"] == 10
    assert result["electrical"]["R"] == 12
    assert result["structural"]["R"] == 4
    assert roundedWeights(result) == {
        "fire": 0.25, "gas": 0.17, "co": 0.14,
        "water": 0.17, "electrical": 0.20, "structural": 0.07,
    }


def testBuildingBMatchesTable35():
    buildingB = {
        "constructionType": "wood",
        "floors": 2,
        "gasSupply": False,
        "fuelBurningAppliances": True,
        "fuelBurningHeating": False,
        "wiringOlderThan30Years": True,
        "seismicZone": "low",
        "basementOrFloodProne": False,
    }
    result = calculateHazardImportance(loadHazards(), buildingB)

    assert result["gas"]["removed"] is True
    assert result["gas"]["w"] == 0
    assert roundedWeights(result) == {
        "fire": 0.29, "gas": 0.0, "co": 0.16,
        "water": 0.24, "electrical": 0.24, "structural": 0.08,
    }


def testWeightsSumToOne():
    result = calculateHazardImportance(loadHazards(), loadBuilding("t0"))
    assert abs(sum(item["w"] for item in result.values()) - 1) < 1e-9