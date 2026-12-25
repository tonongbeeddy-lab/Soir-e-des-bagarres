"""Assemble les silhouettes de tools/build_foule.mjs : 8 angles par ligne, une ligne par personne. Les couleurs débordent sous le vide pour que les bords restent propres de loin."""
import sys, glob, numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
L = sorted(glob.glob(sys.argv[1] + '/f*.png')); w, h = 128, 170; A = np.zeros((h * len(L), w * 8, 4), np.uint8)
for i, f in enumerate(L):
    a = np.asarray(Image.open(f).convert('RGBA')).astype(np.float32); a[..., :3] *= a[..., 3:] / 255
    a = np.stack([np.asarray(Image.fromarray(a[..., k]).resize((w * 8, h), Image.BOX)) for k in range(4)], -1); a[..., :3] /= np.maximum(a[..., 3:], 1) / 255; A[i * h:(i + 1) * h] = np.clip(a, 0, 255)
for i in range(len(L)):
    for k in range(8):
        c = A[i * h:(i + 1) * h, k * w:(k + 1) * w]; q = distance_transform_edt(c[..., 3] < 60, return_distances=False, return_indices=True); c[..., :3] = c[..., :3][q[0], q[1]]
        c[:, 0, 3] = c[:, -1, 3] = c[0, :, 3] = 0
Image.fromarray(A).resize((1024, 2048), Image.LANCZOS).save(sys.argv[2], quality=84, alpha_quality=88, method=6, exact=True); print(A.shape)
