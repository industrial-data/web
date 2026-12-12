"""Reproduce the film's three-point fit using only the archived observations available at each step."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
root=Path(__file__).resolve().parents[3]
data=json.loads((root/'scripts/figure_data/noise-film.json').read_text())
out=Path('source/results.json')
if '--refresh' in sys.argv:
    sys.path.insert(0,str(root/'scripts'))
    from research_sources import rows,N
    from prepare_noise_film import rsm,bayesian
    assert data['rsm']==rsm() and data['bayes']==bayesian()
    fits={}
    for r in rows(N,'03_DoE/results/Doe_rossenbrock_contributions_1000_sims.xlsx'):
        if r['Design']=='RSM (I-optimal)':
            fits.setdefault(int(r['n_simulation']),{})[r['Factor']]=r['Portion']
    differences=[round(100*(f['X2']-f['Random Normal']),5) for i,f in sorted(fits.items())]
else:
    differences=json.loads(out.read_text())['differences']
assert len(differences)==1000 and sum(d<0 for d in differences)==60 and 0 not in differences
assert data['rsm']['wins']==940
def response(X):
    x,y=X.T
    return 1/(1+np.log10(1+(1-x)**2/100+(y-x*x)**2))
observed=np.array(data['bayes']['rows'])
assert np.allclose(response(observed[:,1:3]),observed[:,4],atol=2e-6,rtol=0)
X=observed[:3,1:3]
y=observed[:3,4]
# Fixed prior for three observations. Do not infer input relevance from this fit.
def predict(Z,X,y):
    kernel=lambda a,b: np.exp(-.5*(cdist(a,b)/1.5)**2)
    k=kernel(Z,X)
    coef=np.linalg.solve(kernel(X,X)+1.e-8*np.eye(len(X)),k.T).T
    return y.mean()+coef@(y-y.mean()),np.sqrt(np.maximum(0,1-(coef*k).sum(1)))
choices=X[y.argmax()]+np.array([[0,.5],[0,-.5],[.5,0],[-.5,0]])
choices=choices[((choices>=[-2,-1])&(choices<=[2,3])).all(1)]
means,sds=predict(choices,X,y)
selected=means.argmax()
point=choices[[selected]]
result=response(point)[0]
assert len(choices)==3 and round(means[selected],2)==.81 and round(result,2)==.93
def surface(X,y):
    pts=np.array([(x,b) for b in np.linspace(-1,3,41) for x in np.linspace(-2,2,41)])
    mu,sd=predict(pts,X,y)
    assert np.allclose(predict(X,X,y)[0],y)
    return np.stack((mu,sd),1).round(5).tolist()
info=dict(differences=differences,points=np.column_stack((X,y)).tolist(),candidates=np.column_stack((choices,means,sds)).round(6).tolist(),chosen=int(selected),score=round(result,6),prior=surface(X,y),updated=surface(np.vstack((X,point)),np.append(y,result)))
print(info['points'],info['candidates'],info['score'],flush=True)
out.write_text(json.dumps(info,separators=(',',':'),allow_nan=False))
