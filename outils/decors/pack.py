from PIL import Image;import sys,os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../ecran/img/')
for k in ('eau','faim','sante'):
    a=Image.open(k+'.png');b=Image.open(k+'-vide.png');T=lambda i:i.split()[3].point(lambda v:255*(v>12)).getbbox()
    A,B=T(a),T(b);x=(min(A[0],B[0]),min(A[1],B[1]),max(A[2],B[2]),max(A[3],B[3]));print(k,x,(x[2]-x[0])/(x[3]-x[1]))
    a.crop(x).save(D+k+'.webp',quality=88);b.crop(x).save(D+k+'-vide.webp',quality=88)
for k in ('vaisseau','missile'):
    a=Image.open(k+'.png');a.crop(a.split()[3].point(lambda v:255*(v>12)).getbbox()).save(D+k+'.webp',quality=88)
for k in ('glace','planete','orbite','eva'):
    a=Image.open(k+'.png').convert('RGB')
    if a.width==1920:a.save(D+k+'.webp',quality=86)
    else:print('pas prêt',k)
