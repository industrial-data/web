"""Static equipment, source data and publication previews for the homepage."""
from collections import defaultdict
from datetime import date
import json
from math import cos, sin, pi, sqrt
from pathlib import Path
from statistics import mean

from visual_lessons import SCENES, article_graphic

DIAGRAMS = Path(__file__).parent / 'diagrams'
DATA = json.loads((DIAGRAMS.parent/'figure_data/home.json').read_text())


def payload(data):
    raw = json.dumps(data, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    return '<script type="application/json" class="history">'+raw.replace('<','\\u003c')+'</script>'


def tower(svg):
    data = DATA['tower']
    left = ['Temp1','Temp2','Temp3','Temp4','Temp5','Temp6',
            'Temp7','Temp8','Temp9','Temp10','Temp12','FlowC3']
    right = ['PressureC1','FlowC1','TempC1','TempC2','TempC3','OC1',
             'FlowC9','FlowC2','FlowC4','Temp11','VapourPressure']
    assert sorted(left+right) == sorted(data['tags'])
    # Animated strokes in a <use> shadow tree are unreliable in some browsers.
    streams = ''.join(f'<g transform="translate(0 {dy})"><path d="M7 -3H55V14H7V33" class="stream water"/>'
                      f'<path d="M21 13V2M37 13V2M21 32V21M37 32V21" class="stream gas"/></g>'
                      for dy in range(0, 180, 36))
    svg = svg.replace('<!-- tray streams -->', streams)
    marks = []
    for side, names in enumerate([left, right]):
        for i, name in enumerate(names):
            if side:
                y = 95 if not i else 119+i*21
                tip = [213,196,174,174,174,174,174,174,174,95,143][i]
                x, anchor, probe = 306, 'end', 201
                edge = f'M{probe} {y}H{tip}'
                if name == 'FlowC1':
                    edge = f'M{probe} {y}H190V118H196'
                elif name == 'PressureC1':
                    edge = f'M{probe} {y}H214V76'
                elif name == 'Temp11':
                    edge = f'M{probe} {y}H113V302H95'
                elif name == 'VapourPressure':
                    edge = f'M{probe} {y}H143V317'
                elif name == 'FlowC4':
                    edge = f'M{probe} {y}H172'
            else:
                y = 48+20*i+(21 if i>=6 else 0)
                x, anchor, probe = 17, 'start', 85
                edge = f'M{probe} {y}H112' if i<11 else f'M{probe} {y}H72V317'
                if name == 'Temp1':
                    edge = f'M{probe} {y}H130'
            marks.append(f'<g class="probe" data-tag="{name}"><title>Compare {name} with yield</title>'
                         f'<path d="{edge}"/><circle cx="{probe}" cy="{y}" r="4"/>'
                         f'<rect x="{probe-8 if side else 13}" y="{y-10}" width="{119 if side else 84}" height="20"/>'
                         f'<text x="{x}" y="{y+4}" text-anchor="{anchor}">{name}</text></g>')
    svg = svg.replace('<!-- instruments -->', ''.join(marks))
    options = ''.join(f'<option>{tag}</option>' for tag in dict.fromkeys(['Temp1','FlowC1','PressureC1',*left,*right]))
    return f'''<div class="history-grid">
<div class="rig">{svg}<span class="schematic-note">Illustrative tag positions</span></div>
<div class="history-plots">
<div class="trend-head"><strong>Constructed yield (%)</strong><output data-value="yield"></output></div>
<div class="trend" data-trend="yield"></div>
<div class="trend-head"><select aria-label="Compare a process tag with yield">{options}</select>
<output data-value="sensor"></output></div>
<div class="trend" data-trend="sensor"></div>
<div class="readings"><time></time><span data-correlation></span></div>
</div></div>
<div class="ranking"><span data-rank></span><a href="{data['forest']}">Forest results ↗</a></div>{payload(data)}'''


def batch(svg):
    data = DATA['dryer']
    options = ''.join(f'<option value="{i}"{" selected" if run["id"]==34 else ""}>Batch {run["id"]}</option>'
                      for i, run in enumerate(data['runs']))
    return f'''<div class="history-grid dryer-grid">
<div class="rig dryer">{svg}
<div class="charge"><select aria-label="Inspect a dryer batch">{options}</select>
<span data-duration></span>
<div class="trend-head"><strong>Wet cake charge (kg)</strong><output data-charge></output></div>
<div class="trend" data-trend="charge"></div></div></div>
<div class="history-plots">
<div class="trend-head"><strong>Final solvent (%)</strong><output data-value="solvent"></output></div>
<div class="trend" data-trend="solvent"></div>
<div class="trend-head"><strong>Dryer (°C)</strong><div class="scale" role="group" aria-label="Temperature time scale">
<button type="button" aria-pressed="false">Elapsed</button><button type="button" aria-pressed="true">Aligned</button></div></div>
<div class="trend" data-trend="dryer"></div>
<div class="readings"><span class="reference"></span><span class="chosen"></span></div>
</div></div>{payload(data)}'''


def noise(svg):
    data = DATA['tower']
    days = [date.fromisoformat(d).toordinal() for d in data['dates']]
    bars, histories = [], []
    for i, name in enumerate(['Temp1', 'FlowC1', 'Random Normal Noise']):
        values = data['noise'] if i==2 else data['tags'][name]['values']
        lo, hi = min(values), max(values)
        path = ''
        for k, (day, value) in enumerate(zip(days, values)):
            x = 97+190*(day-days[0])/(days[-1]-days[0])
            y = 100+69*i-44*(value-lo)/(hi-lo)
            path += ('M' if not k or day-days[k-1]>30 else 'L') + f'{x:.1f} {y:.1f}'
        histories.append(f'<path class="spark" d="{path}" pathLength="1" stroke="{"#ffb16d" if i==2 else "#a5e8e4"}" fill="none" stroke-width="1.25"/>')
        for j, series in enumerate(SCENES('noise')[2]['series']):
            value = dict(series['points'])[name]
            width, y = value*7.7, 57+i*69+j*22
            colour = ['#76e3d3', '#ffb16d'][j]
            bars.append(f'<g fill="{colour}"><rect class="growth" style="--delay:{j*.55}s" x="310" y="{y}" width="{width:.2f}" height="13"/>'
                        f'<text class="engraving" x="{318+width:.2f}" y="{y+12}">{value:.2f}</text></g>')
    svg = svg.replace('<!-- histories -->', ''.join(histories))
    return svg.replace('<!-- contributions -->', ''.join(bars))


def process_topic(paper, index):
    svg = (DIAGRAMS / f'{paper}.svg').read_text()
    chart = dict(review=tower, batch=batch, noise=noise)[paper](svg)
    heading, context, detail = {
        'review': ('Why does yield change over time?', 'Distillation · 23 tags · 253 samples',
                   'Explore regression, monitoring and experimental design'),
        'batch': ('Why does residual solvent vary?', '71 batches · 3 phases',
                  'Compare temperature profiles'),
        'noise': ('Which signals stand out above noise?', 'Synthetic noise filter · Bootstrap forest',
                  'Inspect the yield tree')
    }[paper]
    link = DATA['tower' if paper=='review' else 'dryer']['source'] if paper!='noise' else SCENES('noise')[2]['sources'][0]
    return f'''<div class="study-heading"><h2>{heading}</h2><div class="study-source"><span>{context}</span><a href="{link}">Dataset ↗</a></div></div>
{chart}<details class="topic-data"><summary>{detail}</summary>{article_graphic(paper,index)}</details>'''


def heatmap(rows):
    # Hexagonal cells only where the data support them. No extrapolation.
    bins = defaultdict(list)
    radius = 6.7
    for flow, temp, value in rows:
        x, y = (flow-175)*235/450, (80-temp)*91/40
        q, r = (sqrt(3)*x-y)/(3*radius), 2*y/(3*radius)
        a,b,c = round(q), round(r), round(-q-r)
        da,db,dc = abs(a-q),abs(b-r),abs(c+q+r)
        if da>db and da>dc:
            a = -b-c
        elif db>dc:
            b = -a-c
        bins[a,b].append(value)
    colours = ['#493b91','#3859a0','#28748d','#118780','#21a57b','#6dbe63','#b6d84e','#f2dc3b','#ffc637']
    marks = ['<text x="15" y="90" transform="rotate(-90 15 90)">Temp1 (°C)</text>',
             '<text x="161" y="166">FlowC1 (std m³/h)</text><text x="318" y="47">Yield (%)</text>']
    for i in [40,60,80]:
        y = 38+(80-i)*91/40
        marks.append(f'<text x="32" y="{y+4}">{i}</text><path d="M47 {y}H282" stroke="#bfd6d8"/>')
    for f in [200,400,600]:
        marks.append(f'<text x="{47+(f-175)*235/450}" y="146">{f}</text>')
    for i, colour in enumerate(colours):
        y = 121-8*i
        marks.append(f'<rect x="299" y="{y}" width="12" height="8.3" fill="{colour}"/>')
    for v in [65,70,74]:
        marks.append(f'<text x="324" y="{133-8*(v-65)}">{v}</text>')
    for (a,b), values in bins.items():
        x,y = 47+radius*sqrt(3)*(a+b/2), 38+radius*1.5*b
        points = ' '.join(f'{x+radius*.97*sin(j*pi/3):.1f},{y+radius*.97*cos(j*pi/3):.1f}' for j in range(6))
        marks.append(f'<polygon points="{points}" fill="{colours[int(mean(values)-65)]}"/>')
    return ''.join(marks)


def audio_analogy():
    # The waveform is an analogy for comparing sensor importance with a reference.
    data = DATA['tower']['noise'][:100]
    clean = [sin(i*.67)*(.62+.32*cos(i*.15))+.38*sin(i*1.34) for i in range(len(data))]
    noise = [v*.34 for v in data]
    shapes = ['<text x="121" y="98" style="font-size:22px">−</text><text x="237" y="98" style="font-size:21px">=</text>']
    for i, (name, values, stroke) in enumerate([
        ('Noisy signal',[v+n for v,n in zip(clean,noise)],'#395698'),
        ('Synthetic noise',noise,'#b14b27'), ('Signal',clean,'#086c69')]):
        x = 17+i*116
        points = ' '.join(f'{x+j*.94:.1f},{90-21*v:.1f}' for j,v in enumerate(values))
        shapes.append(f'<path d="M{x} 91h93" stroke="#b3c5d2"/><polyline fill="none" stroke="{stroke}" stroke-linejoin="round" stroke-width="1.6" points="{points}"/><text x="{x+46}" y="151">{name}</text>')
    return ''.join(shapes)


def thumbnail(paper):
    scenes = SCENES(paper)
    shapes = ['<svg viewBox="0 0 360 176" aria-hidden="true" class="preview-chart">']
    if paper == 'review':
        shapes.append(heatmap(scenes[7]['rows']))
    elif paper == 'batch':
        for y in [58, 97, 136]:
            shapes.append(f'<path d="M37 {y}H339" stroke="currentColor" opacity=".14"/>')
        for i, label in enumerate(['Break-up', 'Heat', 'Cool']):
            shapes.append(f'<text x="{87+i*100}" y="161">{label}</text>')
        shapes.append('<text x="15" y="98" transform="rotate(-90 15 98)">Dryer (°C)</text><path d="M137 55v83M238 55v83" stroke="currentColor" stroke-dasharray="3 4"/>')
        for s, colour in zip(scenes[3]['series'], ['currentColor','#bc4b24']):
            coords = ' '.join(f'{37+(x-1)*302/3:.1f},{136-y*.93:.1f}' for x,y in s['points'])
            shapes.append(f'<polyline points="{coords}" fill="none" stroke="{colour}" stroke-width="2.5"/>')
    else:
        shapes.append(audio_analogy())
    return ''.join(shapes) + '</svg>'
