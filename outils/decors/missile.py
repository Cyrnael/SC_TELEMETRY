from lib import *
S=float(sys.argv[1]) if len(sys.argv)>1 else 1
c=reset(int(900*S),int(900*S),96,True)
bg=c.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.35,.5,.62,1);bg.inputs[1].default_value=.4
light(c,'AREA',(-7,-3,8),(0,0,0),1900,(1,.95,.88),4);light(c,'AREA',(8,3,4),(0,0,0),1500,(.5,.85,1),3);light(c,'AREA',(0,10,3),(0,0,0),1200,(1,.75,.55),4)
def hull(col,**k):
    m=mat('h',col,**k);T=m.node_tree;N=T.nodes;L=T.links;b=N['Principled BSDF'];tc=N.new('ShaderNodeTexCoord');br=N.new('ShaderNodeTexBrick');br.inputs['Scale'].default_value=1;br.inputs['Brick Width'].default_value=1.15;br.offset=.37;br.inputs['Row Height'].default_value=.55;br.inputs['Mortar Size'].default_value=.006;br.inputs['Color1'].default_value=(1,1,1,1);br.inputs['Color2'].default_value=(.86,.86,.86,1);br.inputs['Mortar'].default_value=(.5,.5,.5,1);L.new(tc.outputs['Object'],br.inputs[0])
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;mx.inputs[6].default_value=(*col,1);L.new(br.outputs[0],mx.inputs[7]);L.new(mx.outputs[2],b.inputs['Base Color']);bu=N.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.02;bu.inputs['Strength'].default_value=.6;bu.invert=True;L.new(br.outputs['Fac'],bu.inputs['Height']);L.new(bu.outputs[0],b.inputs['Normal']);return m
W=hull((.50,.55,.58),Roughness=.30,Metallic=.55);D=hull((.055,.07,.085),Roughness=.42,Metallic=.7);A=mat('a',(.85,.22,.10),Roughness=.35,Coat_Weight=.4)
def loft(secs,m,n=48,p=2.6,mir=False,sub=1): # sections (y,x,z,demi-largeur,demi-hauteur)
    for sg in ((1,-1) if mir else (1,)):
        v=[]
        for y,x,z,w,h in secs:
            for i in range(n):
                a=2*math.pi*i/n;ca,sa=math.cos(a),math.sin(a);v.append((sg*x+w*math.copysign(abs(ca)**(2/p),ca),y,z+h*math.copysign(abs(sa)**(2/p),sa)))
        f=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(len(secs)-1) for j in range(n)]+[tuple(range(n)),tuple(reversed(range((len(secs)-1)*n,len(secs)*n)))]
        mesh(c,'l',v,f,m,sub=sub)
def plate(pts,m,t,z0=0,z1=0,bev=.03): # aile : (x,y), épaisseur t, z varie de z0 à z1 avec x
    X=[p[0] for p in pts];lo,hi=min(X),max(X)
    for sg in (1,-1):
        zf=lambda x:z0+(z1-z0)*(x-lo)/(hi-lo);tt=lambda x:t*(1-.72*(x-lo)/(hi-lo));n=len(pts)
        v=[(sg*x,y,zf(x)-tt(x)/2) for x,y in pts]+[(sg*x,y,zf(x)+tt(x)/2) for x,y in pts];f=[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
        o=mesh(c,'p',v,f,m,smooth=False,bevel=bev);bpy.context.view_layer.objects.active=o;bm=o.data
        import bmesh;b=bmesh.new();b.from_mesh(bm);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(bm);b.free()

R=mat('r',(.05,.055,.07),Roughness=.3,Coat_Weight=.5);Wm=mat('w',(.86,.88,.9),Roughness=.25,Metallic=.2,Coat_Weight=.4)
loft([(4.3,0,0,.02,.02),(4.1,0,0,.14,.14),(3.7,0,0,.27,.27),(3.1,0,0,.38,.38)],R,p=2)
loft([(3.1,0,0,.38,.38),(2.9,0,0,.40,.40),(-3.0,0,0,.40,.40),(-3.2,0,0,.36,.36)],Wm,p=2)
for y in (2.55,1.0,-2.3):loft([(y,0,0,.408,.408),(y-.16,0,0,.408,.408)],D,p=2,sub=0)
loft([(-3.1,0,0,.30,.30),(-3.5,0,0,.36,.36)],D,p=2)
for a in range(4):
    t=a*math.pi/2+.5
    for pts in ([(.3,-1.9),(1.35,-2.9),(1.35,-3.3),(.3,-3.05)],[(.3,1.0),(.95,.35),(.95,.1),(.3,.05)]):
        v=[(x*math.cos(t)-e*math.sin(t),y,x*math.sin(t)+e*math.cos(t)) for e in (-.03,.03) for x,y in pts];o=mesh(c,'t',v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],R,smooth=False,bevel=.02)
F=bpy.data.materials.new('f');F.use_nodes=True;N=F.node_tree.nodes;L=F.node_tree.links;N.remove(N['Principled BSDF']);e=N.new('ShaderNodeEmission');e.inputs[1].default_value=5;tc=N.new('ShaderNodeTexCoord');sx=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Object'],sx.inputs[0]);mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=-6.4;mr.inputs[2].default_value=-3.5;L.new(sx.outputs[1],mr.inputs[0]);cr=N.new('ShaderNodeValToRGB');L.new(mr.outputs[0],cr.inputs[0]);q=cr.color_ramp.elements;q[0].color=(1,.25,.02,1);q[1].color=(1,.62,.2,1);L.new(cr.outputs[0],e.inputs[0]);tr=N.new('ShaderNodeBsdfTransparent');mx=N.new('ShaderNodeMixShader');L.new(mr.outputs[0],mx.inputs[0]);L.new(tr.outputs[0],mx.inputs[1]);L.new(e.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],N['Material Output'].inputs[0])
loft([(-3.45,0,0,.28,.28),(-4.1,0,0,.30,.30),(-5.2,0,0,.17,.17),(-6.4,0,0,.02,.02)],F,p=2)
c.render.resolution_x=int(1200*S);c.render.resolution_y=int(520*S)
cam(c,(8.5,-3.2+3,4.2),(0,-.95,0),29)
c.view_settings.look='AgX - Medium High Contrast'
out(c,'missile.png')
