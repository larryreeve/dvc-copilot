import hashlib, cv2 as cv, numpy as np, json, subprocess, sys, math
from pathlib import Path
work=Path('work')
work.mkdir(exist_ok=True)
def fit(frame,w,h):
    height,width=frame.shape[:2]
    scale=min(w/width,h/height)
    resized=cv.resize(frame,None,fx=scale,fy=scale,interpolation=cv.INTER_AREA)
    y,x=resized.shape[:2]
    tile=np.zeros((h,w,3),np.uint8)
    tile[:y,(w-x)//2:(w-x)//2+x]=resized
    return tile

for video in sys.argv[1:]:
    path=work/(video+'.mp4')
    if not path.exists():
        subprocess.run(['yt-dlp','--js-runtimes','node','--no-playlist','-f','bestvideo[ext=mp4][height<=1080]','-o',str(path),'https://www.youtube.com/watch?v='+video],check=True)
    cap=cv.VideoCapture(str(path))
    fps=cap.get(cv.CAP_PROP_FPS)
    assert fps>0
    step=round(fps*2)
    best={}
    i=0
    while cap.grab():
        i+=1
        if i%max(1,round(fps/12)):continue
        ok,frame=cap.retrieve()
        if not ok:continue
        small=frame
        gray=cv.cvtColor(small,cv.COLOR_BGR2GRAY)
        sharp=cv.Laplacian(gray,cv.CV_32F).var()
        if sharp<35 or gray.mean()<68: continue
        score=math.log(1+sharp)-abs(gray.mean()-145)/55-3*np.mean((gray<15)|(gray>245))
        k=i//step
        if k not in best or best[k][0]<score:
            best[k]=(score,(i-1)/fps,fit(frame,192,108))
            cv.imwrite(str(work/f'{video}_{k}.jpg'),frame,[cv.IMWRITE_JPEG_QUALITY,93])
    tiles=[]
    for k,(s,t,img) in best.items():
        cv.putText(img,str(k),(3,19),0,.6,(0,255,255),2)
        tiles.append(img)
    if not tiles:
        raise ValueError(f'No usable frames for {video}')
    while len(tiles)%6:tiles.append(np.zeros_like(tiles[0]))
    cv.imwrite(str(work/f'{video}.jpg'),np.vstack([np.hstack(tiles[k:k+6]) for k in range(0,len(tiles),6)]))
    (work/f'{video}.json').write_text(json.dumps({k: [float(s),round(t,5),round(t*fps),hashlib.sha256((work/f"{video}_{k}.jpg").read_bytes()).hexdigest()] for k,(s,t,_) in best.items()}))
