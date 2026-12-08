import sys, os, math, subprocess, numpy as np, soundfile as sf
from content import CH
SR=24000; FPS=30; LEAD=0.25; TAIL=0.5; XF=0.3
def run(cmd):
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode: print(r.stderr[-2000:]); raise SystemExit(1)
def clip(prev,cur,D,out):
    if os.path.exists(out): return
    tmp=out[:-4]+".tmp.mp4"
    run(["ffmpeg","-y","-v","error","-framerate","30","-i",prev,"-framerate","30","-i",cur,"-filter_complex",
      f"[0:v]loop=-1:1,trim=duration={XF},format=yuv420p,setpts=PTS-STARTPTS[a];[1:v]loop=-1:1,trim=duration={D:.4f},format=yuv420p,setpts=PTS-STARTPTS[b];[a][b]xfade=transition=fade:duration={XF}:offset=0,fps=30[v]",
      "-map","[v]","-c:v","libx264","-crf","20","-preset","veryfast","-pix_fmt","yuv420p","-r","30",tmp])
    os.rename(tmp,out)
c=8; ch=CH[c]; fr=f"fr/c{c}"; od=f"clips/c{c}"; os.makedirs(od,exist_ok=True)
items=[(f"{fr}/intro.png",f"audio/c{c}_intro.wav",1.0)]
for i,s in enumerate(ch['scenes']):
    for j in range(len(s['steps'])): items.append((f"{fr}/s{i}_t{j}.png",f"audio/c{c}_s{i}_t{j}.wav",0))
items.append((f"{fr}/end.png",None,2.5))
if not os.path.exists("black.png"):
    from PIL import Image; Image.new("RGB",(1280,720),(15,23,42)).save("black.png")
audio=[]; files=[]; prev="black.png"
for k,(img,wav,extra) in enumerate(items):
    a=sf.read(wav)[0] if wav else np.zeros(0)
    D=math.ceil((LEAD+len(a)/SR+TAIL+extra)*FPS)/FPS
    seg=np.zeros(int(round(D*SR))); st=int(LEAD*SR); seg[st:st+len(a)]=a
    audio.append(seg); out=f"{od}/{k:03d}.mp4"; clip(prev,img,D,out); files.append(out); prev=img
sf.write(f"{od}/audio.wav",np.concatenate(audio),SR)
open(f"{od}/list.txt","w").write("".join(f"file '{os.path.basename(f)}'\n" for f in files))
run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",f"{od}/list.txt","-c","copy",f"{od}/video.mp4"])
os.makedirs("out",exist_ok=True)
names={8:"TP8 - REST API with FastAPI"}
run(["ffmpeg","-y","-v","error","-i",f"{od}/video.mp4","-i",f"{od}/audio.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","128k","-movflags","+faststart","-shortest",f"out/{names[c]}.mp4"])
print("built",c, sum(len(x) for x in audio)/SR)
