"""Recompute figure views from the pinned public research checkouts (NumPy and openpyxl)."""
from collections import defaultdict
import json
import math
import subprocess
import numpy as np

from column_units import celsius, gas_flow
from research_sources import DATA, ROOT, N, P, RL, OR, PINS, rows, url

catalog = {}

def view(name, x, y, points, kind='line'):
    clean = []
    for a,b,*tip in points:
        if b in ('',None) or a in ('',None): continue
        if not math.isfinite(float(b)): continue
        clean.append([a if isinstance(a,str) else round(float(a),5),round(float(b),5),*tip])
    if not clean: raise ValueError(name)
    return dict(name=name,x=x,y=y,points=clean,kind=kind)

def save(key,title,method,source,views):
    catalog[key] = dict(title=title,method=method,source=source,views=views)

tower='data/dist_tower_na.xlsx'
noise_tower='01_supervised/distillation_tower_noise_paper.xlsx'
for key,repo,path in [('tower',P,tower),('noise-tower',N,noise_tower)]:
    data=list(rows(repo,path))
    for row in data:
        for name, convert in [('Temp1', celsius), ('FlowC1', gas_flow)]:
            if row[name] is not None:
                row[name] = convert(row[name])
    tags=['Temp1','FlowC1','PressureC1']+(['Random Normal Noise'] if repo==N else [])
    views=[view(tag,{'Temp1':'Temp1 (°C)','FlowC1':'FlowC1 (std m³/h)','PressureC1':'PressureC1 (bar)','Random Normal Noise':'Random normal input'}[tag],'Constructed yield (%)',
                [(r[tag],r['yield'],str(r['Date'])[:10]) for r in data],'scatter') for tag in tags]
    save(key,'Inspect the distillation records','Each dot pairs one dated observation with its constructed yield. Rows missing either plotted value are omitted. Change the input to compare the pattern and its linear correlation with yield.',url(repo,path),views)
    if repo==P:
        review_tower=data
path='01_supervised/results/dist_tower_predictor_model_comaprison_nodiff.xlsx'
data=list(rows(N,path))
views=[]
for target in ['yield','shuffled yield']:
    for model in ['Bootstrap forest','Boosted tree','Partition tree']:
        subset=[r for r in data if r['model']==model and r['target (Y)']==target]
        tags=['Temp1','FlowC1','FlowC9','PressureC1','Random Uniform Noise','Random Normal Noise']
        views.append(view(model+' · '+target,'Selected term','Importance (%)',[(r['Term'],100*r['Portion']) for tag in tags for r in subset if r['Term']==tag],'bar'))
save('importance','Compare sensors with known noise','Original JMP results for six selected inputs. Percentages use the complete model as denominator. Switching the target preserves the sensor rows.',url(N,path),views)
path='01_supervised/results/python/neural_networks/outputs/figure5_pdp_spans.csv'
data=list(rows(N,path))
save('penalty','Does the network respond to random noise?','Python reproduction of the neural-network experiment. Each bar is the maximum minus the minimum of the fitted partial-dependence curve. Compare the random-input span as the network shrinks.',url(N,path),
     [view(m,'Input','Predicted yield span (percentage points)',[(r['feature'],r['pdp_span']) for r in data if r['model']==m],'bar') for m in dict.fromkeys(r['model'] for r in data)])
path='02_unsupervised/01_density_dataset/results/densitiy_PCs_loadings_noise_explanation.xlsx'
data=list(rows(N,path))
save('density-load','Find the first noise-dominated component','Choose a component to compare the magnitudes of its reported loadings. PC1 explains 53.9% of variance. The random input has its largest loading on PC2.',url(N,path),
     [view(r['Principal Component'],'Variable','Absolute loading',[(k,abs(r[k])) for k in ['Oil fraction [%]','Density [kg/m^3]','Random Normal']],'bar') for r in data])
path='02_unsupervised/01_density_dataset/density_PCA_simple_explanation.xlsx'
data=list(rows(N,path))
save('density','Inspect the oil–water mixture','Compare each column with mixture density. The oil fraction has a physical relationship with density. The noise column was generated independently.',url(N,path),[
    view(k,k,'Density (kg/m³)',[(r[k],r['Density [kg/m^3]'],'Run '+str(r['Run'])) for r in data],'scatter') for k in ['Oil fraction [%]','Random Normal']])
path='02_unsupervised/02_TEP/Tennesse MDMSPC - PCA - Eastman Chemical.xlsx'
data=list(rows(N,path));tags=list(data[0])[4:26]+['Random Normal']
X=np.array([[r[k] for k in tags] for r in data],dtype=float)
Z=(X-X.mean(0))/X.std(0,ddof=1)
_,_,tep_axes=np.linalg.svd(Z,full_matrices=False)
views=[]
for j,axis in enumerate(tep_axes[:6]):
    top=np.argsort(-abs(axis))[:4].tolist()
    if 22 not in top:top.append(22)
    views.append(view('PC'+str(j+1),'Leading tags and noise','Absolute unit-vector loading',[(tags[i],abs(axis[i])) for i in top],'bar'))
save('tep-load','Locate the noise cutoff in the plant model','PCA recalculated on the 22 standardised measurements and the random-normal column. Each view shows the four largest absolute eigenvector entries plus the noise entry if outside the four.',url(N,path),views)
save('tep-trace','Inspect a simulated feed disturbance','Every eighth row of the Tennessee Eastman workbook is shown in source order. The data table identifies the historic or current period. Compare the timing of the feed and downstream responses.',url(N,path),[
    view(k,'Workbook row',k+' (workbook units)',[(r['Row number'],r[k],r['type']) for r in data[::8]]) for k in ['A_Feed_S1','Reactor_Pressure','Reactor_Temperature','A_Feed_Flow_Stream_1']])
path='02_unsupervised/02_TEP/results/python/outputs/figure_12_lightgbm_bootstrap_forest_contributions.csv'
data=list(rows(N,path));floor=next(i for i,r in enumerate(data) if r['variable']=='Random Normal')
save('tep-gain','Which tags distinguish earlier from later samples?','The bootstrap-forest reproduction ranks tags by their contribution to predicting row index. Inspect the leaders, then compare the sensors nearest the noise reference.',url(N,path),[
    view(name,'Variable','Contribution (%)',[(r['variable'],r['contribution_percent']) for r in sel],'bar') for name,sel in [('Leading variables',data[:6]),('Around the noise reference',data[floor-3:floor+3])]])
path='03_DoE/python/outputs/figure_14c_lightgbm_bootstrap_forest_contributions.csv'
by=defaultdict(lambda:defaultdict(list))
for r in rows(N,path):by[r['Design']][r['Factor']].append(float(r['Portion']))
save('design','Compare factor screening across designs','Python reproduction of the design comparison. Bars average the stored contribution fractions for each factor within each design. X3 is intentionally inert in the benchmark.',url(N,path),[
    view(d,'Factor','Mean contribution (%)',[(k,100*np.mean(v)) for k,v in sorted(f.items())],'bar') for d,f in by.items()])
path='03_DoE/DoEs_results_bootstrap_analysis.xlsx'
data=list(rows(N,path))
designs=list(dict.fromkeys(r['Design'] for r in data if r['Design']))[:4]
save('design-points','Inspect experimental runs on the benchmark','Each point is a recorded design run. The workbook response is shown against the first design coordinate. The expandable data table lists the other design coordinates.',url(N,path),[
    view(d,'X1 (design coordinate)','Log Rosenbrock response',[(r['X1 (DoE)'],r['Y (Log Rosenbrock)'],f"X2 {r['X2 (DoE)']}, X3 {r['X3 (DoE)']}") for r in data if r['Design']==d],'scatter') for d in designs])
path=next((DATA/'all-you-need-is-noise'/'04_Act_Learning').glob('*noise_zero.xlsx')).name
path='04_Act_Learning/'+path
runs=defaultdict(list)
for r in rows(N,path):
    if (r['selected_benchmark']=='rosenbrock' and r['n_sim']==1 and r['xi'] in (0,0.1)
        and r['low_length_scale_bound']==0.1 and r['high_length_scale_bound']==10 and r['z_noise_factor']==0 and r['run']<=40):
        runs[f"{r['acq_func']} · ξ={r['xi']}"].append(r)
    if len(runs)==8 and all(len(v)==40 for v in runs.values()):break
for key,y,title in [('active','y_new','Replay an experimental search'),('length','x3_fake_var_length_scale','Track the inert factor’s fitted length scale'),('inert','x3_fake_var','Track changes in the inert factor')]:
    save(key,title,'Rosenbrock search, simulation 1, first 40 runs, zero response noise and length-scale bounds 0.1–10. Compare acquisition rules and exploration settings. These are individual runs rather than the paper’s median over replications.',url(N,path),[
        view(k,'Run',{'active':'Recorded response','length':'X3 length scale','inert':'X3 setting'}[key],[(r['run'],r[y]) for r in series]) for k,series in runs.items()])
path='data/dryer_dataset_imanol_et_al_2022.csv'
runs=defaultdict(list)
for r in rows(P,path):
    runs[int(r['BatchID'])].append(r)
phase_names=['Deagglomerate','Heat','Cooldown']
temp='Dryer Temp PV [degC]'
level='Tank level [%]'
sp='Dryer Temp SP [degC]'
ids=[1,12,34,50]
def minutes(s):
    h,m=map(int,s.split(':'))
    return h*60+m
def readings(batch,tag,phase=None):
    return [(minutes(r['Batch time [h:min]']),float(r[tag]),r['Phase']) for r in runs[batch] if r[tag] and (phase is None or r['Phase']==phase)]
def aligned(batch,tag):
    pieces=[]
    for phase in phase_names:
        values=readings(batch,tag,phase)
        times,ys,_=zip(*values)
        pieces.extend(np.interp(np.linspace(times[0],times[-1],31),times,ys))
    return np.array(pieces)
def dryer(key,title,method,views):
    save(key,title,method,url(P,path),views)
def runviews(tag):
    return [view(f'Batch {i}','Elapsed time (min)',tag,readings(i,tag)) for i in ids]
dryer('temperature','Follow a dryer run through its phases','Choose a batch to compare its temperature history with another run. The data table identifies the recipe phase. Missing temperature readings are omitted.',runviews(temp))
dryer('tank','Inspect an alternative progress indicator','Tank level is a potential indicator of collected solvent. Follow its plateaus and reversals across the recorded phases to judge where equal levels could identify more than one time.',runviews(level))
quality='Y (Final solvent concentration) [%]'
weight='Z (Initial cake weight) [kg]'
def runstat(i,phase,tag,fun):
    pts=readings(i,tag,phase)
    return float(fun([p[1] for p in pts])) if pts else None
def sample(r):
    return round(float(r[0][quality]),3)
features=[('Initial cake mass (kg)',lambda i:float(runs[i][0][weight])),
          ('Mean heating temperature (°C)',lambda i:runstat(i,'Heat',temp,np.mean)),
          ('Peak heating temperature (°C)',lambda i:runstat(i,'Heat',temp,max)),
          ('End of heating tank level (%)',lambda i:runstat(i,'Heat',level,lambda a:a[-1]))]
dryer('quality','Pair each run with its final solvent assay','One point represents one batch. Switch the predictor to compare the initial charge, a phase statistic and a tank measurement against the same end-of-run assay.',
      [view(label,label,'Final solvent (%)',[(fun(i),sample(runs[i]),f'Batch {i}') for i in runs],'scatter') for label,fun in features])
dryer('torque-solvent','Heating torque variation and final solvent',
      'Each point pairs the sample standard deviation of heating torque divided by its mean with the final solvent assay for the same batch.',
      [view('Dryer batches','Heating torque CV (%)','Final solvent (%)',
            [(runstat(i,'Heat','Torque [Nm]',lambda ys:100*np.std(ys,ddof=1)/np.mean(ys)),
              sample(runs[i]),f'Batch {i}') for i in runs],'scatter')])
phase_views=[]
for phase in phase_names:
    points=[]
    for i,rs in runs.items():
        subset=[r for r in rs if r['Phase']==phase]
        if subset: points.append((i,minutes(subset[0]['Total phase duration [h:min]']),f'Final solvent {sample(rs)}%'))
    phase_views.append(view(phase,'Batch ID','Phase duration (min)',points,'scatter'))
dryer('duration','Compare phase durations across runs','One point per batch uses the stored phase duration. Select the phase and inspect the solvent assay for an unusually long or short run. A timing departure alone does not determine product acceptance.',phase_views)
def coord_views():
    views=[]
    for i in ids[:3]:
        for tag in [temp,level]:
            trace=readings(i,tag)
            views.append(view(f'Batch {i} · clock · {tag}','Elapsed time (min)',tag,trace))
            phase_aligned=aligned(i,tag)
            views.append(view(f'Batch {i} · aligned · {tag}','Phase coordinate (31 positions per phase)',tag,
                              [(j,v,phase_names[j//31]) for j,v in enumerate(phase_aligned)]))
    return views
dryer('align','Switch between clock time and aligned phases','The aligned view linearly interpolates 31 positions within each recorded phase. Compare batches at the same phase position. Clock time preserves the variation in how long the phases lasted.',coord_views())
dryer('finger','Inspect summaries of a batch by phase','Summaries use all non-missing temperature readings in the selected phase. Compare the maximum, mean and final value to see what information each statistic keeps.',
      [view(f'Batch {i} · {phase}','Statistic','Dryer temperature (°C)',[(k,runstat(i,phase,temp,f)) for k,f in [('Minimum',min),('Mean',np.mean),('Maximum',max),('Final',lambda v:v[-1])]],'bar') for i in ids[:3] for phase in phase_names])
allids=[i for i in runs if all(len(readings(i,temp,p))>=2 for p in phase_names)]
matrix=np.array([aligned(i,temp) for i in allids]);center=matrix.mean(0)
u,s,v=np.linalg.svd(matrix-center,full_matrices=False)
views=[];monitor=[]
for i in ids:
    j=allids.index(i)
    for k in [1,3]:
        fit=center+(u[j,:k]*s[:k])@v[:k]
        for label,y in [('Reconstruction',fit),('Residual',matrix[j]-fit)]:
            views.append(view(f'Batch {i} · {k} component(s) · {label}','Aligned sample',label+' (°C)',[(t,val,phase_names[t//31]) for t,val in enumerate(y)]))
for k in [1,2,3]:
    scores=(u[:,:k]**2).sum(1)*(len(allids)-1)
    monitor.append(view(f'{k} retained component(s)','Batch ID','Score distance T²',zip(allids,scores),'scatter'))
dryer('shape','Reconstruct a temperature trajectory','Teaching calculation on the aligned dryer records. PCA on 93 common temperature positions approximates a functional decomposition. Switch the number of shapes and examine the residual at each phase position.',views)
dryer('monitor','Inspect departures from the common trajectory','Teaching calculation using centred aligned temperature curves. T² sums squared component scores divided by their sample variances. All displayed runs form the reference population. No release limit is assumed.',monitor)
views=[]
for i in ids[:3]:
    rs=runs[i]
    for tag in [temp,sp,level]:
        views.append(view(f'Batch {i} · {tag}','Elapsed time (min)',tag,[(minutes(r['Batch time [h:min]']),r[tag],f"{r['TS']} · {r['Phase']} · final solvent {r[quality]}%") for r in rs]))
dryer('events','Join a historian record to its batch','Each table row links a sensor reading to its timestamp, batch phase and final assay. The same assay is attached to many readings but represents one laboratory outcome per run.',views)
dryer('tracking','Inspect temperature tracking error','For each timestamp with both signals present, subtract measured dryer temperature from its recorded setpoint. Compare the error across recipe phases and runs.',[
    view(f'Batch {i}','Elapsed time (min)','Setpoint minus measured (°C)',[(minutes(r['Batch time [h:min]']),float(r[sp])-float(r[temp]),r['Phase']) for r in runs[i] if r[sp] and r[temp]]) for i in ids])
def warppath(a,b,w):
    n=len(a)
    cost=np.full((n+1,n+1),np.inf);cost[0,0]=0
    parent={}
    for i in range(1,n+1):
        for j in range(max(1,i-w),min(n,i+w)+1):
            prev=min([(i-1,j-1),(i-1,j),(i,j-1)],key=lambda p:cost[p])
            cost[i,j]=cost[prev]+np.linalg.norm(a[i-1]-b[j-1])
            parent[i,j]=prev
    out=[];p=(n,n)
    while p!=(0,0):
        out.append((p[0]-1,p[1]-1));p=parent[p]
    return out[::-1]
views=[]
for i in [12,34]:
    for tags in [[temp],[temp,level]]:
        def resample(i):
            cols=[]
            for tag in tags:
                t,y,_=zip(*readings(i,tag))
                cols.append(np.interp(np.linspace(t[0],t[-1],61),t,y))
            return np.array(cols).T
        a,b=resample(1),resample(i);scale=np.vstack((a,b)).std(0)
        for w in [0,5,15]:
            pairs=warppath(a/scale,b/scale,w)
            views.append(view(f'Batch {i} · {len(tags)} sensor(s) · window {w}','Reference position (batch 1)',f'Matched position (batch {i})',pairs))
dryer('warp','Inspect the optimal time-matching path','Batch 1 is the reference. Each run is resampled to 61 elapsed-time positions. DTW accumulates Euclidean distances after scaling each tag by its pooled standard deviation. Choose temperature alone or temperature plus tank level. A diagonal path matches equal positions.',views)
# A frozen linear soft sensor makes the held-out residuals and split explicit.
valid=[r for r in review_tower if all(isinstance(r[k],(int,float)) for k in ['Temp1','FlowC1','yield'])]
X=np.array([[1,r['Temp1'],r['FlowC1']] for r in valid]);y=np.array([r['yield'] for r in valid])
cut=int(len(y)*.7);coeff=np.linalg.lstsq(X[:cut],y[:cut],rcond=None)[0];pred=X@coeff;soft_coef=coeff.copy()
views=[]
for label,values in [('Observed yield',y),('Linear prediction',pred),('Observed minus predicted',y-pred)]:
    views.append(view(label,'Chronological complete-record index','Percentage points' if 'minus' in label else 'Yield (%)',[(i+1,values[i],str(valid[i]['Date'])[:10]+' · '+('training' if i<cut else 'held out')) for i in range(len(y))]))
save('soft','Test a soft sensor on later records','Teaching fit to the review workbook. An intercept, Temp1 and FlowC1 are fitted by least squares on the first 70% of complete records in date order. The remaining records are held out. The response is the constructed yield.',url(P,tower),views)
rng=np.random.default_rng(42);boot=[]
for _ in range(200):
    ix=rng.integers(0,cut,cut);boot.append(X@np.linalg.lstsq(X[ix],y[ix],rcond=None)[0])
save('uncertain','How sensitive is the fitted yield to the training rows?','Teaching sensitivity calculation using 200 row-bootstrap refits of the two-tag linear predictor, seed 42. The displayed percentiles describe fitted-mean variation. Independent row resampling omits temporal dependence and measurement uncertainty.',url(P,tower),[
    view(f'{p}th percentile','Held-out observation','Predicted yield (%)',[(i+1,val,str(valid[cut+i]['Date'])[:10]) for i,val in enumerate(np.percentile(boot,p,axis=0)[cut:])]) for p in [5,50,95]])
# Closed-form step of SimpleModel with U2 fixed at zero. Terminal objective y2.
rlsource=url(RL,'src/models/ode.py')
dt=.05
actions=np.array([0.,.5,1.,2.,3.,4.,5.])
def step(u,a=.5):
    decay=u+a*u*u
    f=math.exp(-dt*decay)
    return f,(1-f)*u/decay if decay else 0
def backward(horizon):
    future=0;policy=[];values=[]
    for _ in range(horizon):
        q=[g+f*future for f,g in map(step,actions)]
        idx=int(np.argmax(q));future=q[idx]
        policy.append(actions[idx]);values.append(future)
    return policy[::-1],values
def simulate(policy,alpha=.5):
    state,product=1.,0.;out=[(0,state,product)]
    for j,uval in enumerate(policy):
        f,g=step(uval,alpha);product+=g*state;state*=f
        out.append(((j+1)*dt,state,product))
    return np.array(out)
def rl(key,title,method,views):
    save(key,title,'Teaching simulation of the study repository’s SimpleModel. Initial state (1, 0), U2 = 0, α = 0.5 and β = 1. '+method,rlsource,views)
views=[]
for action in [.5,1,2,4]:
    curve=simulate([action]*20)
    for col,name in [(1,'State y1'),(2,'Product y2')]:
        views.append(view(f'U1 = {action} · {name}','Normalised time',name,curve[:,[0,col]]))
rl('response','Follow the state after changing the control','A fixed U1 is applied over the unit time interval. The curves use the exact solution over each step. Compare both intermediate state and terminal product.',views)
values=backward(20)[1]
rl('bellman','Work backwards from a terminal reward','At each of 20 intervals choose U1 from {0, 0.5, 1, 2, 3, 4, 5}. Backward recursion maximises terminal product. Each curve shows the value of committing to one action first and then following the optimum, per unit of current y1.',[
    view(f'First action {u:g}','Intervals remaining','Attainable additional y2',[(j+1,step(u)[1]+step(u)[0]*([0]+values)[j]) for j in range(20)]) for u in actions])
views=[]
for h in [1,5,20]:
    policy=[backward(min(h,20-j))[0][0] for j in range(20)]
    curve=simulate(policy)
    views.append(view(f'Horizon {h} · product','Normalised time','Product y2',curve[:,[0,2]]))
    views.append(view(f'Horizon {h} · actions','Control interval','Chosen U1',enumerate(policy,1),'scatter'))
rl('planning','Change the planning horizon','A discrete-action controller replans at each interval by maximising predicted terminal y2 over the selected horizon. This reduced calculation demonstrates receding-horizon planning. It does not reproduce the study’s trained RL or nonlinear MPC trajectories.',views)
views=[]
for a in [.25,.5,.75]:
    controls=np.linspace(0,5,51)
    rewards=[simulate([u]*20,a)[-1,2] for u in controls]
    views.append(view(f'α = {a} · return','Constant-policy parameter U1','Terminal product y2',zip(controls,rewards)))
    views.append(view(f'α = {a} · slope','Constant-policy parameter U1','Change in return per unit U1',zip(controls,np.gradient(rewards,controls))))
rl('policy','Explore a family of control policies','Here the policy chooses one constant U1 for the entire run. The slope of its terminal return is a finite-difference policy gradient. Compare the nominal response with two explicit α perturbations. These curves are new calculations.',views)
views=[]
for order in [[1,12,34],[34,12,1],[12,1,34]]:
    t=0;out=[]
    for i in order:
        duration=minutes(runs[i][0]['Total batch duration'])
        t+=duration;out.append((f'Batch {i}',t,f'Occupies unit for {duration} min'))
    views.append(view(' → '.join(map(str,order)),'Single-vessel sequence','Completion time (min)',out,'bar'))
dryer('schedule','Schedule three recorded dryer runs','Teaching schedule using observed durations. A single vessel processes the three runs without overlap, idle time or cleaning. Change their order to see which jobs finish sooner. The simplified scenario assumes equal availability at time zero.',views)
views=[]
for order_day in [0,2,4]:
    stock=100;points=[]
    for day in range(9):
        arrival=40 if day==order_day+3 else 0
        available=stock+arrival;lost=max(0,20-available);stock=max(0,available-20)
        points.append((day,stock,f'Received {arrival}, unfilled demand {lost}'))
    views.append(view(f'Order on day {order_day}','Day','Ending stock (units)',points))
save('inventory','Move a replenishment order through time','One-stage teaching adaptation of the OR-Gym benchmark cited in the review. Retailer stock starts at 100 and delivery takes three periods. Demand is fixed at the benchmark mean of 20 rather than sampled; one illustrative order of 40 is allowed. Unfilled demand is lost.',url(OR,'or_gym/envs/supply_chain/inventory_management.py'),views)
# Refit a baseline and then fit its residuals using a second measured tag.
baseline=np.linalg.lstsq(X[:cut,:2],y[:cut],rcond=None)[0];base=X[:,:2]@baseline
adjust=np.linalg.lstsq(X[:cut,[0,2]],(y-base)[:cut],rcond=None)[0]
corrected=base+X[:,[0,2]]@adjust
save('discrepancy','Fit a correction to a baseline','A Temp1-only baseline is fitted on the first 70% of complete observations. A second regression fits the training residuals against FlowC1. Inspect both on the same held-out dates. Both fits are teaching calculations.',url(P,tower),[
    view(label,'Held-out date index','Observed minus predicted yield (points)',[(j+1,y[i]-a[i],str(valid[i]['Date'])[:10]) for j,i in enumerate(range(cut,len(y)))]) for label,a in [('Baseline residual',base),('After flow correction',corrected)]])
# Quantify support in operating space rather than suggesting unvalidated plant settings.
for key in ['support','effect']:
    views=[]
    for col,name in [(1,'Temp1'),(2,'FlowC1')]:
        unit = '°C' if col == 1 else 'std m³/h'
        bins=np.array_split(np.argsort(X[:,col]),8)
        for label,metric in [('Mean',np.mean),('Minimum',np.min),('Maximum',np.max)]:
            views.append(view(f'{name} · {label.lower()} yield',f'Median {name} in bin ({unit})','Constructed yield (%)',[(np.median(X[ix,col]),metric(y[ix]),f'{len(ix)} records · {name} range {X[ix,col].min():.2f}–{X[ix,col].max():.2f} {unit}') for ix in bins]))
    save(key,'Inspect the observed operating window','Complete distillation records are divided into eight equal-count groups after sorting by the selected tag. Minima, maxima and means describe observed constructed yields. Other tags vary within each group. No economic optimum or causal effect is estimated.',url(P,tower),views)
# Fit the next dryer temperature on separate runs, then compare free and one-step prediction.
training=[]
for i in range(1,31):
    for a,b in zip(runs[i],runs[i][1:]):
        if a[temp] and a[sp] and b[temp]:
            training.append([1,float(a[temp]),float(a[sp]),float(b[temp])])
train=np.array(training);coef=np.linalg.lstsq(train[:,:3],train[:,3],rcond=None)[0]
views=[]
for i in [34,50]:
    observed=[];one=[];roll=[];state=None
    for a,b in zip(runs[i],runs[i][1:]):
        if not (a[temp] and a[sp] and b[temp]):
            state=None;continue
        if state is None:state=float(a[temp])
        state=float(np.dot([1,state,float(a[sp])],coef))
        t=minutes(b['Batch time [h:min]'])
        observed.append((t,float(b[temp])));one.append((t,np.dot([1,float(a[temp]),float(a[sp])],coef)));roll.append((t,state))
    for label,series in [('Observations',observed),('One-step prediction',one),('Recursive prediction',roll)]:
        views.append(view(f'Batch {i} · {label}','Elapsed time (min)','Dryer temperature (°C)',series))
dryer('identify','Roll a learned temperature model forward','A linear next-step model uses current dryer temperature and setpoint, fitted on batches 1–30. Batches 34 and 50 are held out. The recursive mode uses its own previous prediction and the recorded setpoint, restarting after a missing pair. This validates a predictor, not a closed-loop controller.',views)
# Recalculate a principal-component projection from the same raw process archive.
tep='02_unsupervised/02_TEP/Tennesse MDMSPC - PCA - Eastman Chemical.xlsx'
teprows=list(rows(N,tep));scores=Z@tep_axes.T
save('projection','Locate a process transition in sensor space','The first two PCA scores come from the standardised Tennessee Eastman measurements and added random input. Each dot is every eighth source row in the selected recorded period. Both periods use the same fitted axes.',url(N,tep),[
    view(group,'PC1 score','PC2 score',[(scores[j,0],scores[j,1],f'Row {j+1}') for j,r in enumerate(teprows) if j%8==0 and r['type']==group],'scatter') for group in dict.fromkeys(r['type'] for r in teprows)])

# Explanations use the fitted linear model itself and a specified baseline.
reference=X[:cut,1:].mean(0)
contribution=(X[:,1:]-reference)*soft_coef[1:]
save('explain','Explain one predicted yield','For the two-tag linear predictor, subtract each input’s training mean and multiply by its fitted coefficient. Contributions add to the prediction minus the mean training prediction. The sign describes model behaviour, not a causal effect.',url(P,tower),[
    view(str(valid[i]['Date'])[:10],'Input (1 = Temp1, 2 = FlowC1)','Contribution (percentage points)',[(j+1,val,tag) for j,(tag,val) in enumerate(zip(['Temp1','FlowC1'],contribution[i]))],'scatter') for i in [cut,cut+10,cut+20]])
views=[]
for i in [34,50]:
    for k in [.1,.3,.5]:
        paired=[(r[sp],r[temp],r['Phase']) for r in runs[i] if r[sp] and r[temp]]
        for label in ['Previous setting','Candidate next setting']:
            pts=[(j,float(a)+(k*(float(a)-float(b)) if label.startswith('Candidate') else 0),phase) for j,(a,b,phase) in enumerate(paired)]
            views.append(view(f'Batch {i} · gain {k} · {label}','Complete sample index','Temperature setpoint (°C)',pts))
dryer('iteration','Build a candidate update for a repeated run','A teaching update adds a fraction of the previous run’s temperature tracking error to its setpoint at each matching sample. The candidate is a calculation only. Future response, input limits and run-to-run repeatability require independent evaluation.',views)
# Temperature predictions from a lumped energy-balance approximation.
jacket='Jacket Temp PV  [degC]'
training=[]
for i in range(1,31):
    for a,b in zip(runs[i],runs[i][1:]):
        if all([a[temp],a[jacket],b[temp]]):
            training.append((float(a[jacket])-float(a[temp]),float(b[temp])-float(a[temp])))
delta,change=np.array(training).T;factor=delta@change/(delta@delta)
views=[]
for i in [34,50]:
    pairs=[(a,b) for a,b in zip(runs[i],runs[i][1:]) if all([a[temp],a[jacket],b[temp]])]
    for label in ['Predicted temperature change','Observed change','Residual']:
        pts=[]
        for a,b in pairs:
            predicted=factor*(float(a[jacket])-float(a[temp])); obs=float(b[temp])-float(a[temp])
            pts.append((minutes(b['Batch time [h:min]']),{'Predicted temperature change':predicted,'Observed change':obs,'Residual':obs-predicted}[label],b['Phase']))
        views.append(view(f'Batch {i} · {label}','Elapsed time (min)','Temperature change (°C per sample)',pts))
dryer('thermal','Monitor a heat-transfer baseline','The model makes the next change in dryer temperature proportional to jacket minus dryer temperature. One coefficient is fitted on batches 1–30. Evaporation, changing charge and other heat flows are omitted. Inspect held-out residuals by phase.',views)
# Replanning in a small identified model; use only historical setpoints as candidates.
history=train[:,2]
choices=np.quantile(history,[.1,.5,.9])
views=[]
for horizon in [1,3,6]:
    i=34; rs=[r for r in runs[i] if r[temp] and r[sp]]
    state=float(rs[0][temp]); target=float(np.median([float(r[temp]) for r in rs])); predicted=[];actions_taken=[]
    for j in range(25):
        def rollout_error(action):
            simulated=state;cost=0
            for _ in range(horizon):
                simulated=float(np.dot([1,simulated,action],coef))
                cost+=(simulated-target)**2
            return cost
        act=min(choices,key=rollout_error)
        state=float(np.dot([1,state,act],coef));predicted.append((j+1,state));actions_taken.append((j+1,act))
    for label,pts in [('Simulated temperature',predicted),('Chosen setpoint',actions_taken)]:
        views.append(view(f'Horizon {horizon} · {label}','Simulated step',label+' (°C)',pts))
dryer('learned-mpc','Replan with a learned dryer model','Teaching rollout of the fitted one-step model from batches 1–30. Start at the first complete temperature in batch 34 and track its median temperature. Each step compares three constant plans from historical setpoint quantiles, minimises cumulative squared tracking error and applies the first move. All subsequent temperatures are simulated.',views)
# Independent implementation of a tabular time-indexed Q policy for the restricted model.
rng=np.random.default_rng(42);Q=np.zeros((21,len(actions)))
for episode in range(3500):
    for t in range(20):
        j=int(rng.integers(len(actions)));f,g=step(actions[j])
        Q[t,j]+=.15*(g+f*Q[t+1].max()-Q[t,j])
views=[]
for label,policy in [('Learned action values',actions[np.argmax(Q[:-1],axis=1)]),
                     ('Five-step planner',[backward(min(5,20-j))[0][0] for j in range(20)])]:
    curve=simulate(policy)
    views.append(view(label+' · product','Normalised time','Product y2',curve[:,[0,2]]))
    views.append(view(label+' · action','Control interval','Chosen U1',enumerate(policy,1),'scatter'))
rl('compare','Compare a learned policy with a rolling planner','Both use the same seven actions, equations and terminal-product objective. The teaching Q policy learns per-unit-y1 action values from 3,500 random-action sweeps (seed 42). The planner looks ahead five steps. Compare actions and product. These are new deterministic examples, separate from the review’s uncertain RL–NMPC benchmark.',views)

notebook='code/python-only/Dryer_dataset_Imanol_et_al_2022_code.ipynb'
dryerbook=json.loads(subprocess.check_output(['git','-C',DATA/'predictor-explainer','show',PINS[P]+':'+notebook]))
tables=[''.join(output.get('data',{}).get('text/plain',[])) for cell in dryerbook['cells'] for output in cell.get('outputs',[])]
screen=next(t for t in tables if t.strip().startswith('normalized_gain_importance'))
ranking=[(label.strip().replace('Deagglome...', 'Deagglomerate'),float(value)*100) for line in screen.splitlines()[1:] if line.strip() for label,value in [line.rsplit(None,1)]]
save('screen','Inspect the batch-screening model','These are the notebook’s normalised gain importances, expressed as percentages. The model screened 254 features and returned a mean five-fold R² of −0.087. The ranks suggest relationships to investigate, while held-out performance gives little support for predicting new assays.',url(P,notebook),[
    view(label,'Phase statistic','Gain importance (%)',subset,'bar') for label,subset in [('Six highest-ranked features',ranking[:6]),('Next six features',ranking[6:12])]])
formats=[t for t in tables if 'Hotelling_T2' in t and 'SPE' in t]
fpc_scores=[(int(i),float(t),float(spe)) for _,i,t,spe in [line.split() for line in formats[-1].splitlines()[1:]]]
save('batch-scores','Inspect the published workflow’s batch diagnostics','The repository notebook lists the ten largest Hotelling T² scores for the combined tank-level and dryer-temperature functional analysis. Compare distance within the retained score space with squared prediction error (SPE). Both views show the same ten batches.',url(P,notebook),[
    view(name,'Batch ID',name,[(i,row[col]) for row in fpc_scores for i in [row[0]]],'scatter') for col,name in [(1,'Hotelling T²'),(2,'SPE')]])
ratios=next(t for t in tables if 'tank_level_variance_ratio' in t)
components=[line.split() for line in ratios.splitlines()[1:]]
save('fpca','Compare the shape components of two sensors','The archived functional PCA output reports the fraction of variance explained by each of the first three shapes. Compare the dominant shape of tank level with the more distributed variation in dryer temperature.',url(P,notebook),[
    view(name,'Component','Variance explained (%)',[(r[1],100*float(r[col])) for r in components],'bar') for col,name in [(2,'Tank level'),(3,'Dryer temperature')]])

destination=ROOT/'scripts/figure_data'
destination.mkdir(exist_ok=True)
for key,record in catalog.items():
    (destination/(key+'.json')).write_text(json.dumps(record,ensure_ascii=False,separators=(',',':'),allow_nan=False))
print(f'Prepared {len(catalog)} data-backed figures.')
