"""Save source ZIP archives only; never install, extract, or execute repositories."""
import concurrent.futures, datetime, hashlib, json, pathlib, shutil, threading, time, urllib.request, zipfile

ROOT=pathlib.Path(__file__).resolve().parent
MP=ROOT/"repository-manifest.json"
manifest=json.loads(MP.read_text(encoding="utf-8"))
DEST=ROOT.parent/"repositories"/"archives"
DEST.mkdir(parents=True,exist_ok=True)
rows=[r for r in manifest["repositories"] if r.get("bytes") is not None]
free=shutil.disk_usage(DEST).free
if free < manifest["total_snapshot_bytes"] + 500_000_000:
    raise SystemExit("Insufficient free space for conservative archive budget.")
lock=threading.Lock()
state={"bytes":0,"done":0}
NETWORK_CAP=3_400_000_000
started=datetime.datetime.now(datetime.timezone.utc).isoformat()
results=[]

def inspect_archive(path):
    sha=hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""):
            sha.update(chunk)
    with zipfile.ZipFile(path) as archive:
        bad=archive.testzip()
        if bad: raise ValueError("Archive CRC failed: "+bad)
        members=archive.infolist()
        return sha.hexdigest(),len(members),sum(i.file_size for i in members)

def download(row):
    full=row["full_name"]
    ref=row["ref"]
    ref_kind="tags" if row.get("extra_snapshot") else "heads"
    filename=full.replace("/","--")+"--"+ref.replace("/","_")+".zip"
    path=DEST/filename
    part=DEST/(filename+".part")
    url="https://codeload.github.com/"+full+"/zip/refs/"+ref_kind+"/"+ref
    network=0
    for attempt in range(1,4):
        try:
            reused=path.exists()
            if not reused:
                request=urllib.request.Request(url,headers={"User-Agent":"MedicalSimulation-SourceArchive","Accept-Encoding":"identity"})
                with urllib.request.urlopen(request,timeout=60) as response, part.open("wb") as output:
                    while True:
                        chunk=response.read(1024*1024)
                        if not chunk:break
                        with lock:
                            state["bytes"]+=len(chunk)
                            if state["bytes"]>NETWORK_CAP:
                                raise RuntimeError("Conservative 3.4 GB network cap reached.")
                        network+=len(chunk)
                        output.write(chunk)
                sha,count,unpacked=inspect_archive(part)
                part.replace(path)
            else:
                sha,count,unpacked=inspect_archive(path)
            result={
                "repo":row["repo"],"full_name":full,"ref":ref,
                "archive":str(path),"archive_url":url,
                "archive_bytes":path.stat().st_size,
                "network_bytes":network,"unpacked_bytes":unpacked,
                "sha256":sha,"zip_entries":count,"crc_verified":True,
                "reused":reused,"downloaded_at_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
            }
            with lock:
                state["done"]+=1
                print(json.dumps({"done":state["done"],"total":len(rows),"repo":full,"ref":ref,"archive_MB":round(result["archive_bytes"]/1e6,2),"network_total_MB":round(state["bytes"]/1e6,2)},ensure_ascii=False),flush=True)
            return result
        except Exception as exc:
            if attempt==3 or "cap reached" in str(exc):
                return {"repo":row["repo"],"full_name":full,"ref":ref,"error":str(exc),"network_bytes":network}
            time.sleep(attempt*2)
    raise AssertionError("unreachable")

with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    futures={pool.submit(download,row):row for row in rows}
    for future in concurrent.futures.as_completed(futures):
        row=futures[future]
        try:result=future.result()
        except Exception as exc:result={"repo":row["repo"],"ref":row["ref"],"error":str(exc)}
        results.append(result)
        journal={"started_at_utc":started,"completed":len(results),"expected":len(rows),"network_bytes":state["bytes"],"results":results}
        (ROOT/"download-results.json").write_text(json.dumps(journal,ensure_ascii=False,indent=2),encoding="utf-8")

successful=[r for r in results if r.get("crc_verified")]
failed=[r for r in results if r.get("error")]
total_zip=sum(r["archive_bytes"] for r in successful)
total_unpack=sum(r["unpacked_bytes"] for r in successful)
index=[
"# أرشيف المستودعات المحفوظة","",
"تاريخ الحفظ: 20 نوفمبر 2026 — بتوقيت الرياض.","",
f"- اكتمل حفظ وفحص **{len(successful)} من {len(rows)}** نسخة.",
f"- حجم ملفات ZIP الفعلي: **{total_zip:,} بايت = {total_zip/1e9:.3f} GB = {total_zip/2**30:.3f} GiB**.",
f"- مجموع المحتوى داخل الأرشيفات قبل فك الضغط: **{total_unpack:,} بايت = {total_unpack/1e9:.3f} GB**.",
f'- بايتات الشبكة المسجلة في هذه العملية، شاملة أي محاولات إعادة: **{state["bytes"]:,} بايت**.',
"- حُفظت المصادر فقط؛ لم تُفك الأرشيفات ولم يُشغّل أو يُثبّت أي مشروع.",
"- لا تحتوي الأرشيفات على تاريخ Git؛ ترخيص الكود والبيانات محفوظ داخل كل أرشيف.",
"- نماذج أو متطلبات تُنزل من مصادر خارجية ليست مضمّنة في هذه التجميعة.",
"- FossFLOW غير محفوظ لأن الرابط الأصلي يعيد 404.",
"",
"| المستودع | النسخة | حجم ZIP | الملف المحلي |","|---|---|---:|---|",
]
for r in sorted(successful,key=lambda x:(x["full_name"].lower(),x["ref"])):
    name=pathlib.Path(r["archive"]).name
    index.append(f'| [{r["full_name"]}](https://github.com/{r["full_name"]}) | {r["ref"]} | {r["archive_bytes"]/1_048_576:.2f} MiB | [{name}](archives/{name}) |')
if failed:
    index+=["","## تنزيلات لم تكتمل",""]
    index += [f'- {r["repo"]} ({r["ref"]}): {r["error"]}' for r in failed]
(DEST.parent/"REPOSITORY-INDEX.md").write_text("\n".join(index)+"\n",encoding="utf-8")
(DEST.parent/"SHA256SUMS.txt").write_text("\n".join(r["sha256"]+"  archives/"+pathlib.Path(r["archive"]).name for r in sorted(successful,key=lambda r:r["archive"]))+"\n",encoding="utf-8")
plan=ROOT/"REPOSITORY-DOWNLOAD-PLAN.md"
text=plan.read_text(encoding="utf-8")
text=text.replace("لم يبدأ تنزيل أرشيفات المستودعات. اقتصر العمل على حصر الروابط وقراءة بيانات أحجام الملفات، التزامًا بطلب عرض الحجم أولًا.",f"عُرض الحجم التقديري للمستخدم قبل التنزيل. اكتمل تنزيل {len(successful)} من {len(rows)} أرشيفًا، بحجم ZIP فعلي {total_zip/1e9:.3f} GB. فُحصت سلامة CRC لكل أرشيف ناجح. الفهرس المحلي في ../repositories/REPOSITORY-INDEX.md.")
plan.write_text(text,encoding="utf-8")
print(json.dumps({"success":len(successful),"failed":failed,"zip_bytes":total_zip,"unpacked_bytes":total_unpack,"network_bytes":state["bytes"],"destination":str(DEST)},ensure_ascii=False),flush=True)

