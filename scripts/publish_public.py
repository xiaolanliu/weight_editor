"""Publish only the minified browser assets to an anonymous GitHub Pages site."""
import base64
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import subprocess

root=Path(__file__).resolve().parents[1]
output=root/'public-dist'
manifest=json.loads((root/'research/public-build.json').read_text())
files=sorted(p for p in output.rglob('*') if p.is_file())
assert {str(p.relative_to(output)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}==manifest['files']
env=os.environ.copy();env.pop('DEBUG',None);env.pop('GH_DEBUG',None)
gh=env.get('GH_BIN','gh')
repo='repos/xiaolanliu/weight-editor-blog'

def api(endpoint,method='GET',data=None,allow_missing=False):
    args=[gh,'api',endpoint,'--method',method]
    if data is not None:args+=['--input','-']
    r=subprocess.run(args,input=None if data is None else json.dumps(data),capture_output=True,text=True,env=env,timeout=40)
    if r.returncode:
        if allow_missing and ('HTTP 404' in r.stderr or 'Git Repository is empty' in r.stderr):return None
        raise RuntimeError(r.stderr[:600])
    return json.loads(r.stdout) if r.stdout.strip() else None

meta=api(repo,allow_missing=True)
if meta is None:
    meta=api('user/repos','POST',dict(name='weight-editor-blog',private=False,
        description='Published browser assets only. Research source is kept in a separate private repository.',
        homepage='https://xiaolanliu.github.io/weight-editor-blog/',auto_init=False,
        has_issues=False,has_wiki=False,has_projects=False))
assert meta['full_name']=='xiaolanliu/weight-editor-blog' and not meta['private']
branch=meta['default_branch']
ref=api(repo+'/git/ref/heads/'+branch,allow_missing=True)
if ref is None:
    seed=api(repo+'/contents/.nojekyll','PUT',dict(message='Initialize static publication',content=''))
    ref=api(repo+'/git/ref/heads/'+branch)
parent=ref['object']['sha']

def upload(p):
    blob=api(repo+'/git/blobs','POST',dict(content=base64.b64encode(p.read_bytes()).decode(),encoding='base64'))
    return dict(path=str(p.relative_to(output)),mode='100644',type='blob',sha=blob['sha'])

with ThreadPoolExecutor(max_workers=4) as executor:
    entries=list(executor.map(upload,files))
tree=api(repo+'/git/trees','POST',{'tree':entries})
current=api(repo+'/git/commits/'+parent)
if current['tree']['sha']==tree['sha']:
    commit=parent
else:
    commit=api(repo+'/git/commits','POST',dict(message='Publish anonymous research blog',tree=tree['sha'],parents=[parent]))['sha']
    api(repo+'/git/refs/heads/'+branch,'PATCH',{'sha':commit,'force':False})
pages=api(repo+'/pages',allow_missing=True)
if pages is None:
    pages=api(repo+'/pages','POST',{'build_type':'legacy','source':{'branch':branch,'path':'/'}})
else:
    assert pages['source']=={'branch':branch,'path':'/'}
api(repo+'/pages/builds','POST')
receipt=dict(url=pages['html_url'],publication_repository='xiaolanliu/weight-editor-blog',
    branch=branch,commit=commit,files=len(files),private_source_uploaded=False,
    authentication_required=False)
(root/'research/publication.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt),flush=True)
