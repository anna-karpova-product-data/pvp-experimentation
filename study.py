"""Monte Carlo comparison of randomization designs under PvP interference.

Inference is at the independent cluster level. The simulator is illustrative;
see README for estimands, assumptions, and production limitations.
"""
from __future__ import annotations
import argparse
import csv
from dataclasses import dataclass, replace
from pathlib import Path
import numpy as np
from scipy.stats import t as student_t

@dataclass(frozen=True)
class Scenario:
    clusters: int = 24
    players_per_cluster: int = 100
    periods: int = 4
    direct: float = 0.08
    spillover: float = 0.05
    cross_cluster: float = 0.0
    carryover: float = 0.0
    trend: float = 0.0
    unequal: bool = False
    seed: int = 42

    def __post_init__(self):
        if self.clusters < 4 or self.clusters % 2: raise ValueError('clusters must be even and >= 4')
        if self.players_per_cluster < 4 or self.periods < 2 or self.periods % 2: raise ValueError('players >= 4 and periods even >= 2')
        if not 0 <= self.cross_cluster <= 1: raise ValueError('cross_cluster must be in [0,1]')
        if not all(np.isfinite(x) for x in (self.direct,self.spillover,self.carryover,self.trend)): raise ValueError('parameters must be finite')

def simulate(s: Scenario, design: str, rng: np.random.Generator) -> dict:
    if design not in {'individual','cluster','switchback'}: raise ValueError('unknown design')
    n,k,t = s.players_per_cluster,s.clusters,s.periods
    sizes = np.full(k,n,dtype=int)
    if s.unequal:
        sizes = np.maximum(4,np.rint(n * rng.lognormal(-0.5*0.5**2,0.5,k)).astype(int))
    cluster = np.repeat(np.arange(k),sizes); total=len(cluster)
    skill=rng.normal(0,1,total); cluster_offset=rng.normal(0,0.2,k)
    assignment=np.zeros((t,total),dtype=int)
    if design == 'individual':
        # Treatment assigned independently within each cluster; cluster is the inference unit.
        for c in range(k):
            ix=np.flatnonzero(cluster==c); z=np.array([0]*(len(ix)//2)+[1]*(len(ix)-len(ix)//2)); rng.shuffle(z); assignment[:,ix]=z
    elif design == 'cluster':
        z=np.array([0]*(k//2)+[1]*(k//2)); rng.shuffle(z); assignment[:]=z[cluster]
    else:
        # Counterbalanced at each period: half the clusters use ABAB, half BABA.
        start=np.array([0]*(k//2)+[1]*(k//2)); rng.shuffle(start)
        for period in range(t): assignment[period]=(start+period)[cluster]%2
    scores=np.zeros((t,total)); opps=np.zeros((t,total))
    for period in range(t):
        z=assignment[period]; global_rate=z.mean()
        sums=np.bincount(cluster,weights=z,minlength=k)
        # Expected opponent exposure: own cluster excludes the player, external pool excludes their cluster.
        local=(sums[cluster]-z)/(sizes[cluster]-1)
        external=(z.sum()-sums[cluster])/(total-sizes[cluster])
        exposure=(1-s.cross_cluster)*local+s.cross_cluster*external
        opps[period]=exposure
        lag=assignment[period-1] if period else np.zeros(total)
        scores[period]=skill+cluster_offset[cluster]+s.direct*z+s.spillover*exposure+s.carryover*lag+s.trend*period+rng.normal(0,1,total)
    if design == 'individual':
        differences=[]
        for c in range(k):
            ids=cluster==c; z=assignment[0,ids]; y=scores[:,ids].mean(axis=0)
            differences.append(y[z==1].mean()-y[z==0].mean())
        values=np.array(differences); estimate=values.mean(); se=values.std(ddof=1)/np.sqrt(k); df=k-1
    elif design == 'cluster':
        vals=np.array([scores[:,cluster==c].mean() for c in range(k)])
        a=vals[z[ np.cumsum(sizes)-1 ]==1]; b=vals[z[np.cumsum(sizes)-1]==0]
        estimate=a.mean()-b.mean(); v1=a.var(ddof=1)/len(a); v0=b.var(ddof=1)/len(b); se=np.sqrt(v1+v0)
        df=(v1+v0)**2/(v1*v1/(len(a)-1)+v0*v0/(len(b)-1)) if v1+v0 else k-2
    else:
        # Remove first period so every analyzed period has a known predecessor.
        # Alternation makes prior assignment opposite current; carryover is not separately identifiable.
        vals=[]
        for c in range(k):
            mask=cluster==c; y=scores[1:,mask].mean(axis=1); zc=assignment[1:,np.flatnonzero(mask)[0]]
            vals.append(y[zc==1].mean()-y[zc==0].mean())
        vals=np.array(vals); estimate=vals.mean(); se=vals.std(ddof=1)/np.sqrt(k); df=k-1
    critical=student_t.ppf(.975,df); lo=estimate-critical*se; hi=estimate+critical*se
    return {'estimate':estimate,'lo':lo,'hi':hi,'reject':bool(lo>0 or hi<0),'se':se}

def run(s: Scenario, design: str, replications: int, target: float) -> dict:
    if replications<2: raise ValueError('replications must be >= 2')
    rng=np.random.default_rng(s.seed)
    rows=[simulate(s,design,rng) for _ in range(replications)]
    estimates=np.array([x['estimate'] for x in rows]); rejections=np.array([x['reject'] for x in rows])
    coverage=np.mean([x['lo']<=target<=x['hi'] for x in rows]); rate=rejections.mean()
    return {'design':design,'replications':replications,'clusters':s.clusters,'players_per_cluster':s.players_per_cluster,'direct':s.direct,'spillover':s.spillover,'cross_cluster':s.cross_cluster,'carryover':s.carryover,'trend':s.trend,'unequal':s.unequal,'target':target,'mean_estimate':estimates.mean(),'bias':estimates.mean()-target,'empirical_sd':estimates.std(ddof=1),'mean_se':np.mean([x['se'] for x in rows]),'coverage':coverage,'rejection_rate':rate,'rejection_mc_se':np.sqrt(rate*(1-rate)/replications)}

def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--replications',type=int,default=500); parser.add_argument('--output',type=Path,default=Path('results/study.csv')); args=parser.parse_args()
    scenarios=[]
    for k in (8,24,48):
        for effect in (0.,.08):
            for design in ('individual','cluster','switchback'):
                # Under the global null both direct and spillover are zero.
                s=Scenario(clusters=k,direct=effect,spillover=0 if effect==0 else .05)
                target=effect if design=='individual' else effect+s.spillover
                scenarios.append((f'baseline_{k}_'+('null' if effect==0 else 'effect'),s,design,target))
    for name,s in [('cross_cluster',Scenario(cross_cluster=.3)),('unequal',Scenario(unequal=True)),('trend',Scenario(trend=.1)),('carryover',Scenario(carryover=.04))]:
        for design in ('individual','cluster','switchback'):
            # Nominal target: direct for individual, full rollout for the others.
            target=s.direct if design=='individual' else s.direct+s.spillover
            scenarios.append((name,s,design,target))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('w',newline='',encoding='utf-8') as f:
        writer=None
        for name,s,design,target in scenarios:
            row={'scenario':name,**run(s,design,args.replications,target)}
            if writer is None: writer=csv.DictWriter(f,fieldnames=row.keys()); writer.writeheader()
            writer.writerow(row)
            print(f"{name:20} {design:10} estimate={row['mean_estimate']:.3f} reject={row['rejection_rate']:.3f} coverage={row['coverage']:.3f}")
if __name__=='__main__': main()
