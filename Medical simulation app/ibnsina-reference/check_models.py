"""Check model catalogs against archived binary chunks without starting WebGL."""
import json
import gzip
from pathlib import Path
from archive import normalize

ROOT=Path(__file__).resolve().parent
manifest=json.loads((ROOT/'manifest.json').read_text('utf-8'))
catalogs=[]
gaps=[]
unavailable_variants=[]
checks=0
for url,rec in manifest.items():
    if '/models/' not in url or not url.endswith('.json') or 'file' not in rec:continue
    data=json.loads((ROOT/rec['file']).read_text('utf-8'))
    chunks=data.get('chunks',[])
    catalogs.append({'url':url,'parts':len(data.get('parts',[])),'chunks':len(chunks)})
    for chunk in chunks:
        available=False
        for key,size_key in [('url','bytes'),('gzip','gzipBytes'),('mesh','meshGzipBytes')]:
            if not chunk.get(key):continue
            target=normalize(chunk[key],url)
            saved=manifest.get(target,{})
            checks+=1
            if 'file' not in saved:unavailable_variants.append({'url':target,'issue':'not saved'})
            elif chunk.get(size_key) is not None and saved['bytes']!=chunk[size_key]:
                gaps.append({'url':target,'issue':'size differs','expected':chunk[size_key],'saved':saved['bytes']})
            else:
                available=True
                if key in ('gzip','mesh'):
                    try:
                        decoded=gzip.decompress((ROOT/saved['file']).read_bytes())
                        expected=chunk.get('bytes' if key=='gzip' else 'meshBytes')
                        if expected is not None and len(decoded)!=expected:
                            gaps.append({'url':target,'issue':'decompressed size differs','expected':expected,'actual':len(decoded)})
                    except (OSError,EOFError) as error:gaps.append({'url':target,'issue':'gzip validation failed','error':str(error)})
        if not available:gaps.append({'catalog':url,'chunk':chunk.get('url'),'issue':'no verified binary variant saved'})
report={'catalogs':catalogs,'binary_references_checked':checks,'gaps':gaps,'unavailable_variants':unavailable_variants,'visual_webgl_test':'Not performed'}
(ROOT/'model-verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
if not catalogs or gaps:raise SystemExit(1)
