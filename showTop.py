import sys
from src.dataLoader import loadBuilding, loadCatalogue
from src.pipeline import runMethod

buildingName = sys.argv[1] if len(sys.argv) > 1 else "t0"
scenario = sys.argv[2] if len(sys.argv) > 2 else "balanced"

result = runMethod(loadBuilding(buildingName), scenario)
names = {option["id"]: option["name"] for option in loadCatalogue()}

stats = {k: v for k, v in result["generationStats"].items() if k != "removedOptions"}
print("Generation:", stats)
print("Ranking:", result["rankingStats"])
print()

for combination in result["ranked"][:5]:
    print(f'{combination["rank"]}. S={combination["S"]:.3f}  '
          f'C1={combination["C1"]:.3f}  C2={combination["C2"]:.0f}  '
          f'C3={combination["C3"]:.3f}  C4={combination["C4"]:.2f}')
    print("   " + ", ".join(names[o] for o in combination["options"]))

first = result["ranked"][0]
topsis = result["topsisFirst"]
print()
print("TOPSIS gives the same first place:", topsis["options"] == first["options"])
print(f'TOPSIS first place is rank {topsis["rank"]} in the weighted sum:')
print("   " + ", ".join(names[o] for o in topsis["options"]))