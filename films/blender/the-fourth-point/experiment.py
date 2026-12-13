"""Reproduce the two-factor teaching example without changing the source study."""
from pathlib import Path
import csv
import json
import numpy as np

ROOT = Path(__file__).resolve().parent
PAPER = ROOT.parents[1] / "the-fourth-point/source/results.json"
ASSETS = ROOT / "assets"
# Retain a single centre setting for direct curvature contrasts in both axes.
OUTER = np.array([[-1,-1],[1,-1],[-1,1],[1,1],[0,-1],[1,0],[0,1],[-1,0]])
DESIGN = np.vstack([OUTER,np.zeros((4,2),dtype=int)])
REDUCED = np.unique(DESIGN, axis=0)
BUDGET = 4
# Fictional pilot settings in the coded coordinates of the coating trial.
START = np.array([[-1.10, 2.88], [0.50, 0.06], [1.75, 1.39]])
# The operator offers one new temperature and three available flow presets.
OPTIONS = np.array([[-1.50, 0.67], [0.50, 0.67], [1.50, 0.67]])
LIMITS = np.array([[-2.,-1.],[2.,3.]])
LENGTH = 1.5
NUGGET = 1.e-6
GRID = np.array([(x,y) for y in np.linspace(-1,3,41) for x in np.linspace(-2,2,41)])


def benchmark(points):
    """Clean response from industrial-data/all-you-need-is-noise, 04_Act_Learning."""
    x,y = np.asarray(points).T
    loss = (1-x)**2 + 100*(y-x*x)**2
    return 1/(1+np.log10(1+loss/100))


# Only the fictional pilot uses this coordinate map. The original paper checks
# and forest data use their published coordinates. Angles are in degrees.
ANGLE = np.deg2rad(18.5)
ROTATE = np.array([[np.cos(ANGLE),-np.sin(ANGLE)],[np.sin(ANGLE),np.cos(ANGLE)]])
MID = LIMITS.mean(axis=0)
OFFSET = np.array([0.43, 0.82])
SCALE = np.array([1.14, 1.35])


def coating(points):
    """Sample the rotated response in the fixed operating window."""
    # Rotate the input axes, then rescale. The operating window stays fixed.
    return benchmark(MID + OFFSET + SCALE * ((np.asarray(points) - MID) @ ROTATE.T))


def kernel(u,v):
    # Matérn 5/2, a fixed isotropic length in equal-width coded ranges.
    q = np.sqrt(5.)*np.linalg.norm(u[:,None]-v,axis=2)/LENGTH
    return (1+q+q*q/3.)*np.exp(-q)


def predict(x,y,query):
    k = kernel(query,x)
    weights = np.linalg.solve(kernel(x,x)+NUGGET*np.eye(len(x)), k.T).T
    mean = y.mean() + weights @ (y-y.mean())
    sd = np.sqrt(np.maximum(0., 1-(weights*k).sum(1)))
    return np.column_stack((mean,sd))


def compute():
    a,b = DESIGN.T
    basis = np.column_stack((np.ones(len(a)),a,b,a*b,a*a,b*b))
    assert len(set(map(tuple,DESIGN)))==9 and len(a)==12
    assert (DESIGN==0).all(axis=1).sum()==4
    _, distinct = np.unique(DESIGN, axis=0, return_index=True)
    assert np.array_equal(DESIGN[distinct], REDUCED)
    assert np.linalg.matrix_rank(basis)==np.linalg.matrix_rank(basis[distinct])==6
    assert len(REDUCED)==9 and len(REDUCED)-BUDGET==5
    assert (REDUCED==0).all(axis=1).sum()==1
    assert len(DESIGN)-len(REDUCED)==3
    xy = np.vstack([START,OPTIONS])
    assert np.all((xy>=LIMITS[0]) & (xy<=LIMITS[1]))
    assert np.min([np.linalg.norm(p-q) for j,p in enumerate(START) for q in START[:j]])>1.8
    observations = coating(START)
    table = predict(START,observations,OPTIONS)
    chosen = int(table[:,0].argmax())
    prior = predict(START,observations,GRID)
    # No held-out response enters the fit or the choice.
    fourth = OPTIONS[chosen]
    barycentric = np.linalg.solve(np.vstack((START.T,np.ones(3))),[*fourth,1.])
    assert np.min(barycentric)>0
    score = float(coating(fourth))
    updated = predict(np.vstack([START,fourth]),np.append(observations,score),GRID)
    # Retrospective grid comparison. These responses never inform the GP.
    fixed = MID + REDUCED * np.ptp(LIMITS,axis=0) / 2
    fixed_scores = coating(fixed)
    peak = MID + ((np.array([1.,1.]) - MID - OFFSET) / SCALE) @ ROTATE
    assert np.all((peak > LIMITS[0]) & (peak < LIMITS[1]))
    assert np.isclose(coating(peak),1.) and not np.any(np.all(np.isclose(fixed,peak),axis=1))
    assert np.max(fixed_scores)<.65 and score>.90 and score-max(fixed_scores)>.28
    # The paper's separate forest study is untouched.
    diffs = json.loads(PAPER.read_text())["differences"]
    assert len(diffs)==1000 and sum(d<0 for d in diffs)==60
    return dict(surface=coating(GRID).round(8).tolist(),peak=peak.round(8).tolist(),
                fixedScores=np.column_stack((fixed,fixed_scores)).round(8).tolist(),
                design=DESIGN.tolist(),reduced=REDUCED.tolist(),budget=BUDGET,points=np.column_stack((START,observations)).round(8).tolist(),
                candidates=np.column_stack((OPTIONS,table)).round(8).tolist(), chosen=chosen,
                score=round(score,8),prior=prior.round(6).tolist(),updated=updated.round(6).tolist(),
                differences=diffs, noiseWins=[517,60,1000], kernel="Matern 5/2",length=LENGTH,nugget=NUGGET)


def write():
    data=compute()
    (ASSETS/"pilot.json").write_text(json.dumps(data,separators=(',',':'),allow_nan=False))
    with (ASSETS/"two-factor.csv").open("w") as stream:
        writer=csv.writer(stream)
        writer.writerow(["Flow (local code)","Temperature (local code)","Initial runs","Runs after removing repeats"])
        for setting in data["design"][:9]:
            writer.writerow([*setting, data["design"].count(setting), data["reduced"].count(setting)])
    with (ASSETS/"fixed-comparison.csv").open("w") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(["Design setting","X1 flow","X2 temperature","Simulated score","Target met"])
        for x,y,z in data["fixedScores"]:
            name=["Centre","Edge midpoint","Corner"][int(x!=0)+int(y!=1)]
            writer.writerow([name,x,y,z,z>=.90])
        writer.writerow(["True maximum",*data["peak"],1.0,True])
    with (ASSETS/"pilot.csv").open("w") as stream:
        writer=csv.writer(stream)
        writer.writerow(["Stage","X1 flow","X2 temperature","Observed score","Forecast","Relative SD","Chosen for trial 4"])
        writer.writerows([f"Trial {i+1}",*row,"","",""] for i,row in enumerate(data['points']))
        for i,row in enumerate(data['candidates']):
            writer.writerow([f"Preset {chr(65+i)}",*row[:2],"",*row[2:],i==data['chosen']])
        writer.writerow(["Trial 4",*data["candidates"][data["chosen"]][:2],data["score"],"","",""])
    print((ASSETS/"pilot.csv").read_text())


if __name__=="__main__":
    write()
