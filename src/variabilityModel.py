"""Step 3 of the method: the variability model.

The groups follow Figure 3.3 and the option types of Table 4.1.
The cross-tree constraints follow Table 3.7 (CT1-CT11).
CT12 (common network) and the budget are checked in generator.py.
"""
from itertools import product

GROUPS = {
    "fire": ["O1", "O2", "O3"],
    "gas": ["O4", "O5"],
    "co": ["O6", "O7"],
    "water": ["O8", "O9"],
    "electrical": ["O10"],
    "structural": ["O11"],
    "gasValve": ["O16"],
    "waterValve": ["O17"],
    "connectivity": ["O12", "O13"],
    "platform": ["O18", "O19"],
}

NOTIFICATION_CHOICES = [(), ("O14",), ("O15",), ("O14", "O15")]

SENSOR_GROUPS = ["fire", "gas", "co", "water", "electrical", "structural"]
SMART_SENSORS = {"O3", "O5", "O7", "O9", "O11"}


def removeExcludedOptions(catalogue, building):
    """CT9-CT11: options that do not fit the building are removed before generation."""
    availableNetworks = set(building.get("availableNetworks", []))
    allowed = set()
    removed = {}

    for option in catalogue:
        optionId = option["id"]

        if not building.get("gasSupply", True) and option["hazard"] == "gas":
            removed[optionId] = "CT9: no gas supply"
            continue

        if not building.get("fuelBurningAppliances", True) and option["hazard"] == "co":
            removed[optionId] = "CT10: no fuel-burning appliances"
            continue

        networks = set(option["networks"])
        if networks and not (networks & availableNetworks):
            removed[optionId] = "CT11: no supported network at the location"
            continue

        allowed.add(optionId)

    return allowed, removed


def generateSelections(allowed):
    """All selections that follow the tree: one option or none per group."""
    groupNames = list(GROUPS.keys())
    choices = [[None] + [o for o in GROUPS[g] if o in allowed] for g in groupNames]
    notifications = [n for n in NOTIFICATION_CHOICES if all(o in allowed for o in n)]

    for values in product(*choices):
        for notification in notifications:
            selection = dict(zip(groupNames, values))
            selection["notification"] = notification
            yield selection


def brokenRules(selection):
    """Returns the rules of Table 3.7 that the selection breaks (CT1-CT8)."""
    broken = []
    sensors = [selection[g] for g in SENSOR_GROUPS if selection[g]]
    smartSensors = [o for o in sensors if o in SMART_SENSORS]
    hasConnectivity = selection["connectivity"] is not None
    hasNotification = len(selection["notification"]) > 0

    if not sensors:
        broken.append("Hazard Detection is mandatory [1..*]")
    if any(o in {"O3", "O5", "O7", "O9"} for o in sensors) and not hasConnectivity:
        broken.append("CT1")
    if selection["structural"] and not hasConnectivity:
        broken.append("CT2")
    if hasConnectivity and not hasNotification:
        broken.append("CT3")
    if hasNotification and not hasConnectivity:
        broken.append("CT4")
    if selection["platform"] and not hasConnectivity:
        broken.append("CT5")
    if selection["gasValve"] and selection["gas"] != "O5":
        broken.append("CT6")
    if selection["waterValve"] and selection["water"] != "O9":
        broken.append("CT7")
    if selection["platform"] and not smartSensors:
        broken.append("CT8")

    return broken


def validSelections(catalogue, building):
    """Step 3 and the first check of Step 5. Returns the valid selections and counts."""
    allowed, removed = removeExcludedOptions(catalogue, building)
    valid = []
    generated = 0

    for selection in generateSelections(allowed):
        generated += 1
        if not brokenRules(selection):
            valid.append(selection)

    stats = {"generated": generated, "valid": len(valid), "removedOptions": removed}
    return valid, stats