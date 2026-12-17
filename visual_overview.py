from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
d=pd.read_csv(p/'all_results_validated.csv')
assert len(d)==252 and d.participant_id.nunique()==21
tracks=['code','text']; layouts=['unified','side']
print(d.groupby(['track','layout']).correct.agg(['count','sum','mean']))
print(d[d.correct].groupby(['track','layout']).response_seconds.agg(['count','mean','median','min','max']))
plt.rcParams.update({'font.size':10,'figure.dpi':150,'savefig.dpi':220,'axes.spines.top':False,'axes.spines.right':False})
# consistent default matplotlib color cycle
colors=plt.rcParams['axes.prop_cycle'].by_key()['color'][:2]
def save(fig,name):
 fig.tight_layout(); fig.savefig(p/name,bbox_inches='tight'); plt.close(fig)
fig,ax=plt.subplots(figsize=(6.5,3.8)); x=np.arange(2)
for i,l in enumerate(layouts):
 vals=[100*d[(d.track==t)&(d.layout==l)].correct.mean() for t in tracks]
 bars=ax.bar(x+(i-.5)*.32,vals,.32,label=['Unified','Side-by-Side'][i],color=colors[i]); ax.bar_label(bars,fmt='%.1f%%',padding=3)
ax.set(xticks=x,xticklabels=['Code (n=12)','Text (n=9)'],xlabel='Participant track',ylabel='Accuracy (%)',ylim=(0,115)); ax.legend(loc='lower right'); save(fig,'figure_1_accuracy.png')
fig,ax=plt.subplots(figsize=(6.5,3.8)); vals=[d[(d.track==t)&(d.layout==l)].response_seconds for t in tracks for l in layouts]; bp=ax.boxplot(vals,patch_artist=True,whis=1.5,tick_labels=['Code\nUnified','Code\nSide-by-Side','Text\nUnified','Text\nSide-by-Side']);
for i,b in enumerate(bp['boxes']): b.set_facecolor(colors[i%2]); b.set_alpha(.45)
ax.set(xlabel='Track and visualization layout',ylabel='Response time (seconds)'); save(fig,'figure_2_time_boxplot.png')
# Separate response-time histograms, as shown in Figures 8a and 8b of the report.
# All responses are included; the bins and axis scales are identical.
bins = np.arange(0, 161, 10)
for track in tracks:
    fig, ax = plt.subplots(figsize=(7.4, 3.3))
    for i, layout in enumerate(layouts):
        v = d[(d.track == track) & (d.layout == layout)].response_seconds
        counts, _ = np.histogram(v, bins=bins)
        assert counts.sum() == len(v)
        ax.bar(bins[:-1] + 1 + i * 4, counts, width=4, align='edge',
               label=f'{["Unified", "Side-by-Side"][i]} (n={len(v)})', color=colors[i])
    ax.set(xlabel='Response time (seconds)', ylabel='Count (number of responses)',
           xlim=(0, 160), ylim=(0, 32), xticks=np.arange(0, 161, 20),
           title=f'{track.title()} Track')
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(p / f'figure_3{"a" if track == "code" else "b"}_time_histogram_{track}.png', dpi=200)
    plt.close(fig)
fig,ax=plt.subplots(figsize=(6.5,3.8)); scores=d.groupby(['track','participant_id']).correct.sum(); x=np.arange(7,13)
for i,t in enumerate(tracks):
 v=scores.loc[t].value_counts().reindex(x,fill_value=0); ax.bar(x+(i-.5)*.35,v,.35,label=t.title(),color=colors[i]);
ax.set(xlabel='Correct answers (out of 12)',ylabel='Count (number of participants)',xticks=x,yticks=range(7)); ax.legend(); save(fig,'figure_4_scores.png')
