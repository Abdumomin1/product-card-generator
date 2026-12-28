"""One-off: cuts two panels out of the older angled photos for render_panels.js --angled.

Usage: python tools/cut_angled.py <734.jpg> <390.png>. Only the background goes; 390 stays as shot.
734 was shot in warm light and the white foil came out beige: its colour is matched to the factory sample (the owner, 2026-12-28).
The bare MDF end keeps its colour. Without the originals, on a cut-out in the shot colours (git: 5d3b902): --recolour <LB-3771_734.webp>
"""
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
O=str(Path(__file__).resolve().parent.parent/'incoming/agt-panels/angled')+'/'
def save(rgb,a,n):
    ys,xs=np.where(a>8);s=np.s_[ys.min():ys.max()+1,xs.min():xs.max()+1]
    im=Image.fromarray(np.dstack([rgb,a])[s]); print(n,im.size); im.save(O+n,quality=95,exact=True)
LIT,TINT,EVEN=92.5,.15,.85      # lightness of the lit part; share of the shot's warm tint that stays; share of the uneven light removed
def white_foil(rgb,a):
    from clean_panels import FACTORY_LAB
    _,a0,b0=FACTORY_LAB[('LB-3771','734')]
    lab=cv2.cvtColor(rgb.astype(np.float32)/255,cv2.COLOR_RGB2LAB)
    mdf=((lab[...,2]>19)&(lab[...,0]<66)&(a>8)).astype(np.uint8)      # brown sawn end
    mdf=cv2.morphologyEx(cv2.morphologyEx(mdf,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    n,l,st,_=cv2.connectedComponentsWithStats(mdf)
    mdf=np.isin(l,[i for i in range(1,n) if st[i,4]>400]).astype(np.uint8)
    foil=(mdf==0)&(a>200)
    k=cv2.GaussianBlur(mdf.astype(np.float32),(0,0),1.0)[...,None]
    out=lab.copy()
    # White balance and exposure only, as if shot in neutral light: the lit part reaches the sample, the shadows of the relief stay.
    # A uniform sample colour looked drawn (the owner, 2026-12-28), so part of the shot's own tint is kept as well.
    lin=lambda v:((v+16)/116)**3
    # The lamp lit only the near end: a smooth surface fitted to the light is divided out, the relief (fine shadows) stays.
    y,x=np.mgrid[-1:1:rgb.shape[0]*1j,-1:1:rgb.shape[1]*1j]
    P=np.stack([x**i*y**j for i in range(5) for j in range(5-i)],-1)
    logy=np.log(np.maximum(lin(lab[...,0]),1e-4)); w=foil.copy()
    for _ in range(4):                                                 # grooves must not pull the fit down
        fit=P@np.linalg.lstsq(P[w],logy[w],rcond=None)[0]; w=foil&(np.abs(logy-fit)<.12)
    even=np.exp(logy-EVEN*(fit-np.percentile(fit[foil],90)))
    ref=np.percentile(even[foil],90)
    out[...,0]=np.minimum(116*np.cbrt(even*lin(LIT)/ref)-16,97)
    mean=lab[...,1:][foil].mean(0)
    out[...,1:]=np.array((a0,b0))+TINT*mean+.2*(lab[...,1:]-mean)
    return np.clip(np.rint(cv2.cvtColor((out*(1-k)+lab*k).astype(np.float32),cv2.COLOR_LAB2RGB)*255),0,255).astype(np.uint8)
if sys.argv[1]=='--recolour':
    im=np.array(Image.open(sys.argv[2]).convert('RGBA'))
    save(white_foil(im[...,:3],im[...,3]),im[...,3],'LB-3771_734.webp'); sys.exit()
# 734: outline by hand, straight edges
P=[(78.6,732),(80,748),(87,753),(122,760),(127,768),(129.6,786),(460,877),(640,927),(721,927),(827,700),(1033,245),(1030,239),(1003,236),(1006,193),(916,185),(902,207),(885,204),(879,184),(796,170),(779,195),(762,191),(758,165),(683,157),(661,178),(646,178),(221.6,598),(126.5,682)]
rgb=np.array(Image.open(sys.argv[1]).convert('RGB'));S=8
m=np.zeros((928*S,1080*S),np.uint8);cv2.fillPoly(m,[np.round(np.array(P)*S).astype(np.int32)],255)
a=cv2.GaussianBlur(cv2.resize(m,(1080,928),interpolation=cv2.INTER_AREA),(0,0),.8)
a=np.clip((a.astype(float)-90)*255/150,0,255).astype(np.uint8)
save(white_foil(rgb,a),a,'LB-3771_734.webp')
# 390: white studio background
im=Image.open(sys.argv[2]).convert('RGB').transpose(Image.ROTATE_90).resize((1824,2736),Image.LANCZOS);rgb=np.array(im)
w=(rgb.min(2)>=247).astype(np.uint8)
_,l,_,_=cv2.connectedComponentsWithStats(w,connectivity=4)
f=(~np.isin(l,np.setdiff1d(np.r_[l[0],l[-1],l[:,0],l[:,-1]],[0]))).astype(np.uint8)
f=cv2.morphologyEx(f,cv2.MORPH_OPEN,np.ones((7,7),np.uint8))
n,l,st,_=cv2.connectedComponentsWithStats(f);f=(l==1+st[1:,4].argmax()).astype(np.uint8)
f=cv2.erode(f,np.ones((3,3),np.uint8),iterations=2)
a=np.clip((cv2.GaussianBlur(f.astype(np.float32)*255,(0,0),2.2)-128)*2+128,0,255).astype(np.uint8)
save(rgb,a,'LB-2050_390.webp')
