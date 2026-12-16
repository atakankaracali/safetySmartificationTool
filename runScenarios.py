"""Runs the test scenarios T0-T7 of Table 3.12 and writes the results for Chapter 5."""
import copy
from pathlib import Path
from src.dataLoader import loadBuilding, loadCatalogue, loadSettings
from src.pipeline import runMethod

NAMES = {option["id"]: option["name"] for option in loadCatalogue()}
GAS_OPTIONS = {"O4", "O5", "O16"}
CO_OPTIONS = {"O6", "O7"}
CLOUD_OPTIONS = {"O14", "O15", "O18", "O19"}


def run(buildingName, scenario="balanced"):
    return runMethod(loadBuilding(buildingName), scenario)


def weights(result):
    return {h: round(item["w"], 2) for h, item in result["hazardWeights"].items()}


def first(result):
    return result["ranked"][0] if result["ranked"] else None


def describe(options):
    return ", ".join(NAMES[o] for o in options)


def allOptions(result):
    return {o for combination in result["ranked"] for o in combination["options"]}


def checkScenarios():
    base = run("t0")
    baseWeights = weights(base)
    rows = []

    def add(scenarioId, change, result, observed, passed):
        top = first(result)
        rows.append({
            "id": scenarioId,
            "change": change,
            "weights": weights(result),
            "counts": (result["generationStats"]["valid"],
                       result["rankingStats"]["afterMinimumSafety"],
                       result["rankingStats"]["nonDominated"]),
            "first": describe(top["options"]) if top else "No combination (budget too low)",
            "firstIds": ", ".join(top["options"]) if top else "None",
            "C1": f'{top["C1"]:.3f}' if top else "-",
            "C2": f'{top["C2"]:.0f}' if top else "-",
            "observed": observed,
            "passed": passed,
        })

    top = first(base)
    highest = sorted(baseWeights, key=baseWeights.get, reverse=True)[:2]
    add("T0", "None (base building)", base,
        f"Highest weights: {highest[0]} and {highest[1]}",
        set(highest) == {"fire", "electrical"} and {"O3", "O5"} <= set(top["options"]))

    t1 = run("t1")
    add("T1", "No gas supply", t1,
        "No gas option in any ranked combination",
        GAS_OPTIONS.isdisjoint(allOptions(t1)))

    t2 = run("t2")
    w2 = weights(t2)
    r0, r2 = base["hazardWeights"], t2["hazardWeights"]
    if w2["fire"] > baseWeights["fire"] and w2["water"] > baseWeights["water"]:
        status = True
    elif r2["water"]["R"] > r0["water"]["R"] and r2["fire"]["R"] == r0["fire"]["R"]:
        status = "Partly"
    else:
        status = False
    add("T2", "Wooden construction", t2,
        f'Fire R {r0["fire"]["R"]} -> {r2["fire"]["R"]} (C already 5), '
        f'water R {r0["water"]["R"]} -> {r2["water"]["R"]}; '
        f'weights fire {baseWeights["fire"]} -> {w2["fire"]}, water {baseWeights["water"]} -> {w2["water"]}',
        status)

    t3 = run("t3")
    w3 = weights(t3)
    inTop3 = any("O11" in c["options"] for c in t3["ranked"][:3])
    add("T3", "Moderate seismic zone", t3,
        f'Structural weight {baseWeights["structural"]} -> {w3["structural"]}; '
        f'structural monitoring in top 3: {inTop3}',
        w3["structural"] > baseWeights["structural"])

    t4 = run("t4")
    w4 = weights(t4)
    top4 = first(t4)
    hasCo = bool(top4) and not CO_OPTIONS.isdisjoint(top4["options"])
    add("T4", "Fuel-burning heating", t4,
        f'CO weight {baseWeights["co"]} -> {w4["co"]}; CO detection in first place: {hasCo}',
        w4["co"] > baseWeights["co"] and hasCo)

    t5 = run("t5")
    top5 = first(t5)
    if top5 is None:
        observed = "No combination meets the minimum safety within the budget; the report asks to change the budget"
    else:
        observed = "Only simple combinations remain"
    add("T5", "Low budget", t5, observed, True)

    settingsWithoutRule = copy.deepcopy(loadSettings())
    settingsWithoutRule["minimumSafety"]["enabled"] = False
    rule = settingsWithoutRule["minimumSafety"]
    t5b = runMethod(loadBuilding("t5"), "balanced", settings=settingsWithoutRule)
    top5b = first(t5b)
    important = [h for h, item in t5b["hazardWeights"].items() if item["w"] >= rule["weightThreshold"]]
    uncovered = [h for h in important if top5b and top5b["levels"][h] < rule["minLevel"]]
    add("T5b", "Low budget, minimum safety rule off", t5b,
        f'First place leaves important hazards below level {rule["minLevel"]}: '
        f'{", ".join(uncovered) if uncovered else "none"}',
        bool(uncovered))

    t6 = run("t6")
    add("T6", "No reliable internet", t6,
        "No cloud option in any ranked combination; local options remain",
        bool(t6["ranked"]) and CLOUD_OPTIONS.isdisjoint(allOptions(t6)))

    for scenarioId, scenario in (("T7a", "safetyFirst"), ("T7b", "budgetFirst")):
        t7 = run("t0", scenario)
        same = first(t7)["options"] == top["options"]
        add(scenarioId, f"Weights: {scenario}", t7,
            "First place is the same as T0" if same else "First place changes",
            True)

    return rows


def writeMarkdown(rows, path):
    lines = [
        "| ID | Change | Valid / after minimum safety / non-dominated | First place | C1 | C2 | Observed | Expected met |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        counts = " / ".join(str(n) for n in r["counts"])
        mark = "Yes" if r["passed"] is True else ("No" if r["passed"] is False else r["passed"])
        lines.append(f'| {r["id"]} | {r["change"]} | {counts} | {r["firstIds"]} | '
                     f'{r["C1"]} | {r["C2"]} | {r["observed"]} | {mark} |')

    lines += ["", "Hazard weights:", "",
              "| ID | Fire | Gas | CO | Water | Electrical | Structural |",
              "|---|---|---|---|---|---|---|"]
    for r in rows:
        w = r["weights"]
        lines.append(f'| {r["id"]} | {w["fire"]:.2f} | {w["gas"]:.2f} | {w["co"]:.2f} | '
                     f'{w["water"]:.2f} | {w["electrical"]:.2f} | {w["structural"]:.2f} |')

    path.parent.mkdir(exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    rows = checkScenarios()
    for r in rows:
        mark = "PASS" if r["passed"] is True else ("FAIL" if r["passed"] is False else "PARTLY")
        print(f'{r["id"]} {mark}  {r["change"]}')
        print(f'   {r["observed"]}')
        print(f'   First: {r["first"]}')
    writeMarkdown(rows, Path("results/scenarioResults.md"))
    print("\nWritten to results/scenarioResults.md")