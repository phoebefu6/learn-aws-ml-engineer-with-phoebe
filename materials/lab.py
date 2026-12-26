"""The AWS lab guide. Uses the session page frame, with the session parts taken out."""
import re
import pagelib
from pagelib import *
code = lambda label, c: f'<div class="prompt-box good"><span class="label">★ {label}</span>{esc(c)}</div>'
f1 = fig("aa", 330, "Your rows go to a spare machine that trains a model. The model waits in the registry until you approve it. Then it answers in two ways: a file for the morning list, and a serverless address for one question. Before each list, your own check compares the new rows with the training rows.",
 "the lab: one model, a gate, and two ways to answer",
 R(24,60,140,64)+R(220,60,160,64,C["soft"])+R(436,60,170,64,C["t50"])+R(690,24,166,60,C["warm"])+R(690,116,166,60,C["warm"])+R(24,230,140,60)+R(220,230,200,60,C["w50"])
 +A("aa","M168 92 L214 92")+A("aa","M384 92 L430 92")+A("aa","M610 84 L684 58")+A("aa","M610 100 L684 140")+A("aa","M168 260 L214 260")+A("aa","M424 256 C560 240 640 220 740 182"),
 T("aaH",40,88,"Old visits")+T("aaS",40,108,"with answers")+T("aaH",236,88,"Spare machine")+T("aaS",236,108,"trains and is gone")+T("aaH",452,88,"Registry")+T("aaS",452,108,"you say yes or no")+T("aaH",706,50,"Ask one question")+T("aaS",706,70,"slow, then quick")+T("aaH",706,142,"Morning list")+T("aaS",706,162,"a file at once")
 +T("aaH",40,256,"This morning")+T("aaS",40,276,"200 visits")+T("aaH",236,256,"Your own check")+T("aaS",236,276,"like the old visits?")+T("aaS",560,262,"only if nothing has changed"),25)
SIGNIN = "aws --version\naws login\naws sts get-caller-identity"
QUOTA = "aws service-quotas list-service-quotas --service-code sagemaker --region us-east-1 \\\n  --query \"Quotas[?contains(QuotaName,'ml.m5.large')].[QuotaName,Value]\" --output table"
DEPLOY = "aws cloudformation deploy --stack-name brackenhall-morning-list \\\n  --template-file template.yaml --capabilities CAPABILITY_IAM \\\n  --region us-east-1\npython3 make_data.py"
ALARM = "aws cloudwatch describe-alarms --alarm-names brackenhall-data-changed --region us-east-1 \\\n  --query \"MetricAlarms[0].StateValue\" --output text"
desc = "Train a model on a spare SageMaker machine, approve it in the registry, let it answer in two ways, and see if your own check notices broken data. About 90 minutes, probably under one dollar."
body = intro("In six sessions, you calculated waiting times, savings and slow first answers with numbers that somebody gave you. Now you measure your own. You train the model for the morning list on a real spare machine, you approve it, and it answers. Then a software update breaks the data, and you find out if your check notices.",
 "Your own four numbers: time trained and time paid, the first and the second serverless answer.")
body += sec("prepare","Before the lab","Prepare your account","",f'''<p class="lede">If you did the lab in {lk("learn-aws-serverless-with-phoebe","Serverless and Event-Driven Apps")}, use the same account. If not, do its section &quot;Prepare your account&quot; first. Plan about 90 minutes. This guide has not been timed yet.</p>
<div class="callout tip"><p><strong>Which AWS sign-up do you have?</strong> This lab uses the region <code>us-east-1</code>. AWS now has two ways to sign up, and the simple one, &quot;Sign up for AWS (new)&quot;, does not offer this region. For a new account, choose <a href="https://docs.aws.amazon.com/accounts/latest/reference/sign-up-for-aws.html">Sign up for AWS (advanced) ↗</a>. If you already have the simple one, you can <a href="https://docs.aws.amazon.com/accounts/latest/reference/activate-advanced-features.html">activate the advanced features ↗</a>. But this needs the Paid plan, and it removes your spend limit, so set a budget alert first.</p></div>
{card("live","1. What it costs",2,tbl(("Part","Price","This lab"),[("Training and the morning list","$0.115 for an hour of ml.m5.large. Spare machines cost less","Two short trainings and two lists: some minutes each"),("The serverless address","$0.00004 for a second, with 2 GB","A few answers"),("Storage, logs, one alarm","Cents, or free","Very small files")])+"<p>Probably well under $1. Prices for US East (N. Virginia), read in December 2026. Check first that your spending alert is still there. If you have none, set one now in the Billing part of the console.</p>"," open")}
{card("live","2. May your account use the machines?",2,"<p>New accounts often have low limits, and some are zero. Look for three lines with <code>ml.m5.large</code>: for <strong>spot training job usage</strong>, for <strong>training job usage</strong> and for <strong>transform job usage</strong>. Each one must be at least 1. If one is 0, ask for more in the console under Service Quotas. The answer can take some days.</p>"+code("Your limits",QUOTA)+"<p>The Free plan may not be enough for this lab. On the Paid plan, AWS charges you for everything above your credits.</p>"," open")}
{card("live","3. Your tools",1,"<p>You need the AWS CLI, version 2.32 or later, and Python 3.10 or later. Nothing else to install. Use your own user, not root.</p>"+code("In the lab folder: check, and sign in",SIGNIN)," open")}''')
body += sec("deploy","Step 1","Put the frame on AWS","",'<p class="lede">One file describes a private bucket, a role, a group for model versions and an alarm. The rest is made by one program, <code>lab.py</code>.</p>'+f1+'<div class="steps">'
 +step("<strong>Read <code>template.yaml</code>.</strong> What may the role do, and in which bucket? What would happen if somebody stole this role?")
 +step("<strong>Deploy it, and make the data.</strong> Use US East (N. Virginia), because the address of AWS's XGBoost container in <code>lab.py</code> is for this region.","★ In the lab folder",DEPLOY)
 +step("<strong>Look at the data.</strong> <code>train.csv</code> has no names in the first line, and the answer comes first. AWS's own algorithms want it like this. <code>monday.csv</code> has the visit first, and no answer.","★ The first lines","head -3 data/train.csv data/monday.csv")+'</div>')
body += sec("train","Step 2","Train on a spare machine","",'<p class="lede">Read the function <code>train</code> in <code>lab.py</code> first. You know all its parts from session 2. Find the two time limits, and the folder for saved progress.</p><div class="steps">'
 +step("<strong>Train version 1.</strong> Watch the states. How long do you wait before the training begins?","★ Version 1","python3 lab.py train 1")
 +step("<strong>Write down two numbers:</strong> the seconds trained, and the seconds paid. How much did the spare machine save today? It is probably not 90%.")
 +step("<strong>Train version 2.</strong> It has deeper trees and more of them.","★ Version 2","python3 lab.py train 2")
 +step("<strong>Open the training job in the SageMaker console.</strong> Find the log, and the line with <code>validation-auc</code>. This number is 0.5 for guessing and 1 for a perfect order.")+'</div>'
 +tip("If you wait for more than ten minutes","Perhaps no spare machine is free at the moment. Stop the program with Ctrl+C, stop the job in the console, and train on a normal machine: <code>SPARE=no python3 lab.py train 1</code>. Then you save nothing, but the lab goes on."))
body += sec("approve","Step 3","Say yes to one version","",'<p class="lede">Both versions are in the registry now, and none may go live.</p><div class="steps">'
 +step("<strong>Try it without a yes.</strong> The program should refuse.","★ Not yet","python3 lab.py list monday")
 +step("<strong>Compare the versions.</strong> Is version 2 clearly better? You have one number for all patients. In a real project, you would now run the check from session 3 for each clinic.","★ What do we have?","python3 lab.py versions")
 +step("<strong>Approve version 2, with a reason.</strong>","★ Who decided, and why",'python3 lab.py approve 2 "higher auc on 1,500 visits, groups not checked"')
 +step("<strong>Find your sentence in the console</strong>, in the registry of SageMaker Studio, or with <code>aws sagemaker describe-model-package</code>. Would somebody understand it in six months?")+'</div>')
body += sec("list","Step 4","Make the morning list","",'<p class="lede">A machine starts, answers 200 visits, and stops. There is no address, and nothing keeps running.</p><div class="steps">'
 +step("<strong>Is this morning normal?</strong> Always check before you send a list.","★ Your own check","python3 lab.py watch monday")
 +step("<strong>Make the list.</strong> How long does it take in total, and how much of this is work? 200 answers need less than a second.","★ Batch","python3 lab.py list monday")
 +step("<strong>Find the filter in <code>lab.py</code>.</strong> The model must not see the number of the visit, but the list needs it. Which line does this?")+'</div>')
body += sec("ask","Step 5","Ask one question","",'<p class="lede">The same model, now behind a serverless address. In session 4, the slow first answer was a guess of 8 seconds.</p><div class="steps">'
 +step("<strong>Guess first.</strong> Write down your number for the first answer, and for the second.")
 +step("<strong>Make the address, and ask three times.</strong> It takes some minutes until the address is ready.","★ Serverless","python3 lab.py ask")
 +step("<strong>Do the next step, and come back after 20 minutes.</strong> Ask again. Is the first answer slow now?","★ After a quiet time","python3 lab.py ask")
 +step("<strong>Put your number into the drill of session 4.</strong> Change <code>COLD</code>, and run the report. Does the choice for the booking page change?")+'</div>')
body += sec("watch","Step 6","Tuesday: something broke","",'<p class="lede">In the night, new software was installed. It also counts visits that a patient moved as missed. Nobody told you. SageMaker Model Monitor would have been AWS\'s tool for this, but new customers cannot use it any more. So you have your own check.</p><div class="steps">'
 +step("<strong>Make the list without looking.</strong> No error appears. Compare it with Monday. Would you notice anything?","★ The mistake","python3 lab.py list tuesday")
 +step("<strong>Now run the check.</strong> Which column has changed, and by how much?","★ The check","python3 lab.py watch tuesday")
 +step("<strong>Look at the alarm.</strong> The check also sent its number to CloudWatch. After a minute or two, the alarm should say <code>ALARM</code>.","★ The state of the alarm",ALARM)
 +step("<strong>Think about it.</strong> The program warned you after the list was made. Where would you put the check, so that a bad list never reaches reception?")+'</div>'
 +tip("What the check cannot see","It compares what goes in. If patients begin to behave differently, and the columns look the same, it says nothing. For this, you need results, and a few patients who are left alone. See session 5."))
body += sec("remove","Step 7","Remove everything","",'<p class="lede">This deletes the address, the models, all versions in the registry, the files in the bucket and the alarm. It cannot be undone. Copy your notes first.</p><div class="steps">'
 +step("<strong>Delete it.</strong>","★ All of it","python3 lab.py remove")
 +step("<strong>Check that it is gone.</strong> AWS should answer that the stack does not exist. The list of old training jobs and some small logs stay. Look at Billing again tomorrow, because costs appear with a delay.","★ Check","aws cloudformation describe-stacks --stack-name brackenhall-morning-list --region us-east-1")
 +'</div>'+card("live","Write it down for an interview",10,"<ol><li>What did you train, and what did the spare machine save?</li><li>Who approved the model, and on which numbers?</li><li>Why does the list run as a file, and the question through an address?</li><li>What broke on Tuesday, how did you notice, and what did you change?</li></ol><p>Say that the clinic is invented. The times and the savings are yours.</p>"))
body += sec("official","Sources covered","What this lab uses, and where it came from","",'<div class="covered">'+"".join(cov(*s) for s in [
 (1,"SageMaker AI Developer Guide","Training with spare machines, form of the data, registry, batch transform with a filter, serverless endpoints; read 2026-12-26"),
 (1,"SageMaker Python SDK, source code","The address of the XGBoost container, version 3.0-5; read 2026-12-26"),
 (1,"The template and the programs","The template passed AWS's template checker. Every request was checked against AWS's own description of the service. The training really ran, with XGBoost 3.2 on one Mac, and with a stand-in for AWS"),
 (0,"The lab on a real account","It has not been run there yet. Waiting times, savings and the first answer are for you to measure"),
 (1,"Brackenhall Clinics","Constructed example. Never use real patient data")])+'</div>')
body += '<div class="callout next"><span class="nx-pill">Next</span><p>You have done the whole course. Tell the story of Tuesday to a friend in two minutes. Then go back to the <a href="../index.html">course home</a> and repeat the drill that you liked least.</p></div>'
def frame(page, h1, sub, body, chips, label, time, back, scripts=()):
    """A page outside the six sessions, in the same frame."""
    pagelib.PAGES.append(page)
    shell(7, h1, sub, body[0], chips, "x", body[1], scripts=scripts)
    pagelib.PAGES.pop()
    p = ROOT/"courses"/page[0]; h = p.read_text()
    for a, b in [("Session 7 · ", ""), ("Session 7 of 6", label), ('<span class="chip time">45 min</span>', f'<span class="chip time">{time}</span>'), (f'<a href="{LAB[0]}">Next: {LAB[1]} →</a>', back)]:
        assert a in h, a
        h = h.replace(a, b)
    h, k = re.subn(r'<div class="agenda">.*?</div>\n', "", h, count=1, flags=re.S); assert k
    p.write_text(h.replace(f'<script src="../assets/timer.js{V}"></script>\n', ""))
if __name__ in ("__main__", "<run_path>"):
    frame(LAB, 'AWS lab: <span class="accent">train it, run it, watch it</span>', "Train on a spare machine, approve a version, and let it answer in two ways. Then break the data and see if your own check notices.", (desc, body), LEVEL+'<span class="chip audience">Needs your own AWS account</span><span class="chip audience">Probably under $1</span>', "AWS lab", "About 90 min", '<a href="../index.html">Course home →</a>')
