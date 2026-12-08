import json
Q=json.load(open("data/quiz.json"))
L=["# 📝 TP8 — MCQs + open questions","","Try first, THEN open the answer. Peeking first = you're cooked 💀","",
   f"**{len(Q['mcq'])} MCQs** (most on TP8, a few refreshers from TP1/3/4/5/6/7) + **{len(Q['open'])} open questions**.","",
   "> Want it scored with instant feedback? Use the interactive site (see the README).","","## Part A — MCQs",""]
for i,m in enumerate(Q["mcq"],1):
    L.append(f"**{i}. [{m['t']}] {m['q']}**\n")
    for k,o in enumerate(m["o"]): L.append(f"- {'ABCD'[k]}) {o}")
    L.append(f"\n<details><summary>Show answer</summary>\n\n**{'ABCD'[m['a']]}) {m['o'][m['a']]}** — {m['e']}\n</details>\n")
L+=["## Part B — Open questions (exam style)",""]
for i,m in enumerate(Q["open"],1):
    L.append(f"**{i}. {m['q']}**\n\n<details><summary>Model answer</summary>\n\n{m['a']}\n</details>\n")
open("notes/TP8-quiz.md","w").write("\n".join(L)); print("ok",len(Q["mcq"]),len(Q["open"]))
