"""Serve the archived sites locally, without forwarding requests to their servers."""
import html
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import threading
import urllib.parse as up
from archive import normalize

ROOT=Path(__file__).resolve().parent
PORTS={'virtualverse.studio':8765,'medsim.virtualverse.studio':8766}

GUARD=r'''<script data-local-reference>
(()=>{
 const ports={'virtualverse.studio':8765,'medsim.virtualverse.studio':8766};
 const rewrite=u=>{try{let x=new URL(u,location.href);if(ports[x.hostname])x=new URL('http://127.0.0.1:'+ports[x.hostname]+x.pathname+x.search+x.hash);return x.href}catch{return u}};
 const local=u=>{try{return ['127.0.0.1','localhost'].includes(new URL(u,location.href).hostname)}catch{return false}};
 const oldFetch=window.fetch.bind(window);
 const report=(kind,values)=>{try{oldFetch('/__reference-diagnostics',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({kind,page:location.pathname,details:values.map(v=>v instanceof Error?(v.stack||v.message):String(v)).join('\n').slice(0,16000)})}).catch(()=>{})}catch{}};
 window.addEventListener('error',e=>report('error',[e.error||e.message,e.filename,e.lineno]));
 window.addEventListener('unhandledrejection',e=>report('rejection',[e.reason]));
 const originalError=console.error.bind(console);console.error=(...args)=>{report('console.error',args);originalError(...args)};
 window.fetch=(input,options={})=>{let u=rewrite(typeof input==='string'||input instanceof URL?String(input):input.url);let m=(options.method||input.method||'GET').toUpperCase();if(!local(u)||!['GET','HEAD'].includes(m))return Promise.resolve(new Response(JSON.stringify({error:'Reference archive: live service unavailable'}),{status:503,headers:{'Content-Type':'application/json'}}));return oldFetch(u,options)};
 const oldOpen=XMLHttpRequest.prototype.open,oldSend=XMLHttpRequest.prototype.send;
 XMLHttpRequest.prototype.open=function(m,u,...rest){this.__referenceBlocked=!['GET','HEAD'].includes(String(m).toUpperCase())||!local(rewrite(u));return oldOpen.call(this,m,this.__referenceBlocked?'/__reference-unavailable':rewrite(u),...rest)};
 XMLHttpRequest.prototype.send=function(data){return oldSend.call(this,this.__referenceBlocked?null:data)};
 navigator.sendBeacon=()=>false;
 try{navigator.serviceWorker.register=()=>Promise.reject(new Error('Reference archive'))}catch{}
 window.WebSocket=class{constructor(){throw new Error('Reference archive: live connections disabled')}};
 document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();alert('Saved reference only. This form does not submit to the original website.');},true);
 document.addEventListener('click',e=>{let a=e.target.closest&&e.target.closest('a[href]');if(!a||e.ctrlKey||e.metaKey||e.shiftKey||a.target==='_blank'||a.hasAttribute('download'))return;let u=new URL(rewrite(a.href),location.href);if(local(u)&&u.pathname!==location.pathname){e.preventDefault();e.stopImmediatePropagation();location.href=u.href}},true);
})();
</script>'''

def read_manifest():
    try:return json.loads((ROOT/'manifest.json').read_text('utf-8'))
    except (FileNotFoundError,json.JSONDecodeError):return {}

def asset_route(rec):
    return '/__assets/'+Path(rec['file']).name

def local_url(url,manifest):
    p=up.urlsplit(url)
    if p.hostname in PORTS:
        return 'http://127.0.0.1:'+str(PORTS[p.hostname])+p.path+('?' + p.query if p.query else '')
    rec=manifest.get(normalize(url))
    return asset_route(rec) if rec and 'file' in rec else url

def transform(body,mime,url,manifest,interactive=False):
    if not any(t in mime for t in ('html','javascript','css','json','xml')):return body
    txt=body.decode('utf-8','replace')
    flight_scripts=[]
    if 'html' in mime and interactive:
        # Flight contains byte-counted text records. Changing URLs inside these
        # records corrupts the stream and produces React error 412.
        def preserve_flight(match):
            script=match.group(0)
            if '__next_f' not in script:return script
            flight_scripts.append(script)
            return '<!--REFERENCE_FLIGHT_'+str(len(flight_scripts)-1)+'-->'
        txt=re.sub(r'<script\b[^>]*>[\s\S]*?</script\s*>',preserve_flight,txt,flags=re.I)
    # Change full origin references, including links and Next image URLs.
    for host,port in PORTS.items():
        txt=txt.replace('https://'+host,'http://127.0.0.1:'+str(port))
        txt=txt.replace('https:\\/\\/'+host,'http:\\/\\/127.0.0.1:'+str(port))
    # External files are self-contained where a download exists.
    for remote,rec in manifest.items():
        if up.urlsplit(remote).hostname not in PORTS and 'file' in rec:
            txt=txt.replace(remote,asset_route(rec))
    if 'css' in mime:
        def fix_css(m):
            value=m.group(2)
            target=manifest.get(normalize(value,url))
            if target and 'file' in target:return 'url('+m.group(1)+asset_route(target)+m.group(1)+')'
            return m.group(0)
        txt=re.sub(r'''url\(\s*(["']?)([^\s)"']+)\1\s*\)''',fix_css,txt)
    if 'html' in mime:
        if not interactive:
            if up.urlsplit(url).hostname=='virtualverse.studio':
                # The studio ships its own no-JavaScript layout: activate it
                # when app scripts are intentionally removed from the archive.
                txt=re.sub(r'</?noscript\b[^>]*>','',txt,flags=re.I)
            # Archived Next/React apps cannot reliably hydrate without their live
            # services. Preserve the server-rendered reference instead.
            txt=re.sub(r'<script\b[^>]*>[\s\S]*?</script\s*>','',txt,flags=re.I)
            txt=re.sub(r'<link\b(?=[^>]*\bas=["\x27]script["\x27])[^>]*>','',txt,flags=re.I)
            reference_style='''<style data-reference-mode>
            [style*="opacity:0"],[style*="opacity: 0"]{opacity:1!important;transform:none!important}
            .reference-mode-bar{position:relative;z-index:2147483647;background:#172033;color:#fff;padding:10px 16px;font:13px/1.5 system-ui;direction:ltr;text-align:center}
            .reference-mode-bar a{color:#b9dbff;text-decoration:underline}
            </style>'''
            txt=re.sub(r'</head>',reference_style+'</head>',txt,count=1,flags=re.I)
            bar='<div class="reference-mode-bar">Saved design reference · Live app features disabled · <a href="?reference-interactive=1">Try interactive mode</a></div>'
            txt=re.sub(r'<body([^>]*)>',lambda m:m.group(0)+bar,txt,count=1,flags=re.I)
        txt=re.sub(r'<head([^>]*)>',lambda m:m.group(0)+GUARD,txt,count=1,flags=re.I)
    for index,script in enumerate(flight_scripts):
        txt=txt.replace('<!--REFERENCE_FLIGHT_'+str(index)+'-->',script)
    return txt.encode('utf-8')

def overview(manifest):
    rows=[]
    counts={h:0 for h in PORTS}
    for url,r in sorted(manifest.items()):
        p=up.urlsplit(url)
        if 'file' not in r or 'text/html' not in r.get('mime','') or p.hostname not in PORTS:continue
        counts[p.hostname]+=1
        rows.append('<a class="page" target="_blank" href="'+html.escape(local_url(url,manifest))+'"><span>'+html.escape(p.hostname)+'</span>'+html.escape(p.path)+'</a>')
    total=sum(r.get('bytes',0) for r in manifest.values())/1024**2
    return ('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Website reference library</title><style>
    *{box-sizing:border-box}body{margin:0;background:#10141b;color:#e8edf4;font:16px/1.6 system-ui}main{max-width:1100px;margin:60px auto;padding:24px}h1{font-size:44px;line-height:1.1}p{color:#aebacc}.cards{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin:32px 0}.card{display:block;background:#1b2330;border:1px solid #344257;border-radius:18px;padding:28px;color:#fff;text-decoration:none}.card strong{font-size:24px}.card small{display:block;color:#aebacc}a{color:#a6d7ff}input{width:100%;padding:16px;background:#1b2330;border:1px solid #344257;color:white;border-radius:10px;margin:16px 0}.page{display:block;padding:12px;border-bottom:1px solid #273344;text-decoration:none;overflow-wrap:anywhere}.page[hidden]{display:none}.page span{display:inline-block;min-width:270px;color:#aebacc;font-size:13px}code{color:#d4e7ff}details{margin:20px 0}@media(max-width:650px){.cards{grid-template-columns:1fr}h1{font-size:32px}.page span{display:block}}
    </style><main><p>LOCAL REFERENCE LIBRARY · CAPTURED 17 NOVEMBER 2026</p><h1>Two websites.<br>One reference collection.</h1><p>Public pages and downloadable assets preserved for design study. Original branding is retained to identify the source. Live AI, accounts, payments, forms and private dashboards are not included.</p><div class="cards"><a class="card" href="http://127.0.0.1:8765/" target="_blank"><strong>Virtual Verse Studio ↗</strong><small>3D studio, portfolio and services · '''+str(counts['virtualverse.studio'])+''' saved pages</small></a><a class="card" href="http://127.0.0.1:8766/en" target="_blank"><strong>MedSim ↗</strong><small>Product, public cases and learning pages · '''+str(counts['medsim.virtualverse.studio'])+''' saved pages</small></a></div><p>'''+str(len(rows))+''' HTML pages · '''+f'{total:.1f}'+''' MB of original files. <a href="http://127.0.0.1:8766/ar" target="_blank">MedSim Arabic ↗</a></p><details><summary>About this archive</summary><p>Some interactions need unavailable server services. Local form submissions and outbound API calls are blocked. Original files and checksums are retained in originals/ and manifest.json. See README.md and DESIGN-NOTES.md for scope, limitations and reuse notes.</p></details><input id="filter" placeholder="Search saved pages: pricing, projects, patients, exams…" aria-label="Search saved pages"><div id="pages">'''+''.join(rows)+'''</div><script>document.querySelector('#filter').addEventListener('input',e=>document.querySelectorAll('.page').forEach(p=>p.hidden=!p.textContent.toLowerCase().includes(e.target.value.toLowerCase())))</script></main></html>''').encode()

class Handler(BaseHTTPRequestHandler):
    def log_message(self,fmt,*args):
        if len(args)>1 and str(args[1]) not in ('200','206','304'):print(fmt%args,flush=True)
    def do_HEAD(self):self.do_GET(head=True)
    def do_POST(self):
        if self.path=='/__reference-diagnostics':
            size=int(self.headers.get('Content-Length','0'))
            if size>24000:self.send_error(413);return
            try:
                entry=json.loads(self.rfile.read(size))
                with (ROOT/'browser-errors.jsonl').open('a',encoding='utf-8') as log:log.write(json.dumps(entry,ensure_ascii=False)+'\n')
                self.send_response(204);self.end_headers()
            except (ValueError,OSError):self.send_error(400)
            return
        self.send_error(503,'Reference archive: live services unavailable')
    def do_GET(self,head=False):
        manifest=read_manifest()
        if self.server.server_port==8764:
            body=overview(manifest);mime='text/html; charset=utf-8'
        else:
            host=next(k for k,v in PORTS.items() if v==self.server.server_port)
            request_parts=up.urlsplit(self.path)
            query=up.parse_qsl(request_parts.query,keep_blank_values=True)
            interactive=('reference-interactive','1') in query
            query=[(k,v) for k,v in query if k!='reference-interactive']
            request_path=up.urlunsplit(('', '',request_parts.path,up.urlencode(query),''))
            url=normalize('https://'+host+request_path)
            rec=manifest.get(url)
            if (not rec or 'file' not in rec) and not request_parts.path.startswith(('/_next/','/api/')):
                candidate=manifest.get(normalize('https://'+host+request_parts.path.rstrip('/')))
                if candidate and 'text/html' in candidate.get('mime',''):rec=candidate
            if self.path.startswith('/__assets/'):
                name=self.path.split('/')[-1].split('?')[0]
                pair=next(((u,r) for u,r in manifest.items() if 'file' in r and Path(r['file']).name==name),None)
                if pair:url,rec=pair
            # Next image optimization is already baked into URL records where available.
            if not rec or 'file' not in rec:
                with (ROOT/'missing-requests.jsonl').open('a',encoding='utf-8') as log:log.write(json.dumps({'url':url,'request':self.path})+'\n')
                self.send_error(404,'Not captured: private, live-only, or unavailable resource')
                return
            mime=rec['mime'];body=transform((ROOT/rec['file']).read_bytes(),mime,url,manifest,interactive)
        status=200
        # Video seek support.
        range_header=self.headers.get('Range')
        if range_header and range_header.startswith('bytes='):
            try:
                start,end=range_header[6:].split('-',1)
                start=int(start or 0);end=min(int(end) if end else len(body)-1,len(body)-1)
                total=len(body);body=body[start:end+1];status=206
                self.send_response(status);self.send_header('Content-Range',f'bytes {start}-{end}/{total}')
            except ValueError:self.send_response(status)
        else:self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Accept-Ranges','bytes')
        self.send_header('Access-Control-Allow-Origin','*')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Reference-Archive','Public snapshot; no live backend')
        self.end_headers()
        if not head:
            try:self.wfile.write(body)
            except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):pass

if __name__=='__main__':
    servers=[]
    for port in (8764,8765,8766):
        server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
        servers.append(server)
        threading.Thread(target=server.serve_forever,daemon=True).start()
    print('Reference library: http://127.0.0.1:8764',flush=True)
    print('Studio: http://127.0.0.1:8765 | MedSim: http://127.0.0.1:8766/en',flush=True)
    try:threading.Event().wait()
    except KeyboardInterrupt:
        for server in servers:server.shutdown()
