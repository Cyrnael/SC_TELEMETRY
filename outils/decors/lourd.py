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

# vaisseau lourd original : coque centrale large et deux nacelles latérales
loft([(4.1,0,0,.30,.10),(3.9,0,0,.52,.22),(3.1,0,.02,.78,.36),(1.6,0,.05,.92,.48),(-.6,0,.06,1.0,.52),(-2.5,0,.05,.95,.48),(-3.1,0,.04,.75,.38),(-3.25,0,.04,.68,.33)],W,p=5)
loft([(2.9,0,.36,.26,.10),(2.5,0,.45,.40,.16),(1.7,0,.55,.42,.18),(1.3,0,.52,.30,.12)],mat('g',(.02,.07,.10),Roughness=.04,Metallic=.3,Coat_Weight=1),p=3)
loft([(1.0,0,.55,.42,.10),(.7,0,.64,.60,.18),(-2.3,0,.64,.60,.18),(-2.7,0,.56,.44,.10)],D,p=5)
loft([(1.9,1.95,0,.14,.10),(1.6,1.95,0,.34,.24),(.4,1.95,.02,.44,.32),(-1.9,1.95,.02,.46,.34),(-2.9,1.95,.02,.36,.27)],W,p=4,mir=True)
loft([(.9,1.95,.30,.14,.06),(.5,1.95,.36,.26,.10),(-1.5,1.95,.36,.26,.10),(-1.9,1.95,.30,.14,.06)],D,p=4,mir=True)
plate([(.7,.9),(1.8,.5),(1.8,-.5),(.7,-.3)],D,.26,0,0);plate([(.7,-1.3),(1.8,-1.2),(1.8,-2.3),(.7,-2.5)],D,.26,0,0)
plate([(2.2,.2),(3.0,-.9),(3.05,-2.1),(2.2,-1.9)],W,.20,0,-.1);plate([(2.42,-.08),(2.92,-.80),(2.92,-1.02),(2.42,-.32)],A,.23,0,-.07,.01)
E_=mat('e',(.1,.5,.8),Emission_Color=(.18,.68,1,1),Emission_Strength=11)
for x,w,y in((1.95,.27,-2.9),(.36,.27,-3.24)):
    loft([(y+.1,x,.03,w+.05,w*.95),(y-.18,x,.03,w,w*.85)],D,p=3,mir=True);loft([(y-.16,x,.03,w*.82,w*.7),(y-.24,x,.03,w*.78,w*.66)],E_,mir=True,p=3,sub=0)
def tour(x,y,z,k):
    import bpy
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.36*k,depth=.16*k,location=(x,y,z));q=bpy.context.object;q.data.materials.append(D);m=q.modifiers.new('b','BEVEL');m.width=.03;m.segments=3
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.28*k,location=(x,y,z+.06*k));q=bpy.context.object;q.scale=(1,1.1,.75);q.data.materials.append(W);bpy.ops.object.shade_smooth()
    for d in(-.11,.11):
        loft([(y+1.0*k,x+d*k,z+.13*k,.035*k,.035*k),(y+.75*k,x+d*k,z+.13*k,.05*k,.05*k),(y+.1*k,x+d*k,z+.13*k,.06*k,.06*k)],D,24,2)
tour(0,-.1,.86,1.15);tour(0,-1.75,.86,1.0);tour(1.95,-.4,.50,.62);tour(-1.95,-.4,.50,.62)
o=cam(c,(0,-9.2,13.2),(0,.12,0),50)
c.camera.data.lens=62
c.view_settings.look='AgX - Medium High Contrast'
out(c,'lourd.png')
