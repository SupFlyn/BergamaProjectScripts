import bpy,os,mathutils,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
def imp(f,**k):
    a=set(bpy.data.objects)
    (bpy.ops.import_scene.gltf if f.lower().endswith('glb') else bpy.ops.import_scene.fbx)(filepath=f); return [o for o in bpy.data.objects if o not in a]
for n,f in dict(willow='tr/willow/s/SilverWillow/SM_SilverWillow.fbx',willow2='tr/willow/s/SilverWillow/SM_SilverWillow_.fbx',plane='tr/plane/source/Platano-Tree.fbx',olive='tr/olive/source/OliveTree2.glb',pine='tr/pine/stone_pine_export.FBX').items():
    try: L=imp(f)
    except Exception as e: print(n,'ERR',e); continue
    M=[o for o in L if o.type=='MESH']; print('##',n)
    for o in M[:12]:
        bb=[o.matrix_world@mathutils.Vector(c) for c in o.bound_box]; print('  ',o.name,len(o.data.polygons),[round(max(v[i] for v in bb)-min(v[i] for v in bb),2) for i in range(3)],[(m.name,[t.image.name if t.image else None for t in m.node_tree.nodes if t.type=='TEX_IMAGE']) if m and m.use_nodes else m for m in o.data.materials])
