"""One-off: cuts two panels out of the older angled photos for render_panels.js --angled.

Usage: python tools/cut_angled.py <734.jpg> <390.png>. Only the background goes; panel pixels stay as shot.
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
# 734: outline by hand, straight edges
P=[(78.6,732),(80,748),(87,753),(122,760),(127,768),(129.6,786),(460,877),(640,927),(721,927),(827,700),(1033,245),(1030,239),(1003,236),(1006,193),(916,185),(902,207),(885,204),(879,184),(796,170),(779,195),(762,191),(758,165),(683,157),(661,178),(646,178),(221.6,598),(126.5,682)]
rgb=np.array(Image.open(sys.argv[1]).convert('RGB'));S=8
m=np.zeros((928*S,1080*S),np.uint8);cv2.fillPoly(m,[np.round(np.array(P)*S).astype(np.int32)],255)
a=cv2.GaussianBlur(cv2.resize(m,(1080,928),interpolation=cv2.INTER_AREA),(0,0),.8)
a=np.clip((a.astype(float)-90)*255/150,0,255).astype(np.uint8)
save(rgb,a,'LB-3771_734.webp')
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
