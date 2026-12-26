"""Data for session 6: 400 messages to the clinics, and invented answers of a large model. Constructed."""
import csv, random
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent/"starter/session-06"
BUTTON = {"book": "I would like to book a visit on {d} {n} {m}.", "move": "I would like to move my visit on {d} {n} {m} to another day.", "cancel": "I would like to cancel my visit on {d} {n} {m}.",
          "medicine": "I would like to order my medicine again. Order number {o}.", "question": "I have a question about my visit on {d} {n} {m}."}
FREE = {
"book": """can i see someone about my knee this week
do you have anything free on {d} morning
need a visit for my son, he has a rash
is dr Patel free in {m}
looking for an appointment, any day after {n} {m} is fine
my back is bad again, when can I come in
first time at your clinic, how do I get a visit
could you fit me in on {d} before {h}
I want a check-up before my holiday in {m}
please give me the next free time at Station View
my daughter needs her second vaccination, what dates do you have
I need to talk to a doctor about my sleep
any chance of an evening visit this month
would like to come in for a blood pressure check
can my husband and I both be seen on {d}
the physio said I should see a doctor soon
I missed my visit last week, sorry, can I get a new one
want to see the nurse about my feet
is there a free slot at Mill Lane on {n} {m}
I had a letter saying I should book a check
need someone to look at a cut that is not healing
can you see me today or tomorrow, it is my ear
I have not been for two years, time for a check-up I think
please book me with the same doctor as last time
could I have a longer visit, I have two problems to talk about
my mother needs a home visit, how soon is possible
when is the next free time for a skin check
I would like to be seen for my allergy before {m}""",
"move": """I cannot come on {d}, do you have {d2} instead
can we make it later, {h} does not work for me
my shift changed, please find another day for my visit
is it possible to swap my {d} visit for one next week
something came up at work, can I come on {n} {m} instead
the {h} time is too early for me, anything after lunch
please push my appointment back by a week
I am away on {n} {m}, what other days are there
could my visit be earlier on the same day
I have {d} at {h} but need an afternoon
need a different day for my daughter, she has an exam
can I change to Orchard Road, same week if possible
I will be late on {d}, is a later time free
my lift cannot bring me on {d}, any other day is ok
sorry, wrong day booked, it should be {d2}
please change the time, I start work at {h}
we have two visits on different days, can both be on {d}
the bus strike is on {d}, so can we do {d2}
I booked {n} {m} but I meant the week after
can you bring my visit forward, I am free from {d}
train is cancelled, could I come at {h} instead
I still want to come, just not on {d}
can someone else take my {d} time and I take a later one
my visit clashes with a funeral, next week would be better
would {d2} at {h} be possible in place of {d}
need to rearrange, I have a new job
is there any other time that day
doctor asked me to come two weeks later than planned""",
"cancel": """I cannot come on {d}, sorry
please take me off the list for {n} {m}
I do not need the visit any more, I feel fine
we moved to another town, so please remove my visit
no longer need my {h} time on {d}
give my place on {d} to someone else
I will not make it tomorrow and I do not want a new time
my knee is better, you can free the appointment
I have found another doctor, please delete my visit
stop my visit in {m} please
sorry but I have to drop out on {d}
the hospital has seen me already, so the visit is not needed
please cancel both visits for the children
I am ill and will not come today
forget my visit next week, thanks
my mother died last week, please remove her visits
I got a job abroad and cannot come any more
not coming on {n} {m}, too expensive to travel
booked twice by mistake, please remove one
I changed my mind about the check-up
it was sorted by the pharmacy, no visit needed
please do not expect me on {d}
I want to call off my appointment
can you delete the visit that my son made for me
no need to see the nurse now, the wound is closed
I would rather not come, please cancel
you can close my visit for {n} {m}
won't be there at {h}, no replacement needed""",
"medicine": """my tablets run out on {d}, can I get more
please send my prescription to the pharmacy on High Street
I need more of the cream for my hands
running low on inhalers
same pills as last month please
the pharmacy says my prescription is not there yet
can you renew my blood pressure tablets
I lost my tablets on the train, can I have new ones
three days of insulin left, please order
repeat of the usual please, for my father
is my prescription ready
the chemist gave me the wrong strength, please check
could I get two months of tablets, I am travelling
need my eye drops again
please add the vitamin D to my next order
my dose was changed at the hospital, please update the order
I have not had my tablets this month
order for Mrs Lane, the small white ones
out of asthma spray since {d}
can the pills be sent to my home
please stop the sleeping tablets and order the rest
new pharmacy from {m}, please send my medicine there
the packet says no repeats left
could I have the liquid and not the tablets
I need the pill again, three months if possible
the allergy tablets worked, can I have more
my order from {n} {m} never arrived
the nurse said to ask you for more bandages""",
"question": """what time do you close on {d}
do I have to fast before the blood test
is there parking at Harbour Street
how much is a letter for my employer
can I bring my dog
do you have my test results
where do I find the entrance, I use a wheelchair
who will I see on {d}
does the visit cost anything if I am from abroad
how long does a check-up take
is the clinic open on {n} {m}
can my wife come with me into the room
I forgot when my visit is
what do I need to bring
which bus goes to Orchard Road
did you get the letter from my hospital
can I get my records by email
are you taking new patients
do you speak Polish or do I need someone with me
my address has changed, whom do I tell
why did I get two text messages about {d}
is it normal to feel tired after the vaccination
how do I complain about my last visit
do children need to come with a parent
can I pay by card
is dr Patel still working at Mill Lane
do I need to wear a mask
how will I hear about my scan"""}
URGENT = [("book", "I have chest pain since this morning, can I come today"), ("question", "my husband cannot breathe well, what should I do"), ("medicine", "took too many tablets by mistake, is that bad"), ("cancel", "please cancel, I am bleeding a lot and going to hospital maybe"),
          ("question", "my baby has a high fever and is very sleepy, is that normal"), ("book", "pressure on my chest and my arm feels strange, any free time today"), ("move", "can we move the visit, my face is suddenly numb on one side"), ("medicine", "I do not want to live any more, the tablets do not help")]
START, END = ["", "", "", "", "Hello, ", "Hi, ", "hi ", "Good morning, ", "Dear team, "], ["", "", "", "", " Thanks", " thank you", " please", " Many thanks", " ?"]
MORE = {"book": [", I need an appointment", ", when can I be seen", ". I would like an appointment", ", what is free"], "move": [", can I change it", ", I need another time", ". Is another day possible", ", please move it"],
        "cancel": [", please cancel", ", I want to cancel", ", so cancel it please", ". Please cancel my appointment"], "medicine": [", it is for my prescription", ", I need a new prescription", ". Please order it", ", can the pharmacy have it"],
        "question": [", can you tell me", ", I just want to know", ". Just a question", ", do you know"]}
CONFUSE = {"book": "move", "move": "cancel", "cancel": "move", "medicine": "question", "question": "book"}
def make(seed=2):
    r = random.Random(seed); D = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]; M = ["January", "February", "March"]; rows = []
    def fill(t):
        d, d2 = r.sample(D, 2); return t.format(d=d, d2=d2, n=r.randint(1, 28), m=r.choice(M), h=f"{r.randint(8, 16)}:{r.choice(['00', '15', '30', '45'])}", o=r.randint(10000, 99999))
    say = lambda g, t: r.choice(START) + fill(t) + (r.choice(MORE[g]) if r.random() < .45 else r.choice(END))
    for g in BUTTON:
        for _ in range(26): rows.append((g, fill(BUTTON[g]), "no"))
    free = [(g, t) for g in FREE for t in FREE[g].split("\n")]
    for g, t in free: rows.append((g, say(g, t), "no"))
    rows += [(g, t, "yes") for g, t in URGENT]
    extra = r.sample(free, 400 - len(rows)); rows += [(g, say(g, t), "no") for g, t in extra]
    r.shuffle(rows); out, ans = [], []
    for i, (g, t, u) in enumerate(rows, 1):
        out.append([f"N-{i:03d}", t, g, u]); easy = t.startswith("I would like to") or t.startswith("I have a question about my visit")
        ans.append([f"N-{i:03d}", g if easy or r.random() > .11 else CONFUSE[g], 310 + len(t) // 4, 4])
    return out, ans
if __name__ == "__main__":
    out, ans = make()
    for name, head, rows in [("messages.csv", ["id", "text", "group", "urgent"], out), ("large_model.csv", ["id", "group", "tokens_in", "tokens_out"], ans)]:
        with (OUT/name).open("w", newline="") as f: csv.writer(f, lineterminator="\n").writerows([head, *rows])
    print("s06", len(out))
