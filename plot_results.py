"""Draw the published simulation results without requiring external data."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

rows=list(csv.DictReader(Path('results/study.csv').open(encoding='utf-8')))
fig, axes=plt.subplots(1,2,figsize=(11,4.5),layout='constrained')
for design in ('individual','cluster','switchback'):
    for metric,axis,kind in [('rejection_rate',axes[0],'effect'),('rejection_rate',axes[1],'null')]:
        group=[r for r in rows if r['scenario'].startswith('baseline_') and r['scenario'].endswith(kind) and r['design']==design]
        group.sort(key=lambda r:int(r['clusters']))
        axis.plot([int(r['clusters']) for r in group],[float(r[metric]) for r in group],marker='o',label=design,color={'individual':'#2143e7','cluster':'#a41fc8','switchback':'#e84929'}[design],alpha=0.7)
axes[0].set(title='Power under specified alternative',xlabel='Independent clusters',ylabel='Rejection rate');axes[1].set(title='A/A: false positive rate',xlabel='Independent clusters',ylabel='Rejection rate');axes[1].axhline(.05,color='gray',ls='--',lw=1,label='Nominal 5%')
for ax in axes: ax.set_ylim(0,1.05); ax.set_xticks([8,24,48]); ax.grid(alpha=.2); ax.legend()
fig.suptitle('Synthetic outcomes; 200 replications per scenario')
Path('results').mkdir(exist_ok=True)
fig.savefig('results/power.png',dpi=140)
fig.savefig('results/power.svg')
