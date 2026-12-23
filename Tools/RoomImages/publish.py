"""Publish only reviewed frames and their room mapping in one GitHub commit."""
import argparse, base64, datetime, hashlib, json, re, subprocess
from pathlib import Path
import cv2 as cv

repo='larryreeve/dvc-copilot'
root=Path(__file__).resolve().parents[2]
args=argparse.ArgumentParser()
args.add_argument('plan',type=Path)
args.add_argument('--publish',action='store_true')
args.add_argument('--include-config',action='store_true')
opt=args.parse_args()
plan=json.loads(opt.plan.read_text())
details=root/'room-details.json'
doc=json.loads(details.read_text())
keys={k:plan[k] for k in ('resortID','roomTypeID','buildingID')}
def matches(row):
    return all(row.get(k)==v for k,v in keys.items())
room,=[r for r in doc['rooms'] if matches(r)]
tours={t['videoID']:t for t in room['tours']}
ids=plan['approvedVideos']
frames=plan['reviewedFrames']
excluded=plan.get('excludedVideos',{})
if not set(excluded)<=set(ids) or not all(excluded.values()):
    raise ValueError('Record a reason for each excluded source')
if set(ids)!=set(tours) or not 5<=len(frames)<=10 or {f[1] for f in frames}!={i for i,v in enumerate(ids) if v not in excluded}:
    raise ValueError('Review both source videos and select 5–10 images')
gallery=dict(keys,urls=[],credits=[])
files=[]
for label,index,frame,approved_hash in frames:
    video=ids[index]
    if not re.fullmatch('[a-z0-9-]+',label) or not re.fullmatch('[A-Za-z0-9_-]{11}',video):
        raise ValueError('Invalid frame or source')
    cap=cv.VideoCapture(f'work/{video}.mp4')
    seconds=int(frame/cap.get(cv.CAP_PROP_FPS))
    cap.set(cv.CAP_PROP_POS_FRAMES,frame)
    ok,image=cap.read()
    cap.release()
    if not ok: raise ValueError(label)
    if label in plan.get('crops',{}):
        x,y,w,h=plan['crops'][label]
        if min(x,y)<0 or min(w,h)<=0 or x+w>image.shape[1] or y+h>image.shape[0]:
            raise ValueError('Invalid crop for '+label)
        image=image[y:y+h,x:x+w]
    data=cv.imencode('.jpg',image,[cv.IMWRITE_JPEG_QUALITY,93])[1].tobytes()
    if hashlib.sha256(data).hexdigest()!=approved_hash:
        raise ValueError('Frame differs from reviewed JPEG: '+label)
    path=Path('room-images',keys['resortID'],keys['roomTypeID'],label+'-'+hashlib.sha256(data).hexdigest()[:12]+'.jpg')
    (root/path).parent.mkdir(parents=True,exist_ok=True)
    (root/path).write_bytes(data)
    files.append(path)
    url=f'https://raw.githubusercontent.com/{repo}/main/{path}'
    gallery['urls'].append(url)
    gallery['credits'].append(dict(imageURL=url,sourceName='YouTube',creator=tours[video]['channel'],sourceURL=f'https://www.youtube.com/watch?v={video}&t={seconds}s'))
if len(set(f[3] for f in frames))!=len(frames): raise ValueError('Duplicate photos')
if opt.publish:
    regions={str(root/path):plan.get('wallArtRegions',{}).get(row[0],[]) for path,row in zip(files,frames)}
    subprocess.run(['swift',str(Path(__file__).with_name('screen.swift')),json.dumps(regions)],check=True)
old=doc.get('tourPhotoSets',[])
new=[x for x in old if not matches(x)]+[gallery]
if new!=old:
    doc['tourPhotoSets']=new
    doc['dataVersion']+=1
    doc['updatedAt']=datetime.date.today().isoformat()
    payload=json.dumps(doc,ensure_ascii=False,indent=2)+'\n'
    if len(payload.encode())>2000000: raise ValueError('Room catalog exceeds app limit')
    details.write_text(payload)
    bundle=root/'DVCEngine/Sources/DVCEngine/Resources'
    if bundle.exists(): (bundle/details.name).write_text(payload)
files.append(Path(details.name))
if opt.include_config: files.append(Path('app-config.json'))
files.extend(Path('Tools/RoomImages')/p for p in ['extract.py','screen.swift','publish.py',opt.plan.name,'README.md'])
if opt.publish:
    def api(path,*args):
        return subprocess.check_output(['gh','api',f'repos/{repo}/'+path,*args]).decode().strip()
    head=api('commits/main','--jq','.sha')
    for path in files:
        if path.name not in ('app-config.json','room-details.json'): continue
        remote=json.loads(base64.b64decode(api(f'contents/{path}?ref={head}','--jq','.content')))
        local=json.loads((root/path).read_text())
        if remote==local: continue
        if local['dataVersion']!=remote['dataVersion']+1: raise ValueError('Sync remote version first')
        remote['dataVersion']=local['dataVersion']
        if path.name=='room-details.json':
            remote['updatedAt']=local['updatedAt']
            remote['tourPhotoSets']=[x for x in remote.get('tourPhotoSets',[]) if not matches(x)]+[gallery]
        else: remote['featureFlags']['roomTourImagesEnabled']=local['featureFlags']['roomTourImagesEnabled']
        if remote!=local: raise ValueError('Unrelated remote data would change')
    commit=dict(branch=dict(repositoryNameWithOwner=repo,branchName='main'),expectedHeadOid=head,
        message=dict(headline='Publish reviewed tour stills for '+keys['resortID']+' '+keys['roomTypeID']),
        fileChanges=dict(additions=[dict(path=str(p),contents=base64.b64encode((root/p).read_bytes()).decode()) for p in files]))
    query='mutation($input:CreateCommitOnBranchInput!){createCommitOnBranch(input:$input){commit{url}}}'
    subprocess.run(['gh','api','graphql','--input','-'],input=json.dumps(dict(query=query,variables=dict(input=commit))).encode(),check=True)
