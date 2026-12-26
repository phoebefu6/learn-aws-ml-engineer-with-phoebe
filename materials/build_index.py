"""Landing page."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from pagelib import *
style_css = "<style>" + (ROOT/"materials/landing.css").read_text() + "</style>"
G,Y,O,R = "#34D399","#FBBF24","#FB923C","#F87171"
S = [
 ("🕖",O,"stretch","Build the rows for a model only from what was known on that morning.","A model that is right for 98 of 100 calls in the test, and for 41 in real life",["Facts from the future","Two clocks","One recipe"]),
 ("⏱️",O,"stretch","Rent spare machines, save your progress, and stop weak attempts early.","The machine is gone in minute 43, and the model must still be the same",["A training job","Three things to save","Stop weak ones"]),
 ("🚦",O,"stretch","Compare a new model with the live one, for each clinic, and write down who said yes.","Better in total, worse for one clinic, and too few patients at another",["Lost and won","Who said yes","Every time"]),
 ("🧾",O,"stretch","Choose between a file, a serverless address and a machine that is always on.","Three users of one model, and three very different bills",["Three ways","Clock, then bill","Follow the day"]),
 ("🔁",O,"stretch","Tell a real fault from calls that worked, and choose what the next model learns from.","Six months in which the better the list, the worse it looks",["Leave a few alone","Something broke","Honest rows"]),
 ("📥",R,"capstone","Compare an instruction, a tuned model and a small one of your own. Then build it.","A 60-minute live build: sort 400 patient messages",["Three ways","The price","Proof"]),
]
cards = "".join(f'''<a class="course-card" href="courses/{PAGES[i][0]}" style="--diff:{d}"><span class="cicon">{ic}</span><span class="cnum">Session {i+1} · {lv}</span><h3>{PAGES[i][1]}</h3><p>{p}</p><p><strong>Drill:</strong> {dr}.</p>{'<span class="meta"><span class="pill amber">▶ Start here</span></span>' if i==0 else ''}</a>
''' for i,(ic,d,lv,p,dr,_) in enumerate(S))
cards = cards.strip() + f'''
<a class="course-card" href="courses/{LAB[0]}" style="--diff:{R}"><span class="cicon">☁️</span><span class="cnum">AWS lab · after session 6</span><h3>Train it, run it, watch it</h3><p>Train on a spare machine, approve a version, get answers in two ways, and see if your own check notices broken data.</p><p><strong>You need:</strong> an AWS account, about 90 minutes and probably less than $1.</p><span class="meta"><span class="pill amber">☁️ real AWS</span></span></a>
'''
mm = {"title":"ML Engineering\non SageMaker","centerColor":C["deep"],"sessions":[{"label":lab,"href":"courses/"+PAGES[i][0],"color":s[1],"concepts":[{"label":c,"href":"courses/"+PAGES[i][0]+f"#part-{k+1}"} for k,c in enumerate(s[5])]} for i,(s,lab) in enumerate(zip(S,["Only what\nyou knew","Without paying\ntwice","May it\ngo live?","Where should\nit answer?","Wrong because\nit works","Ask, tune\nor train?"]))]}
def path(name, ns, why):
    a = '<span class="parr">→</span>'.join(f'<a class="pstep" href="courses/{PAGES[n-1][0]}">{n}</a>' for n in ns)
    return f'<div class="path"><b>{name}</b>{a}<span style="font-size:.82rem;color:var(--muted)">{why}</span></div>'
desc = "Six sessions and one AWS lab: honest training data, spare machines, a check before go-live, three ways to run a model, and what to do when people act on its answers. Practice for the AWS Machine Learning Engineer exam. Free, by Phoebe Fu."
html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<!-- social:start -->
<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Learn with Phoebe">
<meta property="og:title" content="ML Engineering on SageMaker with Phoebe">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{base}{SLUG}/">
<meta property="og:image" content="{base}{SLUG}/assets/og-cover.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<!-- social:end -->
<title>ML Engineering on SageMaker with Phoebe</title>
<link rel="stylesheet" href="assets/style.css{V}">
{style_css}
</head>
<body>
<header class="masthead"><div class="wrap">
<div class="eyebrow">Learn with Phoebe · Machine learning on AWS</div>
<h1>ML Engineering on <span class="accent">SageMaker</span></h1>
<p class="sub">Your model picks the patients who will miss their visit. Reception calls them, and they come. Now the numbers say that the model was wrong. Practise the work around a model: honest data, a careful start, a fair bill, and the right question afterwards.</p>
<div class="stats-row"><div class="stat"><b data-count="6">6</b><span>sessions</span></div><div class="stat"><b data-count="6">6</b><span>Python drills</span></div><div class="stat"><b data-count="1">1</b><span>AWS lab</span></div><div class="stat"><b data-count="60">60</b><span>minute live build</span></div></div>
</div></header>
<main class="wrap">
<section class="section"><div class="paths" style="margin-top:0"><h2>The six sessions 🎯</h2>
<p class="plede"><strong>Brackenhall Clinics</strong>, a constructed group of four clinics, wants a list every morning: which patients should reception call? You build and look after the model behind it. Each session takes 45 minutes: 15 of ideas, a 25-minute drill and a short quiz. The last drill is a live build of one hour. You need basic Python. You need an AWS account only for the lab.</p></div>
<div class="course-grid">
{cards}</div>
<div class="diff-legend"><span><i style="background:{G}"></i>foundations</span><span><i style="background:{Y}"></i>core</span><span><i style="background:{O}"></i>stretch</span><span><i style="background:{R}"></i>capstone</span></div></section>
<section class="section"><div class="paths"><h2>Choose your path 🗺️</h2><p class="plede">New to this? Go in order. Short of time? Choose the row that fits.</p>
{path("🧭 The whole way",[1,2,3,4,5,6],"in order, with the AWS lab at the end")}
{path("📉 Good in the test, bad in real life",[1,5],"data from the future, and results that you changed")}
{path("💸 The bill is too high",[2,4],"spare machines, and the right way to run it")}
{path("🎤 An interview next week",[3,5,6],"a careful yes, a hard question, a live build")}
</div></section>
<section class="section"><div class="paths" style="margin-top:0"><h2>Your passport 🎫</h2><p class="plede">Answer all three quiz questions in a session to stamp it. Stamps are saved in this browser only.</p></div><div class="pp-strip"></div></section>
<section class="section"><div class="not-this"><h3>Looking for something else? 🧭</h3><table class="clean">
<tr><th>If you want to</th><th>Go here</th></tr>
<tr><td>Learn how models work, from the start</td><td>{lk("learn-classification-regression-with-phoebe","Classification and Regression")}</td></tr>
<tr><td>Understand XGBoost and its settings</td><td>{lk("learn-ensemble-methods-with-phoebe","Ensemble Methods")}</td></tr>
<tr><td>Build assistants and agents on Amazon Bedrock</td><td>{lk("learn-aws-genai-with-phoebe","Production GenAI")}</td></tr>
<tr><td>Tune a small language model yourself</td><td>{lk("learn-fine-tuning-slm-with-phoebe","Fine-Tuning Small Models")}</td></tr>
<tr><td>Look after models with open-source tools</td><td>{lk("learn-dataops-with-phoebe","DataOps")}</td></tr></table></div></section>
<section class="section"><div class="paths" style="margin-top:0"><h2>What is real here 🧾</h2></div><table class="clean">
<tr><th>What</th><th>Status</th></tr>
<tr><td>AWS facts and prices</td><td><strong>Read on AWS's own pages</strong> on 26 December 2026. They change often</td></tr>
<tr><td>Brackenhall Clinics</td><td><strong>Constructed</strong> for teaching. No real clinic or patient, and nothing here is medical or legal advice</td></tr>
<tr><td>The numbers in the drills</td><td><strong>Really computed</strong> from that data. Every drill comes with tests and a worked answer</td></tr>
<tr><td>The AWS lab</td><td><strong>Not run on a real account yet.</strong> The programs and the training were tested on a laptop, with a stand-in for AWS</td></tr>
<tr><td>The exam (MLA-C02)</td><td><strong>These sessions are not enough to pass.</strong> Security, labelling, images and much of generative AI are only touched or missing. The exam was still in its test phase in December 2026. Use AWS's exam guide and its official practice questions too. This is not a product of AWS</td></tr></table></section>
<section class="section mm-section"><h2>The knowledge map 🧠</h2><p class="mm-lede">Point at a session to highlight its ideas. Click any box to go there.</p><div class="mm-wrap"><div id="mindmap"></div></div></section>
<footer class="pagefoot"><span>{SLUG} · by Phoebe Fu</span><span>📚 <a href="{base}learn-with-phoebe/">Learn with Phoebe ↗</a></span></footer>
</main>
<script>window.MINDMAP_DATA = {json.dumps(mm)};</script>
<script src="assets/mindmap.js?v=1"></script>
<script src="assets/app.js{V}"></script>
</body>
</html>
'''
(ROOT/"index.html").write_text(html); print("index")
