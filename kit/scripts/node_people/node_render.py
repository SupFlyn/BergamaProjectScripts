# picture of one node block. python node_render.py BLOCKDIR out.png W spp [hide]   env TREES=shadow: trees only throw shadows; TREES=on
import bpy,json,math,sys,os,random,mathutils
import numpy as np
D,out,W,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); TREES=os.environ.get('TREES','on')
S=json.load(open(D+'/scene.json')); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; H=S['size_m']/2
src=open('/mnt/project-files/final_review_2026-12-23/edge_blocks/planting_kit_2026-12-26/trial8.py').read()
exec(src[src.index('def lin('):src.index("sys.path.insert(0,")])      # colours, materials and ground grain of the edge renders
C.update(pavers='B7AFA2',lawn='6B7048',meadow='7C7A50',ground='A79A80',roofskin='A9ADAB',plaster='E4DED2',floor='D9D3C8',tile='B4694B',brickred='A5674F',timber_roof='8F7459',chain='6E7273',railing='565A5E')
def clear(m):
    nt=m.node_tree; ou_=nt.nodes['Material Output']; N=nt.nodes.new; L=nt.links.new; tr=N('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.90,.955,.955,1); gl=N('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.02
    lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; po=N('ShaderNodeMath'); po.operation='POWER'; po.inputs[1].default_value=4; L(lw.outputs['Facing'],po.inputs[0]); fr=N('ShaderNodeMath'); fr.operation='MULTIPLY_ADD'; fr.inputs[1].default_value=.7; fr.inputs[2].default_value=.05; L(po.outputs[0],fr.inputs[0]); mx=N('ShaderNodeMixShader'); L(fr.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(gl.outputs[0],mx.inputs[2]); L(mx.outputs[0],ou_.inputs[0])
def joints(m,k,s):
    """fine tone change and paving joints, in metres"""
    nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; p=nt.nodes['Principled BSDF']; g=N('ShaderNodeNewGeometry'); b=N('ShaderNodeTexBrick'); L(g.outputs['Position'],b.inputs['Vector']); b.inputs['Scale'].default_value=1; b.inputs['Brick Width'].default_value=s[0]; b.inputs['Row Height'].default_value=s[1]; b.inputs['Mortar Size'].default_value=s[2]; b.inputs['Mortar Smooth'].default_value=.1
    c=np.array(lin(C[k])[:3]); b.inputs['Color1'].default_value=(*(c*1.07),1); b.inputs['Color2'].default_value=(*(c*.91),1); b.inputs['Mortar'].default_value=(*(c*.62),1)
    t=N('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.3; t.inputs['Detail'].default_value=8; L(g.outputs['Position'],t.inputs['Vector']); r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=.86; r.inputs[4].default_value=1.1; L(t.outputs[0],r.inputs[0]); x=N('ShaderNodeVectorMath'); x.operation='SCALE'; L(b.outputs[0],x.inputs[0]); L(r.outputs[0],x.inputs['Scale']); L(x.outputs[0],p.inputs['Base Color'])
def imp(f):
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); return [o for o in bpy.data.objects if o not in a]
def river(m,f):      # the shared calm water: f.npy = height in metres (seamless), f.json = size in metres; gravel and stones shine through, as in side_by_side_v5
    h=np.load(f+'.npy').astype(np.float32); J=json.load(open(f+'.json')); lo,hi=float(h.min()),float(h.max()); n=h.shape
    im=bpy.data.images.new('river_h',n[1],n[0],float_buffer=True,is_data=True); q=np.ones((n[0],n[1],4),np.float32); q[...,:3]=((h-lo)/(hi-lo))[...,None]; im.pixels.foreach_set(q.ravel()); im.pack()
    nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Principled BSDF']; g=N('ShaderNodeNewGeometry')
    mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/J['size'],)*3; mp.inputs['Rotation'].default_value=(0,0,-math.pi/2); L(g.outputs['Position'],mp.inputs['Vector']); t=N('ShaderNodeTexImage'); t.image=im; t.extension='REPEAT'; t.interpolation='Cubic'; L(mp.outputs[0],t.inputs[0])
    u=N('ShaderNodeBump'); u.inputs['Strength'].default_value=1; u.inputs['Distance'].default_value=(hi-lo)*float(os.environ.get('WAVE','1')); L(t.outputs['Color'],u.inputs['Height']); L(u.outputs[0],b.inputs['Normal'])
    def tone(node,out,lo_,hi_,c0,c1,under):      # c0 to c1 over the values lo_ to hi_, multiplied on what lies under it
        r=N('ShaderNodeMapRange'); r.inputs[1].default_value=lo_; r.inputs[2].default_value=hi_; L(node.outputs[out],r.inputs[0]); x=N('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=(*c0,1); x.inputs[7].default_value=(*c1,1); L(r.outputs[0],x.inputs[0])
        if under is None: return x.outputs[2]
        y=N('ShaderNodeMix'); y.data_type='RGBA'; y.blend_type='MULTIPLY'; y.inputs[0].default_value=1; L(under,y.inputs[6]); L(x.outputs[2],y.inputs[7]); return y.outputs[2]
    far=N('ShaderNodeTexNoise'); far.inputs['Scale'].default_value=.11; far.inputs['Detail'].default_value=3; L(g.outputs['Position'],far.inputs['Vector'])
    c=tone(far,0,.35,.65,lin('33474C')[:3],lin('5C6960')[:3],None)
    mid_=N('ShaderNodeTexNoise'); mid_.inputs['Scale'].default_value=.6; mid_.inputs['Detail'].default_value=5; L(g.outputs['Position'],mid_.inputs['Vector']); c=tone(mid_,0,.35,.65,(.74,)*3,(1.22,)*3,c)
    for sc_,k in ((2.4,.84),(5.5,.86)):      # round stones: light middle, dark gaps, each another grey
        v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=sc_; L(g.outputs['Position'],v.inputs['Vector']); c=tone(v,'Distance',.1,.65,(1.10,)*3,(.72,)*3,c); c=tone(v,'Color',.1,.9,(k,)*3,(2-k,)*3,c)
    dt=N('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; dt.inputs[1].default_value=mathutils.Vector((.35,1,0)).normalized(); L(u.outputs[0],dt.inputs[0])      # the side of a wave that turns to the light sky shows it
    r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.02; r.inputs[2].default_value=.16; r.inputs[4].default_value=float(os.environ.get('SHEEN','.42')); L(dt.outputs['Value'],r.inputs[0])
    x=N('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[7].default_value=(*lin('A9BDC6')[:3],1); z_=N('ShaderNodeSeparateXYZ'); L(g.outputs['True Normal'],z_.inputs[0]); up=N('ShaderNodeMath'); up.operation='GREATER_THAN'; up.inputs[1].default_value=.9; L(z_.outputs['Z'],up.inputs[0]); k_=N('ShaderNodeMath'); k_.operation='MULTIPLY'; L(r.outputs[0],k_.inputs[0]); L(up.outputs[0],k_.inputs[1]); L(k_.outputs[0],x.inputs[0]); L(c,x.inputs[6]); c=x.outputs[2]
    L(c,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.03; b.inputs['IOR'].default_value=1.333
for part in ('site','things','water'):
    if os.path.getsize(D+'/'+part+'.glb')<400: continue
    for o in imp(D+'/'+part+'.glb'):
        if o.type!='MESH': continue
        n=o.name; q=n.split('__')[-1]
        if 'hex_' in n or n.startswith('hex__'): h=n.split('hex_')[-1].strip('_')[:6]; h={'A8574A':'8E4F46','D3A24E':'BE9557'}.get(h,h); m=mat(n,h,.75)
        elif n.startswith('water'):
            m=mat(n,'36504B',.06); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.5
            if os.environ.get('WATER'): river(m,os.environ['WATER'])
        else:
            k=next((z for z in sorted(C,key=len,reverse=True) if q.startswith(z)),None)
            if k is None: print('FLAG no colour',n)
            m=mat(n,C.get(k,'FF00FF'))
            if k=='glass': clear(m)
            if k=='cut': m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
            if k in ('soil','bank','rock','rock_warm','rock_dark','meadow','lawn'): grain(m,k)
            if k in ('pavers','path'): joints(m,k,(.6,.3,.006))
            if k=='terrace': joints(m,k,(1.2,.6,.006))
            if k in ('deck',): joints(m,k,(4.0,.14,.008))
        o.data.materials.clear(); o.data.materials.append(m)
if os.path.exists(D+'/play.glb'): PLAY=D+'/play.glb'
else: PLAY=None
for q in list(bpy.data.objects):      # loose pieces beside the cut
    if 'timber_roof' in q.name: q.location.z+=.04 #roof boards over the edge lines
    if q.type=='MESH' and S.get('erase'):
        import bmesh; bm=bmesh.new(); bm.from_mesh(q.data); W_=q.matrix_world; vs=[v for v in bm.verts if any(a<(W_@v.co).x<b and c_<(W_@v.co).y<d_ and (W_@v.co).z>e_ for a,b,c_,d_,e_ in S['erase'])]
        if vs and 'cut' not in q.name and any(k in q.name for k in ('timber','metal')): bmesh.ops.delete(bm,geom=vs,context='VERTS'); bm.to_mesh(q.data)
        bm.free()
if PLAY:
    for o in imp(PLAY):
        n=o.name; m=mat(n+'p',{'A8574A':'8E4F46','D3A24E':'BE9557'}.get(n.split('hex_')[1][:6],n.split('hex_')[1][:6]) if 'hex_' in n else C['timber' if 'timber' in n else 'metal'],.7); o.data.materials.clear(); o.data.materials.append(m)
kit={}; MAP=dict(turf='kit_short',mead='kit_mid',straw='kit_dry',weed='kit_herb',cistus='kit_mound',oleander='kit_shrub')
with bpy.data.libraries.load('/home/user/w/kit/kit_real.blend') as (A_,B_): B_.objects=A_.objects
for o in B_.objects:
    me=o.data; z=max(v.co.z for v in me.vertices); q=o.name.split('_')[0]; kit.setdefault(MAP[q],[]).append((me,z))
    if o.name=='cistus_Cistu4': kit.setdefault('kit_shrub',[]).append((me,z))
    if 'Ammop' in o.name or 'Zoysi' in o.name: kit.setdefault('kit_tall',[]).append((me,z))
OLD=set()
for o in imp(os.path.dirname(D)+'/meadow_kit.glb'):
    if o.type!='MESH': continue
    k='kit_'+o.name.split('_')[0]
    if k not in kit or k in OLD:
        for i,s in enumerate(o.material_slots):
            h=s.material.name.split('leaf__')[1][:6]; o.data.materials[i]=bpy.data.materials.get('L'+h) or mat('L'+h,h,.6,0.45)
        kit.setdefault(k,[]).append((o.data,max((o.matrix_world@v.co).z for v in o.data.vertices))); OLD.add(k)
    sc.collection.objects.unlink(o)
with bpy.data.libraries.load('/home/user/w/trees.blend') as (A_,B_): B_.objects=A_.objects
KEEPOUT=S.get('keepout',[])
TR={o.name[5:]:o for o in B_.objects}
for m_ in bpy.data.materials:      # tree crowns: summer green instead of the orange of the pictures; grass a little calmer
    nm=m_.name
    if m_.use_nodes and (nm.startswith(('p_top','p_leaf','w_leaf')) or m_.users and any(o_.data and m_.name in [q.name for q in o_.data.materials if q] for L_ in () for o_ in L_)):
        nt=m_.node_tree
        for n_ in [n_ for n_ in nt.nodes if n_.type=='VECT_MATH']:
            for l_ in list(n_.outputs[0].links):
                hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Hue'].default_value=.62 if nm.startswith('p_') else .5; hs.inputs['Saturation'].default_value=.62; hs.inputs['Value'].default_value=.62 if nm.startswith('p_') else 1; to=l_.to_socket; nt.links.new(n_.outputs[0],hs.inputs['Color']); nt.links.new(hs.outputs[0],to)
GR=set(q.name for L_ in kit.values() for me_,_ in L_ for q in me_.materials if q)
for nm in GR:
    nt=bpy.data.materials[nm].node_tree
    for n_ in [n_ for n_ in nt.nodes if n_.type=='TEX_IMAGE']:
        for l_ in [l_ for l_ in n_.outputs[0].links if l_.to_socket.type=='RGBA']:
            hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Hue'].default_value=.485; hs.inputs['Saturation'].default_value=.72; hs.inputs['Value'].default_value=1.12; to=l_.to_socket; nt.links.new(n_.outputs[0],hs.inputs['Color']); nt.links.new(hs.outputs[0],to)
rnd=random.Random(5); G={}; SP=json.load(open(D+'/species.json')) if os.path.exists(D+'/species.json') else []
for k,x,y,z,h,yaw,w in ([] if os.environ.get('NOPLANT') else S['plants']):
    if k.startswith('tree'):
        s=min(SP,key=lambda s:math.hypot(s[1]-x,s[2]-y),default=None); s=s[0] if s and math.hypot(s[1]-x,s[2]-y)<5 else k[5:]
        if s=='shrub': s='olive'
        if s not in ('willow','plane','olive'): s={'ash':'plane','tamarisk':'willow','stone_pine':'plane'}.get(s,'willow')
        o=TR[s]; q=bpy.data.objects.new('T',o.data); wd=.92*h; q.location=(x,y,z); q.scale=(wd,wd,h); q.rotation_euler=(0,0,math.radians(yaw)); sc.collection.objects.link(q); q.visible_camera=TREES=='on'; print('tree',k,s,round(x,1),round(y,1),round(h,1),w); continue
    if any(a<x<b and c_<y<d_ for a,b,c_,d_ in KEEPOUT) and k!='kit_short': continue
    if k in ('kit_shrub','kit_mound') and any(a<x<b and c_<y<d_ for a,b,c_,d_ in S.get('clear',[])): continue
    if k in kit: i=rnd.randrange(len(kit[k])); G.setdefault((k,i),[]).append((x,y,z,h/kit[k][i][1],math.radians(yaw)))
    else: print('FLAG no plant',k)
for (k,i),L in G.items():
    ob=bpy.data.objects.new('src',kit[k][i][0]); sc.collection.objects.link(ob); A=np.array(L); c,q=np.cos(A[:,4])*A[:,3]/2,np.sin(A[:,4])*A[:,3]/2; x,y,z=A[:,0],A[:,1],A[:,2]
    V=np.stack([np.c_[x-c+q,y-q-c,z],np.c_[x+c+q,y+q-c,z],np.c_[x+c-q,y+q+c,z],np.c_[x-c-q,y-q+c,z]],1).reshape(-1,3); m=bpy.data.meshes.new('f'); m.from_pydata(V.tolist(),[],np.arange(len(V)).reshape(-1,4).tolist()); p=bpy.data.objects.new('f',m); sc.collection.objects.link(p); ob.parent=p; p.instance_type='FACES'; p.use_instance_faces_scale=True; p.show_instancer_for_render=False
i0=src.index("d=mathutils.Vector(S['sun']"); i1=src.index("lp=nt.nodes.new('ShaderNodeLightPath')"); exec(src[i0:i1])      # sun and sky of the edge renders
c=S['camera']; v=mathutils.Vector(c['view_direction_local']).normalized(); cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=c['width_m']; cam.clip_start=1; cam.clip_end=5000; o=bpy.data.objects.new('c',cam); t=mathutils.Vector(c['target_local']); o.location=t-v*300; o.rotation_euler=(-v).to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(o); sc.camera=o
CAM=os.environ.get('CAM')      # right, up (metres on the picture from the middle of the block), width m, pixels high
if CAM:
    q=[float(x) for x in CAM.split(',')]; m3=o.matrix_world.to_3x3() if 0 else o.rotation_euler.to_matrix(); mid=mathutils.Vector((0,0,S['camera']['mid_z'])); o.location=mid+m3@mathutils.Vector((q[0],q[1],300)); cam.ortho_scale=q[2]; c=dict(c,pixels=[W,int(q[3])])
    cam.sensor_fit='HORIZONTAL'
if os.environ.get('TOP') and 'rect' in S: o.location=(0,0,400); o.rotation_euler=(0,0,0); cam.ortho_scale=2*S['rect'][1]; c=dict(c,pixels=[168,84]); o.rotation_euler=(0,0,math.radians(90))
elif os.environ.get('TOP'): o.location=(0,0,300); o.rotation_euler=(0,0,0); cam.ortho_scale=2*H; c=dict(c,pixels=[1,1])
if os.environ.get('DEPTH'):      # height over a level through the middle, seen from the camera, for what stands before the people
    for q in list(bpy.data.objects):
        if 'glass' in q.name or 'railing' in q.name: q.hide_render=True
    dm=bpy.data.materials.new('dep'); dm.use_nodes=True; nt=dm.node_tree; nt.nodes.clear(); cd=nt.nodes.new('ShaderNodeCameraData'); em=nt.nodes.new('ShaderNodeEmission'); nt.links.new(cd.outputs['View Z Depth'],em.inputs[0]); nt.links.new(em.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]); sc.view_layers[0].material_override=dm; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='32'; sc.render.filter_size=.01
r=sc.render; r.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=not os.environ.get('DEPTH'); r.use_persistent_data=False; sc.cycles.max_bounces=6; sc.cycles.transparent_max_bounces=48; sc.cycles.caustics_reflective=False; sc.cycles.caustics_refractive=False; r.resolution_x=W; r.resolution_y=round(W*c['pixels'][1]/c['pixels'][0]); r.film_transparent=True; sc.view_settings.view_transform='Standard'
if os.environ.get('CROP'): r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=[float(q) for q in os.environ['CROP'].split(',')]
if os.environ.get('TH'): r.threads_mode='FIXED'; r.threads=int(os.environ['TH'])
r.filepath=out; r.image_settings.compression=15 if not os.environ.get('DEPTH') else 0; bpy.ops.render.render(write_still=True)

if os.environ.get('DEPTH'):
    im=bpy.data.images.load(out); z=np.empty(len(im.pixels),np.float32); im.pixels.foreach_get(z); np.save(out[:-4]+'.npy',z.reshape(im.size[1],im.size[0],-1)[::-1,:,0])
