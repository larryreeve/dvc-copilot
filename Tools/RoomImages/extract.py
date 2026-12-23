import cv2 as cv, numpy as np, json, subprocess, sys, pathlib, math
from pathlib import Path
work=Path('work')
work.mkdir(exist_ok=True)
for video in sys.argv[1:]:
    path=work/(video+'.mp4')
    if not path.exists():
        subprocess.run(['yt-dlp','--js-runtimes','node','--no-playlist','-f','bestvideo[ext=mp4][height<=1080]','-o',str(path),'https://www.youtube.com/watch?v='+video],check=True)
    cap=cv.VideoCapture(str(path))
    fps=cap.get(cv.CAP_PROP_FPS)
    assert fps>0
    step=round(fps*max(2,cap.get(cv.CAP_PROP_FRAME_COUNT)/fps/48))
    best={}
    i=0
    while cap.grab():
        i+=1
        if i%max(1,round(fps/5)):continue
        ok,frame=cap.retrieve()
        if not ok:continue
        small=cv.resize(frame,(640,360),interpolation=cv.INTER_AREA)
        gray=cv.cvtColor(small,cv.COLOR_BGR2GRAY)
        sharp=cv.Laplacian(gray,cv.CV_32F).var()
        score=math.log(1+sharp)-abs(gray.mean()-145)/55-3*np.mean((gray<15)|(gray>245))
        k=i//step
        if k not in best or best[k][0]<score:
            best[k]=(score,i/fps,cv.resize(small,(192,108)))
            cv.imwrite(str(work/f'{video}_{k}.jpg'),frame,[cv.IMWRITE_JPEG_QUALITY,93])
    tiles=[]
    for k,(s,t,img) in best.items():
        cv.putText(img,str(k),(3,19),0,.6,(0,255,255),2)
        tiles.append(img)
    while len(tiles)%6:tiles.append(np.zeros_like(tiles[0]))
    cv.imwrite(str(work/f'{video}.jpg'),np.vstack([np.hstack(tiles[k:k+6]) for k in range(0,len(tiles),6)]))
    (work/f'{video}.json').write_text(json.dumps({k: [float(s),int(t)] for k,(s,t,_) in best.items()}))
