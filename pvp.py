"""Simulate individual and isolated-cluster assignment in a PvP game."""
import argparse
import json
import random
from dataclasses import dataclass

@dataclass(frozen=True)
class Config:
    players: int = 1200
    clusters: int = 12
    rounds: int = 10
    direct: float = 0.08
    spillover: float = 0.05
    seed: int = 42

    def __post_init__(self):
        if self.clusters < 4 or self.clusters % 2 or self.players % self.clusters or self.players // self.clusters < 4 or (self.players // self.clusters) % 2 or self.rounds < 1:
            raise ValueError('Require even clusters >= 4, even players per cluster >= 4, and positive rounds')

def simulate(c: Config, design: str) -> dict:
    if design not in ('individual', 'cluster'):
        raise ValueError('unknown design')
    r = random.Random(c.seed)
    n, k, m = c.players, c.clusters, c.players // c.clusters
    if design == 'individual':
        z = [0] * (n // 2) + [1] * (n // 2)
        r.shuffle(z)
    else:
        blocks = [0] * (k // 2) + [1] * (k // 2)
        r.shuffle(blocks)
        z = [blocks[i // m] for i in range(n)]
    skill = [r.gauss(0, 1) for _ in range(n)]
    outcome, exposure = [0.0] * n, [0] * n
    for _ in range(c.rounds):
        for cluster in range(k):
            members = list(range(cluster * m, (cluster + 1) * m))
            r.shuffle(members)
            for j in range(0, m, 2):
                a, b = members[j:j+2]
                for i, opponent in ((a, b), (b, a)):
                    exposure[i] += z[opponent]
                    outcome[i] += skill[i] + c.direct*z[i] + c.spillover*z[opponent] + r.gauss(0, 1)
    sizes = [z.count(0), z.count(1)]
    means = [sum(outcome[i] for i in range(n) if z[i] == group)/(sizes[group]*c.rounds) for group in (0, 1)]
    return {'estimate': means[1]-means[0], 'opponent_exposure': [sum(exposure[i] for i in range(n) if z[i] == group)/(sizes[group]*c.rounds) for group in (0, 1)]}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--replications', type=int, default=100)
    p.add_argument('--seed', type=int, default=42)
    args = p.parse_args()
    if args.replications < 1:
        p.error('replications must be positive')
    for design in ('individual', 'cluster'):
        results = [simulate(Config(seed=args.seed+i), design) for i in range(args.replications)]
        print(json.dumps({'design': design, 'replications': args.replications, 'mean_estimate': sum(x['estimate'] for x in results)/len(results), 'mean_opponent_exposure': [sum(x['opponent_exposure'][j] for x in results)/len(results) for j in (0, 1)], 'direct_effect': .08, 'total_rollout_effect': .13}))

if __name__ == '__main__':
    main()
