"""assets/*.png (ombrage en rouge, zone en vert) -> *.webp cinq fois plus légers : ombrage en gris, zone rangée dans la transparence (255 - zone), qui reste exacte."""
import glob, os
import numpy as np
from PIL import Image
a = b = 0
for f in sorted(glob.glob('assets/[CFMS]_*.png')):
    p = np.array(Image.open(f).convert('RGB')); z = np.clip(np.round(p[..., 1] / 85), 1, 3).astype('u1'); o = f[:-4] + '.webp'
    Image.fromarray(np.dstack([p[..., 0]] * 3 + [255 - z]), 'RGBA').save(o, 'WEBP', quality=86, method=6, alpha_quality=100, exact=True)
    assert (np.array(Image.open(o).convert('RGBA'))[..., 3] == 255 - z).all(); a += os.path.getsize(f); b += os.path.getsize(o)
print(f'{a / 1e6:.2f} -> {b / 1e6:.2f} Mo')
