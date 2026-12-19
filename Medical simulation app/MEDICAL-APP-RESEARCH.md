# Interactive 3D / Simulation — research pulled from my bookmarks

**Goal:** a web app for medical students with interactive learning tools and body simulation.

Everything below came out of `data/catalog.json` (2,279 saved items). I searched for
3D / WebGL, interactive design, simulation / physics, anatomy, and learning tools, got
**81 matches**, and curated them here. Each entry carries its catalog `id` so you can
find it in the feed, plus the original post link.

> Search used: `3d|three.js|webgl|webgpu|shader|blender|gltf` ·
> `gsap|framer|lottie|scroll-driven|canvas|interactive` ·
> `simulat|physics|particle|fluid|rigid body` ·
> `anatom|muscle|organ|brain|heart|physiolog|تشريح` · `flashcard|spaced repetition|quiz`

---

## ⭐ Start here — someone already built exactly this, open source

### Interactive 3D human anatomy explorer (three.js)

- **Repo:** https://github.com/thebuggeddev/anatomy
- **Post:** https://x.com/Moath_Abuaysha/status/2116294527443140716 — @Moath_Abuaysha, 2026-10-30
- **Catalog id:** `x_bm_2116294527443140716` (615 likes / 495 bookmarks)

> "An interactive 3D human anatomy explorer built using threejs"

Pick an organ, zoom and rotate it, click hotspots that explain each part. This is your
reference implementation. How it was built, per the thread:

1. Organ images generated with AI
2. **Tripo** converted those images into 3D models
3. **Codex + Three.js** assembled it into an in-browser interactive experience

**The engineering lesson worth stealing:** the hard part wasn't displaying organs, it was
performance. The author got total model size from **~900 MB down to 28.6 MB (≈97% reduction)**
with per-organ lazy loading. Budget for this from day one — med students will open this on
campus wifi and mid-range phones.

**⚠️ The warning in that same thread matters more for you than for him:**

> "النماذج المولّدة تحتاج مراجعة تشريحية؛ جمال الشكل ما يضمن دقّته"
> *AI-generated models need anatomical review — looking good doesn't make it accurate.*

For a hobby demo that's a footnote. For a tool medical students revise from, an anatomically
wrong model is a genuine harm. Plan a review step with a qualified anatomist, and don't ship
AI-generated geometry as factual reference without it. See [Gaps](#gaps--what-your-bookmarks-dont-cover) below.

---

## Core 3D web stack

From a 7-repo thread — https://x.com/thegreatest_sv/status/2118724335905148990
(@thegreatest_sv, 2026-11-06, 617 bookmarks) · id `x_bm_2118724335905148990`

| Library | What it gives you | Link |
|---|---|---|
| **Three.js** | The 3D engine. Interactive scenes, realistic materials, lighting, animation. | https://github.com/mrdoob/three.js |
| **React Three Fiber** | Three.js as React components — the right call if the app is React. | https://github.com/pmndrs/react-three-fiber |
| **Drei** | Ready-made cameras, environments, reflections, glass, orbit controls. Saves weeks. | https://github.com/pmndrs/drei |
| **React Three Rapier** | Real-time physics: collisions, falling, bouncing. | https://github.com/pmndrs/react-three-rapier |
| **React Postprocessing** | Bloom, depth of field, cinematic polish. | https://github.com/pmndrs/react-postprocessing |
| **Theatre.js** | Keyframe/camera choreography — guided "tours" through a model. | https://github.com/theatre-js/theatre |
| **Blender MCP** | Let Claude drive Blender to build and edit models. | https://github.com/ahujasid/mcp-for-blender |

**Why R3F + Drei specifically:** your app needs clickable hotspots, synced UI panels, and
lesson state. Doing that in raw Three.js means hand-rolling React↔scene glue; R3F makes
each organ a component with normal props and events.

### Also saved

- **PlayCanvas** — free open-source web 3D engine, now with streamed-LOD Gaussian Splats.
  Relevant if you ever use **photogrammetry of real specimens** instead of modelled geometry.
  https://x.com/playcanvas/status/1987885430768116081 · id `x_bm_1987885430768116081`
- **WebGPU is now in Chrome, Edge, Firefox and Safari** — GPU compute in the browser, much
  faster than WebGL, and it's what makes real simulation (not just rendering) viable client-side.
  Good Arabic explainer: https://x.com/SultanAlFardan/status/1997590875573002651 · id `x_bm_1997590875573002651`

---

## Animation & simulation toolbox

From a 20-repo thread — https://x.com/e1genqq/status/2116270712390316375
(@e1genqq, 2026-10-30, **12,732 bookmarks**) · id `x_bm_2116270712390316375`

Most relevant to you:

- **Manim** — animated diagrams, equations, explainers (the 3Blue1Brown engine). Ideal for
  physiology curves, pharmacokinetics, action potentials. https://github.com/ManimCommunity/manim
- **Jolt Physics** — collisions, rigid **and soft** bodies. Soft-body is the one that matters
  for tissue/organ deformation. https://github.com/jrouwe/JoltPhysics
- **Three.quarks** — particle systems (blood flow, diffusion, gas exchange). https://github.com/Alchemist0823/three.quarks
- **Tweakpane** — live sliders for scene parameters. Turns a static model into a
  "what happens if I raise the dose / drop the pH" teaching tool. https://github.com/cocopon/tweakpane
- **Three GPU Pathtracer** — photoreal lighting when you need a hero render. https://github.com/gkjohnson/three-gpu-pathtracer
- **Motion** — UI animation and layout transitions. https://github.com/motiondivision/motion
- **Anime.js** — timeline choreography. https://github.com/juliangarnier/anime
- **Lottie** — lightweight vector animation playback. https://github.com/airbnb/lottie-web
- **Remotion** — video programmatically from React (+ official agent skills), for lecture clips.
  https://github.com/remotion-dev/remotion · https://github.com/remotion-dev/skills
- **WhisperX** — word-level caption timing (you already run Whisper locally in this project).
  https://github.com/m-bain/whisperX
- **CosyVoice** — multilingual voiceover, incl. Arabic narration. https://github.com/QwenAudio/CosyVoice

Supporting cast from the same thread: **postprocessing**, **ComfyUI**, **librosa**,
**OBS Studio**, **LosslessCut**, **FFmpeg**.

### Heavier physics

- **Genesis** — open-source generative physics engine, pure Python, 10–80× faster than
  Isaac Gym/MJX. Overkill for a web app, but the reference if you ever need real
  biomechanics offline and bake results into the browser.
  https://github.com/Genesis-Embodied-AI/Genesis · docs https://genesis-world.readthedocs.io/
  · https://x.com/zhou_xian_/status/1869511650782658846 · id `x_bm_1869511650782658846`
- **Sileo** — physics-based toast component for React, SVG morphing + spring animations.
  Small, but good taste for UI feel. https://sileo.aaryan.design/ · id `x_bm_2022985705862139984`

---

## Precedents — study these before designing yours

These are the closest existing things to what you're building. Several are *specifically*
anatomy/biology education.

### 3D book on bones and muscles (closest pedagogical match)

@techartist_ — **10 interactive lessons**, bones and joints → levers and planes → the proteins
inside a muscle, with a test at the end. Built around da Vinci's idea of muscles as cords along
their line of pull: you **pull each cord and the joint moves**.

- https://x.com/techartist_/status/2119850623315456188 · id `x_bm_2119850623315456188` (1,194 bookmarks)
- https://x.com/techartist_/status/2119481246275486150 · id `x_bm_2119481246275486150`

That pull-the-cord interaction is a better teaching primitive than a rotatable mesh — the
student *does* something and sees the consequence. Worth copying directly.

### 3D biology book — follow one carbon atom

@exploraX_ built a 3D biology book tracing a single carbon atom:
`bowl → mouth → small intestine → gut wall → heart → muscle → lungs → leaf → field`.
A journey-through-the-body narrative spine, rather than an organ menu.

- https://x.com/exploraX_/status/2114639979703939079 · id `x_bm_2114639979703939079`
- Same author's engineering version: a 1961 Lamborghini tractor diesel you can start, load,
  cut open and blow apart — **"no blender, no assets, no textures. Just code."**

### Live human cell rig — real equations, not decoration

The most ambitious simulation in your bookmarks. Not a cartoon — it solves actual physiology:

- **Nernst equation** for membrane potential from the K⁺ gradient (`E = RT/zF · ln([K⁺]o/[K⁺]i)`) → −88.0 mV
- **Michaelis–Menten** fitted to measured flux, returning vmax and Km per enzyme
- **Diffusion PDE** (`∂C/∂t = D∇²C`) integrated with RK45 across the cell volume
- Live assay panel: glucose uptake, ROS, Ca²⁺ flux, lactate, caspase-3, telomerase
- Gene-expression heatmap (log2FC across TP53, MYC, ALK, CYP3A4, HNF4α, APOA1, GAPDH, ACTB)

https://x.com/Flandermaxx/status/2114485035357106485 · id `x_bm_2114485035357106485`

**This is the model for "body simulation" done right** — compute the real equation and show
the number, instead of animating a plausible-looking loop. Directly applicable to teaching
membrane potentials, enzyme kinetics and drug diffusion.

### Confidence-weighted biological model — the idea I'd steal for a medical app

A biological model that renders **only what its data can defend**: structure opacity is driven
by evidence strength. Well-measured parts are solid; thin evidence is faint; anything resting
on a single paper is outlined, not filled. On first render, **about a third of the organism came
out translucent**, and two structures "everyone teaches" traced back to one 1998 study.

https://x.com/0xCodio/status/2112491166285345261 · id `x_bm_2112491166285345261`

For a medical education tool this solves a real problem: it stops you presenting
uncertain anatomy with the same authority as settled anatomy. It's also a strong
answer to the accuracy warning flagged at the top.

### Other interactive-explainer patterns

- **Visual Learning** — everyday machines in code, opened up; press steps and watch parts work,
  or switch to Auto. https://visual-learning.app/ · id `x_bm_2111843890324001053` (1,881 bookmarks)
- **Pascal Architecture** — visual encyclopedia with illustrated guides + interactive models.
  Good navigation/IA reference for a large structured subject. https://architecture.pascal.app/ · id `x_bm_2110010920839561542`
- **Flat Pack, Step by Step** — IKEA manuals rebuilt in 3D, each step rotatable.
  Excellent model for **procedural** teaching (think clinical skills, surgical steps).
  https://sael.net/flatpack/ · id `x_bm_2112178744937103607`
- **Interactive particle playground** — three.js + MediaPipe, control particles with your hands.
  MediaPipe is the route to **webcam gesture control**, and also to posture/joint tracking.
  https://x.com/averycode/status/2009302877563703384 · id `x_bm_2009302877563703384`
- Picture → working 3D machine, in code: robot **octopus** (202 links, 480 wheels, 2,616 lines)
  and robot **scorpion** (~300 parts, exploded views, 360° turntable).
  id `x_bm_2116289885870981296` · id `x_bm_2117244612767051881`
  → The exploded-view + "take it apart piece by piece" interaction transfers straight to anatomy.

---

## Asset pipeline (getting models in)

- **Tripo** — image → 3D model. The step that made the anatomy explorer possible. (Named in
  `x_bm_2116294527443140716`; no direct link was saved.)
- **Blender MCP** — Claude builds/edits 3D scenes for you. https://github.com/ahujasid/mcp-for-blender
- **NVIDIA SimReady Assets** — 2,575+ simulation-ready 3D assets, 472 GB, free on Hugging Face,
  with **real physical properties and semantic labels** (not just meshes). No medical content,
  but the gold standard for what "simulation-ready" should mean.
  https://x.com/EngMoElgaraihy/status/2114642098704019792 · id `x_bm_2114642098704019792`
- **Lemo-Opuscar** — 66 code-based motion/animation styles, no video model.
  https://github.com/lemomo-ai/lemo-opuscar · id `x_bm_2117258315784729016`

---

## AI-assisted authoring (fast content production)

Your lessons are the real cost of this project, not the engine. These shorten that.

- **"Anatomy" Claude skill** — send one photo, get back an interactive 3D model explaining how
  the thing works, written in code, click to see inside. Demo used a coffee machine and explicitly
  pitches it for *simplifying ideas for students*. TikTok you saved: https://vt.tiktok.com/ZSp2rK4Eq/ · id `item_1620`
- **PrettySites** — used to build an interactive 3D biology site (cell / biological model) you can
  rotate, zoom and explore in-browser; author shared the prompt and files.
  https://prettysites.io/?prompt · id `x_bm_2117843569088037173`
- **"Living book" prompt (كتاب تفاعلي حي)** — paste lesson page images into Claude, get an
  interactive experience with sound and motion, Arabic or English. Two saved versions:
  - Full prompt (Notion): id `x_bm_2116837714771247229`
  - Steps + prompt (Drive): https://drive.google.com/drive/folders/1qpyG_RUHEazqtn46vPwEFlcQKFj6RaxW · id `x_bm_2115544060618531058`

  Both are directly usable for turning your existing medical course material into interactive lessons.

---

## Visual polish

- **Scrolltide** — 600+ design prompts, 200+ components with full source for 3D and scroll-driven
  sites. https://www.scrolltide.co/
- **Scroll Shaders** — 117 animated WebGL shaders, copy as React or HTML. https://scrollshaders.com/
- **Backgrounds Supply** — backgrounds, wallpapers, gradients. https://backgrounds.supply/
- **CTA Gallery** — CTA inspiration. http://cta.gallery
- **Refero Styles** — real product design styles. http://styles.refero.design

All five from https://x.com/amananimates/status/2119737913541791783 · id `x_bm_2119737913541791783`

- **Lottielab templates** — free motion-graphics templates. https://www.lottielab.com/templates · id `x_bm_2016177861879537963`

---

## App scaffolding & dev tooling

- **next-supa-shad-template** — Next.js + Supabase + shadcn starter. Covers auth, DB and UI, so
  you can spend your time on the 3D. https://github.com/alexandros-lekkas/next-supa-shad-template · id `x_bm_1970906997991051521`
- **Liam ERD** — auto-generates interactive ER diagrams from your schema. Useful once you model
  lessons/progress/question banks. https://github.com/liam-hq/liam · id `x_bm_1923370638200160542`
- **CodeFlow** — paste a GitHub URL, get an interactive architecture map, runs in-browser.
  Handy for reading the anatomy repo. https://github.com/braedonsaunders/codeflow · id `x_bm_2012054399577723286`
- **FossFLOW** — 3D isometric architecture diagrams, local-only. https://github.com/stan-smith/FossFLOW · id `x_bm_1957578171970154555`

---

## Suggested build path

1. **Clone and run** https://github.com/thebuggeddev/anatomy — it's your closest starting point,
   and tells you fastest whether to fork it or start fresh.
2. **Lock the stack:** Next.js + React Three Fiber + Drei. Add Rapier only when you
   actually need physics.
3. **Solve the asset problem early** — it's the real bottleneck. Decide now between
   AI-generated (fast, needs anatomical review) and licensed validated models (costly, defensible).
   Match the 28.6 MB / lazy-load budget.
4. **Build one lesson end to end** before scaling. Steal the pull-the-cord interaction from
   the bones-and-muscles book — one joint, one muscle group, one quiz at the end.
5. **Add real computation where it teaches**, following the cell rig: show the Nernst number,
   don't animate a vague glow. Expose parameters with Tweakpane.
6. **Adopt confidence-weighted rendering** from `x_bm_2112491166285345261`. In a medical tool,
   visibly distinguishing well-established from uncertain structures is a feature, not a caveat.

---

## Gaps — what your bookmarks *don't* cover

Being straight with you: the archive is strong on **3D web engines, interactive-explainer
craft and AI authoring**, and has **nothing** on the medical-specific infrastructure. You'll
need to source these separately:

- **Validated anatomical models with licensing** — no BodyParts3D, Z-Anatomy, Open Anatomy,
  Visible Human, or commercial (Complete Anatomy / Visible Body / BioDigital) references saved.
  This is your biggest unknown, and the accuracy warning above makes it the critical path.
- **Anatomical review workflow** — flagged as a risk in your own bookmark, with no solution saved.
- **DICOM / medical imaging in the browser** (Cornerstone.js, OHIF) — nothing saved, and you'll
  want it if real scans ever feature.
- **Spaced repetition / question-bank engines** — `health_fitness` and `learning_study` have
  study-technique content, but no SR algorithm (FSRS/Anki) or OSCE/USMLE item-bank tooling.
- **Accessibility for 3D** — keyboard navigation and screen-reader alternatives for a rotatable
  mesh. Not covered anywhere in the archive; it will matter for an educational institution.
- **Medical-content regulation** — whether a study aid needs disclaimers or review sign-off in
  your jurisdiction.

Say the word and I'll research any of these and extend this file.

---

### Reproducing this search

```powershell
# the themed search that produced these 81 matches
py -3.13 scripts/find_3d.py          # if you keep the script
# or browse in the feed:
py -3.13 scripts/build_feed.py       # then filter subject = برمجة وتطوير / ذكاء اصطناعي
```

In the feed, search any `id` above (e.g. `x_bm_2116294527443140716`) or a term like
`three.js`, `anatomy`, `تشريح`, `simulation` to pull the original post with its media,
link previews and engagement stats.

---

## متابعة البحث: كتب ومشاريع قابلة للتحويل إلى تعليم تفاعلي — 21 نوفمبر 2026

هذه الجولة تكمل مصادر التشريح السابقة بمحتوى دروس ومحركات محاكاة. راجعت صفحات الناشرين وملفات README والتراخيص؛ لم أشغّل المشاريع الجديدة ولم أختبر صحة نماذجها الطبية. أفكار التحويل والترتيب أدناه اقتراحات للمشروع، وليست خصائص موجودة بالضرورة في الكتب.

### الاختيار الأول للمشروع

أرشح **Hands-on Anatomy** لدرس أول يربط شكل العضلة بحركة المفصل والفحص، و**Anatomy & Physiology 2e من Oregon State** كمصدر أوسع لبناء مكتبة الدروس. لو الأولوية لإثبات تجربة اتخاذ القرار بسرعة، فـ **Open RN Virtual Simulations + H5P** أقرب إلى محتوى قابل للتكييف بالفعل. مواد Open RN موجهة للتمريض، وتحتاج إعادة تحديد الأهداف والمستوى عند استخدامها لطلاب الطب.

### كتب ومحتوى تعليمي

| المصدر المتحقق منه | ما يقدمه | تحويل مقترح | الترخيص والحدود |
|---|---|---|---|
| [Hands-on Anatomy — Temple / North Broad Press](https://temple.manifoldapp.org/projects/hands-on-anatomy) | كتاب 2024 عن التشريح العضلي الهيكلي، landmarks، palpation، مدى حركة المفاصل، ارتباطات سريرية وأسئلة؛ متاح PDF وEPUB | درس كتف أو كوع: تحديد العضلة، تحريك المفصل، اختيار landmark للفحص، ثم سؤال تطبيقي | CC BY 4.0. مناسب مبدئيًا للتعديل والترجمة والاستخدام التجاري مع النسب ومراجعة حقوق المواد المستثناة. الكتاب لا يوفر نموذج 3D جاهزًا |
| [Anatomy & Physiology 2e — Oregon State](https://open.oregonstate.education/anatomy2e/) | إصدار 2025 من كتاب التشريح والفسيولوجي، مع أنشطة ومصطلحات تفاعلية؛ Web وPDF وEPUB | الدورة القلبية، حركة العضلات، جهد الفعل، تبادل الغازات؛ يبدأ الطالب بتوقع ثم يغير متغيرًا ويرى النتيجة | CC BY-SA 4.0، عدا الاستثناءات. إعادة نشر المحتوى المعدل تتطلب المشاركة بالمثل؛ لا نستنتج أن هذا يلزم تلقائيًا كل كود التطبيق بالترخيص نفسه. [تفاصيل الإصدار](https://open.oregonstate.education/anatomy2e/front-matter/preface/) |
| [Nursing Pharmacology 2e — Open RN](https://wtcs.pressbooks.pub/pharmacology2e/front-matter/introduction/) | أساسيات pharmacokinetics وpharmacodynamics، فئات الأدوية وأنشطة تعلم؛ موجه لطلاب التمريض | درس امتصاص وتوزيع وإخراج، مع منحنى تركيز زمني من نموذج تعليمي نحدده ونراجعه بشكل مستقل | الترخيص العام CC BY 4.0، لكن [صفحة النسب](https://wtcs.pressbooks.pub/pharmacology2e/front-matter/preface/) تسرد مصادر NC وSA، و[معايير الكتاب](https://wtcs.pressbooks.pub/pharmacology2e/front-matter/standards-and-conceptual-approach/) تذكر بعض الصور المستخدمة وفق Fair Use. يلزم فحص المقطع والصورة قبل النقل؛ ليس بنك معاملات دوائية جاهزًا |
| [Open RN Virtual Simulations](https://www.wistechopen.org/open-rn-virtual-simulations) | أكثر من 30 محاكاة مبنية بـH5P وفق الجهة، مع feedback؛ تتضمن تفسير نظم القلب وحالات قلبية وغيرها | تكييف حالة إلى العربية وإعادة كتابة الأهداف والأسئلة بما يناسب جمهورنا، مع تمهيد وdebrief | CC BY 4.0 وفق صفحة المشروع. صلاحية الترخيص منفصلة عن توفر ملف H5P قابل للتنزيل؛ لم أتحقق من تصدير كل حالة |
| [Nursing Virtual Case Studies — BCcampus](https://opentextbc.ca/nursingcasestudies/) | أربع حالات متفرعة، بمراحل التحضير والسيناريو والتأمل بعده | تجربة قرارات متتابعة مع شرح تبعات كل اختيار | CC BY 4.0 عدا ما يستثنى. الحالات تمريضية، وليست منهج تشخيص طبي كاملًا. [وصف المورد والترخيص](https://opentextbc.ca/nursingcasestudies/front-matter/introduction/) |
| [Pulmonary Physiology for Pre-Clinical Students — Virginia Tech](https://pressbooks.lib.vt.edu/pulmonaryphysiology/) | كتاب لطلاب الطب قبل المرحلة الإكلينيكية، عن compliance ومقاومة المجرى الهوائي وتبادل الغازات وflow-volume loops | معمل رئة: تغيير compliance أو مقاومة المجرى، والتنبؤ بشكل المنحنى ثم مشاهدة المحاكاة | CC BY-NC-SA 4.0. خيار جيد لمسار غير تجاري ملتزم بالشروط؛ الاستخدام التجاري للمحتوى يحتاج إذنًا منفصلًا |
| [Foundations of Neuroscience — Michigan State](https://openbooks.lib.msu.edu/neuroscience/front-matter/introduction/) | فصول قصيرة، صور ورسوم متحركة وفيديو واختبارات مع feedback | تفاعل عن انتقال الإشارة والمشابك، مع متغيرات محددة وشرح النتائج | CC BY-NC-SA 4.0، عدا الاستثناءات؛ ليس مرشحًا للنقل إلى منتج تجاري دون إذن |
| [Biochemistry Free For All — Oregon State](https://open.oregonstate.education/biochemfreeforall/) | كتاب كيمياء حيوية بصيغ إلكترونية ومواد مرتبطة | مسارات أيض تفاعلية أو تجربة حركية إنزيمات؛ النموذج العددي عمل مستقل يحتاج مرجعًا ومراجعة | CC BY-NC 4.0، عدا الاستثناءات؛ مناسب لمسار غير تجاري أو بإذن تجاري |

معنى الترخيص عمليًا: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) يسمح بالتعديل والاستخدام التجاري مع النسب، رابط الترخيص وبيان التعديلات؛ [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) يضيف ترخيص المادة المشتقة بالشروط نفسها. الترخيص العام لا يحسم حقوق كل صورة أو فيديو خارجي أو علامة تجارية.

### نتيجة مهمة بخصوص OpenStax

لا نستخدم وصفًا عامًا مثل «OpenStax مجاني إذن نقدر ننقله تجاريًا». [مقدمة Anatomy and Physiology 2e الحالية](https://openstax.org/books/anatomy-and-physiology-2e/pages/preface) تنص على **CC BY-NC-SA 4.0**، وتؤكد [صفحة سياسة الاستخدام التجاري](https://help.openstax.org/s/article/Commercial-use-under-the-Creative-Commons-License) القيود الحالية.

تحققت أيضًا من نسخة تاريخية في مستودع OpenStax عند commit **b0058a743bdd**: [README](https://github.com/openstax/osbooks-anatomy-physiology/blob/b0058a743bdd/README.md) و[LICENSE](https://github.com/openstax/osbooks-anatomy-physiology/blob/b0058a743bdd/LICENSE) يحددان **CC BY 4.0**. هذا دليل يخص تلك النسخة، ولا يشمل تلقائيًا التحديثات الحالية أو الأصول ذات الشروط المنفصلة. عند اختيار هذا المسار نثبت النسخة، نحفظ إثبات الترخيص، ونتتبع مصدر كل أصل. لا أدعي أن هذا هو آخر commit مرخص بـCC BY؛ تم التحقق من هذه النسخة تحديدًا فقط.

### مشاريع مفتوحة المصدر

| المشروع | ما يمكن الاستفادة منه | الترخيص / تقدير الجاهزية |
|---|---|---|
| [H5P](https://h5p.org/) و[Branching Scenario](https://h5p.org/branching-scenario) | تأليف حالات بقرارات ونهايات مختلفة؛ صور وhotspots وفيديو وأسئلة | التقنية الأساسية MIT وفق الموقع. أختاره لتجربة تأليف سريعة؛ خدمات الاستضافة المدفوعة منفصلة، وترخيص المحتوى منفصل عن الكود. ليس محرك فسيولوجي |
| [Pulse Physiology Engine](https://pulse.kitware.com/) | محرك فسيولوجي C++، وواجهات للغات أخرى، وExplorer لتجربة التفاعل مع المحرك | Apache 2.0 موثق في [توثيق المشروع](https://pulse.kitware.com/group___any_patient_condition_data.html). مرشح لمحاكاة متعددة الأجهزة؛ دمجه في منتج ويب يحتاج عملًا هندسيًا، وليس مكون React جاهزًا |
| [patient-monitor-engine](https://github.com/samhv-dev/patient-monitor-engine) | شاشة مريض للويب: ECG وضغوط وSpO2 وEtCO2، وسيناريوهات وأوضاع تحكم | [MIT](https://github.com/samhv-dev/patient-monitor-engine/blob/main/LICENSE). README يحدد 1.0.0-rc.5 كإصدار تجريبي، ويذكر أن الفسيولوجي غير معاير سريريًا وأن بعض أهداف الاختبارات نفسها بها مشاكل. مرشح لتجربة العرض والتحكم، وليس اعتماد النموذج الطبي مباشرة |
| [Open Sim Lab](https://github.com/clay-good/opensimlab) | مشروع محاكاة إكلينيكية بالمتصفح مع سيناريوهات وdebrief وتوثيق | [MIT](https://github.com/clay-good/opensimlab/blob/main/LICENSE). README يعلن 256 درسًا عبر 16 تخصصًا، ولم أتحقق من العدد أو الجودة بالتشغيل. يذكر أيضًا عدم مراجعة المحتوى من طبيب؛ يستحق الفحص كمصدر هندسي وتجربة تعليمية أولية |

وفق بيانات GitHub وقت الفحص، أُنشئ patient-monitor-engine في سبتمبر 2026 وOpen Sim Lab في أغسطس 2026، وكلاهما شهد تحديثات في نوفمبر. حداثة النشاط لا تثبت نضج المشروع أو صحة الحسابات. لم أنزّل أو أثبت هذه المشاريع ضمن هذه الجولة.

### مصادر لا نصنفها قابلة للنقل تلقائيًا

- [Neuroscience Online — UTHealth](https://nba.uth.tmc.edu/neuroscience/m/contact.htm): متاح للقراءة، لكن صفحة الحقوق تشترط إذنًا مكتوبًا لإعادة الاستخدام خارج النطاق الشخصي المحدد. يصلح مرجعًا للبحث، ولا يعامل كمحتوى CC مفتوح.
- [Vitalis](https://github.com/pafolol/vitalis): ظهر كمحاكي 3D واعد في نتائج البحث، لكن بيانات المستودع لم تحدد ترخيصًا. لم يثبت في هذه الجولة تصريح إعادة استخدام؛ لذلك لم أدرجه في قائمة الكود المرشح للنقل.

### ثلاث تجارب أولى مقترحة

1. **حركة الكوع أو الكتف:** Hands-on Anatomy + نموذج تشريحي مدقق الترخيص من المصادر السابقة. يحدد الطالب العضلة، يتوقع الحركة، يحرك المفصل، ثم يختار landmark للفحص. أوصي بهذا كبداية لأنه يربط التشريح بوظيفة قابلة للملاحظة.
2. **الدورة القلبية:** فصل مناسب من Oregon State، مع توقيت فتح الصمامات واتجاه الدم وأسئلة توقع. لا نفترض أن كتابًا وصفيًا يوفر معادلات محاكاة كاملة؛ نحدد النطاق والمعادلات المرجعية قبل بناء sliders رقمية.
3. **حالة بقرارات متفرعة:** حالة Open RN باستخدام H5P، مع تكييف عربي وأهداف مناسبة للطالب. هذا أسرع تقديريًا لتقييم تجربة التعلم والتغذية الراجعة، وليس دليلًا على صحة محاكي جسم كامل.

قالب الدرس المقترح: هدف تعلم واحد → توقع من الطالب → تفاعل له نتيجة واضحة → تفسير مرتبط بالمصدر → سؤال نقل إلى مثال جديد. كل درس يحتفظ بعنوان المصدر، نسخته، رابط الفقرة، الترخيص، التعديلات والمراجعة العلمية.
