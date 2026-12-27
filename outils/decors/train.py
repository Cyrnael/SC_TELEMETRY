from lib import *;import mathutils
# usage : train.py <image 0 à 13> [échelle]
I=int(sys.argv[1]);k='train';S=float(sys.argv[2]) if len(sys.argv)>2 else 1;ghost=False
c=reset(int(480*S),int(560*S),96,True)
bg=c.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.35,.5,.6,1);bg.inputs[1].default_value=.35
light(c,'AREA',(-3,-3,4),(0,0,.9),380,(1,.96,.9),2.2);light(c,'AREA',(3.6,1.6,2.6),(0,0,.9),420,(.55,.85,1),1.6);light(c,'AREA',(0,-4,.4),(0,0,.9),60,(1,.8,.6),2)
light(c,'AREA',(-2.6,2.6,2.),(0,0,.9),260,(1,.72,.5),1.4)
G=bpy.data.materials.new('g');G.use_nodes=True;T=G.node_tree;N=T.nodes;L=T.links;N.remove(N['Principled BSDF']) # fantôme : silhouette vide
lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.32;gl=N.new('ShaderNodeBsdfGlossy');gl.inputs[0].default_value=(.75,.9,1,1);gl.inputs['Roughness'].default_value=.12;tr=N.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.72,.78,.8,1);mx=N.new('ShaderNodeMixShader')
mr=N.new('ShaderNodeMapRange');mr.inputs[3].default_value=.10;mr.inputs[4].default_value=.85;L.new(lw.outputs['Facing'],mr.inputs[0]);L.new(mr.outputs[0],mx.inputs[0]);L.new(tr.outputs[0],mx.inputs[1]);L.new(gl.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],N['Material Output'].inputs[0])
def lathe(pr,m,seg=128,f=None):
    v=[];n=len(pr)
    for i in range(seg):
        a=i/seg*2*math.pi
        for r,z in pr:
            x,y,z2=r*math.cos(a),r*math.sin(a),z
            if f:x,y,z2=f(x,y,z2,a)
            v.append((x,y,z2))
    q=[(i*n+j,((i+1)%seg)*n+j,((i+1)%seg)*n+j+1,i*n+j+1) for i in range(seg) for j in range(n-1)]
    return mesh(c,'l',v,q,m)
def smooth(p,n=12):
    P=[p[0]]+p+[p[-1]];o=[]
    for i in range(1,len(P)-2):
        for t in np.linspace(0,1,n,endpoint=False):
            o.append(tuple(.5*(2*P[i][d]+(P[i+1][d]-P[i-1][d])*t+(2*P[i-1][d]-5*P[i][d]+4*P[i+1][d]-P[i+2][d])*t*t+(3*P[i][d]-P[i-1][d]-3*P[i+1][d]+P[i+2][d])*t**3) for d in (0,1)))
    return o+[p[-1]]

def lay(o,ry,z=1.0,rx=0):o.rotation_euler=(rx,ry,0);o.location=(0,0,z)

met=mat('m',(.62,.67,.70),Roughness=.22,Metallic=.9);dk=mat('d',(.11,.14,.17),Roughness=.4,Metallic=.5);rub=mat('ru',(.075,.085,.10),Roughness=.5);org=mat('o',(.85,.25,.07),Roughness=.35,Coat_Weight=.4)
def cyl(a,b,r,m,seg=48,bev=.015):
    a,b=Vector(a),Vector(b);bpy.ops.mesh.primitive_cylinder_add(vertices=seg,radius=r,depth=(b-a).length,location=(a+b)/2);q=bpy.context.object;q.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();q.data.materials.append(m)
    w=q.modifiers.new('b','BEVEL');w.width=bev;w.segments=3;w.limit_method='ANGLE';bpy.ops.object.shade_smooth();return q
P=I/13;ss=lambda t:(lambda u:u*u*(3-2*u))(min(1,max(0,t)));A=ss(P/.38)*math.radians(112);dz=ss((P-.20)/.56);F=ss((P-.62)/.38);on=P>=.999
M4=mathutils.Matrix
bla=mat('bla',(.66,.71,.74),Roughness=.28,Metallic=.25,Coat_Weight=.5);som=mat('som',(.10,.13,.16),Roughness=.34,Metallic=.75);noir=mat('noir',(.035,.045,.055),Roughness=.45,Metallic=.4)
ch=mat('ch',(.88,.93,.96),Roughness=.1,Metallic=1)
glo=mat('glo',(.02,.10,.16),Emission_Color=(.12,.62,1,1),Emission_Strength=3.5+(6 if on else 0)*1.0)
def biseau(q,b,n=3):
    w=q.modifiers.new('b','BEVEL');w.width=b;w.segments=n;w.limit_method='ANGLE';return q
def prisme(pts,y0,y1,m,b=.02,mw=None): # profil (x,z) extrudé de y0 à y1
    n=len(pts);v=[(x,y0,z) for x,z in pts]+[(x,y1,z) for x,z in pts];f=[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(k,k+n,(k+1)%n+n,(k+1)%n) for k in range(n)]
    q=mesh(c,'p',v,f,m,smooth=False);import bmesh;bm=bmesh.new();bm.from_mesh(q.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(q.data);bm.free();biseau(q,b)
    if mw is not None:q.matrix_world=mw
    return q
# ventre du vaisseau : coque anguleuse, ouverte dessous
for y0,y1 in((-.62,-.54),(.54,.62)):prisme([(-1.0,1.42),(-.86,1.26),(.86,1.26),(1.0,1.42),(.92,1.80),(.62,2.02),(-.62,2.02),(-.92,1.80)],y0,y1,som,.025)
prisme([(-1.0,1.42),(-.92,1.80),(-.62,2.02),(.62,2.02),(.92,1.80),(1.0,1.42),(.93,1.42),(.86,1.76),(.58,1.95),(-.58,1.95),(-.86,1.76),(-.93,1.42)],-.60,.60,som,.01)
prisme([(-.60,1.86),(-.50,1.96),(.50,1.96),(.60,1.86),(.44,1.70),(-.44,1.70)],-.67,-.60,bla,.02)
for s in(-1,1):prisme([(s*.94,1.44),(s*.88,1.77),(s*.68,1.80),(s*.52,1.62),(s*.62,1.44)],-.66,-.60,bla,.02)
prisme([(-.46,1.50),(-.42,1.55),(.42,1.55),(.46,1.50)],-.655,-.60,glo,.004)
# trappes en deux volets
for s in(-1,1):
    M=M4.Translation((s*.84,0,1.26))@(M4.Scale(-1,4,(1,0,0)) if s<0 else M4())@M4.Rotation(-A,4,'Y')
    prisme([(-.83,-.04),(-.83,.0),(0,.0),(0,-.07),(-.62,-.07)],-.50,.50,bla,.012,M);prisme([(-.74,-.072),(-.10,-.072),(-.10,-.085),(-.74,-.085)],-.36,.36,som,.004,M);prisme([(-.80,-.045),(-.80,-.012),(-.06,-.012),(-.06,-.045)],-.515,-.498,glo,.003,M)
zf=1.42-1.18*dz # moyeu du pied
# colonne télescopique
def fut(z0,z1,w,d,m,b=.03):
    if z1-z0>.02:prisme([(-w,z0),(-w*.8,z0-.04),(w*.8,z0-.04),(w,z0),(w,z1),(-w,z1)],-d,d,m,b)
cyl((0,0,zf),(0,0,1.92),.085,ch)
fut(max(zf+.62,1.12) if dz>.4 else 1.5,1.92,.20,.17,som)
if dz>.35:fut(zf+.36+.10*dz,min(1.6,zf+.72),.15,.13,noir,.02)
fut(zf+.10,min(1.85,zf+.44),.125,.12,bla,.025)
prisme([(-.022,zf+.15),(.022,zf+.15),(.022,min(1.8,zf+.40)),(-.022,min(1.8,zf+.40))],-.135,-.118,glo,.003)
# vérins latéraux
for s in(-1,1):
    a=Vector((s*.50,0,1.50));b=Vector((s*.13,0,min(1.6,zf+.50)));q=a.lerp(b,.55)
    cyl(a,q,.055,som,32,.01);cyl(q,b,.032,ch,32,.005);cyl((s*.13,-.09,b.z),(s*.13,.09,b.z),.055,noir,32,.01)
# pied articulé : quatre griffes repliées le long de la colonne, puis déployées
cyl((0,-.17,zf),(0,.17,zf),.13,som);cyl((0,-.19,zf),(0,-.165,zf),.07,glo,48,.004);cyl((0,0,zf+.10),(0,0,zf-.09),.16,noir)
for az in(0,90,180,270):
    t=math.radians(80-98*F);u=math.radians(-62*(1-F)+18)
    M=M4.Rotation(math.radians(az),4,'Z')@M4.Translation((.13,0,zf-.01))@M4.Rotation(-t,4,'Y')
    prisme([(0,-.055),(0,.065),(.20,.085),(.40,.045),(.40,-.04)],-.085,.085,bla,.018,M);prisme([(.03,-.075),(.38,-.058),(.38,-.035),(.03,-.05)],-.055,.055,noir,.006,M)
    if az!=270:prisme([(.10,.055),(.30,.055),(.30,.078),(.10,.090)],-.018,.018,glo,.003,M)
    M=M@M4.Translation((.40,0,0))@M4.Rotation(-u,4,'Y');cy=prisme([(-.05,-.05),(-.05,.05),(.05,.05),(.24,-.02),(.26,-.055)],-.12,.12,som,.015,M);prisme([(-.02,-.075),(.27,-.075),(.27,-.05),(-.02,-.05)],-.135,.135,noir,.006,M)
H=2
cam(c,(0,-7.6,1.95),(0,0,.98),84)
c.view_settings.look='AgX - Medium High Contrast'
out(c,f'train-{I:02d}.png')
