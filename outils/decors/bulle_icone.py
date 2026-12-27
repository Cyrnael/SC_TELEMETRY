# Colore bulle-icone.png (sortie de « bulle.py icone 480 ») et l'enregistre en bulle.webp
import numpy as np
from PIL import Image,ImageFilter
A=Image.open('bulle-icone.png').getchannel('A')
h,w=A.size;y,x=np.mgrid[0:h,0:w];r=np.hypot((x-w/2)/(w/2),(y-h/2)/(h/2))/.971
a=np.asarray(A).astype(np.float32)/255;halo=np.asarray(A.filter(ImageFilter.GaussianBlur(12))).astype(np.float32)/255
t=np.clip(a*1.1,0,1)[...,None]**1.8;rgb=np.array([28,120,240.])*(1-t)+np.array([205,240,255.])*t
reflet=np.exp(-(((x-w*.34)/(w*.13))**2+((y-h*.25)/(h*.08))**2))*.75*(r<1)
alpha=np.clip(np.maximum(a,halo*.55)+reflet*.8+.10*(r<1),0,1);rgb=rgb*(1-reflet[...,None])+255*reflet[...,None]
im=Image.fromarray(np.dstack([rgb,alpha*255]).clip(0,255).astype(np.uint8),'RGBA')
im.resize((320,320),Image.LANCZOS).save('bulle.webp',quality=88,method=6)
