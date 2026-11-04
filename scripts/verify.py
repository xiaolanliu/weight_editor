"""Check published snapshot totals, paired statistics and local resource links."""
import hashlib
import json
import math
from html.parser import HTMLParser
from pathlib import Path

root = Path(__file__).resolve().parents[1]
docs = root / 'docs'
data = json.loads((docs / 'data/results.json').read_text())
expected = {'pi-spatial': (400, 276, 294, 48, 30), 'pi-long': (100, 0, 0, 0, 0),
            'pi-cal': (100, 71, 75, 10, 6), 'qwen-full': (2500, 1128, 1064, 24, 88)}
for name, dataset in data['datasets'].items():
    assert tuple(dataset[k] for k in ('n','baseline','edited','wins','losses')) == expected[name]
    for k in ('n','baseline','edited','wins','losses'):
        assert sum(t[k] for t in dataset['tasks']) == dataset[k]
    wins, losses = dataset['wins'], dataset['losses']
    n = wins + losses
    exact = min(1, 2 * sum(math.comb(n,i) for i in range(min(wins,losses)+1)) / 2**n) if n else 1
    assert abs(exact - dataset['p']) < 1e-12
    for t in dataset['tasks']:
        assert t['edited']-t['baseline'] == t['wins']-t['losses']
        assert 0 <= t['baseline']-t['losses'] <= t['n']
        assert 0 <= t['n']-t['baseline']-t['wins'] <= t['n']
assert (docs / 'data/results.js').read_text() == 'window.RESULTS = ' + json.dumps(data, ensure_ascii=False) + ';\n'

class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.ids=set()
    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs)
        if 'id' in attrs:
            assert attrs['id'] not in self.ids, attrs['id']
            self.ids.add(attrs['id'])
        for key in ('href','src'):
            if key in attrs: self.links.append(attrs[key])

page = Links(); page.feed((docs/'index.html').read_text())
for url in page.links:
    if url.startswith('#'):
        assert not url[1:] or url[1:] in page.ids, url
    elif '://' not in url:
        assert (docs / url).is_file(), url
for path in docs.rglob('*'):
    if path.suffix in ('.html','.md','.json','.js','.css'):
        content=path.read_text()
        assert '/data/users/' not in content, path
        assert '127.0.0.1:33299' not in content, path
provenance=json.loads((docs/'data/provenance.json').read_text())
for s in provenance['sources']:
    if s.get('public_asset'):
        assert hashlib.sha256((docs/s['public_asset']).read_bytes()).hexdigest()==s['sha256']
print('PASS: four comparisons, 80 task rows, exact paired p-values, assets, anchors, and public paths.')
