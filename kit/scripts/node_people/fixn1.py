import json
f='B/N1/scene.json'; S=json.load(open(f)); S['clear']=[[-42,42,-84,84]]; S['erase']=[[20.5,31.5,69.6,70.7,78.5],[23.8,24.7,51.5,56.3,78.5]]; S['keepout']=[[-3,13,55,84]]; json.dump(S,open(f,'w'))
