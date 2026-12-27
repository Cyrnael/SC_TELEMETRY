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
loft([(4.2,0,-.10,.05,.03),(3.9,0,-.08,.17,.09),(3.2,0,-.03,.34,.19),(2.2,0,.03,.52,.32),(1.0,0,.08,.68,.42),(-.4,0,.08,.80,.45),(-1.8,0,.06,.74,.42),(-2.7,0,.05,.55,.33),(-2.9,0,.05,.48,.28)],W)
loft([(1.6,0,.16,.10,.05),(1.2,0,.38,.26,.13),(.3,0,.50,.32,.18),(-.8,0,.50,.30,.17),(-2.2,0,.42,.16,.10),(-2.6,0,.38,.06,.04)],D)
loft([(2.75,0,.16,.05,.04),(2.4,0,.27,.22,.14),(1.8,0,.36,.31,.22),(1.1,0,.44,.30,.20),(.6,0,.46,.18,.12)],mat('g',(.02,.07,.10),Roughness=.04,Metallic=.3,Coat_Weight=1),p=2)
plate([(.55,1.35),(1.5,.35),(3.35,-1.55),(3.45,-2.25),(2.5,-2.05),(1.4,-2.35),(.5,-2.2)],W,.24,.02,-.22)
plate([(1.62,.02),(3.05,-1.47),(3.1,-1.62),(1.62,-.22)],A,.27,-.035,-.20,.01)
plate([(.30,3.05),(.95,2.55),(1.0,2.30),(.42,2.35)],D,.07,-.05,-.08,.015)
loft([(.55,1.28,.05,.17,.15),(.35,1.28,.06,.30,.26),(-.6,1.28,.07,.36,.31),(-2.0,1.28,.07,.35,.30),(-2.7,1.28,.07,.29,.25)],D,mir=True)
loft([(.2,1.28,.25,.10,.08),(-.6,1.28,.31,.17,.10),(-1.9,1.28,.29,.15,.09),(-2.2,1.28,.24,.06,.04)],W,mir=True)
E_=mat('e',(.1,.5,.8),Emission_Color=(.18,.68,1,1),Emission_Strength=11)
loft([(-2.66,1.28,.07,.215,.185),(-2.78,1.28,.07,.2,.17)],E_,mir=True,p=2,sub=0)
for sg in (1,-1):
    v=[(sg*.62,-1.5,.30),(sg*.62,-2.75,.30),(sg*1.02,-3.05,1.05),(sg*1.02,-2.60,1.05)];v+=[(x+sg*.06,y,z) for x,y,z in v];o=mesh(c,'t',v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],W,smooth=False,bevel=.02)
    loft([(1.05,sg*3.18,-.20,.02,.02),(0.0,sg*3.18,-.20,.035,.035),(-1.4,sg*3.18,-.20,.07,.07),(-2.0,sg*3.18,-.20,.05,.05)],D)
o=cam(c,(0,-9.2,13.2),(0,.12,0),50)
c.camera.data.lens=62
c.view_settings.look='AgX - Medium High Contrast'
out(c,'vaisseau.png')
