"""Read research files at the revisions cited in the site."""
from pathlib import Path
from urllib.parse import quote
import csv
import os
import subprocess
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
P, N = 'industrial-data/predictor-explainer', 'industrial-data/all-you-need-is-noise'
RL, OR = 'OptiMaL-PSE-Lab/REINFORCE-PSE', 'hubbs5/or-gym'
PINS = {P:'3a67b66a9a7b4bf869d0aa6edf544d0ed090cce6', N:'0ec78fd4aa2c0cab0c202f1211190cb835c24a40',
        RL:'ce815f3f1a5acda71a786d6d99d8c3fa41e52bb4', OR:'0b18d16e569e2db70e83f09e867b53bdb4b87298'}
DATA = Path(os.environ.get('RESEARCH_CHECKOUTS', ROOT.parent))

def url(repo, path):
    return f'https://github.com/{repo}/blob/{PINS[repo]}/{quote(path)}'

def rows(repo, path):
    root = DATA / repo.split('/')[-1]
    expected = subprocess.check_output(['git','-C',root,'rev-parse',PINS[repo]+':'+path],text=True).strip()
    actual = subprocess.check_output(['git','-C',root,'hash-object',path],text=True).strip()
    if expected != actual:
        raise ValueError(f'File differs from pinned source: {path}')
    if path.endswith('.csv'):
        with (root/path).open(encoding='utf-8-sig',newline='') as stream:
            yield from csv.DictReader(stream)
    else:
        wb = load_workbook(root/path,read_only=True,data_only=True)
        try:
            values = iter(wb.active.values)
            headings = next(values)
            for record in values:
                yield dict(zip(headings,record))
        finally:
            wb.close()
