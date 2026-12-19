"""Read-only public-site archiver. No authenticated requests or form submissions."""
import concurrent.futures as cf
import hashlib
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import time
import urllib.error
import urllib.parse as up
import urllib.request as ur
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
HOSTS = {'ibnsina.datxoc.com'}
EXTENSIONS = r'css|js|mjs|png|jpe?g|webp|avif|svg|gif|ico|woff2?|ttf|otf|glb|gltf|bin|hdr|exr|ktx2?|mp4|webm|mp3|wav|ogg|json|wasm|basis|pdf|gz|mesh|br'
ASSET_RE = re.compile(r'\.(?:' + EXTENSIONS + r')(?:\?|$)', re.I)
BLOCK_PATH = re.compile(r'/(?:api|auth|login|signin|sign-in|signout|sign-out|dashboard|admin|checkout|account|unsubscribe)(?:/|$)', re.I)
MANIFEST = ROOT / 'manifest.json'
records = json.loads(MANIFEST.read_text('utf-8')) if MANIFEST.exists() else {}
seen = set(records)
pending = {}
errors = []

def normalize(url, base=''):
    url = html.unescape(url.replace('\\/', '/').replace('\\u0026', '&'))
    p = up.urlsplit(up.urljoin(base, url))
    if p.scheme not in ('http', 'https') or not p.hostname:
        return None
    if p.username or p.password:
        return None
    host = p.netloc.lower()
    if host == 'www.virtualverse.studio':
        host = 'virtualverse.studio'
    query = [(k,v) for k,v in up.parse_qsl(p.query, keep_blank_values=True) if k not in ('dpl','_rsc') and not k.startswith('utm_')]
    return up.urlunsplit(('https',host,p.path or '/',up.urlencode(query),'') )

def queue(url, base='', kind='asset'):
    if url.startswith(('#','data:','blob:')):
        return
    url = normalize(url, base)
    if not url or url in seen:
        return
    p = up.urlsplit(url)
    if BLOCK_PATH.search(p.path):
        return
    if kind == 'page':
        if p.hostname not in HOSTS or p.query:
            return
        if ASSET_RE.search(p.path):
            kind = 'asset'
    if p.hostname not in HOSTS and p.hostname!='fonts.googleapis.com' and not ASSET_RE.search(url):
        return
    seen.add(url)
    pending[url] = kind

class Links(HTMLParser):
    def __init__(self, base):
        super().__init__()
        self.base = base
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'a' and a.get('href'):
            queue(a['href'], self.base, 'page')
        if tag in ('script','img','source','video','audio','iframe','embed','input') and a.get('src'):
            queue(a['src'], self.base)
        if a.get('poster'):
            queue(a['poster'], self.base)
        if tag == 'link' and a.get('href') and any(x in a.get('rel','') for x in ('stylesheet','icon','preload','manifest','modulepreload')):
            queue(a['href'], self.base)
        if a.get('srcset'):
            for part in a['srcset'].split(','):
                queue(part.strip().split(' ')[0], self.base)

def discover(url, body, mime):
    if 'html' in mime and up.urlsplit(url).hostname not in HOSTS:
        return
    if not any(x in mime for x in ('html','javascript','css','json','xml','text/plain','gltf')) and not url.endswith('.gltf'):
        return
    txt = body.decode('utf-8','replace')
    if 'html' in mime:
        parser = Links(url)
        try:
            parser.feed(txt)
        except Exception:
            pass
    if 'xml' in mime or up.urlsplit(url).path.endswith('.xml'):
        try:
            tree = ET.fromstring(txt)
            for node in tree.iter():
                if node.tag.split('}')[-1] == 'loc' and node.text:
                    queue(node.text, url, 'page')
        except Exception:
            pass
    clean = txt.replace('\\/', '/').replace('\\"','"').replace('\\u0026','&')
    for match in re.finditer(r'''["'`](assets/[^"'`\s]+\.(?:js|css))["'`]''',clean):
        queue('/'+match.group(1),url)
    if 'json' in mime:
        try:
            def walk(value):
                if isinstance(value,dict):
                    for item in value.values():walk(item)
                elif isinstance(value,list):
                    for item in value:walk(item)
                elif isinstance(value,str) and ASSET_RE.search(value):queue(value,url)
            walk(json.loads(txt))
        except (ValueError,TypeError):pass
    # Next/Turbopack embeds module paths without a leading slash.
    for match in re.finditer(r'''["'](static/(?:immutable/)?(?:chunks|media)/[^"']+\.(?:js|css|woff2?))["']''', clean):
        prefix=up.urlsplit(url).path.split('/_next/')[0] if '/_next/' in url else ''
        queue(prefix+'/_next/'+match.group(1),url)
    for match in re.finditer(r'''["'`\s(]((?:https?://|/|\./|\.\./)[^\s"'`<>)}{;]+?\.(?:''' + EXTENSIONS + r''')(?:\?[^\s"'`<>)}{;]*)?)["'`\s)]''', clean, re.I):
        queue(match.group(1), url)
        asset_prefix=up.urlsplit(url).path.split('/_next/')[0] if '/_next/' in url else ''
        if asset_prefix and match.group(1).startswith('/') and not match.group(1).startswith(asset_prefix):
            queue(asset_prefix+match.group(1),url)
    if 'css' in mime:
        for match in re.finditer(r'''url\(\s*["']?([^\s)"']+)''', txt):
            queue(match.group(1), url)
    if 'webpack-' in url and 'javascript' in mime:
        # Webpack chunk maps: chunk-id -> content hash, plus named chunks.
        code=txt[txt.find('.u='):txt.find('.miniCssF')]
        names=dict(re.findall(r'''(?:[,{])\s*(\d+):"([a-f0-9]{8})"''',code))
        prefix=up.urlsplit(url).path.split('/_next/')[0]+'/_next/static/chunks/'
        for number, digest in re.findall(r'''(?:[,{])\s*(\d+):"([a-f0-9]{12,32})"''',code):
            queue(prefix+names.get(number,number)+'.'+digest+'.js',url)
    if 'gltf' in mime or url.endswith('.gltf'):
        try:
            data=json.loads(txt)
            for group in ('buffers','images'):
                for item in data.get(group,[]):
                    if item.get('uri'):
                        queue(item['uri'],url)
        except Exception:
            pass

def fetch(url, kind):
    try:
        request=ur.Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; LocalReferenceArchive/1.0)','Accept-Encoding':'identity'})
        with ur.urlopen(request,timeout=35) as response:
            mime=response.headers.get('Content-Type','application/octet-stream')
            body=response.read(200*1024*1024+1)
            if len(body)>200*1024*1024:
                raise ValueError('Asset exceeds 200 MiB individual download limit')
            suffix=Path(up.urlsplit(url).path).suffix
            if 'html' in mime: suffix='.html'
            if not suffix or len(suffix)>9: suffix='.dat'
            name=hashlib.sha256(url.encode()).hexdigest()[:24]+suffix
            rel=Path('originals')/up.urlsplit(url).hostname/name
            target=ROOT/rel
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(body)
            return url,{'file':rel.as_posix(),'mime':mime,'bytes':len(body),'kind':kind,'final_url':response.url,'sha256':hashlib.sha256(body).hexdigest()},body
    except Exception as e:
        return url,{'error':str(e),'kind':kind},b''

def save():
    MANIFEST.write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')

def run():
    for host in sorted(HOSTS):
        for path in ('/','/sitemap.xml','/robots.txt'):
            queue('https://'+host+path,kind='page')
    # Re-discovery allows improved asset extraction without redownloading originals.
    for url, rec in list(records.items()):
        if 'file' in rec and (url=='https://ibnsina.datxoc.com/' or any(t in rec.get('mime','') for t in ('javascript','css','json','gltf'))):
            discover(url,(ROOT/rec['file']).read_bytes(),rec['mime'])
    started=time.time()
    with cf.ThreadPoolExecutor(max_workers=6) as pool:
        jobs={}
        completed=0
        while pending or jobs:
            while pending and len(jobs)<6:
                url,kind=pending.popitem()
                jobs[pool.submit(fetch,url,kind)]=url
            done,_=cf.wait(jobs,return_when=cf.FIRST_COMPLETED)
            for job in done:
                del jobs[job]
                url,rec,body=job.result()
                records[url]=rec
                completed+=1
                if 'error' in rec:
                    print('UNAVAILABLE',url,rec['error'],flush=True)
                else:
                    discover(url,body,rec['mime'])
                if completed%20==0:
                    save()
                    print('PROGRESS',len(records),'saved/indexed;',len(pending)+len(jobs),'pending;',round(sum(r.get('bytes',0) for r in records.values())/1024**2,1),'MiB',flush=True)
                if len(records)>6000:
                    raise RuntimeError('6000-resource crawl guard reached; inspect manifest before continuing')
    save()
    print('DONE',len(records),'resources in',round(time.time()-started),'seconds',flush=True)

if __name__=='__main__':
    try:
        run()
    finally:
        save()
