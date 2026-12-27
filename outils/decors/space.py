from lib import *
k=sys.argv[1];S=float(sys.argv[2]) if len(sys.argv)>2 else 1;eva=k=='eva'
c=reset(int(1920*S),int(1080*S),40)
def sph(R,loc,m,n=256):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=n,ring_count=n//2,radius=R,location=loc);o=bpy.context.object;bpy.ops.object.shade_smooth();o.data.materials.append(m);return o
sun=Vector((.75,.30,.42)) if eva else Vector((.62,.55,.40));sun.normalize()
light(c,"SUN",sun*100,(0,0,0),5 if eva else 7,(1,.95,.88),.008)
def planet(loc,R,scale,cols,cloud,atm,rot,ak=1):
    M=mat('p');T=M.node_tree;N=T.nodes;L=T.links;b=N['Principled BSDF'];tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=rot;L.new(tc.outputs['Object'],mp.inputs[0]);mp.inputs['Scale'].default_value=(1/R,1/R,1/R)
    def nz(sc,det,dist=0,ro=.55):
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;n.inputs['Distortion'].default_value=dist;n.inputs['Roughness'].default_value=ro;L.new(mp.outputs[0],n.inputs['Vector']);return n.outputs[0]
    def ramp(f,ps):
        r=N.new('ShaderNodeValToRGB');L.new(f,r.inputs[0]);e=r.color_ramp.elements;e[0].position=ps[0][0];e[0].color=(*ps[0][1],1);e[1].position=ps[-1][0];e[1].color=(*ps[-1][1],1)
        for p,q in ps[1:-1]:e.new(p).color=(*q,1)
        return r.outputs[0]
    land=nz(scale,15,.3,.62);col=ramp(land,cols);cl=ramp(nz(scale*1.5,15,1.1,.66),[(cloud,(0,0,0)),(cloud+.2,(1,1,1))])
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(cl,mx.inputs[0]);L.new(col,mx.inputs[6]);mx.inputs[7].default_value=(.82,.86,.9,1);L.new(mx.outputs[2],b.inputs['Base Color'])
    bu=N.new('ShaderNodeBump');bu.inputs['Distance'].default_value=R*.012;bu.inputs['Strength'].default_value=.55;L.new(land,bu.inputs['Height']);L.new(bu.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=.75;sph(R,loc,M,512)
    # atmosphère : halo visible au bord, côté soleil
    A=bpy.data.materials.new('a');A.use_nodes=True;T=A.node_tree;N=T.nodes;L=T.links;N.remove(N['Principled BSDF']);g=N.new('ShaderNodeNewGeometry')
    def dot(a,v):
        d=N.new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';L.new(a,d.inputs[0])
        if isinstance(v,Vector):d.inputs[1].default_value=v
        else:L.new(v,d.inputs[1])
        return d.outputs['Value']
    def ma(op,a,bv):
        n=N.new('ShaderNodeMath');n.operation=op;L.new(a,n.inputs[0])
        if isinstance(bv,(int,float)):n.inputs[1].default_value=bv
        else:L.new(bv,n.inputs[1])
        return n.outputs[0]
    f=ma('ABSOLUTE',dot(g.outputs['Normal'],g.outputs['Incoming']),0);RR=1.022;edge=math.sqrt(1-1/RR**2)
    rmp=N.new('ShaderNodeValToRGB');L.new(f,rmp.inputs[0]);e=rmp.color_ramp.elements;e[0].position=0;e[0].color=(0,0,0,1);e[1].position=.9;e[1].color=(.0,.0,.0,1);e.new(edge*.55).color=(.09,)*3+(1,);e.new(edge).color=(1,1,1,1);e.new(edge+.10).color=(.35,)*3+(1,);e.new(edge+.32).color=(.08,)*3+(1,)
    s=ma('MAXIMUM',ma('ADD',ma('MULTIPLY',dot(g.outputs['Normal'],sun),1.15),.22),0);st=ma('MULTIPLY',ma('MULTIPLY',rmp.outputs[0],s),1.9*ak)
    em=N.new('ShaderNodeEmission');em.inputs[0].default_value=(*atm,1);L.new(st,em.inputs[1]);tr=N.new('ShaderNodeBsdfTransparent');ad=N.new('ShaderNodeAddShader');L.new(em.outputs[0],ad.inputs[0]);L.new(tr.outputs[0],ad.inputs[1])
    bf=N.new('ShaderNodeMixShader');L.new(g.outputs['Backfacing'],bf.inputs[0]);L.new(ad.outputs[0],bf.inputs[1]);L.new(tr.outputs[0],bf.inputs[2]);L.new(bf.outputs[0],N['Material Output'].inputs[0]);o=sph(R*RR,loc,A,512);o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False
W=c.world.node_tree;n=W.nodes;l=W.links;tc=n.new('ShaderNodeTexCoord');tot=None
def add(a,b_):
    v=n.new('ShaderNodeVectorMath');v.operation='ADD';l.new(a,v.inputs[0]);l.new(b_,v.inputs[1]);return v.outputs[0]
for sc,th,br in((90,.05,16),(210,.07,7),(420,.10,3)):
    v=n.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=sc;l.new(tc.outputs['Generated'],v.inputs['Vector']);r=n.new('ShaderNodeMapRange');r.inputs[1].default_value=th;r.inputs[2].default_value=th*.3;l.new(v.outputs['Distance'],r.inputs[0])
    p=n.new('ShaderNodeSeparateColor');l.new(v.outputs['Color'],p.inputs[0]);q=n.new('ShaderNodeMath');q.operation='POWER';l.new(p.outputs[0],q.inputs[0]);q.inputs[1].default_value=7;m=n.new('ShaderNodeMath');m.operation='MULTIPLY';l.new(q.outputs[0],m.inputs[0]);l.new(r.outputs[0],m.inputs[1])
    x=n.new('ShaderNodeVectorMath');x.operation='SCALE';x.inputs[0].default_value=(br,br*.95,br*.88);l.new(m.outputs[0],x.inputs['Scale']);tot=x.outputs[0] if tot is None else add(tot,x.outputs[0])
for sc,col,lo,of in(((1.6,(.020,.075,.095),.46,0),(2.1,(.13,.045,.022),.52,7.3)) if eva else ((1.5,(.012,.045,.06),.48,2),(2.3,(.03,.018,.02),.55,5))):
    mp=n.new('ShaderNodeMapping');mp.inputs[1].default_value=(of,of,of);l.new(tc.outputs['Generated'],mp.inputs[0]);z=n.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=sc;z.inputs['Detail'].default_value=14;z.inputs['Roughness'].default_value=.62;z.inputs['Distortion'].default_value=.6;l.new(mp.outputs[0],z.inputs['Vector'])
    r=n.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.inputs[1].default_value=lo;r.inputs[2].default_value=.85;l.new(z.outputs[0],r.inputs[0]);x=n.new('ShaderNodeVectorMath');x.operation='SCALE';x.inputs[0].default_value=[i*2.2 for i in col];l.new(r.outputs[0],x.inputs['Scale']);tot=add(tot,x.outputs[0])
l.new(tot,n['Background'].inputs[0]);cam(c,(0,0,0),(0,100,0),30)
if eva:
    planet((34,150,8),30,2.1,[(.36,(.03,.09,.15)),(.5,(.12,.30,.40)),(.62,(.55,.68,.74)),(.75,(.85,.9,.93))],.60,(.35,.75,1),(.4,.2,1.3))
    planet((-52,260,30),6.5,2.6,[(.4,(.10,.05,.035)),(.7,(.45,.27,.18))],.95,(.9,.6,.4),(0,0,.3),.12)
else:planet((38,190,-152),160,3.2,[(.40,(.012,.05,.075)),(.50,(.02,.10,.12)),(.525,(.22,.085,.045)),(.64,(.42,.19,.10)),(.78,(.7,.45,.3))],.60,(.35,.78,1),(.9,.35,2.1))
c.view_settings.look='AgX - Medium High Contrast'
out(c,f'{k}.png')
