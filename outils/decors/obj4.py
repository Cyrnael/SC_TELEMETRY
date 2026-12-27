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
elif k=='goutte':
    pr=smooth([(.001,0.0),(.34,.05),(.62,.26),(.72,.60),(.62,.98),(.40,1.36),(.20,1.70),(.07,1.98),(.001,2.12)],16)
    lathe(pr,mat('w',(.05,.42,.90),Roughness=.03,Transmission_Weight=.55,IOR=1.33,Coat_Weight=1,Emission_Color=(.0,.28,.75,1),Emission_Strength=.30),160);H=2.1
elif k=='verre':
    gls=mat('v',(.96,.99,1),Roughness=.01,Transmission_Weight=1.,IOR=1.2)
    lathe(smooth([(.001,0),(.44,0),(.50,.05),(.54,.5),(.60,1.2),(.645,1.8),(.63,1.83),(.61,1.80),(.565,1.2),(.505,.5),(.47,.20),(.40,.16),(.001,.16)],8),gls)
    lathe([(.001,.17),(.40,.17),(.462,.21),(.497,.5),(.556,1.2),(.575,1.42),(.565,1.44),(.001,1.44)],mat('w',(.18,.62,.95),Roughness=0,Transmission_Weight=.8,IOR=1.25,Emission_Color=(.02,.30,.65,1),Emission_Strength=.30))
    ic=mat('i',(.90,.97,1),Roughness=.08,Transmission_Weight=.55,IOR=1.25,Emission_Color=(.6,.85,1,1),Emission_Strength=.15)
    for x,y,z,r in((-.2,-.14,1.40,.3),(.2,-.05,1.46,1.0),(.0,.22,1.36,.6)):
        bpy.ops.mesh.primitive_cube_add(size=.34,location=(x,y,z),rotation=(r*.5,r*.7,r));q=bpy.context.object;q.data.materials.append(ic);m_=q.modifiers.new('b','BEVEL');m_.width=.05;m_.segments=4;bpy.ops.object.shade_smooth()
    H=1.83
elif k=='gourde':
    lathe(smooth([(.001,0),(.44,0),(.50,.04),(.51,.10),(.51,1.35),(.49,1.48),(.40,1.60),(.33,1.66),(.33,1.70),(.001,1.70)],8),mat('b',(.02,.30,.52),Roughness=.38,Metallic=.35,Coat_Weight=.35))
    st=mat('s',(.72,.75,.78),Roughness=.2,Metallic=1);lathe([(.33,1.66),(.355,1.67),(.355,1.73),(.33,1.74)],st);lathe([(.512,.0),(.518,.01),(.518,.14),(.512,.15)],st)
    lathe(smooth([(.001,2.0),(.28,2.0),(.33,1.97),(.34,1.78),(.33,1.745),(.001,1.745)],6),mat('c',(.06,.07,.08),Roughness=.45))
    bpy.ops.mesh.primitive_torus_add(major_radius=.20,minor_radius=.038,location=(0,0,2.06),rotation=(math.pi/2,0,.35));bpy.context.object.data.materials.append(st);bpy.ops.object.shade_smooth()
    import bmesh;pr=smooth([(.001,-.24),(.10,-.21),(.15,-.10),(.10,.05),(.001,.25)],8);d_=mat('d',(.85,.95,1),Roughness=.3,Emission_Color=(.7,.9,1,1),Emission_Strength=.5);ob=lathe(pr,d_,48);ob.scale=(1,.16,1);ob.location=(-.10,-.505,.80);ob.rotation_euler=(0,0,-.2)
    H=2.2
elif k=='conserve':
    st=mat('s',(.74,.76,.78),Roughness=.2,Metallic=1);R=.62
    body=[(.001,.03),(R-.05,.03),(R-.04,0),(R+.02,0),(R+.03,.04),(R,.08)]+[(R+.012*math.sin(z*70),z) for z in np.linspace(.10,1.50,120)]+[(R,1.52),(R+.03,1.56),(R+.02,1.60),(R-.04,1.60),(R-.05,1.55),(R-.10,1.55),(R-.12,1.535),(.001,1.535)];lathe(body,st)
    lathe([(R+.018,.28),(R+.022,.30),(R+.022,1.30),(R+.018,1.32)],mat('l',(.80,.16,.05),Roughness=.45));lathe([(R+.026,.62),(R+.027,.63),(R+.027,1.00),(R+.026,1.01)],mat('l2',(.95,.86,.66),Roughness=.5))
    bpy.ops.mesh.primitive_torus_add(major_radius=.13,minor_radius=.024,location=(.05,-.14,1.58),rotation=(.12,0,0));bpy.context.object.scale=(1,1.35,1);bpy.context.object.data.materials.append(st);bpy.ops.object.shade_smooth()
    H=1.6
elif k=='burger':
    bun=mat('p',(.62,.27,.07),Roughness=.38,Coat_Weight=.3,Subsurface_Weight=.1);wob=lambda A,n,p:(lambda x,y,z,a:(x*(1+A*.6*math.sin(n*a+p)),y*(1+A*.6*math.sin(n*a+p)),z+A*math.sin(n*a*1.0+p*2)*min(1,(math.hypot(x,y)/.75)**4)))
    lathe(smooth([(.001,0),(.60,0),(.80,.06),(.86,.18),(.84,.28),(.001,.30)],8),bun,96)
    lathe(smooth([(.001,.30),(.86,.30),(.92,.36),(.93,.46),(.86,.55),(.001,.55)],6),mat('v',(.10,.032,.014),Roughness=.65),160,wob(.018,17,0))
    ch=mat('f',(1,.50,.04),Roughness=.3);v=[(-.86,-.86,.565),(.86,-.86,.565),(.86,.86,.565),(-.86,.86,.565)];nn=25;v=[];
    for i in range(nn):
        for j in range(nn):
            x=(i/(nn-1)-.5)*1.62;y=(j/(nn-1)-.5)*1.62;r=math.hypot(x,y);v.append((x*.98,y*.98,.575-max(0,r-.86)*1.05))
    q=[(i*nn+j,(i+1)*nn+j,(i+1)*nn+j+1,i*nn+j+1) for i in range(nn-1) for j in range(nn-1)];ob=mesh(c,'ch',v,q,ch);so=ob.modifiers.new('s','SOLIDIFY');so.thickness=.035;ob.rotation_euler=(0,0,.62)
    lathe(smooth([(.001,.60),(.80,.60),(.85,.64),(.80,.70),(.001,.70)],6),mat('t',(.75,.04,.02),Roughness=.2,Coat_Weight=.5),96)
    lathe([(.001,.72),(.5,.72),(.8,.73),(1.0,.71),(1.0,.725),(.8,.75),(.5,.74),(.001,.74)],mat('s',(.22,.52,.05),Roughness=.45),240,wob(.055,13,.7))
    top=smooth([(.001,.78),(.78,.78),(.89,.84),(.90,.98),(.78,1.22),(.50,1.42),(.22,1.50),(.001,1.52)],12);lathe(top,bun,96)
    import random;random.seed(4);se=mat('g',(.95,.82,.55),Roughness=.5)
    for _ in range(70):
        a=random.random()*6.283;r=.74*math.sqrt(random.random());z=np.interp(r,[p[0] for p in reversed(top[-50:])],[p[1] for p in reversed(top[-50:])]);bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.034,location=(r*math.cos(a),r*math.sin(a),z+.004));ob=bpy.context.object;ob.scale=(1.5,.8,.6);ob.rotation_euler=(0,r*.9,a+random.random()*.8);bpy.ops.object.shade_smooth();ob.data.materials.append(se)
    H=1.52
elif k=='ration':
    W_,L_=.62,1.62;v=[];nu,nv=64,120
    fo=mat('fo',(.85,.30,.05),Roughness=.24,Metallic=.65,Coat_Weight=.3)
    for sg in(1,-1):
        v=[]
        for i in range(nv):
            y=(i/(nv-1)-.5)*2;e=max(0,(abs(y)-.80)/.20);h=.19*(1-min(1,max(0,(abs(y)-.70)/.13))**2);w=W_*(1+.03*e)
            for j in range(nu):
                x=(j/(nu-1)-.5)*2;z=h*(1-abs(x)**6)**.5+.012*math.sin(x*60)*min(1,e*4)+.012*math.sin(y*23+x*5)*(h/.19);yy=y*L_*.62
                if i in(0,nv-1):yy+=.02*math.copysign(1,y)*(1 if j%4<2 else -1)
                v.append((x*w,-sg*z-(0 if sg>0 else -.004),yy+1.0))
        q=[(i*nu+j,(i+1)*nu+j,(i+1)*nu+j+1,i*nu+j+1) for i in range(nv-1) for j in range(nu-1)];ob=mesh(c,'r',v,q,fo);ob.rotation_euler=(0,math.radians(16),math.radians(-22));ob.location=(-.28,0,.04)
    H=2.1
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
cam(c,(0,-7.6,H/2+(2.3 if k in('conserve','burger','verre') else 1.25)),(.02,0,H/2),95)
c.view_settings.look='AgX - Medium High Contrast'
out(c,f'{k}{"-vide" if ghost else ""}.png')
