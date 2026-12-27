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
if k=='coeur':
    n,m_=160,40;v=[]
    for j in range(m_+1):
        p=-math.pi/2+math.pi*j/m_;sc=max(math.cos(p),1e-7)**.62;d=.40*math.sin(p)
        for i in range(n):
            t=2*math.pi*i/n;x=16*math.sin(t)**3;z=13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t);v.append((x/17*sc,d,1.04+(z+2.5)/17*sc))
    q=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m_) for i in range(n)]+[tuple(range(n)),tuple(range(m_*n,m_*n+n))]
    import bmesh
    o=mesh(c,'h',v,q,mat('h',(.78,.012,.03),Roughness=.14,Coat_Weight=1,Coat_Roughness=.05,Emission_Color=(.8,.0,.02,1),Emission_Strength=.12));b=bmesh.new();b.from_mesh(o.data);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free();o.modifiers.new('s','SMOOTH').iterations=3;o.rotation_euler=(0,0,math.radians(-18));H=2
elif k=='radiation':
    R=.98;tilt=math.radians(-20)
    def ext(pts,y0,y1,m,b_=.03):
        import bmesh;n=len(pts);v=[(x,y0,z) for x,z in pts]+[(x,y1,z) for x,z in pts];f=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
        o=mesh(c,'e',v,f,m,bevel=b_);b=bmesh.new();b.from_mesh(o.data);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free();o.modifiers[0].limit_method='ANGLE';o.rotation_euler=(0,0,tilt);o.location=(0,0,1);return o
    circ=lambda r,a0=0,a1=360,n=96:[(r*math.cos(math.radians(a)),r*math.sin(math.radians(a))) for a in np.linspace(a0,a1,n,endpoint=a1-a0<360)]
    ext(circ(R),-.13,.13,mat('r',(.60,.65,.68),Roughness=.2,Metallic=.95),.06)
    ext(circ(R*.86),-.19,-.05,mat('y',(.95,.50,.01),Roughness=.22,Coat_Weight=.8,Emission_Color=(1,.45,0,1),Emission_Strength=.18),.04)
    bl=mat('b',(.012,.014,.018),Roughness=.28,Coat_Weight=.6)
    ext(circ(.15),-.27,-.15,bl,.025)
    for a in(60,180,300):ext(circ(.70,a-30+0,a+30,40)+circ(.24,a-30,a+30,20)[::-1],-.27,-.15,bl,.025)
    H=2
else:
    r=.40;h=.55
    cap=[(r*math.sin(t),h+r*math.cos(t)) for t in np.linspace(.002,math.pi/2,24)]
    A=lathe(cap+[(r,-.02)],mat('a',(.72,.05,.42),Roughness=.10,Coat_Weight=1,Transmission_Weight=.25,Emission_Color=(.7,.0,.35,1),Emission_Strength=.15))
    B=lathe([(r*.95,.02)]+[(x*.95,-z*.985) for x,z in cap[::-1]],mat('w',(.90,.93,.95),Roughness=.14,Coat_Weight=1))
    for o in(A,B):lay(o,math.radians(38),1.0,math.radians(8))
    H=2
cam(c,(0,-7.6,H/2+1.25),(.02,0,H/2),95)
c.view_settings.look='AgX - Medium High Contrast'
out(c,f'{k}{"-vide" if ghost else ""}.png')
