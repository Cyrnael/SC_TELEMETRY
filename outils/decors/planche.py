# Assemble les 14 images train-00.png à train-13.png en une bande train-anim.webp
import sys
from PIL import Image
L=[Image.open(f'train-{i:02d}.png') for i in range(14)];B=[a.getbbox() for a in L]
b=(min(x[0] for x in B)-2,min(x[1] for x in B)-2,max(x[2] for x in B)+2,max(x[3] for x in B)+2)
w=round(248*(b[2]-b[0])/(b[3]-b[1])) # largeur d'une image, proportions gardées
s=Image.new('RGBA',(w*14,248))
for i,a in enumerate(L):s.paste(a.crop(b).resize((w,248),Image.LANCZOS),(i*w,0))
s.save(sys.argv[1] if len(sys.argv)>1 else 'train-anim.webp',quality=82,method=6)
