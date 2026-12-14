# PvP experiments with interference

A reproducible simulation of a multiplayer experiment where a player's outcome depends on their own treatment and their opponent's treatment. All data are synthetic; this is an educational portfolio prototype, not a production system or a real game experiment.

## Decision

Does assigning individual players give the same answer as assigning isolated groups? Mixed-treatment matches can make the experiment estimate a different effect from a full rollout.

## Model and estimands

Players are paired randomly within fixed, equal-sized clusters. A continuous engagement score combines persistent skill, random noise, direct treatment and an additive opponent-treatment spillover. Individual randomization mixes treatments within clusters; cluster randomization assigns entire isolated clusters. Under the default model the direct effect is 0.08 and the all-treated versus all-control effect is 0.13. Individual randomization approximates the direct effect at about 50% opponent treatment exposure; isolated clusters target the rollout contrast under this model. Inspect repeated runs rather than cherry-picking seeds.

## Run

Python 3.10+, no external dependencies:

```bash
python pvp.py --replications 100 --seed 42
python -m unittest discover -s tests -v
```

The program prints one JSON summary per design. Parameters are defined in `Config`.

## Limitations

This is not a real matchmaking system or a power analysis. There are no confidence intervals or formal type-I error estimates; outcomes from the same player are correlated. Real clusters may interact or be unequal. Before live use define the estimand, validate telemetry, measure cross-cluster matches, use uncertainty estimates appropriate for cluster assignment, and run null and alternative simulations. Cluster isolation may increase waiting times and reduce effective sample size. Switchback designs need separate carryover and time-trend analysis and are not implemented.
