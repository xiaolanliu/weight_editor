"""Fetch a licensed Google Fonts subset for all page and dynamic result characters."""
import json
from pathlib import Path
import re
import urllib.parse
import urllib.request

docs = Path(__file__).resolve().parents[1] / 'docs'
text = ''.join((docs / name).read_text() for name in ('index.html', 'app.js', 'social.js', 'views.js', 'data/results.js'))
chars = ''.join(sorted(set(c for c in text if c >= ' ' and c not in '\\<>')))
url = 'https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400&text=' + urllib.parse.quote(chars)
with urllib.request.urlopen(url, timeout=30) as r:
    css = r.read().decode()
urls = re.findall(r'url\(([^)]+)\)', css)
assert len(urls) == 1
with urllib.request.urlopen(urls[0], timeout=30) as r:
    font = r.read()
assert font[:4] == b'\x00\x01\x00\x00', 'Expected TrueType font'
(docs / 'assets/lab-cjk.ttf').write_bytes(font)
(docs.parent / 'research/font.json').write_text(json.dumps(dict(family='Noto Sans SC', source='Google Fonts',
    glyph_count=len(chars), asset='assets/lab-cjk.ttf', license='assets/FONT_LICENSE.txt'), indent=2)+'\n')
print(f'Updated Noto Sans SC subset: {len(chars)} characters, {len(font)} bytes.')
