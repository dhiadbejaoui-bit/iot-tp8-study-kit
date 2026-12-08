import os, sys
from content import CH
from render import frame, title_frame, end_frame
c=8; ch=CH[c]; os.makedirs(f"fr/c{c}",exist_ok=True)
title_frame(ch).save(f"fr/c{c}/intro.png"); end_frame(ch).save(f"fr/c{c}/end.png")
for i,s in enumerate(ch['scenes']):
    for j in range(len(s['steps'])):
        frame(ch,i,j).save(f"fr/c{c}/s{i}_t{j}.png")
print("ok")
