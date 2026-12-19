"""Measure repository snapshots; do not download archives or run projects."""
from __future__ import annotations
import concurrent.futures, datetime, json, pathlib, re, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
MP = ROOT / "repository-manifest.json"
manifest = json.loads(MP.read_text(encoding="utf-8"))
HEADERS = {"User-Agent": "MedicalSimulation-SourceInventory", "Accept": "application/vnd.github+json"}

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=90) as response:
        return json.load(response)

def measure(args):
    repo, ref, original, extra = args
    metadata = get("https://api.github.com/repos/" + repo)
    tree = get("https://api.github.com/repos/" + repo + "/git/trees/" + ref + "?recursive=1")
    if tree.get("truncated"):
        raise ValueError("Truncated tree: " + repo)
    blobs = [node for node in tree["tree"] if node["type"] == "blob"]
    return {
        "repo": original or repo, "full_name": metadata["full_name"],
        "default_branch": metadata["default_branch"], "ref": ref,
        "extra_snapshot": extra, "size_kib": metadata["size"],
        "license": (metadata.get("license") or {}).get("spdx_id"),
        "commit_tree": tree["sha"], "truncated": False, "files": len(blobs),
        "bytes": sum(node.get("size", 0) for node in blobs),
        "submodules": [node["path"] for node in tree["tree"] if node["type"] == "commit"],
        "license_files": [node["path"] for node in blobs if node["path"].split("/")[-1] in (".gitattributes", ".gitmodules")],
    }

pending = [
    ("remotion-dev/remotion", "main", None, False),
    ("Genesis-Embodied-AI/genesis-world", "main", "Genesis-Embodied-AI/Genesis", False),
    ("Nurkan1/Anatria-3D", "v0.4.0", None, True),
]
results=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    jobs={pool.submit(measure,args):args for args in pending}
    for job in concurrent.futures.as_completed(jobs):
        args=jobs[job]
        try:
            row=job.result()
        except Exception as exc:
            row={"repo":args[0],"ref":args[1],"error":str(exc)}
        results.append(row)
        print(json.dumps({k:row.get(k) for k in ("repo","ref","bytes","files","error")}),flush=True)
rows=[row for row in manifest["repositories"] if row.get("bytes") is not None]+results
for row in rows:
    row.setdefault("full_name",row["repo"])
    row.setdefault("ref",row.get("default_branch","main"))

def attributes(row):
    notes={}
    for path in row.get("license_files",[]):
        if path not in (".gitattributes",".gitmodules"): continue
        url="https://raw.githubusercontent.com/"+row["full_name"]+"/"+row["ref"]+"/"+path
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers=HEADERS),timeout=35) as response:
                data=response.read(200_000).decode("utf-8",errors="replace")
            if path==".gitattributes":
                notes["lfs_rules"]=[s for s in data.splitlines() if "filter=lfs" in s and not s.lstrip().startswith("#")]
                notes["export_ignore_rules"]=[s for s in data.splitlines() if "export-ignore" in s and not s.lstrip().startswith("#")]
            else: notes["submodule_declarations"]=data
        except Exception as exc: notes[path+"_error"]=str(exc)
    return row,notes

with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
    for row,notes in pool.map(attributes,rows): row.update(notes)
manifest["repositories"]=rows
manifest["unavailable"]=[{"repo":"stan-smith/FossFLOW","reason":"Original GitHub URL returns 404. No unverified fork substituted."}]
manifest["unresolved"]=[r for r in results if r.get("error")]
manifest["checked_at_utc"]=datetime.datetime.now(datetime.timezone.utc).isoformat()
manifest["total_snapshot_bytes"]=sum(r.get("bytes",0) for r in rows)
manifest["snapshot_count"]=len([r for r in rows if r.get("bytes") is not None])
manifest["unique_available_repositories"]=len({r["full_name"].lower() for r in rows if r.get("bytes") is not None})
manifest["archive_bytes_known"]=False
manifest["archive_size_note"]="GitHub codeload HEAD returns no Content-Length. Sizes sum tracked Git blobs before compression, excluding external data, dependencies, submodules and LFS payloads."
MP.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")

def gb(n): return f"{n/1_000_000_000:.3f} GB"
def mib(n): return f"{n/1_048_576:.2f} MiB"
def label(url): return url.replace("https://","").replace("http://","")
links=json.loads((ROOT/"conversation-links.json").read_text(encoding="utf-8"))
url_re=re.compile(r"""https?://[^\s<>"'\[\]\(\)\*]+""".replace("'", "'"+chr(96)))
docs=[ROOT.parent/"MEDICAL-APP-RESEARCH.md",ROOT.parent/"MARKET-ANALYSIS-GULF-EGYPT.md"]
doc_links={}
for path in docs:
    for raw in url_re.findall(path.read_text(encoding="utf-8-sig")):
        url=raw.rstrip(".,;:،؛")
        doc_links.setdefault(url,set()).add(path.name)
user_urls=[r for r in links if "المستخدم" in r["origins"]]
assistant_urls=[r for r in links if "المساعد" in r["origins"] and r not in user_urls]
out=[
"# مصادر مشروع تطبيق تعليم جسم الإنسان","",
"تاريخ التجميع: 20 نوفمبر 2026 — بتوقيت الرياض.","",
"يجمع هذا الملف الروابط التي أرسلها المستخدم أو أوردها المساعد في نصوص المحادثة، ثم مستودعات البحث ومراجع الملفين المرفقين. أُزيل تكرار الروابط المتطابقة. لا تُدرج نتائج البحث العارضة غير المتعلقة بالمشروع، أو روابط جلسات العارض المحتوية على مفاتيح وصول.","",
f"الروابط الفريدة في نص المحادثة: **{len(links)}**.",
"UNIQUE_COUNT_PLACEHOLDER","",
"## المواقع التي أرسلها المستخدم","",
]
out += [f'- [{label(r["url"])}]({r["url"]})' for r in user_urls]
out += ["","## روابط المساعد في المحادثة",""]
out += [f'- [{label(r["url"])}]({r["url"]})' for r in assistant_urls]
out += ["","## المستودعات الموحدة وأحجام ملفاتها","",
"الأحجام للملفات المتتبعة قبل الضغط، وليست أحجام ZIP على الشبكة. ترخيص الكود لا يغطي تلقائيًا جميع النماذج والبيانات.","",
"| المستودع | النسخة | حجم الملفات | ملاحظات |","|---|---|---:|---|"]
for row in sorted(rows,key=lambda r:(r["full_name"].lower(),r["ref"])):
    notes=[]
    if row.get("extra_snapshot"): notes.append("نسخة إضافية مثبتة؛ كود Apache 2.0")
    if row.get("repo")!=row.get("full_name"): notes.append("تغيّر الاسم من "+row["repo"])
    if row.get("submodules"): notes.append("مستودعات فرعية خارج الحساب")
    if row.get("lfs_rules"): notes.append("أصول Git LFS الخارجية غير محسوبة")
    if row["repo"]=="tspiriev/Anatomia-Aperta-3D": notes.append("نماذج GLB منفصلة؛ المستودع توثيق فقط")
    if row["repo"]=="CognitionLabSNUC/open-anatomy-atlas": notes.append("التشريح يُنزل عند التشغيل")
    size=mib(row["bytes"]) if row.get("bytes") is not None else "غير محسوب"
    out.append(f'| [{row["full_name"]}](https://github.com/{row["full_name"]}) | {row["ref"]} | {size} | {"؛ ".join(notes)} |')
out.append("| [stan-smith/FossFLOW](https://github.com/stan-smith/FossFLOW) | — | غير متاح | الرابط الأصلي يعيد 404؛ لم يُستبدل بفرع غير مؤكد |")
for doc in docs:
    out += ["",f"## مراجع الملف المرفق: {doc.name}","",f"المصدر المحلي: [{doc.name}](../{doc.name}). المراجع محفوظة كما وردت؛ ليست كل الادعاءات مختبرة.",""]
    out += [f"- [{label(url)}]({url})" for url,origins in doc_links.items() if doc.name in origins]
extra=[
("Human Atlas: إعلان النسخة human-atlas.co","https://github.com/ashemag/human-atlas/issues/433"),
("Human Atlas: مصدر النماذج","https://human-atlas.co/ATTRIBUTION.md"),
("LearnAnatomy3D: شرح المطور","https://discourse.threejs.org/t/learnanatomy3d-interactive-human-anatomy-atlas-2-900-structures/95449"),
("Anatria: أوامر المشهد في v0.4.0","https://github.com/Nurkan1/Anatria-3D/blob/v0.4.0/engine/anatria_engine/scene_tools.py"),
("Anatria: حفظ الجلسات والملاحظات في v0.4.0","https://github.com/Nurkan1/Anatria-3D/blob/v0.4.0/src/stores/studyStore.ts"),
("Anatria: ترخيص الإصدار الحالي","https://github.com/Nurkan1/Anatria-3D/blob/main/LICENSE"),
("Plasticboy: مكتبة نماذج مدفوعة","https://plasticboyanatomy.com/"),
("Plasticboy: دمج النماذج في التطبيقات","https://plasticboyanatomy.com/pages/faq"),
("Plasticboy: الترخيص","https://plasticboyanatomy.com/pages/license"),
]
out += ["","## مراجع إضافية فُحصت أثناء البحث",""]+[f"- [{title}]({url})" for title,url in extra]
out += ["","## نطاق الحفظ","",
"- الخطة: أرشيف ZIP لملفات كل مستودع في نسخته المحددة، دون تاريخ Git أو تثبيت المتطلبات أو تنزيل البيانات الخارجية.",
"- فُصل Anatria v0.4.0 عن الفرع الحالي لاختلاف الترخيص.",
"- حفظ الروابط أو المستودعات لا يعني اعتماد الدقة العلمية أو صلاحية كل أصل للاستخدام التجاري.",
"- لا تتضمن القائمة مستودعات ظهرت فقط كاقتراحات بحث عارضة غير مفحوصة.",
]
final_urls={u.rstrip(".,;:،؛") for u in url_re.findall("\n".join(out))}
out=[s.replace("UNIQUE_COUNT_PLACEHOLDER",f"الروابط الخارجية الفريدة في هذا الملف، مع مراجع الملفين والمستودعات: **{len(final_urls)}**.") for s in out]
(ROOT/"SOURCES.md").write_text("\n".join(out)+"\n",encoding="utf-8")
total=manifest["total_snapshot_bytes"]
git_kib=sum(r.get("size_kib",0) for r in rows if not r.get("extra_snapshot"))
plan=[
"# خطة تنزيل المستودعات وحساب الحجم","",
"تاريخ الفحص: 20 نوفمبر 2026 — بتوقيت الرياض.","",
"## النتيجة","",
f'- حُصر 35 مستودعًا فريدًا؛ المتاح {manifest["unique_available_repositories"]}، ورابط FossFLOW الأصلي غير متاح.',
f'- عدد النسخ المقترح حفظها: **{manifest["snapshot_count"]}**، يشمل Anatria v0.4.0 الإضافية.',
f'- مجموع الملفات قبل الضغط: **{total:,} بايت = {gb(total)} = {total/1_073_741_824:.3f} GiB**.',
"- حجم التنزيل المضغوط الدقيق غير متاح قبل التنزيل؛ استجابة GitHub لا تتضمن Content-Length. المجموع أعلاه أساس تقدير محافظ وليس قياسًا لبايتات الشبكة.",
f'- حقل GitHub size للمستودعات المتاحة مجموعه **{gb(git_kib*1024)}**؛ ليس حجم ZIP ولا قياسًا دقيقًا لنسخ Git الكاملة.',
"","## ما يدخل في الخطة","",
"- ملفات الفروع الافتراضية الحالية لجميع المستودعات المتاحة، ونسخة مستقلة من Anatria v0.4.0.",
"- لا تشغيل للمشاريع، ولا تثبيت للحزم، ولا تنزيل لتاريخ Git الكامل.",
"","## ما لا يدخل في الأرقام","",
"- متطلبات npm/pip وبيئات البناء، وبرامج التثبيت وأوزان نماذج الذكاء الاصطناعي.",
"- محتوى Git submodules وملفات Git LFS الأصلية إن كانت مخزنة خارج Git.",
"- مجموعات النماذج المرتبطة خارجيًا مثل Anatomia Aperta، وتشريح Open Anatomy Atlas الذي يُحمّل عند التشغيل.",
"","## حالة التنفيذ","",
"لم يبدأ تنزيل أرشيفات المستودعات. اقتصر العمل على حصر الروابط وقراءة بيانات أحجام الملفات، التزامًا بطلب عرض الحجم أولًا.",
"","## الأحجام حسب المستودع","",
"| المستودع | النسخة | عدد الملفات | الحجم قبل الضغط |","|---|---|---:|---:|"]
for row in sorted(rows,key=lambda r:r.get("bytes",0),reverse=True):
    plan.append(f'| [{row["full_name"]}](https://github.com/{row["full_name"]}) | {row["ref"]} | {row.get("files","—")} | {mib(row.get("bytes",0))} |')
plan += ["","## إضافات غير داخلة في المجموع",""]
for row in rows:
    if row.get("submodules"): plan.append(f'- {row["full_name"]}: submodules = {", ".join(row["submodules"])}.')
    if row.get("lfs_rules"): plan.append(f'- {row["full_name"]}: Git LFS: '+", ".join(row["lfs_rules"]))
if manifest["unresolved"]: plan += ["","## أحجام لم يكتمل حسابها","",json.dumps(manifest["unresolved"],ensure_ascii=False,indent=2)]
(ROOT/"REPOSITORY-DOWNLOAD-PLAN.md").write_text("\n".join(plan)+"\n",encoding="utf-8")
print(json.dumps({"snapshots":manifest["snapshot_count"],"available_repos":manifest["unique_available_repositories"],"total_bytes":total,"total_GB":total/1e9,"total_GiB":total/2**30,"github_size_GB":git_kib*1024/1e9,"unique_links":len(final_urls),"lfs":[r["full_name"] for r in rows if r.get("lfs_rules")],"unresolved":manifest["unresolved"]},ensure_ascii=False),flush=True)

