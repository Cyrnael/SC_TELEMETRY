from lib import *
k=sys.argv[1];S=float(sys.argv[2]) if len(sys.argv)>2 else 1;ice=k=='glace'
c=reset(int(1920*S),int(1080*S),40)
nx,ny=1500,1500
t=np.linspace(0,1,ny);Y=4*(3500)**t;U=np.linspace(-1,1,nx);yy,uu=np.meshgrid(Y,U,indexing='ij');xx=uu*(yy*.95+4)
sd=11 if ice else 47
def ridged(x,y,f,o):
    r=0;a=1;w=1
    for i in range(o):
        n=1-np.abs(noise(x*f,y*f,sd+i));n=n*n*w;w=np.clip(n*1.6,0,1);r=r+n*a;a*=.5;f*=2.03
    return r
def fbm(x,y,f,o,s=90):
    r=0;a=1
    for i in range(o):r=r+noise(x*f,y*f,sd+s+i)*a;a*=.5;f*=2.05
    return r
wx=xx+300*fbm(xx,yy,1/900,3,40);wy=yy+300*fbm(xx,yy,1/900,3,60)
m=np.clip((yy-900)/4500,0,1)**1.1
valley=.45+.55*np.clip(np.abs(xx-yy*.13)/(yy*.33+1),0,1)
h=m*valley*900*(ridged(wx,wy,1/2600,9)-.55)
h+=np.clip(yy/160,0,1)*20*fbm(wx,wy,1/260,6)+np.clip(yy/30,.05,1)*1.1*fbm(xx,yy,1/17,5,130)+.10*fbm(xx,yy,1/1.6,4,170)
if not ice:h+=np.clip(yy/60,0,1)*3.2*(1-np.abs(np.sin((xx*.5+yy+30*fbm(xx,yy,1/140,3,200))/16)))**1.5*np.clip(1-yy/900,0,1)
else:h+=np.clip(yy/60,0,1)*1.6*(1-np.abs(fbm(xx,yy,1/38,4,210)))**6
h-=h[:3].mean()
V=np.stack([xx,yy,h],-1).reshape(-1,3).astype(np.float32);i=np.arange((ny-1)*nx).reshape(ny-1,nx)[:,:-1].ravel()
F=np.stack([i,i+1,i+nx+1,i+nx],1).astype(np.int32);d=bpy.data.meshes.new('t');d.vertices.add(len(V));d.vertices.foreach_set('co',V.ravel());d.loops.add(F.size);d.loops.foreach_set('vertex_index',F.ravel());d.polygons.add(len(F));d.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32));d.polygons.foreach_set('use_smooth',np.ones(len(F),bool));d.update()
o=bpy.data.objects.new('t',d);c.collection.objects.link(o)
M=bpy.data.materials.new('m');M.use_nodes=True;T=M.node_tree;N=T.nodes;L=T.links;b=N['Principled BSDF'];ou=N['Material Output']
g=N.new('ShaderNodeNewGeometry');sx=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Normal'],sx.inputs[0])
nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=.02;nz.inputs['Detail'].default_value=12;L.new(g.outputs['Position'],nz.inputs['Vector'])
ad=N.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';L.new(nz.outputs[0],ad.inputs[0]);ad.inputs[1].default_value=.35;L.new(sx.outputs[2],ad.inputs[2])
r=N.new('ShaderNodeValToRGB');L.new(ad.outputs[0],r.inputs[0]);e=r.color_ramp.elements
if ice:e[0].position=.80;e[0].color=(.035,.06,.085,1);e[1].position=.98;e[1].color=(.80,.88,.95,1);x=e.new(.90);x.color=(.22,.34,.44,1)
else:e[0].position=.78;e[0].color=(.075,.022,.014,1);e[1].position=1.12;e[1].color=(.50,.215,.105,1);x=e.new(.95);x.color=(.27,.085,.043,1)
L.new(r.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.45 if ice else .95
bn=N.new('ShaderNodeTexNoise');bn.inputs['Scale'].default_value=3.;bn.inputs['Detail'].default_value=10;L.new(g.outputs['Position'],bn.inputs['Vector']);bu=N.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.25;bu.inputs['Distance'].default_value=.12;L.new(bn.outputs[0],bu.inputs['Height']);L.new(bu.outputs[0],b.inputs['Normal'])
# perspective aérienne
cd=N.new('ShaderNodeCameraData');q=N.new('ShaderNodeMath');q.operation='DIVIDE';L.new(cd.outputs['View Distance'],q.inputs[0]);q.inputs[1].default_value=-9000 if ice else -11000;ex=N.new('ShaderNodeMath');ex.operation='EXPONENT';L.new(q.outputs[0],ex.inputs[0]);iv=N.new('ShaderNodeMath');iv.operation='SUBTRACT';iv.inputs[0].default_value=1;L.new(ex.outputs[0],iv.inputs[1])
em=N.new('ShaderNodeEmission');em.inputs[0].default_value=(.30,.50,.62,1) if ice else (.62,.36,.22,1);em.inputs[1].default_value=.62;mx=N.new('ShaderNodeMixShader');L.new(iv.outputs[0],mx.inputs[0]);L.new(b.outputs[0],mx.inputs[1]);L.new(em.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],ou.inputs[0]);d.materials.append(M)
# ciel
W=c.world.node_tree;n=W.nodes;l=W.links;bg=n['Background'];tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sp.inputs[0]);cr=n.new('ShaderNodeValToRGB');l.new(sp.outputs[2],cr.inputs[0]);e=cr.color_ramp.elements
if ice:P=[(0,(.42,.62,.72)),(.07,(.22,.42,.56)),(.22,(.06,.17,.29)),(.6,(.010,.035,.085))]
else:P=[(0,(.85,.47,.27)),(.06,(.52,.28,.20)),(.2,(.13,.14,.17)),(.6,(.02,.045,.075))]
e[0].position=P[0][0];e[0].color=(*P[0][1],1);e[1].position=P[-1][0];e[1].color=(*P[-1][1],1)
for p,q_ in P[1:-1]:x=e.new(p);x.color=(*q_,1)
az=math.radians(16);el=math.radians(7.5 if ice else 5);D=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)))
dt=n.new('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';l.new(tc.outputs['Generated'],dt.inputs[0]);dt.inputs[1].default_value=D
def glow(p,s,col,prev):
    a=n.new('ShaderNodeMath');a.operation='POWER';cl=n.new('ShaderNodeMath');cl.operation='MAXIMUM';cl.inputs[1].default_value=0;l.new(dt.outputs['Value'],cl.inputs[0]);l.new(cl.outputs[0],a.inputs[0]);a.inputs[1].default_value=p
    v=n.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[0].default_value=[x*s for x in col];l.new(a.outputs[0],v.inputs['Scale']);z=n.new('ShaderNodeVectorMath');z.operation='ADD';l.new(prev,z.inputs[0]);l.new(v.outputs[0],z.inputs[1]);return z.outputs[0]
col=(.75,.93,1) if ice else (1,.70,.42)
s=glow(30,.35,col,cr.outputs[0]);s=glow(700,.9,col,s);s=glow(30000,14,(1,.97,.92),s);l.new(s,bg.inputs[0]);bg.inputs[1].default_value=1
L=Vector((.80,.42,.30 if ice else .27));light(c,'SUN',L*100,(0,0,0),3.6 if ice else 6.5,(1,.93,.84) if ice else (1,.76,.52),.012)
cam(c,(0,0,2.6),(0,100,8.5),26)
c.view_settings.look='AgX - Medium High Contrast'
out(c,f'{k}.png')
