# Recommendation report: t5

Weight scenario: balanced. Budget: 300 units.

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
- Rejected by the budget: 6006
- Valid combinations: 1235
- After the minimum safety rule: 0
- Non-dominated combinations: 0

Minimum safety: fire level 2, gas level 2, water level 2, electrical level 2.

## Recommended combinations

No combination meets the minimum safety within the budget. The budget or the minimum safety level must be changed.
The lowest budget that meets the minimum safety is 857 units.

## Assumptions

- Costs are relative cost units from Table 4.2, not prices.
- Total cost covers installation and 5 years of yearly cost.
- Protection levels follow Table 3.6.
- Default L and C values come from Table 3.3 and are changed by the rules of Table 3.4.
