import bpy,numpy as np,math,os,sys
from mathutils import Vector
def reset(w,h,s,transp=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c=bpy.context.scene;c.render.engine='CYCLES';c.cycles.device='CPU';c.cycles.samples=s;c.cycles.use_denoising=True;c.cycles.denoiser='OPENIMAGEDENOISE'
    c.cycles.max_bounces=8;c.cycles.transparent_max_bounces=12;c.render.resolution_x=w;c.render.resolution_y=h;c.render.film_transparent=transp
    c.render.threads_mode='FIXED';c.render.threads=4;c.render.image_settings.file_format='PNG';c.render.image_settings.color_mode='RGBA' if transp else 'RGB'
    c.world=bpy.data.worlds.new('w');c.world.use_nodes=True
    return c
def cam(c,loc,tgt,lens=50):
    d=bpy.data.cameras.new('c');d.lens=lens;d.clip_end=1e6;o=bpy.data.objects.new('c',d);c.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();c.camera=o;return o
def light(c,kind,loc,tgt,e,col=(1,1,1),size=1):
    d=bpy.data.lights.new('l',kind);d.energy=e;d.color=col
    if kind=='AREA':d.size=size
    if kind=='SUN':d.angle=size
    o=bpy.data.objects.new('l',d);c.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def mat(n,col=(1,1,1),**k):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1)
    for a,v in k.items():b.inputs[a.replace('_',' ')].default_value=v
    return m
def mesh(c,n,v,f,m=None,smooth=True,sub=0,bevel=0):
    d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(n,d);c.collection.objects.link(o)
    if smooth:d.polygons.foreach_set('use_smooth',[True]*len(d.polygons))
    if m:d.materials.append(m)
    if bevel:
        b=o.modifiers.new('b','BEVEL');b.width=bevel;b.segments=4
    if sub:
        s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    return o
def noise(x,y,seed=0):
    xi=np.floor(x).astype(np.int64);yi=np.floor(y).astype(np.int64);xf=x-xi;yf=y-yi
    def g(ix,iy,dx,dy):
        h=(ix*374761393+iy*668265263+seed*974711)&0xffffffff;h=((h^(h>>13))*1274126177)&0xffffffff;h=h^(h>>16);a=(h&0xffff)/65536*2*np.pi
        return np.cos(a)*dx+np.sin(a)*dy
    u=xf**3*(xf*(xf*6-15)+10);w=yf**3*(yf*(yf*6-15)+10)
    a=g(xi,yi,xf,yf);b=g(xi+1,yi,xf-1,yf);d=g(xi,yi+1,xf,yf-1);e=g(xi+1,yi+1,xf-1,yf-1)
    return ((a+(b-a)*u)+((d+(e-d)*u)-(a+(b-a)*u))*w)*1.5
def out(c,p):
    c.render.filepath=os.path.abspath(p);bpy.ops.render.render(write_still=True)
