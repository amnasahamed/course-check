# OCR 1fps frames of a camera recording; print times with phone numbers / emails (text not saved)
import sys,os,subprocess,tempfile,glob,re,json
sys.path.insert(0,os.path.dirname(__file__))
from ocr import scan
from PIL import Image
EM=re.compile(r'[A-Za-z0-9._%+-]{3,}@(gmail|gma|gm\b|yahoo|hotmail|outlook|icloud|rediff|[A-Za-z0-9-]+\.(com|in|org|net|co|edu|gov))',re.I)
PH=re.compile(r'(\+91[\s-]?)?(?<![\d])[6-9]\d{4}[\s-]?\d{5}(?!\d)')
ok=lambda x:(x[0]=='email' and EM.search(x[1]) and not re.search(r'(abc|example|name|youremail|email)@',x[1],re.I)) or (x[0]=='phone' and PH.search(x[1]) and len(set(re.sub(r'\D','',x[1])))>3)
v=sys.argv[1]; out=sys.argv[2]
with tempfile.TemporaryDirectory() as T:
    subprocess.run(['ffmpeg','-nostdin','-v','error','-i',v,'-vf','fps=1','-q:v','3',f'{T}/%05d.jpg'],check=True)
    res=[]
    for i,f in enumerate(sorted(glob.glob(f'{T}/*.jpg'))):
        h=[x for x in scan(Image.open(f).convert('RGB')) if x[0] in ('email','phone') and ok(x)]
        if h: res.append({'t':i,'hits':[(x[0],x[2],x[3],x[4],x[5]) for x in h]})
json.dump(res,open(out,'w'))
print(v,[ (r['t'],len(r['hits'])) for r in res])
