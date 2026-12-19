"""Verify downloaded bytes and direct HTML asset coverage without a browser."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import urllib.parse as up
import urllib.request as ur
from archive import normalize

ROOT=Path(__file__).resolve().parent
records=json.loads((ROOT/'manifest.json').read_text('utf-8'))
corrupt=[]
missing=[]
counts=Counter()
pages=Counter()

class Assets(HTMLParser):
    def __init__(self,url):super().__init__();self.url=url
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs);values=[]
        if tag in ('script','img','source','video','audio') and attrs.get('src'):values.append(attrs['src'])
        if attrs.get('poster'):values.append(attrs['poster'])
        if attrs.get('srcset'):
            values.extend(part.strip().split(' ')[0] for part in attrs['srcset'].split(','))
        if tag=='link' and any(x in attrs.get('rel','') for x in ('stylesheet','preload','icon')) and attrs.get('href'):values.append(attrs['href'])
        for value in values:
            url=normalize(value,self.url)
            if url and 'file' not in records.get(url,{}):missing.append({'page':self.url,'asset':url})

def check_record(pair):
    url,r=pair
    if 'file' not in r:return
    path=ROOT/r['file']
    if not path.exists():corrupt.append(url);return
    with path.open('rb') as source:
        if hashlib.file_digest(source,'sha256').hexdigest()!=r['sha256']:corrupt.append(url)
    mime=r['mime'].split(';')[0];counts[mime]+=1
    if mime=='text/html':
        pages[up.urlsplit(url).hostname]+=1
        try:
            if up.urlsplit(url).hostname in ('virtualverse.studio','medsim.virtualverse.studio'):
                Assets(url).feed(path.read_text('utf-8'))
        except Exception:pass

with ThreadPoolExecutor(max_workers=8) as workers:
    list(workers.map(check_record,records.items()))

checks=[]
opener=ur.build_opener(ur.ProxyHandler({}))
for url in ('http://127.0.0.1:8764/','http://127.0.0.1:8765/','http://127.0.0.1:8765/projects','http://127.0.0.1:8766/en','http://127.0.0.1:8766/ar','http://127.0.0.1:8766/en/patients'):
    try:
        with opener.open(url,timeout=5) as response:
            body=response.read()
            checks.append({'url':url,'status':response.status,'bytes':len(body),'local_guard':b'data-local-reference' in body})
    except Exception as error:checks.append({'url':url,'error':str(error)})

report={'capture_date':'2026-11-17','saved_resources':sum('file' in r for r in records.values()),'original_bytes':sum(r.get('bytes',0) for r in records.values()),'html_pages_by_host':dict(pages),'content_types':dict(counts),'checksum_failures':corrupt,'direct_html_asset_gaps':missing,'download_errors':{u:r['error'] for u,r in records.items() if 'error' in r},'local_http_checks':checks,'visual_browser_qa':'Not performed: browser automation unavailable','scope':'Public GET-accessible resources; no private backend or authenticated content'}
(ROOT/'verification.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k not in ('download_errors','direct_html_asset_gaps')},indent=2))
print('Unique direct HTML asset gaps:',len({m['asset'] for m in missing}))
print('Download errors/candidates:',len(report['download_errors']))
if corrupt:raise SystemExit(1)
