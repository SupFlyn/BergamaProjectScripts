"""real trees for the renders -> trees.blend: plane, willow, olive, foot at 0, upright, height 1"""
import bpy, math, sys, numpy as np
from mathutils import Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
T="/tmp/tm/"
def load(f,name):
    b=set(bpy.data.objects)
    (bpy.ops.import_scene.gltf if f.lower().endswith("glb") else bpy.ops.import_scene.fbx)(filepath=f)
    bpy.context.view_layer.update()
    n=[o for o in bpy.data.objects if o not in b]
    k=max((o for o in n if o.type=="MESH"),key=lambda o:len(o.data.polygons))
    me=k.data; me.transform(k.matrix_world); k.parent=None; k.matrix_world=Matrix.Identity(4)
    for o in n:
        if o is not k: bpy.data.objects.remove(o)
    V=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",V); V=V.reshape(-1,3)
    print(name,V.min(0),V.max(0))
    lo=0; h=V[:,2].max(); g=V[abs(V[:,2]-h*.06)<h*.05]; g=g[np.hypot(*(g[:,:2]-np.median(g[:,:2],0)).T)<h*.1]; c=g.mean(0)
    V=(V-(c[0],c[1],lo))/h
    me.vertices.foreach_set("co",V.ravel()); me.update(); bpy.data.objects.remove(k); me.name=name; k=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(k); k.use_fake_user=me.use_fake_user=True
    return k
def look(m,col,alpha=None,green=None,sat=1,val=1,leaf=False,rough=.6):
    m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.clear()
    o=N.new("ShaderNodeOutputMaterial"); b=N.new("ShaderNodeBsdfPrincipled"); b.inputs["Roughness"].default_value=rough
    t=N.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(T+col); c=t.outputs[0]
    h=N.new("ShaderNodeHueSaturation"); h.name="HUE"; h.inputs["Hue"].default_value=.5+(green or 0); h.inputs["Saturation"].default_value=sat; h.inputs["Value"].default_value=val; L.new(c,h.inputs["Color"]); c=h.outputs[0]
    L.new(c,b.inputs["Base Color"]); sh=b.outputs[0]
    if leaf:
        tr=N.new("ShaderNodeBsdfTranslucent"); L.new(c,tr.inputs[0]); mx=N.new("ShaderNodeMixShader"); mx.inputs[0].default_value=.35; L.new(sh,mx.inputs[1]); L.new(tr.outputs[0],mx.inputs[2]); sh=mx.outputs[0]
    if alpha is not None:
        if alpha=="": a=t.outputs[1]
        else:
            q=N.new("ShaderNodeTexImage"); q.image=bpy.data.images.load(T+alpha); q.image.colorspace_settings.name="Non-Color"; a=q.outputs[0]
        g=N.new("ShaderNodeMath"); g.operation="GREATER_THAN"; g.inputs[1].default_value=.4; L.new(a,g.inputs[0])
        z=N.new("ShaderNodeBsdfTransparent"); mx=N.new("ShaderNodeMixShader"); L.new(g.outputs[0],mx.inputs[0]); L.new(z.outputs[0],mx.inputs[1]); L.new(sh,mx.inputs[2]); sh=mx.outputs[0]
    L.new(sh,o.inputs[0])
p=load(T+"platano-tree/source/Platano-Tree.fbx","plane")
for m in p.data.materials:
    if "Trunk" in m.name: look(m,"platano-tree/textures/platano-trunk_C.jpg",rough=.9)
    else:
        k="treetop" if "treetop" in m.name else "leafs"
        look(m,"platano-tree/textures/%s-platano_C.jpg"%k,"platano-tree/textures/%s-platano_M.jpg"%k,.13,.62,.72,True)
w=load(T+"silver-willow-tree/source/SilverWillow/SilverWillow/SM_SilverWillow.fbx","willow")
for m in w.data.materials:
    if "Bark" in m.name: look(m,"silver-willow-tree/textures/Bark_SilverWillow_Col.png",rough=.9)
    else: look(m,"silver-willow-tree/textures/Branch_Willow_Col.png","",0,.9,1.5,True)
o=load(T+"olive-tree-portugal/source/OliveTree2.glb","olive")
for m in o.data.materials:
    if m.name=="OliveLeaf": look(m,"olive-tree-portugal/textures/AfricanOliveLeaf_Diffuse-AfricanOliveLeaf_Diffuse_8.png","",0,.75,1.7,True)
    elif m.name=="OliveSingleLeaf": look(m,"olive-tree-portugal/textures/AfricanOliveSingleLeaf_Diffuse-AfricanOliveSingleLeaf_Diffus.png","",0,.75,1.7,True)
    elif m.name=="Cap_02": look(m,"olive-tree-portugal/textures/Cap_02_Diffuse_1.png",rough=.9)
    else: look(m,"olive-tree-portugal/textures/AfricanOliveBark_Nodules_Diffuse_4.png",rough=.9)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=T+"trees.blend")
S=bpy.context.scene
for i,k in enumerate((p,w,o)): k.location.x=i*1.25-1.25
bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.object.data.materials.append(bpy.data.materials.new('g')); bpy.data.materials['g'].diffuse_color=(1,1,1,1); bpy.context.object.is_holdout=False
s=bpy.data.lights.new("s","SUN"); s.energy=3; q=bpy.data.objects.new("s",s); q.rotation_euler=(.7,.5,0); S.collection.objects.link(q)
W=S.world=bpy.data.worlds.new("w"); W.use_nodes=True; W.node_tree.nodes["Background"].inputs[0].default_value=(.8,.9,1,1)
c=bpy.data.cameras.new("c"); c.type="ORTHO"; c.ortho_scale=3.9; co=bpy.data.objects.new("c",c); a=math.radians(22); co.location=(0,-10*math.cos(a),.45+10*math.sin(a)); co.rotation_euler=(math.pi/2-a,0,0); S.collection.objects.link(co); S.camera=co
S.render.engine="CYCLES"; S.cycles.device="CPU"; S.cycles.samples=12; S.cycles.transparent_max_bounces=32
S.render.resolution_x,S.render.resolution_y=1500,560; S.view_settings.view_transform="Standard"; S.render.filepath=T+"trees.png"
bpy.ops.render.render(write_still=True)
