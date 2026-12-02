"""The site's 9 images (realistic set, 2 Dec 2026), made from Dr. Ayman's Higgsfield generations (Nano Banana 2.1, 2k).

usage: python3 -I make_images.py <out dir>
Downloads each original from Higgsfield's CDN and writes bg, bgplain, arch, cover, end, end2 (900 px wide),
lens (the brass magnifier cut out, its glass emptied: the app draws the letter in it) and
paper / page (the handmade paper of 30 Nov: cut from its linen with its deckled edges, and its plain texture).
The lens geometry the templates use comes from this cut: glass centre 30.19% / 30.73%, diameter 45.25% of the square.
Needs Pillow, numpy, scipy. Images carry no text and no people, and no red: red is for the focus letter only.
"""
import io, os, sys, urllib.request
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd

CDN = 'https://d8j0ntlcm91z4.cloudfront.net/user_3MnKT3DX2BWTjlXuNC7Q5tWZSGZ/'
SRC = {   # file name on the CDN; the job id is the uuid in it
    'bg': 'hf_20261202_085352_37292e4a-2aa7-4b2b-8b0e-e0343efc52cf.png',       # old mosque wall, lamplight from the left
    'arch': 'hf_20261202_085351_9b19559e-909d-433a-9458-3f840ff7dea8.png',     # stone arch niche, geometric carving only, dark inside
    'cover': 'hf_20261202_085352_fecee15f-0f85-4ff6-b806-14a54944d2c4.png',    # closed manuscript on a rahl, oil lamp
    'bgplain': 'hf_20261202_090818_a3d89c52-4062-4638-b30a-5bd71e8ab49e.png',  # arcade in amber lamplight (the index)
    'end': 'hf_20261202_090816_fde7f335-6255-4d6e-9632-b09966471710.png',      # courtyard after sunset
    'end2': 'hf_20261202_085937_fb726f0f-7fa1-44e2-b173-66da9aaa7722.png',     # manuscript open on blank pages, reed pen, lamp
    'lens': 'hf_20261202_085937_c4870f4f-76b3-4b42-a081-a3e70417a85d.png',     # brass magnifier on plain black
    'paper': 'hf_20261130_083540_cc2b9b19-f5bc-46d3-bfe4-8e0d2d2a216d.png',    # handmade deckled paper on green linen
}
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
get = lambda k: Image.open(io.BytesIO(urllib.request.urlopen(CDN + SRC[k]).read())).convert('RGB')
fit = lambda im, w=900: im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)

for k in ('bg', 'arch', 'cover', 'bgplain', 'end', 'end2'):
    fit(get(k)).save(os.path.join(out, k + '.webp'), quality=82)

# the magnifier: brass and wood kept, background and glass transparent
raw = get('lens'); a = np.asarray(raw).astype(float); H, W, _ = a.shape
mask = nd.binary_opening((a.max(2) - a.min(2) > 18) | (a.max(2) > 74), iterations=2)
lab, n = nd.label(mask); sizes = nd.sum(mask, lab, range(1, n + 1)); mask = np.isin(lab, np.argsort(sizes)[::-1][:2] + 1)
cx, cy, R = 707.1, 709.75, 362          # the glass, measured on this image
yy, xx = np.mgrid[:H, :W]; disk = (xx - cx) ** 2 + (yy - cy) ** 2 <= R * R
sil = nd.binary_opening(nd.binary_fill_holes(nd.binary_closing(mask, iterations=12) | disk) & ~disk, iterations=3)
lens = raw.convert('RGBA'); lens.putalpha(Image.fromarray((sil * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.6)))
x0, y0, x1, y1 = lens.getbbox(); x0, y0 = x0 - 20, y0 - 20; s = max(x1 + 20 - x0, y1 + 20 - y0)
lens.crop((x0, y0, x0 + s, y0 + s)).resize((1024, 1024), Image.LANCZOS).save(os.path.join(out, 'lens.webp'), quality=90)

# the paper: cut from the linen with its deckled edges, warmed slightly toward cream
def warm(im):
    a = np.asarray(im).astype(float); a[..., 0] *= 1.04; a[..., 1] *= 1.02; a[..., 2] *= 0.95
    return Image.fromarray(a.clip(0, 255).astype('uint8'), im.mode)
raw = get('paper'); m = nd.binary_fill_holes(nd.binary_opening(np.asarray(raw).astype(float).mean(2) > 150, iterations=2))
lab, n = nd.label(m); m = lab == (nd.sum(m, lab, range(1, n + 1)).argmax() + 1)
cut = raw.convert('RGBA'); cut.putalpha(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2)))
bb = cut.getbbox(); cut = cut.crop(bb)
paper = warm(cut.convert('RGB')).convert('RGBA'); paper.putalpha(cut.split()[3])
paper.resize((660, 860), Image.LANCZOS).save(os.path.join(out, 'paper.webp'), quality=88, method=6)   # border-image slice 46
fit(warm(raw.crop((bb[0] + 120, bb[1] + 120, bb[2] - 120, bb[3] - 120)))).save(os.path.join(out, 'page.webp'), quality=85)
print('images written to', out)
