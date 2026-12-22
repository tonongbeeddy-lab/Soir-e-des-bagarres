import glob, os, numpy as np, OpenEXR
for f in glob.glob('rendu/fond/*.exr'):
    o = f[:-4] + '.npy'
    if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(f): continue
    with OpenEXR.File(f) as e:
        for q in e.parts:
            for k, c in q.channels.items():
                if 'mist' in k.lower() or 'mist' in str(q.header.get('name', '')).lower(): a = c.pixels; np.save(o, (a if a.ndim == 2 else a[..., 0]).astype(np.float16))
    print(o, os.path.exists(o))
