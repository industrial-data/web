"""Two-minute article films. Inputs are the same pinned extracts used in the lessons."""
from html import escape
from figure_links import source_anchors
import json
from pathlib import Path
from statistics import mean, stdev
from column_units import SPLITS, celsius, gas_flow

SCENE_SECONDS = 10
PAPER_LINKS = {
    'review': 'https://doi.org/10.1039/D1RE00541C',
    'batch': 'https://arxiv.org/abs/2209.09660',
    'noise': 'https://doi.org/10.1016/j.dche.2026.100290',
}

DATA = Path(__file__).parent / 'figure_data'


def series(key, index, label, keep=None):
    data = json.loads((DATA / (key + '.json')).read_text())
    points = data['views'][index]['points']
    if keep:
        points = [p for p in points if keep(p)]
    return dict(name=label, points=[p[:2] for p in points])


def scene(title, section, first, second, kind, axis='', series_list=None, **options):
    return dict(title=title, section=section, captions=[first, second] if second else [first], kind=kind,
                axis=axis, series=series_list or [], **options)


def source(key):
    return json.loads((DATA / (key + '.json')).read_text())['source']


def neural_noise_spans():
    views = json.loads((DATA/'penalty.json').read_text())['views']
    return [dict(view['points'])['Random Normal Noise'] for view in views]


def noise_story():
    film_data = json.loads((DATA/'noise-film.json').read_text())
    supervised = json.loads((DATA/'noise-supervised-film.json').read_text())
    # Original profile coordinates are stored in the digitised source's units.
    domains = supervised['profiler']['domains']
    domains[1] = [round(gas_flow(v), 5) for v in domains[1]]
    domains[2] = [round(celsius(v), 5) for v in domains[2]]
    authors = ['Mattia Vallerio', 'Antonio del Rio Chanona', 'Francisco J. Navarro-Brull']
    mixture = json.loads((DATA/'density.json').read_text())
    oil, noise = [v['points'] for v in mixture['views']]
    samples = []
    for (fraction,density,run), (random,other_density,other_run) in zip(oil,noise):
        if (run,density) != (other_run,other_density):
            raise ValueError('Mixture measurements must refer to the same sample.')
        samples.append([fraction,density,random])
    pca, design, bayes = (film_data[key] for key in ('pca','rsm','bayes'))
    tags = ('Temp1', 'FlowC1', 'Random Normal Noise')
    forest = series('importance', 0, 'Original yield', lambda p: p[0] in tags)
    shuffled = series('importance', 3, 'Shuffled yield', lambda p: p[0] in tags)
    spans = neural_noise_spans()
    return [
        scene('A reference signal for three engineering decisions', '1',
              'All you need is noise — from feature selection to explainable industrial AI. What can a fake sensor tell an engineer?',
              None, 'noiseCover', titleLines=['All you need is noise', '— from feature selection', 'to explainable industrial AI'],
              authors=authors, reference=[float(row[0]) for row in series('noise-tower',3,'')['points'][:48]],
              coverLink=PAPER_LINKS['noise'], coverLinkLabel='DOI 10.1016/j.dche.2026.100290',
              description=', '.join(authors) + '. Digital Chemical Engineering (2026). DOI 10.1016/j.dche.2026.100290.',
              sources=['../papers/noise.pdf#page=1']),
        scene('Supervised learning · Which tags explain yield?', '2.1',
              'Add an independent random column beside the temperature and flow readings.',
              'Fit a forest to constructed column yield. Both sensors outrank noise.',
              'bars', 'Forest importance (%)', [forest], sources=[source('importance')]),
        scene('What if yield and sensors no longer match?', '2.3',
              'Shuffle yield across records. That breaks its link to the sensors.',
              'Now noise outranks both. A ranking alone can send engineers chasing chance.',
              'bars', 'Forest importance (%)', [forest, shuffled], sources=[source('importance')]),
        scene('Stop splitting when the tree uses noise', '2.3',
              'The full yield tree splits forty times. The twelfth split uses noise.',
              'Stop just before it. The eleven remaining splits all use process measurements.',
              'prunedTree', splits=supervised['tree']['splits'], noiseFeature=supervised['tree']['noiseFeature'],
              description='Both diagrams show the same tree fitted to the repository’s distillation data. The first 11 splits use temperature, flow or pressure change. The 12th uses the synthetic input. Pruning removes that split and every split fitted after it, wherever it occurs in the tree.',
              sources=[supervised['tree']['source'], '../papers/noise.pdf#page=5']),
        scene('Two neural networks see the same four inputs', '2.4',
              'Both networks see three process signals and the same fake sensor.',
              'Compare two hidden layers of five neurons with one layer of three.',
              'networkPair', spans=spans, sources=[source('penalty'), '../papers/noise.pdf#page=6']),
        scene('How much can noise move predicted yield?', '2.4',
              'Hold the sensors fixed. The larger network predicts lower yield as noise rises.',
              'That slope reveals overfitting. The compact network barely responds to noise.',
              'responseProfiles', **supervised['profiler'],
              description='Each profile varies one input while the others stay fixed. For the noise sweep, both published models use FlowC1 at 300, Temp1 at 135 and pressure change at zero. The noise panel enlarges the yield scale so the slopes are easy to compare. Curves digitized from the published profiles by Vallerio, del Rio Chanona and Navarro-Brull (CC BY 4.0). The preceding scene reports averaged noise spans from the repository refits.',
              sources=['../papers/noise.pdf#page=6']),
        scene('Oil fraction, density and a noise reference', '3.2',
              'Moving on to monitoring, consider oil fraction and density in fifty-one samples.',
              'Oil-rich samples tend to be less dense. Add an independent noise column.',
              'mixture', samples=samples,
              description='The three traces follow the same 51 samples. Each dot on the right pairs density with oil fraction. Samples 36 and 51 are highlighted in both views.',
              sources=[mixture['source']]),
        scene('How many principal components should we keep?', '3.4',
              'The first principal component captures the link between oil fraction and density.',
              'Noise dominates the second. Stop before it and keep one component here.',
              'pcaResult', series_list=[series('density-load',i,f'PC{i+1}') for i in range(3)],
              variance=pca['variance'],
              description='Absolute loadings show how strongly each variable relates to each component. PC1 explains 53.9% of variance. PC2 explains another 34.3%, but its noise loading is 0.989. The noise-based stopping rule retains PC1.',
              sources=[pca['source']]),
        scene('Why can chance look important in a small design?', '4.2',
              'Lastly, for experimental design, where data are scarce, consider these sixteen trials.',
              'With so little data, even an independent noise column can look important.',
              'rsmPlan', sites=design['sites'],
              description='The I-optimal response-surface design has 16 trials. Labels count trials at each projected X2–X1 location. The colours on the second map interpolate the scaled Rosenbrock responses between sampled locations.',
              sources=[design['planSource']]),
        scene('Repeat the analysis with fresh noise', '4.2',
              'Keep the trials. Draw fresh noise and refit the forest a thousand times.',
              'Factor two beats noise in ninety-four percent of fits. Factor one overlaps it.',
              'rsmRefits', distributions=design['distributions'], refits=design['refits'], wins=design['wins'],
              description='Each distribution summarises the contribution of one input across 1,000 forest refits of the same 16 RSM trials. X2 exceeds its paired noise reference in 940 refits. X1 overlaps the noise distribution. X3 is inert by construction.',
              sources=[design['refitSource']]),
        scene('Bayesian optimization chooses the next trial', '4.3',
              'This also applies to Bayesian optimization. Here we start with nine trials.',
              'It tests the settings most likely to improve on the best response so far.',
              'bayesSearch', records=[row[:5] for row in bayes['rows']],
              description='One 100-trial Rosenbrock simulation using probability of improvement, with nine initial trials. The traces and map advance together. Each map point shows tested X1 and X2 settings. Colour marks trial order and the ring marks the best response observed so far.',
              sources=[bayes['source']]),
        scene('Which settings could an engineer hold fixed?', '4.4',
              'A long length scale means little effect. Consider fixing factors that behave like noise.',
              'Read more in the paper using the links below.',
              'bayesLengths', records=[[r[0],r[3],*r[5:]] for r in bayes['rows']],
              description='In the same search, X3 continues to vary even after its fitted length scale reaches the upper bound of 10. A length scale as long as the known dummy’s suggests a candidate to hold fixed in future trials.',
              sources=[bayes['source'],'../papers/noise.pdf#page=12']),
    ]


def batch_story():
    examples = []
    for batch, index in [(1, 0), (12, 3), (34, 6)]:
        def avg(phase):
            return dict(series('finger', index+phase, '')['points'])['Mean']
        assay = series('quality', 0, '', lambda p: p[2] == f'Batch {batch}')['points'][0][1]
        examples.append([str(batch), f'{avg(0):.1f}', f'{avg(1):.1f}', f'{assay:.2f}'])
    aligned = [series('align', i, label) for i, label in [(1,'Batch 1'), (5,'Batch 12')]]
    for trace in aligned:
        trace['points'] = [[1 + int(pos)//31 + (int(pos)%31)/30, value] for pos, value in trace['points']]
    durations = [dict(name=f'Batch {batch}', points=[
        [phase, dict(series('duration', index, '')['points'])[batch]]
        for index, phase in enumerate(['Break-up','Heat','Cool'])]) for batch in (1,12)]
    # Use the recorded phase changes instead of inferring them from temperature.
    raw = json.loads((DATA/'align.json').read_text())['views']
    clock = []
    for i, batch in [(0, 1), (4, 12)]:
        points = raw[i]['points']
        boundaries = [x for j, (x, _, phase) in enumerate(points) if j and phase != points[j-1][2]]
        clock.append(dict(**series('align', i, f'Batch {batch}'), transitions=boundaries))
    contributions = [['Heat · torque CV',14.20], ['Break-up · speed SD',4.83],
                     ['Break-up · mean torque',4.44], ['Break-up · noise range',1.58]]
    assays = json.loads((DATA/'quality.json').read_text())['views'][0]['points']
    authors = ['Imanol Arzac-Garmendia', 'Mattia Vallerio', 'Carlos Perez-Galvan', 'Francisco J. Navarro-Brull']
    return [
        scene('Why does solvent remain after drying?', '2.1',
              'Industrial Data Science for Batch Manufacturing Processes.',
              'This chapter takes the review’s yield investigation into a dryer, where residual solvent matters.',
              'batchCover', titleLines=['Industrial Data Science', 'for Batch Manufacturing', 'Processes'],
              authors=authors, coverLink=PAPER_LINKS['batch'], description=', '.join(authors) + '.',
              series_list=[series('events', 2, 'Batch 1 tank level')], sources=['../papers/batch.pdf#page=1',source('events')]),
        scene('One solvent assay per finished batch', '2.1',
              'Each dot is one finished batch. The lab measures how much solvent remains.',
              'The engineer has many sensor readings, but only one solvent result per run.',
              'scatter', 'Residual solvent (%)', [dict(name='Final lab assay', points=[
                  [int(label.split()[-1]), y] for _, y, label in assays])],
              xlabel='Batch number', sources=[source('quality')]),
        scene('A minute on the clock can mean different things', '2.2',
              'These dryer runs differ in duration by forty-nine minutes.',
              'At the same minute, one batch can be heating while another is cooling.',
              'lines', 'Dryer temperature (°C)', clock,
              xlabel='Elapsed minutes', sources=[source('align')]),
        scene('Compare equal progress within each phase', 'A.2.2',
              'Use the recorded phase changes to line up cake break-up, heating and cooling.',
              'Halfway through heating now means the same phase position in both runs.',
              'lines', 'Dryer temperature (°C)', aligned, clock=clock, xlabel='Aligned phase index',
              boundaries=[2,3], phases=['Break up cake','Heat','Cool'], sources=[source('align')]),
        scene('Keep actual minutes alongside aligned progress', '2.2',
              'Alignment makes shapes comparable, but a long heating phase can still matter.',
              'Keep its duration as a separate variable when investigating residual solvent.',
              'bars', 'Phase duration (minutes)', durations, sources=[source('duration')]),
        scene('Pair sensor summaries with the final assay', '2.3.1',
              'For each phase, calculate a sensor’s mean, spread or peak.',
              'Pair those summaries with the solvent assay. Each row is one batch.',
              'table', columns=['Batch','Break-up mean','Heating mean','Final solvent'],
              units=['ID','temperature (°C)','temperature (°C)','assay (%)'], rows=examples,
              sources=[source('finger')]),
        scene('Rank sensor and phase together', '3.1.1',
              'Train a random forest to explain residual solvent. Include a random noise tag.',
              'Relative variation in agitator torque during heating leads the published ranking.',
              'bars', 'Forest contribution (%)', [dict(name='Selected summaries', points=contributions)],
              longLabels=True, note='CV = standard deviation / mean     ·     SD = standard deviation',
              sources=['../papers/batch.pdf#page=14']),
        scene('Turn the torque ranking into a plant question', '3.1',
              'Plot heating torque variation against the solvent assay for each batch.',
              'The spread matters. Inspect loading and agitation before changing the recipe.',
              'scatter', 'Residual solvent (%)', [series('torque-solvent',0,'71 dryer batches')],
              xlabel='Heating torque CV (%)', sources=[source('torque-solvent')]),
        scene('Inspect what a phase average can hide', '3.2',
              'We’ve investigated solvent content. Now we monitor batches for unusual behaviour.',
              'Overlay aligned curves to see when heating or cooling begins to diverge.',
              'lines', 'Dryer temperature (°C)', [aligned[0], dict(name='Batch 34', points=[
                  [1+int(x)//31+(int(x)%31)/30, y] for x,y in series('align',9,'')['points']])],
              xlabel='Aligned phase index', boundaries=[2,3], phases=['Break up cake','Heat','Cool'],
              sources=[source('align')]),
        scene('Summarise the shapes of whole curves', '2.3.2',
              'Functional principal component analysis finds recurring shapes in those aligned curves.',
              'One shape captures most tank-level variation. Dryer temperature takes more than one.',
              'bars', 'Variance explained (%)', [series('fpca',0,'Tank level'),series('fpca',1,'Dryer temperature')],
              limit=100, sources=[source('fpca')]),
        scene('Trace a monitoring flag back to the batch', '3.2.2',
              'Tank level and temperature give batch thirty-four the largest combined score distance.',
              'Inspect its curves, then check its measured solvent content of four point three percent.',
              'shapeMonitor', assay=examples[-1][-1], series_list=[
                  series('batch-scores',0,'Combined score distance'),
                  series('align',1,'Batch 1'),series('align',9,'Batch 34')],
              sources=[source('batch-scores'),source('align')]),
        scene('Investigate a solvent result phase by phase', '3.1',
              'Use the assay to diagnose solvent variation and aligned curves to spot unusual runs.',
              'Read more in the chapter using the links below.',
              'recap', examples=[[[int(label.split()[-1]), y] for _, y, label in assays],
                                 series('torque-solvent',0,'')['points'], aligned[0]['points']],
              steps=[['Quality measurement','Pair one final solvent assay with each run'],
                              ['Diagnosis','Investigate agitator torque during heating'],
                              ['Monitoring','Inspect the phase that produced a shape alert']],
              sources=['../papers/batch.pdf#page=14', source('batch-scores')]),
    ]


def engineering_examples():
    # Figure 2 of the review, evaluated at one illustrative Prandtl number.
    reynolds = [200 + 100*i for i in range(99)]
    curves = [[[re, round(c*re**a*5**b, 3)] for re in reynolds]
              for c, a, b in [(0.89, 0.48, 0.4), (0.75, 0.5, 0.33)]]
    feed = json.loads((DATA/'tep-trace.json').read_text())
    points = feed['views'][0]['points']
    historical = [v for _, v, period in points if period == 'historic']
    center, sd = mean(historical), stdev(historical)
    signal = [[row, round((v-center)/sd, 3)] for row, v, _ in points[:160]]
    search = json.loads((DATA/'noise-film.json').read_text())['bayes']
    return dict(curves=curves, signal=signal, trials=[r[:5] for r in search['rows']],
                exampleSources=['../papers/review.pdf#page=25', feed['source'], search['source']])


def review_story():
    column = json.loads((DATA/'noise-tower.json').read_text())
    temperature, flow = [v['points'] for v in column['views'][:2]]
    rows = []
    for (t, y, day), (f, other_y, other_day) in zip(temperature, flow):
        if (day, y) != (other_day, other_y):
            raise ValueError('Column tags and yield must share the same sampling date.')
        rows.append([f, t, y])
    splits = SPLITS
    groups = [[] for _ in range(4)]
    for f, t, y in rows:
        leaf = 0 if t >= splits[0] else 1 if f < splits[1] else 2 if f < splits[2] else 3
        groups[leaf].append(y)
    leaves = [dict(count=len(group), value=round(mean(group), 5)) for group in groups]
    fit = json.loads((DATA/'review-network.json').read_text())
    paper = '../papers/review.pdf#page=6'
    publication_title = 'Industrial data science – a review of machine learning applications for chemical and process industries'
    authors = ['Max Mowbray', 'Mattia Vallerio', 'Carlos Perez-Galvan', 'Dongda Zhang',
               'Antonio Del Rio Chanona', 'Francisco J. Navarro-Brull']
    citation = ', '.join(authors) + '. Reaction Chemistry & Engineering (2022). DOI 10.1039/D1RE00541C.'
    return [
        scene('Industrial data science', '1',
              publication_title + '. Which sensor readings explain changes in yield?',
              None, 'reviewCover', titleLines=['Industrial data science', '– a review of machine learning',
                  'applications for chemical and', 'process industries'],
              authors=authors, doi='10.1039/D1RE00541C', description=citation,
              sources=['../papers/review.pdf#page=1']),
        scene('Three familiar engineering problems', '2',
              'Engineers have long fitted heat-transfer correlations and monitored control charts.',
              'In active learning, the last result guides the next trial.',
              'engineering', **engineering_examples(),
              description='Regression fits an output such as a heat-transfer coefficient. Monitoring detects departures from a baseline. Active learning chooses a new trial using previous results.',
              sources=['../papers/review.pdf#page=3','../papers/review.pdf#page=4']),
        scene('Yield varies from sample to sample', '3.1',
              'Each date pairs column readings with a constructed yield. Look at the variation.',
              'Which of the plant’s hundreds of sensors best explain this yield variation?',
              'yieldTrend', samples=[[day,y] for _,y,day in temperature],
              description='253 sampling dates from August 2016 to February 2019. Constructed yield ranges from 65.2% to 73.5%. The histogram counts the same samples by yield.',
              sources=[column['source']]),
        scene('Screen many sensors with a random forest', '3.1',
              'Each tree samples records and tries different sensors at each split.',
              'Average the trees’ yield predictions. Rank sensors by their contributions across the forest.',
              'forestScreen', sources=[paper]),
        scene('Use a noise signal to decide where to stop', '3.1',
              'Add an independent random signal. Its rank gives chance a reference level.',
              'Flow ranks first here. Start with sensors above noise when investigating yield.',
              'noiseCutoff', ranking=[['FlowC1',19.88],['TempC9',14.13],['Temp1',11.30],
                  ['Random normal noise',2.27],['VapourPressure',2.26],['Temp11',.93]],
              description='Selected forest contributions. FlowC1 accounts for 19.88%, TempC9 for 14.13% and Temp1 for 11.30%. The random normal reference contributes 2.27%.',
              sources=[paper]),
        scene('Turn temperature and flow into if–then rules', '3.1.1',
              'If temperature crosses about 152 degrees Fahrenheit, the tree predicts lower yield.',
              'Otherwise, split on flow. The middle flow range has the highest average yield.',
              'tree', splits=splits, leaves=leaves,
              description='With rounded thresholds, Temp1 at or above 151.65 °F gives mean yield 67.37%. Below this temperature, mean yield is 69.03% below 315.20 MSCFD, 70.65% from 315.20 to under 429.85 MSCFD, and 69.43% at higher flows.',
              sources=[paper,column['source']]),
        scene('See where the tree draws its boundaries', '3.1.1',
              'Move those rules onto two axes. Each dot is a column record.',
              'At cooler temperatures, the middle flow band averages just over seventy percent yield.',
              'partitions', rows=rows, splits=splits, leaves=leaves,
              description='FlowC1 runs horizontally and Temp1 vertically. A horizontal temperature split and two flow splits below it form four regions. Dot colour gives the tree’s group-mean yield.',
              sources=[paper,column['source']]),
        scene('See the nonlinear yield pattern in the data', '3.1',
              'Keep the axes. Now colour each hexagon by the average yield of its samples.',
              'Yield rises and falls with flow in the cooler region. Empty cells have no samples.',
              'yieldHex', rows=rows,
              description='Hexagon colour represents the local mean of the recorded, constructed yield. The heatmap uses the same flow and temperature scales as the partition plot.',
              sources=[column['source']]),
        scene('From operating rules to a yield predictor', '3.3',
              'To estimate yield between operating conditions, the review uses a neural network.',
              'Flow, temperature and pressure change pass through hidden layers to one yield estimate.',
              'network', sources=[paper]),
        scene('How hidden neurons can fit a bend', '3.3',
              'Look at flow alone in the cooler records. A straight line misses the peak.',
              'One curved unit can flatten. Two weighted units can rise and then fall.',
              'curveFits', grid=fit['flowGrid'], curves=fit['curves'], samples=fit['coolRecords'],
              description='Illustrative one-input fits to the cooler training records. The same flow readings are fitted with a straight line, one tanh unit, and a weighted sum of two tanh units.',
              sources=[fit['source'],paper]),
        scene('Use a noise sensor to check for overfitting', '3.3.3.1',
              'Vary only the fake sensor. If predicted yield changes, suspect overfitting.',
              'Fewer neurons reduce that response here. Check accuracy on fresh data.',
              'noiseResponse', spans=neural_noise_spans(),
              description='The review suggests using an independent noise input as a check on model complexity. In the later column experiment, varying this input while retaining the process readings moved average predicted yield across a span of 0.077 percentage points for the larger network and 0.010 for the compact network.',
              sources=['../papers/review.pdf#page=12','../papers/noise.pdf#page=5',source('penalty')]),
        scene('Three more questions in the review', '3',
              'Engineers also monitor drift, quantify uncertainty, and identify process dynamics.',
              'Read more in the review using the links below.',
              'applications', series_list=[series('tep-trace',1,'Reactor pressure'),
                  series('uncertain',0,'5th percentile'),series('uncertain',2,'95th percentile'),
                  series('identify',0,'Temperature'),series('identify',1,'One-step estimate')],
              description='Monitoring compares reactor pressure with its baseline. A bootstrap interval shows how fitted mean yield varies across refits. System identification fits a dynamic model to observed dryer behaviour.',
              sources=[source('tep-trace'),source('uncertain'),source('identify')]),
    ]


def storyboard(paper):
    return {'review': review_story, 'batch': batch_story, 'noise': noise_story}[paper]()


def render_film(paper, sections):
    scenes=storyboard(paper)
    duration = SCENE_SECONDS * len(scenes)
    def timestamp(seconds):
        minutes, seconds = divmod(seconds, 60)
        return f'{minutes}:{seconds:02d}'
    links={s.number:paper+'/'+s.filename for s in sections}
    # Preserve the recorded transcript and its notes in the original publication units.
    transcript=[]
    chapters=[]
    for i, item in enumerate(scenes):
        item['url']=links[item['section']]
        start=timestamp(i*SCENE_SECONDS)
        references = []
        for url in item.get('sources', []):
            if url.startswith('../papers/'):
                label = 'Paper, p. ' + url.split('#page=')[1]
                if paper == 'review' and url.startswith('../papers/noise.pdf'):
                    label = 'All you need is noise, p. ' + url.split('#page=')[1]
            elif 'Dryer_dataset_Imanol_et_al_2022_code.ipynb' in url:
                label = 'Batch shape scores'
            elif 'dryer_dataset_imanol_et_al_2022.csv' in url:
                label = 'Dryer records'
            else:
                label = 'Repository data' if len(item['sources']) == 1 else 'Data · ' + url.split('/blob/')[0].split('/')[-1]
            references.append(source_anchors(url,label))
        reference_links = ' · '.join(references)
        visual_note = f'<p>{escape(item["description"])}</p>' if item.get('description') else ''
        transcript.append(f'<li><a href="{item["url"]}">{escape(item["title"])}</a><p>{escape(" ".join(item["captions"]))}</p>{visual_note}<small>{reference_links}</small></li>')
        chapters.append(f'<button type="button" data-jump="{i*SCENE_SECONDS}" aria-label="Jump to {escape(item["title"])}, {start}"><time>{start}</time> {escape(item["title"])}</button>')
    next_paper, next_label = {
        'review': ('batch', 'Continue to batch diagnostics'),
        'batch': ('noise', 'Continue to synthetic noise features'),
        'noise': ('review', 'Revisit the review’s diagnostic workflow'),
    }[paper]
    first=scenes[0]
    cover_link = ''
    if first.get('coverLink'):
        link_label = escape(first.get('coverLinkLabel','Read chapter on arXiv'))
        cover_link = f'<div class="film-cover-link"><a href="{escape(first["coverLink"], quote=True)}">{link_label} ↗</a></div>'
    poster_alt = escape(first['captions'][0] + ' ' + first['description'], quote=True) if cover_link else ''
    return f'''<section id="summary" class="film" data-film="{paper}" aria-label="Two-minute animated paper summary">
<div class="film-head"><h2>Two-minute summary</h2><span class="film-voice-credit">AI narration · Kokoro Heart</span></div>
<div class="film-player" role="group" aria-label="Paper summary player">
<div class="film-screen"><div class="film-visual"><img class="film-still" src="../assets/film-stills/{paper}-1.webp" alt="{poster_alt}"><canvas aria-hidden="true" hidden></canvas>{cover_link}</div>
<div class="film-subtitles">
<div class="film-scene"><span>1 / {len(scenes)}</span><h3>{first["title"]}</h3></div>
<p class="film-caption">{escape(first["captions"][0])}</p>
<div class="film-read-more" hidden><a href="{PAPER_LINKS[paper]}">Read the {'chapter' if paper == 'batch' else 'paper'} ↗</a><a href="../papers/{paper}.pdf">Open full text (PDF)</a></div></div></div>
<audio data-voice-track controls preload="metadata" aria-label="Listen to the narrated paper summary" src="../assets/narration/{paper}.mp3"></audio>
<div class="film-controls" hidden><button type="button" data-play>Play summary</button><input type="range" min="0" max="{duration}" step="0.1" value="0" aria-label="Summary playback time"><time>0:00 / {timestamp(duration)}</time><button type="button" class="film-sound" data-sound aria-label="AI narration" aria-pressed="true" title="Mute narration"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9h4l5-4v14l-5-4H3z"/><path class="sound-waves" d="M16 8a6 6 0 0 1 0 8m3-11a10 10 0 0 1 0 14"/><path class="sound-cross" d="m16 9 5 6m0-6-5 6"/></svg></button><button type="button" class="film-expand" data-fullscreen aria-label="Enter fullscreen" title="Enter fullscreen"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6"/></svg></button></div></div>
<details class="film-chapters" hidden><summary>Jump to a scene</summary><div>{''.join(chapters)}</div></details>
<details class="film-transcript"><summary>Read the captions and explore the lessons</summary><ol>{''.join(transcript)}</ol></details>
<a class="film-next" href="{next_paper}.html#summary">{next_label} →</a>
<script type="application/json">{json.dumps(scenes,ensure_ascii=False).replace('<', chr(92)+'u003c')}</script>
</section>'''
