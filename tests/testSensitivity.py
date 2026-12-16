from src.dataLoader import loadBuilding
from src.sensitivity import runSensitivity


def testSensitivityRunsAllTests():
    result = runSensitivity(loadBuilding("t0"))
    assert set(result["scenarios"]) == {"balanced", "safetyFirst", "budgetFirst"}
    assert result["scenarios"]["balanced"]["same"] is True
    assert 0 < result["testCount"] <= 24
    assert 0 <= result["stableCount"] <= result["testCount"]