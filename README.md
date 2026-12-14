# Experimentation under interference in PvP games

A reproducible Monte Carlo case study comparing player-level, cluster-level and switchback randomization when opponents affect one another. **All data and outcomes are simulated.** This is research code, not a deployed experiment platform or a claim about an actual game.

## Product question

Can we estimate the effect of a new gameplay feature when treated and untreated players meet? We compare three randomization designs, quantify false positives and power under a specified model, and examine the consequences of cross-cluster matchmaking and carryover.

## Designs, estimands and uncertainty

| Design | Assignment | Nominal target | Interval |
|---|---|---|---|
| Individual | Balanced within each cluster; fixed across periods | Direct effect at the observed opponent-treatment mix | t interval for the mean of within-cluster treated/control differences |
| Cluster | Half of independent clusters assigned to treatment | Full rollout vs no rollout when clusters are isolated | Welch t interval using cluster means |
| Switchback | Each cluster alternates ABAB or BABA; initial sequence counterbalanced | Full rollout contrast when isolated and without carryover | t interval for mean within-cluster treated/control period contrast |

All designs weight clusters equally, not players equally. Unequal cluster sizes change the target population. In individual randomization, excluding a player from their own opponent pool introduces a small finite-population difference in exposure. Intervals rely on approximately independent clusters and adequate t approximations; few-cluster performance should be checked. No claim of production readiness is made.

## Simulation

`study.py` models persistent player skill, random noise, cluster heterogeneity, period trend, direct effect, effect of opponent exposure, and optional one-period carryover. Opponent exposure is an **expected mixing rate**, not individual simulated matches; thus this is a simplified interference model. Baseline settings: 100 players per cluster, four periods, direct effect 0.08 and spillover 0.05. Scores use arbitrary units, not percent or actual retention. Cluster counts of 8, 24 and 48 are compared. A/A sets both treatment effects to zero; the alternative uses the stated effects.

The experiment repeats each scenario with deterministic seeded randomness. It reports the mean estimate, bias against a clearly stated nominal target, empirical standard deviation, mean standard error, 95% interval coverage, rejection rate and Monte Carlo standard error. Under the null, rejection is the false-positive rate; under the alternative, it is power for the specified model. For 200 runs the worst-case Monte Carlo standard error of a rate is about 3.5 percentage points; increase repetitions for decisions.

![Power and false positive rates](results/power.svg)

## Illustrative results (200 replications, seed 42)

| Clusters | Design | A/A rejection | Power | Mean estimate under alternative |
|---:|---|---:|---:|---:|
| 8 | Individual | 4.5% | 10.5% | 0.066 |
| 8 | Cluster | 6.0% | 11.5% | 0.135 |
| 8 | Switchback | 8.0% | 74.0% | 0.132 |
| 24 | Individual | 4.5% | 38.5% | 0.076 |
| 24 | Cluster | 6.0% | 25.0% | 0.128 |
| 24 | Switchback | 3.5% | 100.0% | 0.131 |
| 48 | Individual | 6.0% | 63.5% | 0.077 |
| 48 | Cluster | 6.5% | 50.5% | 0.134 |
| 48 | Switchback | 6.0% | 100.0% | 0.130 |

Switchback's high simulated power arises from favorable assumptions: stable player skill and cluster effects cancel within cluster, same players persist across periods, and there is no carryover in the baseline. It is not evidence that switchback always wins. The designs target different effects; power numbers should not be interpreted as an equal-effect comparison.

With 24 clusters, 30% cross-cluster exposure reduced the cluster estimate from 0.128 to 0.112 against the **nominal full-rollout** target of 0.13. With one-period carryover 0.04, the alternating switchback estimate fell to 0.091; previous assignment is opposite current assignment, so its effect is confounded with current treatment. Trend and unequal-size scenarios are included in the CSV; these scenarios illustrate assumptions and do not validate any real game.

## Run

Python 3.10+:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python study.py --replications 200 --output results/study.csv
python plot_results.py
```

`pvp.py` remains the original simple match-level simulation. `study.py` is the separate study underlying the published table and plots.

## Limitations and deployment work

Real matchmaking depends on queue size, region, rating, bots and player availability. Current model does not estimate queue times, real retention, actual match-level variance, attrition, nonstationary populations, asymmetric interference or long-run equilibria. Carryover at period zero is initialized to zero; other periods use only the immediately preceding assignment. Some scenarios retain nominal targets intentionally to show bias; true policy effects under carryover need a separately defined intervention and simulation. Results with few clusters can have poorly calibrated intervals. Before deployment, define the policy estimand, measure cross-cluster interactions, validate event logging, model realistic traffic and carryover, consider constrained randomization and randomization-based inference, estimate power with real pre-experiment data, and run monitoring and staged rollout. Do not interpret model correlations as real business impact.
