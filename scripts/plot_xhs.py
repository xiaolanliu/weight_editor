"""Produce standalone figures from the exact public experiment aggregates."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parents[1]
out=root/'promotion/xiaohongshu_20261104/assets'
out.mkdir(parents=True,exist_ok=True)
d=json.loads((root/'research/results.json').read_text())
green,orange,ink='#91a780','#d18b58','#344b3c'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':18,'text.color':ink,
 'axes.labelcolor':ink,'xtick.color':'#74816c','ytick.color':ink,'svg.fonttype':'path'})
fig,ax=plt.subplots(figsize=(9.36,3.0),layout='constrained')
q=d['datasets']['qwen-full']
values=[100*q['baseline']/q['n'],100*q['edited']/q['n']]
ax.barh([1,0],values,color=[green,orange],height=.45)
for y,v,n in zip([1,0],values,[q['baseline'],q['edited']]):
 ax.text(v+2,y,f'{v:.2f}%  ({n}/2500)',va='center',fontsize=17)
ax.set(yticks=[1,0],yticklabels=['Original','Edited'],xlim=(0,100),xticks=[0,25,50,75,100],xlabel='Success rate (%)')
ax.grid(axis='x',color='#dce4d2',zorder=0);ax.set_axisbelow(True)
for s in ax.spines.values():s.set_visible(False)
ax.tick_params(length=0,pad=12);fig.patch.set_alpha(0);ax.patch.set_alpha(0)
fig.savefig(out/'qwen_full.svg',transparent=True);plt.close(fig)
fig,ax=plt.subplots(figsize=(9.36,3.6),layout='constrained')
r=d['spatial_rounds']['rounds'];x=[0,1]
for offset,color,key,label in [(-.19,green,'baseline','Original'),(.19,orange,'edited','Edited')]:
 values=[100*t[key]/t['n'] for t in r]
 bars=ax.bar([v+offset for v in x],values,width=.34,color=color,label=label)
 for bar,v in zip(bars,values):ax.text(bar.get_x()+bar.get_width()/2,v+2,f'{v:.1f}%',ha='center',fontsize=17)
ax.set(xticks=x,xticklabels=['Round 1','Round 2'],ylim=(0,100),yticks=[0,25,50,75,100],ylabel='Success rate (%)')
ax.legend(loc='upper center',bbox_to_anchor=(.5,1.23),ncol=2,frameon=False,fontsize=16)
ax.grid(axis='y',color='#dce4d2');ax.set_axisbelow(True)
for s in ax.spines.values():s.set_visible(False)
ax.tick_params(length=0,pad=8);fig.patch.set_alpha(0);ax.patch.set_alpha(0)
fig.savefig(out/'spatial_two_rounds.svg',transparent=True);plt.close(fig)
for artifact in out.glob('*.svg'):
 artifact.write_text('\n'.join(line.rstrip() for line in artifact.read_text().splitlines())+'\n')
print('Saved two accurate standalone SVG figures; only the first two Spatial rounds used.')
