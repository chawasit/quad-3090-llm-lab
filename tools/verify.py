"""Recompute the capped scorecard and validate all archived throughput trials."""
import csv
import itertools
import json
import math
from collections import Counter
from pathlib import Path

from report import build_report, load_records

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
PANELS = dict(coding=5, upstream=6, ops=20, thai=20, arc=48, mmlu=48, aa=20,
              maxx=3, extract=24, consolidate=12)
EFFORTS = dict(nano='low high max', muse='low medium high xhigh', flash='off low medium high')


def quality():
    expected = {(m, e, k, t, i) for m, efforts in EFFORTS.items() for e in efforts.split()
                for k, n in PANELS.items() for t, i in itertools.product(range(1, n+1), range(1, 4))}
    totals = Counter()
    with (DATA / 'primary.csv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            m, e, k = r['model'], r['effort'], r['panel']
            key = (m, e, k, int(r['task']), int(r['rep']))
            if key not in expected:
                raise ValueError(f'Duplicate or unknown trial: {key}')
            expected.remove(key)
            score, limit = int(r['credit']), int(r['possible'])
            if limit != {'extract': 4, 'consolidate': 8}.get(k, 1) or not 0 <= score <= limit:
                raise ValueError(f'Invalid score: {key}')
            submitted = r['stop'] in ('stop', 'finish')
            if int(r['submitted']) != int(submitted):
                raise ValueError(f'Inconsistent completion: {key}')
            if k == 'maxx' and score != int(r['stop'] == 'finish' and r['patch_pass'] == '1'):
                raise ValueError(f'Invalid repository score: {key}')
            totals[m, e, k] += score
    if expected:
        raise ValueError(f'Missing {len(expected)} primary trials')
    print('model effort', *PANELS)
    for m, efforts in EFFORTS.items():
        for e in efforts.split():
            print(m, e, *(totals[m, e, k] for k in PANELS))


def serving():
    files = sorted(DATA.glob('*.jsonl'))
    records = load_records(files)
    arms = {arm['name'] for arm in json.loads((DATA / 'muse-counters.json').read_text())}
    if len(arms) != 8:
        raise ValueError('Expected eight Muse vLLM configurations')
    arms.update("""
        flash-live-shape muse-none1 muse-tensor4 muse-tensor2 muse-layer4 muse-layer2
        muse-layer2-b512 muse-layer2-b2048 muse-layer4-b1024-draft muse-layer2-b1024-draft
        nano-t2p2-b1024-m3-prio nano-t4p1-b1024-m0-prio nano-t4p1-b1024-m3-prio
        nano-t4p1-b2048-m3-prio nano-t4p1-b4096-m3-prio nano-t4p1-b4096-m3
    """.split())
    shapes = ('decode1', 'decode4', 'decode8', 'cold1', 'cold8', 'mix')
    expected = set(itertools.product(arms, shapes, (1, 2, 3)))
    actual = {(r['arm'], r['shape'], r['rep']) for r in records}
    if expected != actual:
        raise ValueError(f'Unexpected or missing trials: {sorted(expected ^ actual)[:3]}')
    report = build_report(records)
    for g in report['groups']:
        if g['status'] != 'confirmed' or g['valid_count'] != 3 or g['failures']:
            raise ValueError(f"Incomplete group: {g['arm']} {g['shape']}")
    for f in files:
        for line in f.read_text(encoding='utf-8').splitlines():
            r = json.loads(line)
            output = sum(s['completion_tokens'] for s in r['streams'])
            if not math.isclose(output / r['wall_s'], r['e2e_tps'], rel_tol=0.001):
                raise ValueError(f"Output rate mismatch: {r['arm']} {r['shape']} {r['rep']}")
    print(report['records_total'], 'serving trials;', len(report['groups']), 'groups')
    for message in report['warnings']:
        print('Caution:', message)


if __name__ == '__main__':
    quality()
    serving()
