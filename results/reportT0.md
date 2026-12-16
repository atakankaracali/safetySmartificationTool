# Recommendation report: t0

Weight scenario: balanced. Budget: 1000 units.

## Hazard importance

| Hazard | L | C | R | w | Applied rules |
|---|---|---|---|---|---|
| Fire and smoke | 3 | 5 | 15 | 0.25 | Five or more floors: C + 1 |
| Gas leak | 2 | 5 | 10 | 0.17 | - |
| Carbon monoxide | 2 | 4 | 8 | 0.14 | - |
| Water leak and flooding | 5 | 2 | 10 | 0.17 | Basement or flood-prone location: L + 1 |
| Electrical fault | 4 | 3 | 12 | 0.20 | Wiring older than 30 years: L + 1 |
| Structural movement | 1 | 4 | 4 | 0.07 | - |

## Search

- Generated selections: 62208
- After feature rules CT1-CT8: 13289
- Rejected by the network check CT12: 6048
- Rejected by the budget: 1764
- Valid combinations: 5477
- After the minimum safety rule: 96
- Non-dominated combinations: 12

Minimum safety: fire level 2, gas level 2, water level 2, electrical level 2.

## Recommended combinations

The first place is the best combination for the chosen weights. It is not an absolute best: other weights can give another first place (see the stability section).

### Option 1: score 0.730

- O3 Smart smoke sensor (quantity 60)
- O5 Smart gas sensor (quantity 60)
- O9 Smart water leak sensor (quantity 60)
- O10 Arc fault detection device (quantity 60)
- O12 Local gateway (quantity 4)
- O18 Monitoring platform, rule-based (quantity 1)
- O14 Resident app (quantity 1)

Installation cost: 873 units. Yearly cost: 91 units. Total cost C2: 1328 units.

Safety coverage C1 = 0.756. Adoption risk C3 = 0.765. Ease of use C4 = 4.00.

Main adoption barrier: connectivity.

| Hazard | Weight | Current level | New level |
|---|---|---|---|
| Fire and smoke | 0.25 | 1 | 5 |
| Gas leak | 0.17 | 0 | 5 |
| Carbon monoxide | 0.14 | 0 | 0 |
| Water leak and flooding | 0.17 | 0 | 5 |
| Electrical fault | 0.20 | 0 | 4 |
| Structural movement | 0.07 | 0 | 0 |

### Option 2: score 0.650

- O3 Smart smoke sensor (quantity 60)
- O5 Smart gas sensor (quantity 60)
- O7 Smart CO sensor (quantity 60)
- O9 Smart water leak sensor (quantity 60)
- O10 Arc fault detection device (quantity 60)
- O12 Local gateway (quantity 4)
- O18 Monitoring platform, rule-based (quantity 1)
- O14 Resident app (quantity 1)

Installation cost: 993 units. Yearly cost: 121 units. Total cost C2: 1598 units.

Safety coverage C1 = 0.892. Adoption risk C3 = 0.765. Ease of use C4 = 4.00.

Main adoption barrier: connectivity.

| Hazard | Weight | Current level | New level |
|---|---|---|---|
| Fire and smoke | 0.25 | 1 | 5 |
| Gas leak | 0.17 | 0 | 5 |
| Carbon monoxide | 0.14 | 0 | 5 |
| Water leak and flooding | 0.17 | 0 | 5 |
| Electrical fault | 0.20 | 0 | 4 |
| Structural movement | 0.07 | 0 | 0 |

### Option 3: score 0.615

- O3 Smart smoke sensor (quantity 60)
- O5 Smart gas sensor (quantity 60)
- O9 Smart water leak sensor (quantity 60)
- O10 Arc fault detection device (quantity 60)
- O11 Structural monitoring kit (quantity 1)
- O12 Local gateway (quantity 4)
- O18 Monitoring platform, rule-based (quantity 1)
- O14 Resident app (quantity 1)

Installation cost: 889 units. Yearly cost: 92 units. Total cost C2: 1349 units.

Safety coverage C1 = 0.824. Adoption risk C3 = 1.000. Ease of use C4 = 3.75.

Main adoption barrier: connectivity.

| Hazard | Weight | Current level | New level |
|---|---|---|---|
| Fire and smoke | 0.25 | 1 | 5 |
| Gas leak | 0.17 | 0 | 5 |
| Carbon monoxide | 0.14 | 0 | 0 |
| Water leak and flooding | 0.17 | 0 | 5 |
| Electrical fault | 0.20 | 0 | 4 |
| Structural movement | 0.07 | 0 | 5 |

TOPSIS check: the TOPSIS first place is option 2 of the weighted sum.

## Stability of the first place

- Weight scenario balanced: same first place
- Weight scenario safetyFirst: first place changes to O3 Smart smoke sensor, O5 Smart gas sensor, O7 Smart CO sensor, O9 Smart water leak sensor, O10 Arc fault detection device, O12 Local gateway, O18 Monitoring platform, rule-based, O14 Resident app
- Weight scenario budgetFirst: same first place
- One-at-a-time test: the first place stays in 15 of 22 tests.
  - gas L -1: first place changes to O3 Smart smoke sensor, O7 Smart CO sensor, O9 Smart water leak sensor, O10 Arc fault detection device, O12 Local gateway, O18 Monitoring platform, rule-based, O14 Resident app
  - gas C -1: first place changes to O3 Smart smoke sensor, O5 Smart gas sensor, O7 Smart CO sensor, O9 Smart water leak sensor, O10 Arc fault detection device, O12 Local gateway, O18 Monitoring platform, rule-based, O14 Resident app
  - co L +1: first place changes to O3 Smart smoke sensor, O5 Smart gas sensor, O7 Smart CO sensor, O9 Smart water leak sensor, O10 Arc fault detection device, O12 Local gateway, O18 Monitoring platform, rule-based, O14 Resident app
  - co C +1: first place changes to O3 Smart smoke sensor, O5 Smart gas sensor, O7 Smart CO sensor, O9 Smart water leak sensor, O10 Arc fault detection device, O12 Local gateway, O18 Monitoring platform, rule-based, O14 Resident app
  - water L -1: first place changes to O3 Smart smoke sensor, O5 Smart gas sensor, O7 Smart CO sensor, O9 Smart water leak sensor, O10 Arc fault detection device, O12 Local gateway, O18 Monitoring platform, rule-based, O14 Resident app
  - water C -1: first place changes to O3 Smart smoke sensor, O5 Smart gas sensor, O7 Smart CO sensor, O10 Arc fault detection device, O12 Local gateway, O18 Monitoring platform, rule-based, O14 Resident app
  - electrical C -1: first place changes to O3 Smart smoke sensor, O5 Smart gas sensor, O7 Smart CO sensor, O9 Smart water leak sensor, O12 Local gateway, O18 Monitoring platform, rule-based, O14 Resident app

## Assumptions

- Costs are relative cost units from Table 4.2, not prices.
- Total cost covers installation and 5 years of yearly cost.
- Protection levels follow Table 3.6.
- Default L and C values come from Table 3.3 and are changed by the rules of Table 3.4.
