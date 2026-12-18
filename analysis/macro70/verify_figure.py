"""python verify_figure.py path/to/paper.pdf (PyMuPDF, numpy)."""
import contextlib, io, sys, hashlib
import fitz
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    from check import eggs
assert hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest()=='9b21a26f63e9d70d33f842a59edd24da8c553363d2e4c57e3c588eb293042656'
doc=fitz.open(sys.argv[1])
pix=fitz.Pixmap(fitz.csRGB,fitz.Pixmap(doc,doc[4].get_images()[0][0]))
mask=np.frombuffer(pix.samples,dtype=np.uint8).reshape(1915,2622,3).mean(axis=2)<85
# Axis origins, baselines and pixels per percentage point at reference width 1180.
axes=[(80,[140,260,379],.94),(429,[138,251,378],1.24),(783,[139,250,375],1.04),
      (77,[573,676,789],1),(437,[562,675,788],1.6)]
scale=2622/1180
for (name,rows),(x,ys,s) in zip(eggs.items(),axes):
    for (n,a,b),y in zip(rows,ys):
        for j,count in enumerate((a,b),1):
            u,v=round((x+13.3*j)*scale),round(y*scale)
            bar=mask[v-166:v-2,u-5:u+6].mean(1)>.45
            h=next((i for i,p in enumerate(bar[::-1]) if not p),164)
            estimate=(h+2)*n/(100*s*scale) if h else 0
            assert round(estimate)==count,(name,y,j,estimate,count)
print('30 bar heights checked against manual transcription')
