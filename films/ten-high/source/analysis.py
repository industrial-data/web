"""Recompute the charts and values shown in Ten High from the site's pinned dryer file."""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'scripts'))
from research_sources import P, rows, url

file = 'data/dryer_dataset_imanol_et_al_2022.csv'
raw = pd.DataFrame(rows(P, file))
raw.BatchID = raw.BatchID.astype(int)
phases = ['Deagglomerate', 'Heat', 'Cooldown']
tags = ['Tank level [%]', 'Differential pressure [mmHg]', 'Dryer pressure [mmHg]',
        'Power [W]', 'Agitator Speed [rpm]', 'Torque [Nm]', 'Jacket Temp SP [degC]',
        'Jacket Temp PV  [degC]', 'Dryer Temp SP [degC]', 'Dryer Temp PV [degC]']
target = 'Y (Final solvent concentration) [%]'
raw[tags+[target]] = raw[tags+[target]].apply(pd.to_numeric)
raw['minute'] = raw['Batch time [h:min]'].map(lambda x: int(x.split(':')[0])*60 + int(x.split(':')[1]))
raw['Noise'] = np.random.default_rng(42).standard_normal(len(raw))
groups = raw.groupby('BatchID',sort=False)
assert len(groups)==71 and len(raw)==9269 and (groups[target].nunique()==1).all()
y = groups.first()[target]
assert list(y.index)==list(range(1,72))
assert list(groups.first().query("Quality == 'High-Solvent'").index)==list(range(62,72))
assert (y.at[34],y.at[69],y.at[71])==(4.30,5.50,5.28)

# No resampling for the forest. Undefined CVs remain NaN for native missing-value routing.
def cv(x):
    return x.std()/x.mean() if x.mean()!=0 else np.nan
table = raw.groupby(['BatchID','Phase'],sort=False)[tags+['Noise']].agg(
    ['mean','min','max','std',cv]).unstack()
assert table.shape==(71,165) and table.index.equals(y.index)
def screen(x):
    m = RandomForestRegressor(n_estimators=600,random_state=42,max_features=1.0,
                              min_samples_leaf=3,n_jobs=4).fit(x,y)
    return [[*k,round(v*100,4)] for k,v in
            pd.Series(m.feature_importances_,index=x.columns).sort_values(ascending=False).items()]
initial = screen(table.drop(columns='Noise',level=0))
rank = screen(table)
best_noise = next(r for r in rank if r[0]=='Noise')
assert rank[0][:3]==['Torque [Nm]','cv','Heat'] and rank[0][-1]>best_noise[-1]
rmean = table['Torque [Nm]','mean','Heat'].corr(y)
runs=[]
for i,b in groups:
    assert list(b.Phase.unique())==phases and np.array_equal(b.minute,np.arange(len(b)))
    def series(t):
        return [None if pd.isna(v) else round(float(v),5) for v in b[t]]
    starts = [int(b[b.Phase==p].minute.min()) for p in phases]
    bounds = starts+[int(b.minute.max())]
    assert b.iloc[0]['Total batch duration']=='%d:%02d'%divmod(bounds[-1],60)
    # Use actual times within the phase, preserving both endpoints. No bridge across a phase switch.
    def align(t):
        result=[]
        for p in phases:
            block=b[b.Phase==p].dropna(subset=[t])
            u=block.minute
            result.append(np.interp(np.linspace(u.iloc[0],u.iloc[-1],31),u,block[t]).round(4).tolist())
        return result
    runs.append(dict(id=i,solvent=y.at[i],quality=b.iloc[0].Quality,bounds=bounds,
        temperature=series(tags[9]),torque=series(tags[5]),noise=series('Noise'),
        alignedTemp=align(tags[9]),alignedTorque=align(tags[5]),
        heatStats=[round(table.loc[i,(tags[5],s,'Heat')],5) for s in ['mean','min','max','std','cv']],
        early=round(table.loc[i,(tags[5],'mean','Deagglomerate')],4)))
assert [raw.query('BatchID==@i and minute==70').iloc[0].Phase for i in [34,71,12]]==phases
assert [r['bounds'][-1] for r in [runs[11],runs[33],runs[70]]]==[98,200,111]
assert runs[33]['early']<runs[68]['early'] and runs[33]['heatStats'][0]<runs[68]['heatStats'][0]
print('Top predictors',rank[:6], 'Best noise', best_noise, 'Heat mean r', rmean)
out = dict(source=url(P,file),tags=tags,phases=phases,runs=runs,rank=rank,noise=best_noise,
           initial=initial,heatMeanR=rmean)
Path('source/data.json').write_text(json.dumps(out,allow_nan=False,separators=(',',':'))+'\n')
