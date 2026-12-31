"""Small 3D cartoon kit on Blender. x right, z up, camera looks along +y. Frame is about 7 x 5.5 units."""
import bpy,math
from mathutils import Vector
def rgb(h): 
    h=h.lstrip('#'); f=lambda c:(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4); return tuple(f(int(h[i:i+2],16)/255) for i in(0,2,4))+(1,)
M={}
def mat(c,rough=.42,metal=0,coat=.25,sss=.08,glow=0,alpha=1):
    k=(c,rough,metal,coat,sss,glow,alpha)
    if k in M: return M[k]
    m=bpy.data.materials.new(c); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); I=b.inputs
    I['Base Color'].default_value=rgb(c); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal
    I['Coat Weight'].default_value=coat; I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(.3,.15,.1)
    if glow: I['Emission Color'].default_value=rgb(c); I['Emission Strength'].default_value=glow
    if alpha<1: I['Transmission Weight'].default_value=1-alpha; I['Roughness'].default_value=.05; I['IOR'].default_value=1.15
    M[k]=m; return m
def fin(o,m,smooth=True):
    o.data.materials.clear(); o.data.materials.append(m if not isinstance(m,str) else mat(m))
    if smooth and o.type=='MESH': o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    return o
def ball(p,r,m,s=(1,1,1),rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=p,rotation=[math.radians(a) for a in rot]); o=bpy.context.object; o.scale=[r*k for k in s]; return fin(o,m)
def box(p,s,m,bev=.12,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p,rotation=[math.radians(a) for a in rot]); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    b=o.modifiers.new('b','BEVEL'); b.width=min(bev,min(s)*.49); b.segments=6; return fin(o,m)
def cyl(p,r,h,m,rot=(0,0,0),bev=.05,r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=64,radius1=r,radius2=r if r2 is None else r2,depth=h,location=p,rotation=[math.radians(a) for a in rot]); o=bpy.context.object
    b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4; b.limit_method='ANGLE'; b.angle_limit=.8
    return fin(o,m)
def torus(p,R,r,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=64,minor_segments=24,location=p,rotation=[math.radians(a) for a in rot]); return fin(bpy.context.object,m)
def tube(pts,r,m,r2=None):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=1; c.bevel_resolution=8; c.use_fill_caps=True; s=c.splines.new('NURBS'); s.points.add(len(pts)-1); n=len(pts)
    for i,p in enumerate(pts): s.points[i].co=(*p,1); s.points[i].radius=r+((r2 if r2 is not None else r)-r)*i/(n-1)
    s.use_endpoint_u=True; s.order_u=min(4,n); s.resolution_u=16
    o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); c.materials.append(mat(m) if isinstance(m,str) else m)
    ball(pts[0],r,m); ball(pts[-1],r2 if r2 is not None else r,m); return o
def eye(p,r,look=(0,0),lid=None):
    x,y,z=p; ball(p,r,mat('#ffffff',.12,0,.6,0)); a,b=look; d=Vector((a,-1,b)).normalized()
    q=Vector(p)+d*r*.62; ball(q,r*.56,mat('#141414',.08,0,1,0)); q=Vector(p)+d*r*1.03+Vector((-.17*r,-.05*r,.2*r)); ball(q,r*.15,mat('#ffffff',.2,0,0,0,2))
def eyes(x,y,z,g,r,look=(0,0)): eye((x-g/2,y,z),r,look); eye((x+g/2,y,z),r,look)
def smile(x,y,z,w,t=.05,up=1,m='#1b1b1b'): return tube([(x-w/2,y,z),(x-w/4,y-.03,z-up*w*.24),(x+w/4,y-.03,z-up*w*.24),(x+w/2,y,z)],t,m)
def tear(x,y,z,r): 
    m=mat('#35c5ff',.05,0,1,0,.15); ball((x,y,z),r,m); cyl((x,y,z+r*1.15),r*.82,r*1.7,m,r2=.01,bev=.001)
def scene(bg,cam=(0,-15,2.2),aim=(0,0,1.9),lens=74,floor=0,warm='#fff1dd'):
    global M; M.clear(); bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=26; s.cycles.use_denoising=True; s.cycles.max_bounces=6; s.cycles.diffuse_bounces=2; s.render.threads_mode='AUTO'
    s.render.resolution_x=840; s.render.resolution_y=660; s.view_settings.view_transform='Standard'; s.view_settings.look='None'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; n=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); n.inputs[0].default_value=(1,1,1,1); n.inputs[1].default_value=.5
    # curved studio backdrop
    pr=[(-16,floor),(3.5,floor)]+[(3.5+3*math.sin(a),floor+3-3*math.cos(a)) for a in [i*math.pi/24 for i in range(1,13)]]+[(6.5,22)]
    v=[(x,y,z) for y,z in pr for x in(-30,30)]; f=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pr)-1)]; me=bpy.data.meshes.new('b'); me.from_pydata(v,[],f); o=bpy.data.objects.new('b',me); bpy.context.collection.objects.link(o); fin(o,mat(bg,.75,0,0,0))
    def area(p,size,e,c):
        l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=size; l.color=rgb(c)[:3]; o=bpy.data.objects.new('l',l); o.location=p; o.rotation_euler=(Vector(aim)-Vector(p)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
    area((-6,-8,9),4,1150,warm); area((8,-7,4),6,380,'#dfe9ff'); area((3,3.4,8),3,420,'#ffffff')
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); o.location=cam; o.rotation_euler=(Vector(aim)-Vector(cam)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o); s.camera=o
def shoot(name): 
    s=bpy.context.scene; s.render.filepath=f'out/{name}.png'; bpy.ops.render.render(write_still=True)
from contextlib import contextmanager
@contextmanager
def at(p=(0,0,0),s=1,rot=(0,0,0)):
    old=set(bpy.data.objects); yield
    e=bpy.data.objects.new('g',None); bpy.context.collection.objects.link(e)
    for o in set(bpy.data.objects)-old:
        if o is not e and o.parent is None: o.parent=e
    e.location=p; e.scale=(s,s,s) if not isinstance(s,tuple) else s; e.rotation_euler=[math.radians(a) for a in rot]
K='#1d1d1d';WH='#ffffff';RED='#e0263a';YE='#ffc300';BL='#2476ff';GR='#2fa84f';OR='#ff7b00';PU='#7b2cbf';PK='#ff5d9e';BR='#8d5a34';AQ='#35c5ff'
gold=lambda:mat('#ffbe0b',.28,.25,.7,0)
def camel(c='#d99a4e',look=(.3,0)):   # Hisab, about 3 wide, 3.4 high, faces right
    ball((-.3,0,1.6),.62,c,(1.55,.85,.8)); ball((-.35,0,2.0),.5,c,(.95,.8,.85))
    for x,y in((-.95,-.22),(-.85,.25),(.2,-.22),(.3,.25)): tube([(x,y,1.4),(x,y,.15)],.12,c,.1); ball((x+.04,y-.03,.1),.15,'#8a5a28',(1.2,1,.6))
    tube([(.35,0,1.6),(.95,0,1.6),(.95,0,2.3),(1.05,0,3.0)],.25,c,.18); ball((1.2,0,3.05),.29,c,(1.15,.9,.9)); ball((1.5,0,2.95),.21,c,(1.2,.9,.8))
    eye((1.14,-.2,3.24),.13,look); eye((1.36,-.18,3.24),.13,look); ball((1.0,-.05,3.33),.08,c,(.7,.6,1.5)); smile(1.5,-.2,2.88,.24,.022)
    ball((-.35,-.02,2.08),.54,RED,(.95,.86,.5)); 
    for a in(-.62,-.35,-.08): ball((a,-.46,1.98),.06,YE)
    tube([(-1.2,0,1.75),(-1.45,0,1.5),(-1.4,0,1.15)],.05,c); ball((-1.4,0,1.1),.09,'#6b3f1d')
def cowhead(open_=0,look=(0,0)):   # about 2 wide
    ball((0,0,0),.72,WH,(1,.95,1.02)); ball((.27,-.5,.3),.3,K,(1,.5,1.1)); ball((0,-.55,-.32),.5,'#ff9ec4',(1.15,.75,.75))
    if open_: ball((0,-.86,-.42),.27,'#6a1030',(1,.45,1.15)); ball((0,-.95,-.56),.17,PK,(1,.4,.6)); tube([(-.42,-.68,.2),(-.27,-.76,.3),(-.12,-.72,.2)],.035,K); tube([(.12,-.74,.2),(.27,-.8,.3),(.42,-.7,.2)],.035,WH)
    else: eyes(0,-.66,.24,.54,.2,look); smile(0,-.95,-.48,.4,.035)
    for s in(-1,1):
        ball((s*.17,-.93,-.18 if not open_ else -.05),.05,'#7a2348'); ball((s*.88,0,.18),.28,WH,(1.3,.4,.7),(0,s*20,0)); tube([(s*.38,0,.6),(s*.62,0,.85),(s*.5,0,1.15)],.12,'#e8c07a',.04)
def wheat(x,y,h,z=0,c=YE):
    tube([(x,y,z),(x,y,z+h)],.035,'#b8860b')
    for i in range(5):
        for s in(-1,1): ball((x+s*.09,y,z+h-i*.17),.1,c,(.7,.7,1.2),(0,s*25,0))
    ball((x,y,z+h+.15),.09,c,(.7,.7,1.5))
def tree(h=1.4,r=.7,c=GR): tube([(0,0,0),(0,0,h)],.16,BR); ball((0,0,h+r*.5),r,c); ball((-r*.7,-.05,h+r*.1),r*.6,c); ball((r*.7,-.05,h+r*.1),r*.6,c); ball((0,.05,h+r*1.1),r*.65,c)
def car(c=RED,face=0):   # about 3 wide, faces right
    box((0,0,.72),(3,1.35,.62),c,.26); box((-.1,0,1.22),(1.65,1.2,.7),c,.3); box((-.1,-.02,1.27),(1.4,1.22,.42),mat('#bfe9ff',.08),.12); box((-.1,-.02,1.27),(.12,1.26,.5),c,.03)
    for x in(-.9,.95):
        for y in(-.62,.62): cyl((x,y,.4),.4,.3,'#222222',(90,0,0),.09); cyl((x,y-.15 if y<0 else y,.4),.2,.06,'#e6e6e6',(90,0,0),.02)
    ball((1.48,-.42,.78),.13,mat('#fff3b0',.1,0,1,0,.6)); ball((-1.48,-.42,.78),.1,'#ff5a5a')
def dropman(c=AQ,look=(.3,0),run=1):
    m=mat('#1ea7f2',.12,0,1,.1); ball((0,0,1.25),.85,m); cyl((0,0,2.27),.66,1.25,m,r2=.02,bev=.001); eyes(.08,-.76,1.42,.58,.24,look); smile(.1,-.84,1.02,.5,.045,m=WH)
    for s,a in((-1,.5),(1,.55)): tube([(s*.25,0,.55),(s*.5,0,.35),(s*(.75 if run else .35),0,.15+.18*(s<0)*run)],.09,m); ball((s*(.85 if run else .4)+.05,-.05,.13+.2*(s<0)*run),.18,YE,(1.5,1,.7)); tube([(s*.78,-.1,1.25),(s*1.15,-.2,1.2),(s*1.3,-.25,1.2+.45*s)],.08,m); ball((s*1.3,-.25,1.2+.5*s),.13,m)
def corn(look=(0,0),arms=1):   # about 1.2 wide 2.9 high
    ball((0,0,1.7),.62,YE,(1,1,2)); 
    for r in range(7):
        z=2.75-r*.2; w=.62*math.sqrt(max(0,1-((z-1.7)/1.24)**2))
        if not .95<z<2.35 or 1:
            for i in range(7): a=math.pi*(i+.5)/7; ball((-math.cos(a)*w,-math.sin(a)*w,z),.115,'#ffd23f')
    eyes(0,-.68,1.95,.52,.2,look); smile(0,-.72,1.5,.4,.045)
    for s in(-1,1): tube([(s*.35,.05,.45),(s*.8,-.1,.8),(s*.75,-.1,1.6)],.28,GR,.05)
    for i in(-2,-1,0,1,2): tube([(i*.06,0,2.85),(i*.14,0,3.15),(i*.26,0,3.35)],.045,'#ff9e00',.03)
def book(w,h,d,c,f=1,look=(0,0)):
    box((0,0,h/2),(w,d,h),c,.08); box((.06,0,h/2),(w-.02,d*.72,h*.94),'#fff8e7',.03); box((-w/2+.13,-.03,h/2),(.12,d+.03,h*.98),WH,.03)
def star(p,r=.12): ball(p,r,mat('#ffffff',.3,0,0,0,1.5))
def thermo(p,h,lv,s=1,rot=(0,0,0)):
    with at(p,s,rot): cyl((0,0,h/2+.2),.2,h,mat('#ffffff',.12,0,1,0),bev=.15); ball((0,0,h+.15),.2,WH); ball((0,-.02,.1),.34,RED); tube([(0,-.17,.1),(0,-.17,.25+h*lv)],.09,RED); [tube([(.04,-.2,.45+i*.25),(.16,-.13,.45+i*.25)],.018,K) for i in range(int(h/.25)-1)]
def phone(c):
    box((0,0,.3),(1,.7,.55),c,.18); cyl((0,-.36,.32),.24,.06,WH,(90,0,0),.02); ball((0,-.39,.32),.07,c); tube([(-.5,0,.72),(-.35,0,.95),(.35,0,.95),(.5,0,.72)],.13,c); ball((-.52,0,.68),.2,c); ball((.52,0,.68),.2,c)
