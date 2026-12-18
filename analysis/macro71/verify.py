"""python verify.py Tanaka2017.pdf Sakamoto2019.pdf"""
import sys,hashlib,fitz
import numpy as np
from replay import same,apart
for path,sha in zip(sys.argv[1:],['72e9e3939f3531f9a0499323f1c507782213f8f657a48c3a5cda903a1aa0410d','c7bdb502032b66d73dd7f99b5e9a540c6c508881b87b5a7e7f014f2617bd7e3f'],strict=True):
    assert hashlib.sha256(open(path,'rb').read()).hexdigest()==sha
doc=fitz.open(sys.argv[1])
pix=fitz.Pixmap(fitz.csRGB,fitz.Pixmap(doc,48))
a=np.array(np.frombuffer(pix.samples,dtype=np.uint8).reshape(1467,2100,3).mean(axis=2)<100)
f=2100/1390
# Six histograms. Reference x intercept, x step, baseline, bar height per observation, last bin.
checks=0
for data,(x,dx,y,dy,n) in zip((*same,*apart),[
 (127.2,9.60,197,22,51),(124.3,9.49,536,20.7,51),(138.5,43.1,836,11.85,10),
 (748.5,8.81,200,21.3,54),(745.6,8.81,544,21.5,54),(765,49.7,838,6.8,10)]):
    for j in range(1,n+1):
        u=round((x+j*dx)*f)
        v=round(y*f)
        run=a[v-160:v-2,u-1:u+2].mean(axis=1)[::-1]>.45
        h=next((i for i,b in enumerate(run) if not b),160)
        count=round((h+2)/(dy*f)) if h else 0
        assert count==data.get(j,0),(x,j,count,data.get(j,0),h)
        checks+=1
print(checks,'bins verified in Fig 13. Fig 7 variance labels read manually.')
