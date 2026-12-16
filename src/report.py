"""Step 8 of the method: the recommendation report (Section 3.7.4).

The report shows the hazard importance, the search counts, the top combinations,
what they change for each hazard, the main adoption barrier and how stable the first place is.
"""

TOP_COUNT = 3


def describe(options, names):
    return ", ".join(f"{o} {names[o]}" for o in options) if options else "none"


def hazardImportanceSection(hazardWeights):
    lines = ["## Hazard importance", "",
             "| Hazard | L | C | R | w | Applied rules |",
             "|---|---|---|---|---|---|"]
    for item in hazardWeights.values():
        rules = "; ".join(item["rules"]) if item["rules"] else "-"
        lines.append(f'| {item["name"]} | {item["L"]} | {item["C"]} | {item["R"]} | '
                     f'{item["w"]:.2f} | {rules} |')
    lines.append("")
    return lines


def searchSection(generationStats, rankingStats):
    lines = ["## Search", "",
             f'- Generated selections: {generationStats["generated"]}',
             f'- After feature rules CT1-CT8: {generationStats["afterFeatureRules"]}',
             f'- Rejected by the network check CT12: {generationStats["rejectedByNetwork"]}',
             f'- Rejected by the budget: {generationStats["rejectedByBudget"]}',
             f'- Valid combinations: {generationStats["valid"]}',
             f'- After the minimum safety rule: {rankingStats["afterMinimumSafety"]}',
             f'- Non-dominated combinations: {rankingStats.get("nonDominated", 0)}',
             ""]

    removed = generationStats["removedOptions"]
    if removed:
        lines += ["Options removed before generation:", ""]
        lines += [f"- {optionId}: {reason}" for optionId, reason in removed.items()]
        lines.append("")

    required = rankingStats.get("requiredLevels", {})
    if required:
        text = ", ".join(f"{hazard} level {level}" for hazard, level in required.items())
        lines += [f"Minimum safety: {text}.", ""]
    return lines


def hazardTable(combination, hazardWeights, currentLevels):
    lines = ["| Hazard | Weight | Current level | New level |", "|---|---|---|---|"]
    for hazardId, item in hazardWeights.items():
        if item["removed"]:
            continue
        current = currentLevels.get(hazardId, 0)
        new = max(current, combination["levels"][hazardId])
        lines.append(f'| {item["name"]} | {item["w"]:.2f} | {current} | {new} |')
    return lines


def combinationSection(combination, result, names):
    currentLevels = result["building"].get("currentLevels", {})
    lines = [f'### Option {combination["rank"]}: score {combination["S"]:.3f}', ""]
    lines += [f'- {o} {names[o]} (quantity {combination["quantities"][o]})'
              for o in combination["options"]]
    lines += ["",
              f'Installation cost: {combination["installCost"]:.0f} units. '
              f'Yearly cost: {combination["yearlyCost"]:.0f} units. '
              f'Total cost C2: {combination["C2"]:.0f} units.',
              "",
              f'Safety coverage C1 = {combination["C1"]:.3f}. '
              f'Adoption risk C3 = {combination["C3"]:.3f}. '
              f'Ease of use C4 = {combination["C4"]:.2f}.',
              "",
              f'Main adoption barrier: {combination["mainBarrier"]}.',
              ""]
    lines += hazardTable(combination, result["hazardWeights"], currentLevels)
    lines.append("")
    return lines


def recommendationSection(result, names, budgetHint):
    lines = ["## Recommended combinations", ""]
    if not result["ranked"]:
        lines.append("No combination meets the minimum safety within the budget. "
                     "The budget or the minimum safety level must be changed.")
        if budgetHint is not None:
            lines.append(f"The lowest budget that meets the minimum safety is {budgetHint:.0f} units.")        
            lines.append("")
        return lines

    lines += ["The first place is the best combination for the chosen weights. "
              "It is not an absolute best: other weights can give another first place "
              "(see the stability section).", ""]
    for combination in result["ranked"][:TOP_COUNT]:
        lines += combinationSection(combination, result, names)

    topsis = result["topsisFirst"]
    lines += [f'TOPSIS check: the TOPSIS first place is option {topsis["rank"]} of the weighted sum.', ""]
    return lines


def sensitivitySection(sensitivity, names):
    if sensitivity is None:
        return []
    lines = ["## Stability of the first place", ""]
    for name, item in sensitivity["scenarios"].items():
        text = "same first place" if item["same"] else "first place changes to " + describe(item["first"], names)
        lines.append(f"- Weight scenario {name}: {text}")

    lines.append(f'- One-at-a-time test: the first place stays in {sensitivity["stableCount"]} '
                 f'of {sensitivity["testCount"]} tests.')
    for item in sensitivity["oneAtATime"]:
        if not item["same"]:
            sign = "+1" if item["delta"] > 0 else "-1"
            lines.append(f'  - {item["hazard"]} {item["field"]} {sign}: first place changes to '
                         f'{describe(item["first"], names)}')
    lines.append("")
    return lines


def assumptionsSection(settings):
    return ["## Assumptions", "",
            "- Costs are relative cost units from Table 4.2, not prices.",
            f'- Total cost covers installation and {settings["horizonYears"]} years of yearly cost.',
            "- Protection levels follow Table 3.6.",
            "- Default L and C values come from Table 3.3 and are changed by the rules of Table 3.4.",
            ""]


def buildReport(result, buildingName, names, settings, sensitivity=None, budgetHint=None):
    building = result["building"]
    lines = [f"# Recommendation report: {buildingName}", "",
             f'Weight scenario: {result["scenario"]}. Budget: {building["budget"]} units.', ""]
    lines += hazardImportanceSection(result["hazardWeights"])
    lines += searchSection(result["generationStats"], result["rankingStats"])
    lines += recommendationSection(result, names, budgetHint)
    lines += sensitivitySection(sensitivity, names)
    lines += assumptionsSection(settings)
    return "\n".join(lines)