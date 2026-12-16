import sys
from src.dataLoader import loadBuilding, loadCatalogue
from src.sensitivity import runSensitivity

buildingName = sys.argv[1] if len(sys.argv) > 1 else "t0"
result = runSensitivity(loadBuilding(buildingName))
names = {option["id"]: option["name"] for option in loadCatalogue()}


def describe(options):
    return ", ".join(names[o] for o in options) if options else "none"


print("Base first place:", describe(result["baseFirst"]))
print()
print("Scenario test:")
for name, item in result["scenarios"].items():
    mark = "same" if item["same"] else "CHANGED"
    print(f"  {name:12} {mark}")
    if not item["same"]:
        print("     -> " + describe(item["first"]))

print()
print(f'One-at-a-time test: first place stays in {result["stableCount"]} '
      f'of {result["testCount"]} tests')
for item in result["oneAtATime"]:
    if not item["same"]:
        sign = "+1" if item["delta"] > 0 else "-1"
        print(f'  {item["hazard"]} {item["field"]} {sign} -> {describe(item["first"])}')