# reads only: railing details, 3D boxes, ids, storeys, library names, zones of the open copy
import json,sys
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bergama_ifc_to_glb_v6 as C
port,want,out=int(sys.argv[1]),sys.argv[2],sys.argv[3]
assert C.tapir(port,'GetProjectInfo').get('projectName')==want
R={'stories':C.tapir(port,'GetStories').get('stories'),'layers':{a['index']:a['name'] for a in C.tapir(port,'GetAttributesByType',{'attributeType':'Layer'})['attributes']},'el':[],'rail':[],'zone':[]}
for t in 'Wall Column Beam Window Door Object Lamp Slab Roof Mesh Zone CurtainWall Shell Skylight Morph Stair Railing Opening Hotlink'.split():
    try: el=C.tapir(port,'GetElementsByType',{'elementType':t}).get('elements',[])
    except Exception as e: print('type not listed',t,str(e)[:80]); continue
    for k in range(0,len(el),500):
        p=el[k:k+500]
        try: bb=C.tapir(port,'Get3DBoundingBoxes',{'elements':p}).get('boundingBoxes3D',[])
        except Exception as e: print('no boxes',t,str(e)[:80]); bb=[{}]*len(p)
        dd=C.tapir(port,'GetDetailsOfElements',{'elements':p})['detailsOfElements']
        for e,b,d in zip(p,bb,dd):
            q=d.get('details') or {}; b=b.get('boundingBox3D')
            R['el'].append({'g':e['elementId']['guid'].upper(),'t':t,'id':d.get('id'),'f':d.get('floorIndex'),'L':d.get('layerIndex'),'lib':(q.get('libPart') or {}).get('name'),'b':[b[x] for x in ('xMin','yMin','xMax','yMax','zMin','zMax')] if b else None})
            if t=='Railing': R['rail'].append({'g':e['elementId']['guid'].upper(),**d})
            if t=='Zone': R['zone'].append({'g':e['elementId']['guid'].upper(),**d})
json.dump(R,open(out,'w',encoding='utf-8'),ensure_ascii=False)
print('dump: %d elements, %d railings, %d zones'%(len(R['el']),len(R['rail']),len(R['zone'])))
