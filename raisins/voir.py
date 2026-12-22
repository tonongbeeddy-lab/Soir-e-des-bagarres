# planche de contrôle d'un personnage : python voir.py <nom> <sortie.png> [mime]
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voiture-benin'))
from commun import *; import commun
n, out = sys.argv[1:3]; bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache', n + '.blend'))
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data.shape_keys:
        for a in sys.argv[3:]: k, v = a.split('='); o.data.shape_keys.key_blocks[k].value = float(v)
import numpy as np
H = 1.7
apercu(out, [((.0, -5.2, 1.2), (0, 0, .92), 60), ((.35, -1.5, 1.62), (0, 0, 1.52), 55)], (400, 600))
