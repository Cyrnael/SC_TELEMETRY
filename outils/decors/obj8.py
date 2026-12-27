from lib import *
k=sys.argv[1];S=float(sys.argv[2]) if len(sys.argv)>2 else 1;ghost=len(sys.argv)>3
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

met=mat('m',(.62,.67,.70),Roughness=.22,Metallic=.9);dk=mat('d',(.05,.065,.08),Roughness=.4,Metallic=.5);rub=mat('ru',(.018,.02,.023),Roughness=.6);org=mat('o',(.85,.25,.07),Roughness=.35,Coat_Weight=.4)
def cyl(a,b,r,m,seg=48,bev=.015):
    a,b=Vector(a),Vector(b);bpy.ops.mesh.primitive_cylinder_add(vertices=seg,radius=r,depth=(b-a).length,location=(a+b)/2);q=bpy.context.object;q.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();q.data.materials.append(m)
    w=q.modifiers.new('b','BEVEL');w.width=bev;w.segments=3;w.limit_method='ANGLE';bpy.ops.object.shade_smooth();return q

wh=mat('w',(.82,.86,.88),Roughness=.25,Coat_Weight=.6)
def ball(loc,sc,m,r=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=1,location=loc,rotation=r);q=bpy.context.object;q.scale=sc;q.data.materials.append(m);bpy.ops.object.shade_smooth();return q

def txt(t,loc,size,m,ext=.05,rot=(math.pi/2,0,0),sub=None):
    d=bpy.data.curves.new('t','FONT');d.body=t;d.size=size;d.extrude=ext;d.bevel_depth=.022;d.bevel_resolution=4;d.offset=.02;d.align_x='CENTER';d.align_y='CENTER'
    if sub is not None:
        d.body_format[sub].use_small_caps=False
    o=bpy.data.objects.new('t',d);c.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;d.materials.append(m);return o
if k=='o2-bouteille':
    tq=mat('tq',(.02,.42,.60),Roughness=.18,Coat_Weight=1)
    lathe(smooth([(.001,0),(.42,0),(.50,.05),(.52,.14),(.52,1.18),(.47,1.36),(.32,1.50),(.17,1.56),(.15,1.62),(.001,1.62)],10),tq)
    lathe([(.525,.98),(.532,.99),(.532,1.12),(.525,1.13)],wh);lathe([(.525,.12),(.535,.13),(.535,.20),(.525,.21)],dk)
    cyl((0,0,1.58),(0,0,1.78),.12,met);cyl((-.26,0,1.76),(.30,0,1.76),.075,met);cyl((-.40,0,1.76),(-.26,0,1.76),.14,org);cyl((0,0,1.78),(0,0,1.92),.055,met)
    cyl((.36,.06,1.78),(.36,-.10,1.78),.17,met);cyl((.36,-.10,1.78),(.36,-.115,1.78),.135,wh);cyl((.36,-.12,1.78),(.43,-.12,1.86),.016,org,12,.004)
    txt('O',(-.10,-.56,.60),.52,wh,.02);txt('2',(.17,-.555,.46),.30,wh,.02);H=1.95
elif k=='o2-poumons':
    pk=mat('pk',(.80,.16,.18),Roughness=.28,Coat_Weight=.7,Subsurface_Weight=.15,Emission_Color=(.8,.1,.12,1),Emission_Strength=.08);tr=mat('tr',(.86,.80,.74),Roughness=.35,Coat_Weight=.4)
    for sg in(-1,1):
        v=[];n,m_=96,60
        for a in range(m_+1):
            t=a/m_;z=.10+1.62*t
            w=.44*(math.sin(math.pi*min(1,t*.92+.10))**.55)*(1-.42*t);d=.34*(math.sin(math.pi*min(1,t*.90+.10))**.55)*(1-.30*t)
            if a==0 or a==m_:w=d=.01
            cx=.54-.14*t
            for i_ in range(n):
                h=2*math.pi*i_/n;x=cx+w*math.cos(h);y=d*math.sin(h)
                if math.cos(h)<0:x=cx+w*math.cos(h)*(.80 if sg>0 else .70)
                v.append((sg*x,y,z-.10*max(0,math.cos(h))*(1-t)))
        f=[(p*n+q,p*n+(q+1)%n,(p+1)*n+(q+1)%n,(p+1)*n+q) for p in range(m_) for q in range(n)]+[tuple(range(n)),tuple(range(m_*n,m_*n+n))]
        import bmesh
        o=mesh(c,'p',v,f,pk);b=bmesh.new();b.from_mesh(o.data);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free();o.modifiers.new('s','SMOOTH').iterations=6
        cyl((0,-.10,1.40),(sg*.30,-.16,1.10),.075,tr)
    cyl((0,-.10,2.0),(0,-.10,1.38),.105,tr)
    for z in np.linspace(1.48,1.94,6):
        bpy.ops.mesh.primitive_torus_add(major_radius=.105,minor_radius=.026,location=(0,-.10,z));bpy.context.object.data.materials.append(tr);bpy.ops.object.shade_smooth()
    H=2
else:
    bb=mat('bb',(.45,.86,1),Roughness=.05,Transmission_Weight=.35,IOR=1.2,Coat_Weight=1,Emission_Color=(.10,.55,.95,1),Emission_Strength=.55)
    ball((-.05,0,.92),(.92,.92,.92),bb);ball((.80,-.10,1.72),(.20,.20,.20),bb)
    K=mat('K',(0,0,0),Roughness=1.,Specular_IOR_Level=0.)
    for t,l,z_,o_ in(('O',(-.24,-1.0,1.20),1.05,.045),('2',(.40,-1.0,.95),.66,.035)):txt(t,l,z_,K,.02).data.offset=o_
    H=2
cam(c,(0,-7.6,H/2+1.25),(.02,0,H/2),95)
c.view_settings.look='AgX - Medium High Contrast'
out(c,f'{k}{"-vide" if ghost else ""}.png')
