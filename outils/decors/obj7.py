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
T=math.radians(-24);rot=lambda x,y:(x*math.cos(T)-y*math.sin(T),x*math.sin(T)+y*math.cos(T))
ball((0,0,1.12),(.86,.90,.88),wh)
x,y=rot(0,-.30);ball((x,y,1.14),(.70,.70,.62),org,(0,0,T))
x,y=rot(0,-.36);ball((x,y,1.14),(.655,.685,.575),mat('v',(.01,.10,.16),Roughness=.04,Metallic=.5,Coat_Weight=1),(0,0,T))
for s_ in(-1,1):
    a=rot(s_*.80,.05);b=rot(s_*.98,.05);cyl((*a,1.10),(*b,1.10),.24,dk);b2=rot(s_*1.02,.05);cyl((*b,1.10),(*b2,1.10),.15,org)
lathe([(.001,.40),(.66,.40),(.72,.36),(.74,.26),(.72,.16),(.66,.12),(.001,.12)],met);lathe([(.735,.31),(.76,.30),(.76,.22),(.735,.21)],dk)
H=2.05
cam(c,(0,-7.6,H/2+1.25),(.02,0,H/2),95)
c.view_settings.look='AgX - Medium High Contrast'
out(c,f'{k}{"-vide" if ghost else ""}.png')
