"""Turns the scenes into hand-drawn style pictures: ink lines, marker colour, pencil hatching on paper.
Usage: python3 sketch.py name ...   (wide:name for a chapter opener)"""
import sys,time,zlib,os; [os.makedirs(d,exist_ok=True) for d in('sk','tmp')]; A=sys.argv[1:]; sys.argv=sys.argv[:1]
import numpy as np, cv2; from kit import *; import rest, extra
from bpy_extras.object_utils import world_to_camera_view as wcv
def isbg(o): return o.name=='b' or (o.type=='MESH' and max(o.dimensions)>25)
def fit(s,mx,my):
    c=s.camera; bpy.context.view_layer.update(); u=[]
    for o in s.objects:
        if o.type in('MESH','CURVE') and not isbg(o) and .35<max(o.dimensions)<9 and o.dimensions[2]>.1: u+=[wcv(s,c,o.matrix_world@Vector(b))[:2] for b in o.bound_box]
    u=np.array(u); lo,hi=u.min(0),u.max(0); W,H=s.render.resolution_x,s.render.resolution_y
    k=min((1-2*mx)/(hi[0]-lo[0]),(1-2*my)/(hi[1]-lo[1])); c.data.lens*=k; m=(lo+hi)/2-.5; c.data.shift_x=m[0]*k; c.data.shift_y=m[1]*k*H/W
def ov(mode):
    m=bpy.data.materials.new(mode); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; out=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); t.links.new(e.outputs[0],out.inputs[0])
    if mode=='col': t.links.new(N('ShaderNodeObjectInfo').outputs['Color'],e.inputs[0])
    if mode=='nor':
        g=N('ShaderNodeNewGeometry'); a=N('ShaderNodeVectorMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=(.5,)*3; a.inputs[2].default_value=(.5,)*3; t.links.new(g.outputs['Normal'],a.inputs[0]); t.links.new(a.outputs[0],e.inputs[0])
    if mode=='dep':
        g=N('ShaderNodeCameraData'); a=N('ShaderNodeMath'); a.operation='DIVIDE'; a.inputs[1].default_value=40; t.links.new(g.outputs['View Distance'],a.inputs[0]); t.links.new(a.outputs[0],e.inputs[0])
    return m
SS=2
def glow(o):
    m=o.data.materials[0] if o.data.materials else None; return bool(m) and next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value>.4 and min(base(o)[0])>.8
def grab(s,f):
    s.render.filepath=os.path.abspath(f'tmp/{f}.png'); bpy.ops.render.render(write_still=True); return cv2.imread(s.render.filepath,-1)[...,:3].astype(np.float32)/65535
def base(o):
    m=o.data.materials[0] if o.data.materials else None
    if not m: return (.5,.5,.5),1
    I=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs; return tuple(I['Base Color'].default_value)[:3],1-I['Transmission Weight'].default_value
srgb=lambda c:tuple(12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055 for x in c)
def passes(name):
    s=bpy.context.scene; s.render.resolution_percentage=100*SS; s.cycles.samples=1; s.cycles.use_denoising=False; s.cycles.pixel_filter_type='BOX'; s.cycles.filter_width=.01; s.cycles.max_bounces=0
    s.view_settings.view_transform='Raw'; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_depth='16'; s.render.image_settings.color_mode='RGB'; s.render.dither_intensity=0
    V=s.view_layers[0]; ob=[o for o in s.objects if o.type in('MESH','CURVE')]; inf={o:base(o) for o in ob}; glass=[o for o in ob if inf[o][1]<.9]
    col,nor,dep=ov('col'),ov('nor'),ov('dep'); R={}
    def three(k):
        V.material_override=nor; R['n'+k]=grab(s,'n'); V.material_override=dep; R['d'+k]=grab(s,'d')[...,0]*40
        V.material_override=col
        for i,o in enumerate(ob): st=max(o.dimensions)<.36 and glow(o); j=0 if isbg(o) else i+1; o.color=(1,1,1,1) if st else ((j*67%251)/250,(j*131%241)/250,(j%97)/100,1)
        R['i'+k]=grab(s,'i')
        for o in ob: o.color=srgb(inf[o][0])+(1,)
        R['c'+k]=grab(s,'c')
    if glass:
        three('g')
        for o in glass: o.hide_render=True
    three(''); return R
def lines(R,k,h,w):
    d,n,i,c=R['d'+k],R['n'+k]*2-1,R['i'+k],R['c'+k]; e=np.zeros((h,w),np.uint8)
    for ax in(0,1):
        f=lambda a:np.diff(a,axis=ax); dd=np.abs(f(d)); id=np.abs(f(i)).max(-1)>.002; cc=np.abs(f(c)).max(-1)>.04
        nn=(np.roll(n,-1,ax)*n).sum(-1); nn=nn[:-1] if ax==0 else nn[:,:-1]
        m=(id&(cc|(dd>.09)|(nn<.72)))|(dd>.28)|(nn<.55)
        if ax==0: e[:-1][m]=255
        else: e[:,:-1][m]=255
    return e
def noise(rg,h,w,cell,amp): 
    a=rg.normal(size=(h//cell+3,w//cell+3)).astype(np.float32); return cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC)*amp
def warp(im,dx,dy,b=0):
    h,w=im.shape[:2]; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); return cv2.remap(im,X+dx,Y+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def draw(R,name):
    h,w=R['d'].shape; rg=np.random.default_rng(zlib.crc32(name.encode())); N=lambda c,a:noise(rg,h,w,c,a)
    X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    e=lines(R,'',h,w); 
    if 'ng' in R: e=np.maximum(e,lines(R,'g',h,w)*(R['ig']!=R['i']).any(-1)*1)
    star=cv2.dilate((R['i'].min(-1)>.995).astype(np.uint8),np.ones((9,9),np.uint8)); e[star>0]=0
    # drop specks
    q,l,st,_=cv2.connectedComponentsWithStats(e,connectivity=8); keep=st[:,4]>26; keep[0]=False; e=(keep[l]*255).astype(np.uint8)
    ink=np.zeros((h,w),np.float32)
    for t,(th,am) in enumerate(((5,2.4),(3,4.6))):
        a=cv2.dilate(e,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(th,th))).astype(np.float32)/255; b=cv2.dilate(e,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(th+3,th+3))).astype(np.float32)/255
        z=np.clip(N(70,1)*.6+.5,0,1); a=warp(a*(1-z)+b*z,N(64,am)+N(20,.7),N(64,am)+N(20,.7)); ink=np.maximum(ink,a*(1 if t==0 else .75))
    ink*=np.clip(1.08-np.abs(N(3,.13)),0,1)
    bg=(R['i'].max(-1)<.002); n=R['n']*2-1; n=n[...,::-1]  # BGR->xyz
    L=np.array([-.5,-.62,.6]); L/=np.linalg.norm(L); sh=np.clip((n*L).sum(-1),-1,1); sh=cv2.GaussianBlur(sh.astype(np.float32),(0,0),2)
    c=R['c'].copy(); 
    if 'cg' in R: g=(R['ig']!=R['i']).any(-1); c[g]=c[g]*.72+R['cg'][g]*.28
    lum=(c*[.11,.59,.3]).sum(-1); dark=lum<.16; c[dark]=c[dark]*.6+.1
    bc=c[bg].mean(0) if bg.any() else np.ones(3); bl=(bc*[.11,.59,.3]).sum(); mixw=.12 if bl>.45 else .3; bc2=bc*(1-mixw)+mixw
    # marker streaks
    u=(X*.94+Y*.34)+N(120,7); v=(Y*.94-X*.34)+N(90,5); band=np.sin(v/ (6.5*SS))*.5+.5; grain=N(2,.03)
    fig=c*(1-.13*(1-np.clip(sh*1.3+.25,0,1)))[...,None]; hi=np.clip((sh-.86)/.1,0,1)*(~bg)*(lum<.93); fig=fig*(1-.72*hi[...,None])+.72*hi[...,None]
    fig=fig+(1-fig)*(.10*(band>.86)+np.abs(grain))[...,None]
    # misregistered colour
    fm=(~bg).astype(np.float32); dx,dy=N(110,2.6)+2,N(110,2.6)-2; fm=warp(fm,dx,dy); fig=warp(fig.astype(np.float32),dx,dy)
    paper=np.ones((h,w,3),np.float32)*np.array([.965,.985,.995],np.float32)*(1-np.abs(N(3,.012)))[...,None]
    # background scribble with ragged ends
    row=np.floor(v/(20*SS)); rr=lambda s:(np.sin(row*s)*43758.5453)%1
    m0=16*SS; ed=np.minimum(np.minimum(X-m0*(.55+1.3*rr(12.98)),w-m0*(.55+1.3*rr(78.23))-X),np.minimum(Y-m0*.8,h-m0*.8-Y)+N(24,5)); wash=np.clip(ed/3,0,1)
    fr=(v/(20*SS))%1; gap=np.clip((np.abs(fr-.5)-.44)*18,0,1)*(.35+.65*(N(60,1)>.1)); wash=wash*(1-.55*gap)*(1-np.abs(N(2,.05)))*(.95+.05*np.sin(row*2.4))
    out=paper*(1-wash[...,None])+(paper*bc2)*wash[...,None]
    out=out*(1-fm[...,None])+(paper*fig)*fm[...,None]
    # pencil hatching
    hp=lambda ang,per:np.clip(1.25*np.cos(2*np.pi*((X*np.sin(ang)+Y*np.cos(ang))+N(80,3.2)+N(18,.7))/per)-.35,0,1)
    s1=np.clip((.30-sh)/.35,0,1)*fm; s2=np.clip((-.12-sh)/.35,0,1)*fm
    hat=np.clip(hp(.75,7.5*SS)*s1*.62+hp(-.6,8.5*SS)*s2*.5,0,.75)*np.clip(1-np.abs(N(3,.35)),0,1); out*=(1-hat[...,None])
    # scribbled ground shadow
    fl=np.zeros((h,w),np.float32)
    if (~bg).any():
        k=int(9*SS); f=(~bg).astype(np.uint8); below=np.clip(np.roll(f,k,0)-f,0,1) if False else None
    K=np.array([.13,.10,.09]); out=out*(1-ink[...,None])+K*ink[...,None]
    out=cv2.resize(np.clip(out,0,1).astype(np.float32),(w//SS,h//SS),interpolation=cv2.INTER_AREA); cv2.imwrite(f'sk/{name}.png',(out*255).astype(np.uint8))
def shoot(name):
    s=bpy.context.scene; W,H=s.render.resolution_x,s.render.resolution_y
    if W==1280: fit(s,.05,.075)
    draw(passes(name),name)
rest.shoot=extra.shoot=shoot; rest.five.shoot=shoot
def go(n):
    if n in extra.E:
        extra.E[n](); s=bpy.context.scene
        if n=='cover': s.render.resolution_x=900; s.render.resolution_y=1280; s.camera.data.sensor_fit='VERTICAL'; s.camera.data.lens=31
        shoot(n)
    else: rest.go(n)
_w3=rest.W['w03']
def w03():
    _w3(); me=bpy.data.meshes.new('beam'); me.from_pydata([(-2.35,.3,1.05),(-2.35,.3,.8),(.9,.3,.06),(2.7,.3,.06),(1.6,.3,1.9)],[],[(0,1,2,3,4)]); o=bpy.data.objects.new('beam',me); bpy.context.collection.objects.link(o); fin(o,'#ffe680',False)
rest.W['w03']=w03
if __name__=='__main__':
    for n in A:
        t=time.time()
        try: go(n); print(n,round(time.time()-t),'s',flush=True)
        except Exception: import traceback; print('FAIL',n,traceback.format_exc()[-500:],flush=True)
