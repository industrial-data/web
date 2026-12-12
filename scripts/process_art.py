"""Static homepage diagrams. All numerical marks use the same extracts as the player."""
from pathlib import Path
from visual_lessons import SCENES, article_graphic

DIAGRAMS = Path(__file__).parent / 'diagrams'


def process_topic(paper, index):
    svg = (DIAGRAMS / f'{paper}.svg').read_text()
    if paper == 'noise':
        bars = []
        for j, series in enumerate(SCENES('noise')[2]['series']):
            lookup = dict(series['points'])
            for row, name in enumerate(['Temp1', 'FlowC1', 'Random Normal Noise']):
                value = lookup[name]
                x, y = value * 12.2, 60 + row * 72 + j * 21
                colour = ['#76e3d3', '#ffb16d'][j]
                bars.append(f'<g fill="{colour}"><rect class="growth" style="--delay:{j*.55}s" x="140" y="{y}" width="{x:.2f}" height="13"/>'
                            f'<text class="engraving" x="{149+x:.2f}" y="{y+12}">{value:.2f}</text></g>')
        svg = svg.replace('<!-- contributions -->', ''.join(bars))
    label = dict(review='Explore heat transfer', batch='Compare temperature profiles', noise='Inspect the yield tree')
    return f'{svg}<details class="topic-data"><summary>{label[paper]}</summary>{article_graphic(paper,index)}</details>'


def thumbnail(paper):
    """Use actual data on compact scales. These decorative charts link to the full figures."""
    scenes = SCENES(paper)
    shapes = ['<svg viewBox="0 0 360 176" aria-hidden="true" class="preview-chart">']
    for y in [58, 97, 136]:
        shapes.append(f'<path d="M37 {y}H339" stroke="currentColor" opacity=".14"/>')
    if paper == 'review':
        shapes.append('<text x="15" y="101" transform="rotate(-90 15 101)">Temp1 (°F)</text><text x="187" y="161">FlowC1 (MSCFD)</text>')
        for f, t, value in scenes[7]['rows']:
            x, y = 37+(f-150)*302/380, 136-(t-103)*78/73
            shapes.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.45" fill="currentColor" opacity=".75"/>')
    elif paper == 'batch':
        for i, label in enumerate(['Break-up', 'Heat', 'Cool']):
            shapes.append(f'<text x="{87+i*100}" y="161">{label}</text>')
        shapes.append('<text x="15" y="98" transform="rotate(-90 15 98)">Dryer (°C)</text><path d="M137 55v83M238 55v83" stroke="currentColor" stroke-dasharray="3 4"/>')
        for s, colour in zip(scenes[3]['series'], ['currentColor','#bc4b24']):
            coords = ' '.join(f'{37+(x-1)*302/3:.1f},{136-y*.93:.1f}' for x,y in s['points'])
            shapes.append(f'<polyline points="{coords}" fill="none" stroke="{colour}" stroke-width="2.5"/>')
    else:
        profiles = scenes[5]['profiles']
        shapes.append('<text x="15" y="100" transform="rotate(-90 15 100)">Yield (%)</text><text x="187" y="161">Synthetic input</text>')
        for model, colour in zip(profiles, ['#bc4b24','currentColor']):
            points = model[-1]
            coords = ' '.join(f'{37+i*302/(len(points)-1):.1f},{136-(y-70)*39:.1f}' for i,y in enumerate(points))
            shapes.append(f'<polyline points="{coords}" fill="none" stroke="{colour}" stroke-width="2.5"/>')
    return ''.join(shapes) + '</svg>'
