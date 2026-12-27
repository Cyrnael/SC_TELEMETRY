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
if k=='eau':
    body=smooth([(0.001,.02),(.40,.02),(.50,.08),(.51,.25),(.47,.55),(.47,.72),(.51,1.0),(.50,1.25),(.38,1.52),(.215,1.70),(.20,1.80),(.20,1.90)],14)
    gls=mat('v',(.93,.98,1),Roughness=.02,Transmission_Weight=1.,IOR=1.12);inn=[(max(r-.035,.001),z+.02 if z<.1 else z) for r,z in body if z<1.68];inn.append((.001,inn[-1][1]))
    lathe(body,G if ghost else gls)
    if not ghost:lathe(inn,mat('w',(.10,.52,.86),Roughness=.0,Transmission_Weight=.72,IOR=1.25,Emission_Color=(.03,.30,.62,1),Emission_Strength=.35))
    cap=smooth([(.001,2.10),(.21,2.10),(.245,2.07),(.245,1.90),(.22,1.86),(.20,1.86)],6);lathe(cap,mat('c',(.9,.93,.95),Roughness=.28,Metallic=.1),f=lambda x,y,z,a:(x*(1+.018*math.cos(a*36)),y*(1+.018*math.cos(a*36)),z))
    lathe([(.245,1.885),(.29,1.88),(.29,1.84),(.22,1.835)],mat('r',(.75,.78,.8),Roughness=.25,Metallic=1))
    H=2.10
elif k in('fuel','quantum'):
    q=k=='quantum';met=mat('m',(.50,.55,.58) if not q else (.10,.12,.15),Roughness=.26,Metallic=.9);acc=mat('ac',(.85,.30,.06) if not q else (.08,.45,.80),Roughness=.3,Coat_Weight=.5)
    gls=mat('v',(.95,.98,1),Roughness=.02,Transmission_Weight=1.,IOR=1.1)
    lathe([(.50,.26),(.52,.28),(.52,1.78),(.50,1.80)],G if ghost else gls)
    if not ghost:
        lathe([(.001,.27),(.475,.27),(.485,.29),(.485,1.77),(.475,1.79),(.001,1.79)],mat('w',(1,.42,.04) if not q else (.22,.30,1),Roughness=.0,Transmission_Weight=.65,IOR=1.25,Emission_Color=((1,.30,.01,1) if not q else (.10,.25,1,1)),Emission_Strength=.45 if not q else 1.5))
    for z,s_ in ((.0,1),(2.06,-1)):lathe([(.001,z),(.50,z),(.60,z+s_*.05),(.62,z+s_*.09),(.62,z+s_*.21),(.58,z+s_*.26),(.44,z+s_*.27),(.001,z+s_*.27)][::s_],met);lathe([(.625,z+s_*.11),(.632,z+s_*.12),(.632,z+s_*.18),(.625,z+s_*.19)][::s_],acc)
    for i in range(4):
        a=i*math.pi/2+.62;lathe([(.001,.2),(.042,.2),(.042,1.86),(.001,1.86)],met,24);bpy.data.objects[-1];ob=c.collection.objects[-1];ob.location=(.60*math.cos(a),.60*math.sin(a),0)
    H=2.06
elif k=='bouclier':
    n=72;pts=[]
    half=[(0,2.02),(.22,1.90),(.50,1.80),(.80,1.76),(.84,1.40),(.80,1.02),(.66,.62),(.40,.27),(0,.02)]
    hs=smooth(half[1:],8);pts=[(0,2.02)]+hs+[(-x,y) for x,y in reversed(hs[:-1])]
    def pl(sc,y0,y1,m,b_):
        P=[(x*sc,1.05+(z-1.05)*sc) for x,z in pts];m_=len(P);v=[(x,y0,z) for x,z in P]+[(x,y1,z) for x,z in P];f=[tuple(range(m_)),tuple(range(2*m_-1,m_-1,-1))]+[(i,i+m_,(i+1)%m_+m_,(i+1)%m_) for i in range(m_)]
        import bmesh;ob=mesh(c,'b',v,f,m,bevel=b_);b2=bmesh.new();b2.from_mesh(ob.data);bmesh.ops.recalc_face_normals(b2,faces=b2.faces);b2.to_mesh(ob.data);b2.free();ob.modifiers[0].limit_method='ANGLE';ob.rotation_euler=(0,0,math.radians(-20))
    pl(1,-.16,.16,G if ghost else mat('b',(.62,.67,.70),Roughness=.2,Metallic=.95),.06)
    if not ghost:pl(.80,-.23,-.10,mat('b2',(.03,.38,.62),Roughness=.12,Coat_Weight=1,Emission_Color=(.0,.35,.65,1),Emission_Strength=.35),.05)
    H=2.03
elif k=='faim':
    pr=smooth([(.001,1.36),(.07,1.40),(.20,1.56),(.42,1.63),(.68,1.50),(.82,1.18),(.80,.82),(.64,.42),(.44,.14),(.28,.05),(.12,.10),(.001,.18)],14)
    lob=lambda x,y,z,a:(x*(1+.030*math.cos(5*a)*(1.6-z)*.8),y*(1+.030*math.cos(5*a)*(1.6-z)*.8),z+.035*math.cos(5*a+.4)*(1 if z>1.3 else 0)*min(1,math.hypot(x,y)*3)+(.03*math.cos(5*a) if z<.3 else 0)*min(1,math.hypot(x,y)*3))
    M=mat('a',(.6,.02,.02),Roughness=.22,Coat_Weight=.6,Coat_Roughness=.08);T=M.node_tree;N=T.nodes;L=T.links;b=N['Principled BSDF'];tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(9,9,1.1);L.new(tc.outputs['Object'],mp.inputs[0]);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.6;n.inputs['Detail'].default_value=9;L.new(mp.outputs[0],n.inputs['Vector'])
    sx=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Object'],sx.inputs[0]);ad=N.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';L.new(sx.outputs[2],ad.inputs[0]);ad.inputs[1].default_value=.16;L.new(n.outputs[0],ad.inputs[2]);r=N.new('ShaderNodeValToRGB');L.new(ad.outputs[0],r.inputs[0]);e=r.color_ramp.elements;e[0].position=.45;e[0].color=(.46,.006,.012,1);e[1].position=.88;e[1].color=(.92,.36,.06,1);e.new(.66).color=(.66,.03,.018,1);L.new(r.outputs[0],b.inputs['Base Color'])
    lathe(pr,G if ghost else M,160,lob)
    st=[];
    for t in np.linspace(0,1,14):
        for a in np.linspace(0,2*math.pi,12,endpoint=False):R=.038+.03*max(0,t-.75)*2;st.append((.16*t*t+R*math.cos(a),R*math.sin(a),1.36+.62*t))
    q=[(i*12+j,i*12+(j+1)%12,(i+1)*12+(j+1)%12,(i+1)*12+j) for i in range(13) for j in range(12)]+[tuple(range(156,168))];mesh(c,'s',st,q,mat('s',(.12,.055,.02),Roughness=.7))
    lv=[];nu,nv=24,11
    for i in range(nu):
        t=i/(nu-1);w=.20*math.sin(math.pi*t**.8)*(1-.15*t)
        for j in range(nv):
            s=(j/(nv-1)-.5)*2;lv.append((.08+.72*t,-.05+s*w*.8,1.70+.34*math.sin(t*1.9)+abs(s)*w*.45))
    q=[(i*nv+j,i*nv+j+1,(i+1)*nv+j+1,(i+1)*nv+j) for i in range(nu-1) for j in range(nv-1)];mesh(c,'f',lv,q,mat('f',(.10,.36,.04),Roughness=.35,Coat_Weight=.4))
    H=2.05
else:
    a,b_,z=.34,.95,.30;pts=[(-a,-b_),(a,-b_),(a,-a),(b_,-a),(b_,a),(a,a),(a,b_),(-a,b_),(-a,a),(-b_,a),(-b_,-a),(-a,-a)]
    v=[(x,-z,y+1) for x,y in pts]+[(x,z,y+1) for x,y in pts];f=[tuple(range(12)),tuple(range(23,11,-1))]+[(i,i+12,(i+1)%12+12,(i+1)%12) for i in range(12)]
    f=[tuple(reversed(x)) for x in f];o=mesh(c,'x',v,f,G if ghost else mat('h',(.02,.62,.36),Roughness=.16,Transmission_Weight=.25,Coat_Weight=.8,Emission_Color=(.0,.55,.28,1),Emission_Strength=.22),bevel=.11);o.rotation_euler=(0,0,math.radians(-24));H=2
    if not ghost:
        a,b_,z2=.15,.62,.315;pts=[(-a,-b_),(a,-b_),(a,-a),(b_,-a),(b_,a),(a,a),(a,b_),(-a,b_),(-a,a),(-b_,a),(-b_,-a),(-a,-a)]
        v=[(x,-z2-.02,y+1) for x,y in pts]+[(x,-z+.02,y+1) for x,y in pts];o=mesh(c,'y',v,[tuple(reversed(x)) for x in f] and f,mat('i',(.8,1,.92),Roughness=.3,Emission_Color=(.7,1,.86,1),Emission_Strength=.5),bevel=.03);o.rotation_euler=(0,0,math.radians(-24))
cam(c,(0,-7.6,H/2+1.25),(.02,0,H/2),95)
c.view_settings.look='AgX - Medium High Contrast'
out(c,f'{k}{"-vide" if ghost else ""}.png')
