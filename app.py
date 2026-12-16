"""Streamlit demo of the method: streamlit run app.py"""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from src.dataLoader import loadBuilding, loadCatalogue, loadSettings
from src.pipeline import runMethod, lowestBudget
from src.report import buildReport
from src.sensitivity import runSensitivity

PRESETS = {
    "t0": "T0 Base building",
    "t1": "T1 No gas supply",
    "t2": "T2 Wooden construction",
    "t3": "T3 Moderate seismic zone",
    "t4": "T4 Fuel-burning heating",
    "t5": "T5 Low budget",
    "t6": "T6 No reliable internet",
}
CONSTRUCTION_TYPES = ["concrete", "masonry", "wood"]
SEISMIC_ZONES = ["low", "moderate", "high"]
NETWORKS = ["wifi", "zigbee", "cellular", "lorawan", "internet"]
TOP_COUNT = 3

st.set_page_config(page_title="Safety Smartification Tool", layout="wide")
css = Path("styles/app.css").read_text(encoding="utf-8")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


@st.cache_data
def loadNames():
    return {option["id"]: option["name"] for option in loadCatalogue()}


@st.cache_data
def loadSettingsOnce():
    return loadSettings()


@st.cache_data(show_spinner="Running the method...")
def runAll(buildingText, scenario):
    building = json.loads(buildingText)
    settings = loadSettingsOnce()
    result = runMethod(building, scenario, settings=settings)
    sensitivity, budgetHint = None, None
    if result["ranked"]:
        sensitivity = runSensitivity(building, scenario, settings=settings)
    else:
        budgetHint = lowestBudget(building, settings)
    return result, sensitivity, budgetHint


def buildingForm(settings):
    sidebar = st.sidebar
    sidebar.header("1. Building")
    preset = sidebar.selectbox("Start from", list(PRESETS), format_func=PRESETS.get)
    base = loadBuilding(preset)

    def key(name):
        return f"{preset}{name}"

    building = dict(base)
    building["constructionType"] = sidebar.selectbox(
        "Construction", CONSTRUCTION_TYPES,
        index=CONSTRUCTION_TYPES.index(base["constructionType"]), key=key("construction"))
    building["floors"] = sidebar.number_input(
        "Floors", min_value=1, max_value=30, value=base["floors"], key=key("floors"))
    building["apartments"] = sidebar.number_input(
        "Apartments", min_value=1, max_value=500, value=base["apartments"], key=key("apartments"))
    building["staircases"] = sidebar.number_input(
        "Staircases", min_value=1, max_value=20, value=base["staircases"], key=key("staircases"))

    building["gasSupply"] = sidebar.checkbox("Gas supply", base["gasSupply"], key=key("gas"))
    building["apartmentsWithGas"] = building["apartments"] if building["gasSupply"] else 0
    building["fuelBurningAppliances"] = sidebar.checkbox(
        "Fuel-burning appliances", base["fuelBurningAppliances"], key=key("fuel"))
    building["apartmentsWithFuel"] = building["apartments"] if building["fuelBurningAppliances"] else 0
    building["fuelBurningHeating"] = sidebar.checkbox(
        "Fuel-burning heating", base["fuelBurningHeating"], key=key("heating"))
    building["wiringOlderThan30Years"] = sidebar.checkbox(
        "Wiring older than 30 years", base["wiringOlderThan30Years"], key=key("wiring"))
    building["basementOrFloodProne"] = sidebar.checkbox(
        "Basement or flood-prone location", base["basementOrFloodProne"], key=key("basement"))
    building["seismicZone"] = sidebar.selectbox(
        "Seismic zone", SEISMIC_ZONES,
        index=SEISMIC_ZONES.index(base["seismicZone"]), key=key("seismic"))
    building["availableNetworks"] = sidebar.multiselect(
        "Available networks", NETWORKS, default=base["availableNetworks"], key=key("networks"))
    building["budget"] = sidebar.number_input(
        "Budget (cost units)", min_value=0, max_value=100000, value=base["budget"],
        step=50, key=key("budget"))

    sidebar.header("2. Preferences")
    scenario = sidebar.radio("Weight scenario", list(settings["weightScenarios"]))
    return building, scenario


def hazardSection(result):
    st.header("Step 2: Hazard importance")
    st.caption("R = L x C (Formula 3.1), w = R / sum of R (Formula 3.2). Rules from Table 3.4.")
    rows = [{
        "Hazard": item["name"],
        "L": item["L"],
        "C": item["C"],
        "R": item["R"],
        "Weight w": round(item["w"], 2),
        "Applied rules": "; ".join(item["rules"]) if item["rules"] else "-",
    } for item in result["hazardWeights"].values()]
    st.dataframe(pd.DataFrame(rows), hide_index=True)


def searchSection(result):
    st.header("Steps 3-5: Generating and checking combinations")
    generation, ranking = result["generationStats"], result["rankingStats"]
    steps = [
        ("Generated", generation["generated"]),
        ("After CT1-CT8", generation["afterFeatureRules"]),
        ("After CT12", generation["afterFeatureRules"] - generation["rejectedByNetwork"]),
        ("Within budget", generation["valid"]),
        ("Minimum safety", ranking["afterMinimumSafety"]),
        ("Non-dominated", ranking.get("nonDominated", 0)),
    ]
    for column, (label, value) in zip(st.columns(len(steps)), steps):
        column.metric(label, f"{value:,}")

    removed = generation["removedOptions"]
    if removed:
        st.caption("Removed before generation: "
                   + "; ".join(f"{optionId} ({reason})" for optionId, reason in removed.items()))
    required = ranking.get("requiredLevels", {})
    if required:
        st.caption("Minimum safety: "
                   + ", ".join(f"{hazard} level {level}" for hazard, level in required.items()))


def combinationTab(combination, result, names):
    metrics = [
        ("Score S", f'{combination["S"]:.3f}'),
        ("C1 Safety coverage", f'{combination["C1"]:.3f}'),
        ("C2 Total cost", f'{combination["C2"]:.0f}'),
        ("C3 Adoption risk", f'{combination["C3"]:.3f}'),
        ("C4 Ease of use", f'{combination["C4"]:.2f}'),
    ]
    for column, (label, value) in zip(st.columns(len(metrics)), metrics):
        column.metric(label, value)

    left, right = st.columns(2)
    options = pd.DataFrame([{
        "ID": o,
        "Option": names[o],
        "Quantity": combination["quantities"][o],
    } for o in combination["options"]])
    left.subheader("Options")
    left.dataframe(options, hide_index=True)
    left.write(f'Installation cost: {combination["installCost"]:.0f} units. '
               f'Yearly cost: {combination["yearlyCost"]:.0f} units. '
               f'Main adoption barrier: {combination["mainBarrier"]}.')

    current = result["building"].get("currentLevels", {})
    levels = pd.DataFrame([{
        "Hazard": item["name"],
        "Current level": current.get(hazardId, 0),
        "New level": max(current.get(hazardId, 0), combination["levels"][hazardId]),
    } for hazardId, item in result["hazardWeights"].items() if not item["removed"]]).set_index("Hazard")
    right.subheader("Protection level per hazard")
    right.bar_chart(levels, stack=False)


def recommendationSection(result, names, budgetHint):
    st.header("Steps 6-7: Recommended combinations")
    if not result["ranked"]:
        st.warning("No combination meets the minimum safety within the budget.")
        if budgetHint is not None:
            st.info(f"The lowest budget that meets the minimum safety is {budgetHint:.0f} units.")
        return

    st.write("The first place is the best combination for the chosen weights. "
             "It is not an absolute best: other weights can give another first place.")
    top = result["ranked"][:TOP_COUNT]
    for tab, combination in zip(st.tabs([f'Option {c["rank"]}' for c in top]), top):
        with tab:
            combinationTab(combination, result, names)

    topsis = result["topsisFirst"]
    st.caption(f'TOPSIS check: the TOPSIS first place is option {topsis["rank"]} of the weighted sum.')

    with st.expander(f'All {len(result["ranked"])} non-dominated combinations'):
        rows = [{
            "Rank": c["rank"],
            "S": round(c["S"], 3),
            "C1": round(c["C1"], 3),
            "C2": round(c["C2"]),
            "C3": round(c["C3"], 3),
            "C4": round(c["C4"], 2),
            "Options": ", ".join(c["options"]),
        } for c in result["ranked"]]
        st.dataframe(pd.DataFrame(rows), hide_index=True)


def sensitivitySection(sensitivity):
    if sensitivity is None:
        return
    st.header("Sensitivity analysis")
    st.metric("One-at-a-time test: first place stays the same",
              f'{sensitivity["stableCount"]} of {sensitivity["testCount"]}')

    scenarios = [{
        "Weight scenario": name,
        "First place": "same" if item["same"] else ", ".join(item["first"] or []),
    } for name, item in sensitivity["scenarios"].items()]
    st.dataframe(pd.DataFrame(scenarios), hide_index=True)

    changes = [{
        "Change": f'{item["hazard"]} {item["field"]} {"+1" if item["delta"] > 0 else "-1"}',
        "New first place": ", ".join(item["first"] or []) or "none",
    } for item in sensitivity["oneAtATime"] if not item["same"]]
    if changes:
        st.dataframe(pd.DataFrame(changes), hide_index=True)


settings = loadSettingsOnce()
names = loadNames()
building, scenario = buildingForm(settings)
result, sensitivity, budgetHint = runAll(json.dumps(building, sort_keys=True), scenario)

st.title("Safety Smartification Tool")
st.caption("Compares safety smartification options for a non-smart multi-apartment building.")

hazardSection(result)
searchSection(result)
recommendationSection(result, names, budgetHint)
sensitivitySection(sensitivity)

report = buildReport(result, "selected building", names, settings, sensitivity, budgetHint)
st.download_button("Download the recommendation report", report, file_name="recommendationReport.md")