# joins the tree models into one library: trunk at 0,0,0, height 1
import bpy,mathutils,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
A='/home/user/w/tr/'
def imp(f):
    a=set(bpy.data.objects); (bpy.ops.import_scene.gltf if f.lower().endswith('glb') else bpy.ops.import_scene.fbx)(filepath=f); return [o for o in bpy.data.objects if o not in a and o.type=='MESH']
def leafmat(n,col,mask=None,leaf=True,tint=(1,1,1)):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
    i=N('ShaderNodeTexImage'); i.image=bpy.data.images.load(col); i.image.pack(); out=N('ShaderNodeOutputMaterial'); v=N('ShaderNodeVectorMath'); v.operation='MULTIPLY'; v.inputs[1].default_value=tint; L(i.outputs[0],v.inputs[0])
    d=N('ShaderNodeBsdfDiffuse'); L(v.outputs[0],d.inputs[0])
    if not leaf: L(d.outputs[0],out.inputs[0]); return m
    t=N('ShaderNodeBsdfTranslucent'); L(v.outputs[0],t.inputs[0]); x=N('ShaderNodeMixShader'); x.inputs[0].default_value=.4; L(d.outputs[0],x.inputs[1]); L(t.outputs[0],x.inputs[2])
    a=i.outputs[1]
    if mask: k=N('ShaderNodeTexImage'); k.image=bpy.data.images.load(mask); k.image.pack(); k.image.colorspace_settings.name='Non-Color'; a=k.outputs[0]
    g=N('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.4; L(a,g.inputs[0]); y=N('ShaderNodeMixShader'); L(g.outputs[0],y.inputs[0]); L(N('ShaderNodeBsdfTransparent').outputs[0],y.inputs[1]); L(x.outputs[0],y.inputs[2]); L(y.outputs[0],out.inputs[0]); return m
W=A+'willow/textures/'; P=A+'plane/textures/'; O=A+'olive/textures/'
sets=dict(willow=('willow/s/SilverWillow/SM_SilverWillow.fbx',lambda s:(leafmat('w_leaf',W+'Branch_Willow_Col.png',tint=(1.0,1.12,.75)) if 'Branch' in s else leafmat('w_bark',W+'Bark_SilverWillow_Col.png',leaf=False))),
 plane=('plane/source/Platano-Tree.fbx',lambda s: leafmat('p_top',P+'treetop-platano_C.jpg',P+'treetop-platano_M.jpg',tint=(1.05,1.15,.9)) if 'treetop' in s else leafmat('p_leaf',P+'leafs-platano_C.jpg',P+'leafs-platano_M.jpg',tint=(1.05,1.15,.9)) if 'leaf' in s else leafmat('p_bark',P+'platano-trunk_C.jpg',leaf=False)),
 olive=('olive/source/OliveTree2.glb',lambda s: leafmat('o_'+s[:9],O+('AfricanOliveSingleLeaf_Diffuse-AfricanOliveSingleLeaf_Diffus.png' if 'Single' in s else 'AfricanOliveLeaf_Diffuse-AfricanOliveLeaf_Diffuse_8.png')) if 'Leaf' in s else leafmat('o_'+s[:9],O+'AfricanOliveBark_Nodules_Diffuse_4.png',leaf=False)))
keep=[]
for n,(f,fm) in sets.items():
    o=max(imp(A+f),key=lambda o:len(o.data.polygons)); me=o.data; W_=np.array(o.matrix_world); v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@W_[:3,:3].T+W_[:3,3]
    z0,z1=v[:,2].min(),v[:,2].max(); b=v[v[:,2]<z0+.06*(z1-z0)]; c=b.mean(0); v=(v-[c[0],c[1],z0])/(z1-z0); me.vertices.foreach_set('co',v.ravel())
    ms=[fm(m.name) for m in me.materials]
    for i,m in enumerate(ms): me.materials[i]=m
    q=bpy.data.objects.new('tree_'+n,me); q['crown']=float(np.percentile(np.hypot(v[:,0],v[:,1]),97)*2); keep.append(q); print(n,len(me.polygons),q['crown'])
bpy.data.libraries.write('/home/user/w/trees.blend',set(keep),compress=False)
