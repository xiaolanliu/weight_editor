"""Export reviewed aggregate data; never load weights or start evaluations."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil

parser = argparse.ArgumentParser()
parser.add_argument('--pi-project', type=Path, required=True)
parser.add_argument('--qwen-project', type=Path, required=True)
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
out = root / 'docs'
sources = []

def read(project, relative):
    path = project / relative
    value = json.loads(path.read_text())
    sources.append(dict(project=project.name, file=relative,
                        sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    return value

datasets = {}
for key, file, title, scope, steps in [
    ('pi-spatial', 'analysis/spatial_final_report_v1.json', 'π0.5 / Spatial 独立测试', '10任务 × 40初态；初态10–49', 256),
    ('pi-long', 'analysis/long_final_report_v1.json', 'π0.5 / Long 独立测试', '10任务 × 10初态；初态10–19', 520),
    ('pi-cal', 'analysis/spatial_transfer_report_v1.json', 'π0.5 / Spatial 校准', '10任务 × 10初态；初态0–9；用于选择', 256),
]:
    d = read(args.pi_project, file)
    for name, expected in d['input_sha256'].items():
        path = Path(name)
        if not path.is_absolute():
            path = args.pi_project / path
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, name
    o = d['overall']
    tasks = [dict(task=k, label=v['instruction'], n=v['episodes'],
                  baseline=v['baseline_successes'], edited=v['edited_successes'],
                  wins=v['edited_only'], losses=v['baseline_only'],
                  p=v['mcnemar_exact_two_sided_p']) for k, v in d['per_task'].items()]
    datasets[key] = dict(title=title, scope=scope, steps=steps, n=o['episodes'],
                         baseline=o['baseline_successes'], edited=o['edited_successes'],
                         wins=o['edited_only'], losses=o['baseline_only'],
                         p=o['mcnemar_exact_two_sided_p'], tasks=tasks)

q = read(args.qwen_project, 'runs/full50_paired_v2_20261103_r1/comparison_after_resource_release_verified.json')
# The review embeds the reviewed fields, avoiding operational metadata in public data.
import re
page = args.qwen_project / 'reports/weight_edit_review_20261104/index.html'
review = json.loads(re.search(r'<script[^>]*id="review-data"[^>]*>(.*?)</script>', page.read_text(), re.S).group(1))
assert review['comparison_sha256'] == sources[-1]['sha256']
o = review['overall']
assert o == q['overall']
assert {t['task']: {k: v for k, v in t.items() if k != 'task'} for t in review['tasks']} == q['comparisons']
tasks = [dict(task=t['task'], label=t['task'], n=t['n'], baseline=t['baseline_successes'],
              edited=t['candidate_successes'], wins=t['rescues'], losses=t['regressions'],
              p=t['mcnemar_exact_two_sided_p'], adjusted_p=t['holm50_adjusted_p']) for t in review['tasks']]
datasets['qwen-full'] = dict(title='Qwen / RoboTwin 全量测试', scope='50任务 × 50场景；新200xxx种子',
                            steps='原生任务预算', n=o['n'], baseline=o['baseline_successes'], edited=o['candidate_successes'],
                            wins=o['rescues'], losses=o['regressions'], p=o['mcnemar_exact_two_sided_p'],
                            delta_ci95=o['within_task_paired_bootstrap_macro_ci95'], tasks=tasks)
for d in datasets.values():
    for field in ('n', 'baseline', 'edited', 'wins', 'losses'):
        assert sum(t[field] for t in d['tasks']) == d[field], field
    assert d['edited'] - d['baseline'] == d['wins'] - d['losses']

case = read(args.qwen_project, 'analyses/action_head_replay_v2/phase_v2_first_pot_pair_seed140000_observation.json')
for record in case['records']:
    source = Path(record['end_image_path'])
    assert hashlib.sha256(source.read_bytes()).hexdigest() == record['end_image_sha256']
    name = 'qwen-baseline.jpg' if record['variant'] == 'baseline' else 'qwen-edited.jpg'
    shutil.copy2(source, out / 'assets' / name)
    sources.append(dict(project='weight_space', file=str(source.relative_to(args.qwen_project)),
                        sha256=record['end_image_sha256'], public_asset='assets/' + name))
for name in ('FONT_LICENSE.txt',):
    license_text = (args.pi_project / 'web/experiment-explorer/dist/assets' / name).read_text()
    (out / 'assets' / name).write_text('\n'.join(line.rstrip() for line in license_text.splitlines())+'\n')

data = dict(snapshot='2026-11-04', timezone='Asia/Shanghai',
            scope='First accepted pi05 comparison and completed Qwen v2 evaluation; later pi05 seed repeats excluded.',
            datasets=datasets)
(out / 'data/results.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
(out / 'data/results.js').write_text('window.RESULTS = ' + json.dumps(data, ensure_ascii=False) + ';\n')
(out / 'data/provenance.json').write_text(json.dumps(dict(snapshot=data['snapshot'], sources=sources,
    note='SHA256 identifies the reviewed local artifacts. Full checkpoints and rollout archives are not bundled. Public data are aggregate excerpts.'), ensure_ascii=False, indent=2) + '\n')
with (out / 'data/results.csv').open('w', newline='') as f:
    fields = ['dataset', 'task', 'n', 'baseline', 'edited', 'wins', 'losses', 'p', 'adjusted_p']
    writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore', lineterminator='\n')
    writer.writeheader()
    for key, d in datasets.items():
        for t in d['tasks']:
            writer.writerow(dict(dataset=key, **t))
print('Exported 4 comparisons, 80 task rows and verified illustrative images. No evaluations started.')
