"""Steps 4 and 5 of the method: generating and checking combinations.

Follows the algorithm in Figure 3.4 and Figure 3.5:
feature rules (CT1-CT8) -> product compatibility (CT12) -> budget.
Costs use the cost units of Table 4.2. Formula 3.5 (first part) is used for the budget.
"""
from src.variabilityModel import validSelections
from src.evaluator import hazardLevels

LOCAL_NETWORK_ROLES = {"sensor", "valve"}


def optionsInSelection(selection):
    options = [value for key, value in selection.items()
               if key != "notification" and value is not None]
    options.extend(selection["notification"])
    return options


def quantity(option, building):
    rule = option["unitRule"]
    quantities = {
        "perApartment": building["apartments"],
        "perApartmentWithGas": building.get("apartmentsWithGas", 0),
        "perApartmentWithFuel": building.get("apartmentsWithFuel", 0),
        "perStaircase": building.get("staircases", 1),
        "perBuilding": 1,
    }
    return quantities[rule]


def commonNetwork(optionIds, catalogueById, building):
    """CT12: all smart sensors and valves must support the network of the gateway."""
    gatewayId = next((o for o in optionIds if catalogueById[o]["role"] == "gateway"), None)
    smartLocal = [catalogueById[o] for o in optionIds
                  if catalogueById[o]["smart"] and catalogueById[o]["role"] in LOCAL_NETWORK_ROLES]

    if gatewayId is None:
        return None if not smartLocal else False

    available = set(building.get("availableNetworks", []))
    for network in catalogueById[gatewayId]["networks"]:
        if network not in available:
            continue
        if all(network in option["networks"] for option in smartLocal):
            return network
    return False


def costOf(optionIds, catalogueById, building, settings):
    installUnits = settings["installCostUnits"]
    yearlyUnits = settings["yearlyCostUnits"]
    quantities, installCost, yearlyCost = {}, 0, 0

    for optionId in optionIds:
        option = catalogueById[optionId]
        q = quantity(option, building)
        quantities[optionId] = q
        installCost += q * installUnits[str(option["installLevel"])]
        yearlyCost += q * yearlyUnits[str(option["yearlyLevel"])]

    return quantities, installCost, yearlyCost


def generateCombinations(catalogue, building, settings):
    """Returns the valid and affordable combinations and the count after each check."""
    catalogueById = {option["id"]: option for option in catalogue}
    selections, featureStats = validSelections(catalogue, building)

    hazardIds = {o["hazard"] for o in catalogue if o["hazard"]}
    reachable = {h: 0 for h in hazardIds}
    combinations = []
    rejectedByNetwork = 0
    rejectedByBudget = 0

    for selection in selections:
        optionIds = optionsInSelection(selection)

        network = commonNetwork(optionIds, catalogueById, building)
        if network is False:
            rejectedByNetwork += 1
            continue

        for hazard, level in hazardLevels(optionIds, catalogueById, hazardIds).items():
            reachable[hazard] = max(reachable[hazard], level)

        quantities, installCost, yearlyCost = costOf(optionIds, catalogueById, building, settings)
        if installCost > building["budget"]:
            rejectedByBudget += 1
            continue

        combinations.append({
            "options": optionIds,
            "network": network,
            "quantities": quantities,
            "installCost": installCost,
            "yearlyCost": yearlyCost,
        })

    stats = {
        "generated": featureStats["generated"],
        "afterFeatureRules": featureStats["valid"],
        "rejectedByNetwork": rejectedByNetwork,
        "rejectedByBudget": rejectedByBudget,
        "valid": len(combinations),
        "removedOptions": featureStats["removedOptions"],
        "achievableLevels": reachable,
    }
    return combinations, stats