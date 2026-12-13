"""Cross-check the source workbook and reproduce the on-screen rank counts."""
import json, csv, subprocess
from pathlib import Path
import numpy as np
from openpyxl import load_workbook
from experiment import ROOT, ASSETS, compute, benchmark

repo = ROOT.resolve().parents[3] / "all-you-need-is-noise"
if not repo.is_dir():
    repo = (ROOT.parents[2]/"scripts").resolve().parents[1]/"all-you-need-is-noise"
pin = "0ec78fd4aa2c0cab0c202f1211190cb835c24a40"
file = "03_DoE/results/Doe_rossenbrock_contributions_1000_sims.xlsx"
def git(*args):
    return subprocess.check_output(["git","-C",str(repo),*args],text=True).strip()
assert git("rev-parse",pin+":"+file)==git("hash-object",file)
source = ROOT.parents[2]/"scripts/figure_data/noise-film.json"
reference = json.load(source.open())
rows = np.array(reference["bayes"]["rows"])
assert np.allclose(benchmark(rows[:,1:3]),rows[:,4],atol=2e-6,rtol=0)
book=load_workbook(repo/file,read_only=True,data_only=True)
records=iter(book.active.values)
names=next(records)
fits={}
for values in records:
    r=dict(zip(names,values))
    if r["Design"]=="RSM (I-optimal)":
        assert r["N"] == 16
        fits.setdefault(int(r["n_simulation"]),{})[r["Factor"]]=100*r["Portion"]
book.close()
assert sorted(fits)==list(range(1,1001))
labels=["X1","X2","X3 (non-informative)","Random Normal"]
values=np.array([[r[k] for k in labels] for i,r in sorted(fits.items())])
assert np.allclose(values.sum(1),100)
for d in reference["rsm"]["distributions"]:
    column=values[:,labels.index(d["name"])]
    assert np.histogram(column,bins=50,range=(0,100))[0].tolist()==d["bins"]
    assert round(float(np.median(column)),3)==d["median"]
counts=(values[:,:3]<values[:,3:]).sum(0).tolist()
assert counts==compute()['noiseWins']==[517,60,1000]
assert compute()['differences']==np.round(values[:,1]-values[:,3],5).tolist()
with (ASSETS/"noise-ranks.csv").open("w") as stream:
    writer=csv.writer(stream)
    writer.writerow(["Factor","Coating example","Median importance (%)","Noise ranked higher","Fits"])
    for j,k in enumerate(labels):
        writer.writerow([k, ["Flow","Temperature","Irrelevant factor","Random noise"][j], round(float(np.median(values[:,j])),3), counts[j] if j<3 else "",len(values)])
print("Verified 100 active-learning responses and 1,000 paired forest rankings", counts)

# The ranking workbook records importance shares, not all the generated columns.
# The separate input workbook contains the coded settings and observed responses.
design_file = "03_DoE/DoEs_results_bootstrap_analysis.xlsx"
assert git("rev-parse",pin+":"+design_file)==git("hash-object",design_file)
book = load_workbook(repo/design_file, read_only=True, data_only=True)
records = iter(book.active.values)
names = next(records)
design = [dict(zip(names,row)) for row in records if row[names.index("Design")]=="RSM (I-optimal)"]
book.close()
assert len(design) == 16
fixed = [[r[f"X{i} (DoE)"] for i in [1,2,3]]+[r["Y (Rosenbrock)"]] for r in design]
assert all(abs(x)<=1 for row in fixed for x in row[:3])
# Keep only the four illustrations seen in the film. Never use these to compute ranks.
noise = np.random.default_rng(1284).standard_normal((1000,len(fixed)))
examples = {str(n):noise[n-1].round(2).tolist() for n in (1,2,3,1000)}
with (ASSETS/"refits.json").open("w") as stream:
    json.dump(dict(fixed=fixed,illustrativeNoise=examples),stream,indent=2)
print("Verified 16 fixed rows. Four noise columns for illustration.")
