"""Writes the recommendation report for one building: python makeReport.py t0 balanced"""
import sys
from pathlib import Path
from src.dataLoader import loadBuilding, loadCatalogue, loadSettings
from src.pipeline import runMethod, lowestBudget
from src.sensitivity import runSensitivity
from src.report import buildReport

buildingName = sys.argv[1] if len(sys.argv) > 1 else "t0"
scenario = sys.argv[2] if len(sys.argv) > 2 else "balanced"

building = loadBuilding(buildingName)
settings = loadSettings()
names = {option["id"]: option["name"] for option in loadCatalogue()}
result = runMethod(building, scenario, settings=settings)

sensitivity, budgetHint = None, None
if result["ranked"]:
    sensitivity = runSensitivity(building, scenario, settings=settings)
else:
    budgetHint = lowestBudget(building, settings)

report = buildReport(result, buildingName, names, settings, sensitivity, budgetHint)
path = Path("results") / f"report{buildingName.upper()}.md"
path.parent.mkdir(exist_ok=True)
path.write_text(report, encoding="utf-8")
print(report)
print(f"\nWritten to {path}")