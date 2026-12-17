import pandas as pd
import numpy as np
from scipy import stats
from pathlib import Path
base=Path(__file__).parent
d=pd.read_csv(base/'all_results_validated.csv')
assert len(d)==252 and d.participant_id.nunique()==21
print(d.groupby(['track','layout']).correct.agg(['count','sum']))
g=d.groupby(['track','layout']).response_seconds
q=g.quantile([.25,.75]).unstack(); q.columns=['q1','q3']; q['upper']=q.q3+1.5*(q.q3-q.q1); q['lower']=q.q1-1.5*(q.q3-q.q1)
d=d.join(q[['upper','lower']],on=['track','layout']); d['outlier']=(d.response_seconds>d.upper)|(d.response_seconds<d.lower)
print(q); print(d[d.outlier][['participant_id','track','layout','question_id','response_seconds','correct']].to_string(index=False)); print(d.groupby(['track','layout']).outlier.sum())
a=d.groupby(['participant_id','track','layout']).correct.mean().unstack(); a.columns=['accuracy_'+c for c in a.columns]
for label,subset in [('all',d),('correct',d[d.correct]),('correct_no_outliers',d[d.correct & ~d.outlier])]:
 t=subset.groupby(['participant_id','track','layout']).response_seconds.mean().unstack(); t.columns=[label+'_'+c for c in t.columns]; a=a.join(t)
a.to_csv(base/'participant_summary.csv')
rows=[]
for metric in ['accuracy','correct','all','correct_no_outliers']:
 for track in ['overall','code','text']:
  x=a if track=='overall' else a[a.index.get_level_values('track')==track]
  x=x[[metric+'_unified',metric+'_side']].dropna(); z=x.iloc[:,0]-x.iloc[:,1]; n=len(z); m=z.mean(); sd=z.std(); se=sd/np.sqrt(n); ci=stats.t.interval(.95,n-1,loc=m,scale=se); tt=stats.ttest_rel(x.iloc[:,0],x.iloc[:,1]); effect=m/np.sqrt((x.iloc[:,0].var()+x.iloc[:,1].var())/2)
  rows.append(dict(metric=metric,track=track,n=n,unified=x.iloc[:,0].mean(),side=x.iloc[:,1].mean(),difference=m,ci_low=ci[0],ci_high=ci[1],t=tt.statistic,p=tt.pvalue,df=n-1,sd_difference=sd,sem=se,cohen_d=effect))
r=pd.DataFrame(rows); print(r.round(4).to_string(index=False)); r.to_csv(base/'inferential_results.csv',index=False); d[d.outlier].to_csv(base/'flagged_outliers.csv',index=False)
