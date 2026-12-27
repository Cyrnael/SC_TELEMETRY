# Vaisseau original (aucun modèle du jeu) rendu en nuage de points façon hologramme.
# usage : points.py <sortie.png> <élévation en degrés>
import sys
P_OUT=sys.argv[1];EL=float(sys.argv[2]);sys.argv=sys.argv[:1]
exec(open('lourd.py').read().split('# vaisseau lourd original')[0])
_l=open('lourd.py').read();exec(_l[_l.index('def tour('):_l.index('tour(0,-.1')])
import bmesh
from mathutils.bvhtree import BVHTree
from PIL import Image,ImageFilter
rng=np.random.default_rng(4)
B=dict(n=16,p=7,sub=0)
# coque : proue en coin, dos étagé, poupe large
loft([(5.6,0,-.05,.16,.05),(4.9,0,-.03,.55,.16),(3.4,0,0,.95,.30),(1.6,0,.02,1.20,.42),(-1.2,0,.04,1.35,.50),(-3.0,0,.04,1.25,.46),(-3.6,0,.04,1.0,.36)],W,**B)
loft([(3.0,0,.34,.40,.10),(2.3,0,.46,.62,.20),(.2,0,.56,.78,.28),(-2.6,0,.58,.74,.28),(-3.2,0,.50,.55,.18)],W,**B)
loft([(-.5,0,.95,.26,.10),(-.9,0,1.08,.40,.26),(-1.9,0,1.10,.42,.28),(-2.3,0,1.0,.32,.16)],W,**B) # passerelle
loft([(4.2,0,-.30,.25,.08),(3.0,0,-.44,.50,.20),(-2.2,0,-.52,.62,.26),(-2.9,0,-.40,.45,.14)],W,**B) # quille
# épaules et blocs moteurs
loft([(1.9,1.35,-.02,.16,.10),(1.2,1.55,0,.42,.28),(-2.6,1.75,0,.52,.36),(-3.3,1.75,0,.46,.32)],W,mir=True,**B)
for x in(.48,1.75):loft([(-3.2,x,.02,.36,.30),(-3.75,x,.02,.42,.34),(-4.05,x,.02,.32,.26)],D,n=24,p=2.4,sub=0,mir=True)
# ailes brisées, empennage et dérives
plate([(1.9,.6),(4.0,-1.3),(4.3,-2.6),(3.7,-2.65),(3.0,-2.3),(2.0,-2.5)],W,.24,.0,-.55)
plate([(3.96,-.2),(4.24,-1.0),(4.30,-3.4),(4.02,-3.2)],D,.30,-.52,-.56)
plate([(1.0,3.6),(2.0,2.2),(2.1,1.7),(1.1,2.2)],W,.12,-.02,-.12)
for s in(1,-1):
    v=[(s*1.75,-1.5,.3),(s*2.15,-2.9,1.45),(s*2.18,-3.4,1.45),(s*1.8,-3.3,.3)];v+=[(x+s*.09,y,z) for x,y,z in v];mesh(c,'d',v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],W,smooth=False)
tour(0,1.35,.80,.95);tour(0,2.9,.36,.6);tour(1.75,-.6,.36,.62);tour(-1.75,-.6,.36,.62)
def tris():
    dg=bpy.context.evaluated_depsgraph_get();V=[];T=[];E=[];k=0
    for o in c.objects:
        if o.type!='MESH':continue
        b=bmesh.new();b.from_object(o,dg);b.transform(o.matrix_world);b.normal_update()
        for e in b.edges:
            if len(e.link_faces)==2 and e.calc_face_angle(0)>.35:E.append([list(x.co) for x in e.verts])
        bmesh.ops.triangulate(b,faces=b.faces);b.verts.index_update()
        V+=[list(x.co) for x in b.verts];T+=[[x.index+k for x in f.verts] for f in b.faces];k=len(V);b.free()
    return np.array(V),np.array(T),np.array(E)
def samp(V,T,n):
    a,b,d=V[T[:,0]],V[T[:,1]],V[T[:,2]];N=np.cross(b-a,d-a);A=np.linalg.norm(N,axis=1);i=rng.choice(len(T),n,p=A/A.sum());u,v=rng.random((2,n));m=u+v>1;u[m]=1-u[m];v[m]=1-v[m]
    return a[i]+(b-a)[i]*u[:,None]+(d-a)[i]*v[:,None],N[i]/np.maximum(A[i],1e-9)[:,None]
# petits détails de coque, symétriques
bpy.context.view_layer.update();V,T,E=tris();tree=BVHTree.FromPolygons(V.tolist(),T.tolist())
occ=[]
for _ in range(150):
    x,y=rng.uniform(.08,3.9),rng.uniform(-3.4,4.2);h=tree.ray_cast(Vector((x,y,5)),Vector((0,0,-1)))
    if h[0] is None or abs(h[1].z)<.8:continue
    sx,sy,sz=rng.uniform(.03,.10),rng.uniform(.04,.20),rng.uniform(.015,.05)
    if x-sx<.05 or any(abs(x-a)<sx+b+.05 and abs(y-d)<sy+g+.05 for a,b,d,g in occ):continue
    occ.append((x,sx,y,sy))
    for s in(1,-1):
        q=[(s*x+i*sx,y+j*sy,h[0].z+k*sz) for k in(-1,1) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
        mesh(c,'g',q,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],W,smooth=False)
bpy.context.view_layer.update();V,T,E=tris();tree=BVHTree.FromPolygons(V.tolist(),T.tolist())
S_,_n=samp(V,T,1300000);L=np.linalg.norm(E[:,1]-E[:,0],axis=1);i=rng.choice(len(E),260000,p=L/L.sum());t=rng.random(260000)[:,None]
Q=np.concatenate([S_,E[i,0]*(1-t)+E[i,1]*t]);w=np.concatenate([.20+.85*np.clip(np.abs(_n@np.array([0,-.45,.89])),0,1)**5,np.full(260000,.85)]);
for sx in(-1.75,-.48,.48,1.75):
    k=15000;r=np.sqrt(rng.random(k))*.27;a=rng.random(k)*6.283;l=rng.random(k)**2.6*.35;Q=np.concatenate([Q,np.c_[sx+r*(1-l*.55)*np.cos(a),-4.08-l,.02+r*(1-l*.55)*np.sin(a)]]);w=np.concatenate([w,1.3*(1-l)**1.5])
Q=Q+rng.normal(0,.007,Q.shape)
e=math.radians(EL);cp=np.array([0,-17*math.cos(e),17*math.sin(e)])+np.array([0,.6,0]);f=np.array([0,math.cos(e),-math.sin(e)]);up=np.array([0,math.sin(e),math.cos(e)])
R_=Q-cp;z=R_@f;W_,H_=1300,1100;F=1750
px=W_/2+F*R_[:,0]/z;py=H_/2-F*(R_@up)/z
# points cachés par la coque : gardés, mais plus faibles
cv=Vector(cp);hid=np.zeros(len(Q),bool)
for k,q in enumerate(Q.tolist()):
    d=Vector(q)-cv;l=d.length;h=tree.ray_cast(cv,d/l,l-.06);hid[k]=h[0] is not None
w=w*np.where(hid,.16,1)*(rng.random(len(Q))**1.5*1.5+.35)
I=np.zeros((H_,W_));x0,y0=np.floor(px).astype(int),np.floor(py).astype(int);ok=(x0>1)&(x0<W_-2)&(y0>1)&(y0<H_-2)
for dx in(0,1):
    for dy in(0,1):
        g=np.abs(1-dx-(px-x0))*np.abs(1-dy-(py-y0));np.add.at(I,(y0[ok]+dy,x0[ok]+dx),(w*g)[ok])
im=Image.fromarray(np.clip(I*60,0,255).astype(np.uint8));gl=np.asarray(im.resize((W_//4,H_//4),Image.BOX).filter(ImageFilter.GaussianBlur(4)).resize((W_,H_),Image.BICUBIC))/255.
v=1-np.exp(-(I*.95+gl*.55));t=v[...,None]
col=np.where(t<.55,np.array([38,128,215])+(np.array([92,200,250])-np.array([38,128,215]))*(t/.55),np.array([92,200,250])+(np.array([240,253,255])-np.array([92,200,250]))*((t-.55)/.45))
o=Image.fromarray(np.dstack([col,np.clip(v*1.25,0,1)*255]).clip(0,255).astype(np.uint8),'RGBA');o.save(P_OUT)
b=Image.new('RGBA',o.size,(24,42,54,255));b.alpha_composite(o);b.convert('RGB').save(P_OUT[:-4]+'-vue.jpg')
