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
if k=='train':
    lathe([(.001,1.98),(.55,1.98),(.58,1.95),(.58,1.82),(.55,1.79),(.001,1.79)],dk,8*8)
    cyl((0,0,1.80),(0,0,1.05),.17,met);cyl((0,0,1.12),(0,0,.42),.105,mat('ch',(.9,.93,.95),Roughness=.08,Metallic=1));cyl((0,0,1.16),(0,0,1.06),.205,org)
    cyl((.44,.0,1.80),(.12,0,1.12),.055,met);cyl((-.44,.0,1.80),(-.12,0,1.12),.055,met)
    cyl((-.42,0,.36),(.42,0,.36),.085,dk);cyl((0,0,.50),(0,0,.24),.15,met)
    for x in(-.40,.40):
        bpy.ops.mesh.primitive_torus_add(major_radius=.245,minor_radius=.125,major_segments=96,minor_segments=32,location=(x,0,.37),rotation=(0,math.pi/2,0));q=bpy.context.object;q.scale=(1,1,1.25);q.data.materials.append(rub);bpy.ops.object.shade_smooth()
        cyl((x-.11,0,.37),(x+.11,0,.37),.19,met);cyl((x-.13,0,.37),(x+.13,0,.37),.07,org)
    for o in list(c.collection.objects):
        if o.type=='MESH':
            pass
    H=2
else:
    on=k=='vtol-on'
    lathe([(.001,2.0),(.42,2.0),(.50,1.95),(.56,1.72),(.56,1.55),(.001,1.55)],dk)
    lathe([(.57,1.66),(.60,1.65),(.60,1.55),(.57,1.54)],org)
    lathe([(.50,1.56),(.53,1.54),(.47,1.40),(.46,1.30),(.52,1.12),(.62,.93),(.64,.90),(.62,.89),(.59,.90),(.48,1.12),(.42,1.30),(.001,1.34)],met)
    for z in(1.22,1.05):lathe([(.50+(1.22-z)*.45,z+.03),(.535+(1.22-z)*.45,z+.02),(.535+(1.22-z)*.45,z-.02),(.50+(1.22-z)*.45,z-.03)],dk)
    if on:
        for pr,col,e in(([(.001,.96),(.50,.96),(.46,.62),(.30,.28),(.001,-.02)],(.10,.45,1),2.2),([(.001,.97),(.33,.97),(.28,.70),(.16,.45),(.001,.26)],(.75,.93,1),7)):
            m=bpy.data.materials.new('f');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.remove(N['Principled BSDF']);em=N.new('ShaderNodeEmission');em.inputs[0].default_value=(*col,1);em.inputs[1].default_value=e;t=N.new('ShaderNodeBsdfTransparent');x=N.new('ShaderNodeMixShader');lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;L.new(lw.outputs['Facing'],x.inputs[0]);L.new(em.outputs[0],x.inputs[1]);L.new(t.outputs[0],x.inputs[2]);L.new(x.outputs[0],N['Material Output'].inputs[0]);lathe(smooth(pr,10),m)
    H=2
cam(c,(0,-7.6,H/2+1.25),(.02,0,H/2),95)
c.view_settings.look='AgX - Medium High Contrast'
out(c,f'{k}{"-vide" if ghost else ""}.png')
