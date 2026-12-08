import json, markdown, os, subprocess
notes = markdown.markdown(open("notes/TP8-resume.md").read(), extensions=["tables", "fenced_code"])
quiz = json.load(open("data/quiz.json"))
dur = "?"
if os.path.exists("docs/v/tp8.mp4"):
    s = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0","docs/v/tp8.mp4"],capture_output=True,text=True).stdout)
    dur = f"{int(s//60)} min {int(s%60)} s"
t = open("generator/site_template.html").read()
t = t.replace("__NOTES__", notes).replace("__QUIZ__", json.dumps(quiz, ensure_ascii=False).replace("</", "<\\/")).replace("__DUR__", dur)
os.makedirs("docs", exist_ok=True); open("docs/index.html", "w").write(t); open("docs/.nojekyll", "w").close()
print("site ok", dur)
