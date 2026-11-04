"""Build a minimal, minified publication without private source or source maps."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

parser=argparse.ArgumentParser()
parser.add_argument('--esbuild',required=True)
args=parser.parse_args()
root=Path(__file__).resolve().parents[1]
source,output=root/'docs',root/'public-dist'
assert not output.is_symlink()
if output.exists():
    assert (output/'.nojekyll').exists(), 'Refuse to replace an unknown directory'
    shutil.rmtree(output)
output.mkdir()
for name in ('.nojekyll','favicon.svg'):
    shutil.copy2(source/name,output/name)
shutil.copytree(source/'assets',output/'assets')
entry='\n'.join('import '+json.dumps(str(source/name))+';' for name in ('data/results.js','app.js','social.js','views.js'))
subprocess.run([args.esbuild,'--bundle','--minify','--format=iife','--target=es2020',
    '--legal-comments=none','--outfile='+str(output/'app.js')],input=entry,text=True,check=True)
subprocess.run([args.esbuild,str(source/'style.css'),'--minify','--legal-comments=none',
    '--outfile='+str(output/'style.css')],check=True)
html=(source/'index.html').read_text().replace('<script src="data/results.js" defer></script>','')
html=html.replace('<script src="social.js" defer></script>','')
html=html.replace('<script src="views.js" defer></script>','')
html=html.replace('<link rel="stylesheet"', '<link rel="canonical" href="https://xiaolanliu.github.io/weight-editor-blog/"><link rel="stylesheet"',1)
html=re.sub(r'>\s+<','><',html)
(output/'index.html').write_text(html)
assert not list(output.rglob('*.map'))
allowed={'.nojekyll','index.html','app.js','style.css','favicon.svg',
    'assets/FONT_LICENSE.txt','assets/lab-cjk.ttf','assets/qwen-baseline.jpg','assets/qwen-edited.jpg'}
files={str(p.relative_to(output)):hashlib.sha256(p.read_bytes()).hexdigest() for p in output.rglob('*') if p.is_file()}
assert set(files)==allowed
for name in ('index.html','app.js','style.css'):
    text=(output/name).read_text()
    assert '/data/users/' not in text
    assert 'sourceMappingURL' not in text
    assert 'github.com/xiaolanliu/weight_editor' not in text
(root/'research/public-build.json').write_text(json.dumps({'files':files,'private_source_bundled':False,
    'source_maps':False,'frontend_notice':'Browser assets are necessarily readable; private research source is excluded.'},indent=2)+'\n')
print(f'Built {len(files)} public files in {output}; private source and source maps excluded.')
