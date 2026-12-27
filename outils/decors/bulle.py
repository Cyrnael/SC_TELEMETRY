# bulle d'énergie en hexagones : bulle.py <icone|vaisseau> <taille> ; sortie en niveaux de transparence
import sys;from lib import *;import bmesh,random,mathutils
k=sys.argv[1];S=int(sys.argv[2]);c=reset(S,S if k=='icone' else int(S*.78),64,True);c.cycles.transparent_max_bounces=24;random.seed(4)
bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3 if k=='icone' else 4,radius=1)
# dual de l'icosphère : une alvéole hexagonale par sommet
V=[];F=[];idx={}
for f in bm.faces:idx[f.index]=len(V);V.append(f.calc_center_median().normalized())
for v in bm.verts:
    n=v.co.normalized();t=n.orthogonal().normalized();b=n.cross(t);L=sorted(v.link_faces,key=lambda f:math.atan2(V[idx[f.index]].dot(b),V[idx[f.index]].dot(t)));F.append([idx[f.index] for f in L])
rot=mathutils.Euler((.42,.18,.3)).to_matrix();V=[rot@v for v in V];sy=1 if k=='icone' else .78
vue=mathutils.Vector((0,-1,0) if k=='icone' else (0,0,1));F=[f for f in F if sum((V[i] for i in f),mathutils.Vector()).normalized().dot(vue)>-.12] # moitié tournée vers l'œil
def lumiere(n,fac): # mélange transparent / lumière, plus dense au bord de la bulle
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');x=t.nodes.new('ShaderNodeMixShader');tr=t.nodes.new('ShaderNodeBsdfTransparent');e=t.nodes.new('ShaderNodeEmission')
    lw=t.nodes.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;p=t.nodes.new('ShaderNodeMath');p.operation='POWER';t.links.new(lw.outputs['Facing'],p.inputs[0]);p.inputs[1].default_value=fac[2]
    a=t.nodes.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';t.links.new(p.outputs[0],a.inputs[0]);a.inputs[1].default_value=fac[1];a.inputs[2].default_value=fac[0]
    t.links.new(a.outputs[0],x.inputs[0]);t.links.new(tr.outputs[0],x.inputs[1]);t.links.new(e.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0]);return m
ic=k=='icone'
M=[lumiere('f%d'%i,(b,.5,2.2)) for i,b in enumerate((.05,.12,.22,.42) if ic else (.0,.03,.07,.15))]
o=mesh(c,'f',[(v.x*.995,v.y*sy*.995 if not ic else v.y*.995,v.z*.995) for v in V],F,None,smooth=False)
for m in M:o.data.materials.append(m)
for p in o.data.polygons:p.material_index=random.choices((0,1,2,3),(5,4,2,1))[0]
l=mesh(c,'l',[(v.x,v.y*sy,v.z) for v in V],F,lumiere('l',(.62,.4,1.3) if ic else (.20,.8,1.5)),smooth=False)
w=l.modifiers.new('w','WIREFRAME');w.thickness=.034 if ic else .011;w.use_even_offset=False;w.use_replace=True
q=cam(c,(0,-6,0) if ic else (0,0,6),(0,0,0));q.data.type='ORTHO';q.data.ortho_scale=2.06
if not ic:q.rotation_euler=(0,0,0)
c.view_settings.view_transform='Standard';out(c,f'bulle-{k}.png')
