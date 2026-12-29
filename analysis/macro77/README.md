# Macro77 | Does the cost of entering water early persist?

Run `python analysis/macro77/analysis.py` from the repository root. Optionally supply the [pinned AECO coverage CSV](https://github.com/zuizui0223/aeco/blob/8306a4ddf406be012f68019d9f630fc5de110420/results/field_niche/fixed_pool_coverage.csv) as the first argument to check membership. Both routes reproduced results.json.

## A separate test of the Macro76 scenario

[Wojdak et al. Fig. 2 and Table 1](https://doi.org/10.1007/s00442-014-2962-2) compared day-four and day-six hatchlings placed in water together in calendar time but in separate tanks. Six blocks, 60 outdoor tanks, 50 tadpoles per tank. Predator treatments began with three individuals of one type or one each of dragonfly, waterbug and fish. Controls had none. The earlier hatchlings came from later laid clutches. Follow-up is time since hatching. Macro75 compared equal age instead.

Manual y coordinates from [PDF page 6](https://repository.si.edu/server/api/core/bitstreams/b1fa06ca-dcba-480c-8dce-8634cd768f32/content#page=6) give approximate early minus late survival in percentage points.

| Treatment | 7 days | 28 days |
|---|---:|---:|
| Control | −1.7 | −21.7 |
| Dragonfly | −10.3 | −22.8 |
| Waterbug | −13.7 | +3.7 |
| Fish | −19.7 | −5.7 |
| Mixed | −12.8 | +3.1 |

The published predator × hatch × time test gives P=.013, with hatch × time P=.003 in the mixture. The mixed gap closes by about 16 points. Its final positive point estimate does not establish a late benefit. The pixel perturbation only measures reading error. No new test treats larvae as independent. Predator composition changed during follow-up.

With Macro76 playback rates and the same illustrative p=.02, gain over waiting is ptE−(1−p)f(L−E). All treatment means give positive values at both visits. The predicted cross-treatment sign reversal at this p therefore fails to generalize to these endpoints. The mixed estimate is +0.27 points at week one. These are modeled gains assuming lethal attacks, perfect escape conditional on hatching, transferable response and no further danger in eggs. A zero boundary means no positive attack frequency is required to offset an observed aquatic penalty. It does not establish that responding beats unconditional early hatching.

[Caldwell et al. 2010](https://doi.org/10.1016/j.anbehav.2009.11.005) report about 20% of clutches attacked by snakes over two days at Corcovado and about 80% exposed to rain at Gamboa. These events can recur and overlap. Neither supplies the fraction of comparable disturbances due to attack. The two sites must not be pooled to estimate p.

## Where PAYOFF and AECO meet

The [Macro68 manuscript](../../manuscript/PAYOFF_B_INFORMATION_ACTIONABILITY_DEC13_AUTHOR_HANDOFF.md) asks when one partner gaining better information increases separation as timing constraints relax. The frog studies identify parts of the cost of waiting or acting. They lack a private versus shared information manipulation crossed with feasibility in a pair. The original architecture theory in main concerns heritable alternatives and also requires evidence beyond larval survival.

The [AECO comparison](https://github.com/zuizui0223/aeco/blob/8306a4ddf406be012f68019d9f630fc5de110420/reports/coexistence_oviposition_run_52224018250.md) requires matched environmental availability and use. Agalychnis callidryas is outside its fixed 408. Leptodactylus fuscus is inside. [Downie and Weir 1997, Table 1](https://www.thebhs.org/publications/the-herpetological-journal/volume-7-number-3-july-1997/1491-01-developmental-arrest-in-leptodactylus-fuscus-tadpoles-anura-leptodactylidae-iii-effect-of-length-of-arrest-period-on-growth-potential/file) measured metamorphosis after transfer from foam to water. The Glasgow series used Trinidad material and repeated sampling of 12 nests. Mean success fell from 96.7% at 9.9 days after laying to 41.7% at 31 days. The shorter Trinidad comparison was nonsignificant. Groups are not independent nests. Survival before transfer is unmeasured here. Assuming no other losses, an additional proportional loss of 56.9% on early entry would offset the endpoint difference. This is a hypothetical threshold.

A joint test could link nest position and dated water-level histories to the first feasible entry date and time to drying. Within species and pond, estimate how many offspring reach metamorphosis per original clutch across entry delays. Across species sharing structure, compare these response curves with measured nest-site use relative to available sites, accounting for relatedness. Keep separate records for oviposition, hatching and entry. This tests a cost mechanism behind site choice. It leaves the paired information contrast open.
