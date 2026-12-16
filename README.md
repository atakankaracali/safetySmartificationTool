# Safety Smartification Tool

Prototype of the method for comparing safety smartification options for non-smart multi-apartment buildings.
It was built for the master thesis of Atakan Karacali at Riga Technical University (2027).

Live demo: https://safetysmartification.streamlit.app/

## What the tool does

For one building, the tool:

1. calculates the importance of each hazard (fire, gas, carbon monoxide, water, electrical, structural),
2. generates all combinations of safety options from the variability model,
3. removes combinations that break the rules, have no common network or do not fit the budget,
4. evaluates each combination on four criteria: safety coverage, cost, adoption risk and ease of use,
5. removes combinations that do not reach the minimum safety level for important hazards,
6. ranks the remaining non-dominated combinations and checks the result with TOPSIS and a sensitivity analysis,
7. writes a recommendation report.

The first place is the best combination for the chosen weights. It is not an absolute best.

## Method steps and code

| Method step | Module | Formulas and tables in the thesis |
|---|---|---|
| Step 2: Hazard importance | `src/riskModel.py` | Formulas 3.1, 3.2; Tables 3.3, 3.4 |
| Step 3: Variability model | `src/variabilityModel.py` | Figure 3.3; Table 3.7 (CT1-CT11) |
| Steps 4-5: Generation and checks | `src/generator.py` | Figures 3.4, 3.5; CT12; Formula 3.5 |
| Step 6: Evaluation | `src/evaluator.py` | Formulas 3.3-3.7; Tables 3.6, 3.9 |
| Step 7: Ranking | `src/ranking.py` | Formulas 3.8-3.10; Section 3.7.3 |
| Sensitivity analysis | `src/sensitivity.py` | Section 3.7.3; Table 3.11 |
| Step 8: Report | `src/report.py` | Section 3.7.4 |

Data files are in `data/`: hazards, settings (weights and cost units), the option catalogue and the test buildings T0-T6.

## Run it locally

Python 3.13 is used.

    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

Start the demo:

    streamlit run app.py

Run the tests:

    pytest

Other scripts:

    python showTop.py t0 balanced      # top 5 combinations
    python showSensitivity.py t0       # sensitivity analysis
    python runScenarios.py             # test scenarios T0-T7, writes results/scenarioResults.md
    python makeReport.py t0            # recommendation report, writes results/reportT0.md

## Notes

- Costs are relative cost units, not real prices, so the method stays independent of one country or shop.
- The test buildings are hypothetical.