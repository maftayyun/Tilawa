"""Tilawa's icons: three candidate styles for Dr. Ayman to choose from (graphics session, 6 Dec 2026).

Each set draws the same icons as inline SVG on a 24-unit grid: play, stop, mic, check, lock, next, prev.
No gradients or ids, so many copies on one page never clash and dark mode keeps them.
`app_svg(style)` draws the 512 px app icon; `lens` is the site's own brass magnifier (assets/lens.webp).

    brass  engraved brass: a dark outline, a brass body, a light edge and an engraved inner line
    geo    Islamic geometric: each glyph inside an eight-pointed star of two squares
    line   simple modern: thin rounded lines in the current colour

Nothing here is red: red stays the focus letter's alone.
"""

DARK, MID, LIGHT = '#5A3D10', '#B8862E', '#F3D58A'
GOLD = '#B08A35'


def _svg(body, size, extra=''):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" aria-hidden="true"{extra}>{body}</svg>')


def _brass_stroke(d, w=2.6, body=MID):
    """A brass line: dark rim, brass body, light edge."""
    return (f'<path d="{d}" fill="none" stroke="{DARK}" stroke-width="{w + 1.6}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{body}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{LIGHT}" stroke-width="{w * .3:.2f}" stroke-linecap="round" stroke-linejoin="round" transform="translate(-.35 -.35)" opacity=".85"/>')


def _brass_shape(d, inner, fill=MID):
    """A brass solid: dark rim, brass body, an engraved line inside."""
    return (f'<path d="{d}" fill="{fill}" stroke="{DARK}" stroke-width="1.4" stroke-linejoin="round"/>'
            f'<path d="{inner}" fill="none" stroke="{DARK}" stroke-width=".7" stroke-linejoin="round" opacity=".55"/>'
            f'<path d="{inner}" fill="none" stroke="{LIGHT}" stroke-width=".5" stroke-linejoin="round" transform="translate(-.45 -.45)" opacity=".8"/>')


BRASS = {
    'play': _brass_shape('M7.5 4.6v14.8l12-7.4z', 'M9.6 8.4v7.2l5.9-3.6z'),
    'stop': _brass_shape('M5.5 7.5a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-9a2 2 0 0 1-2-2z', 'M8.2 8.2h7.6v7.6h-7.6z'),
    'mic': (_brass_shape('M9 6a3 3 0 0 1 6 0v5a3 3 0 0 1-6 0z', 'M10.2 6.5h3.6M10.2 8.5h3.6M10.2 10.5h3.6', '#E2B45A')
            + _brass_stroke('M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5v3.2M9 20.7h6', 1.6, '#E2B45A')),
    'check': _brass_stroke('M5 12.6l4.4 4.4L19 7.2', 2.6),
    'lock': (_brass_stroke('M8 10.5V8a4 4 0 0 1 8 0v2.5', 1.8)
             + _brass_shape('M5.5 11.5a1.5 1.5 0 0 1 1.5-1.5h10a1.5 1.5 0 0 1 1.5 1.5v7a1.5 1.5 0 0 1-1.5 1.5h-10a1.5 1.5 0 0 1-1.5-1.5z',
                            'M12 13.6v3')),
    'next': _brass_stroke('M19 12H5.5M10.5 7l-5 5 5 5', 2.2),   # the page runs right to left: «next» points left
    'prev': _brass_stroke('M5 12h13.5M13.5 7l5 5-5 5', 2.2),
}

STAR = (f'<path d="M5 5h14v14H5z" fill="none" stroke="{GOLD}" stroke-width="1.1" stroke-linejoin="round"/>'
        f'<path d="M12 2.1L21.9 12 12 21.9 2.1 12z" fill="none" stroke="{GOLD}" stroke-width="1.1" stroke-linejoin="round"/>')


def _geo(glyph):
    return STAR + glyph


GEO = {
    'play': _geo('<path d="M10 8.6v6.8l5.6-3.4z" fill="currentColor" stroke="currentColor" stroke-width=".8" stroke-linejoin="round"/>'),
    'stop': _geo('<rect x="9.4" y="9.4" width="5.2" height="5.2" rx=".8" fill="currentColor"/>'),
    'mic': _geo('<g fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"><rect x="10.6" y="7.4" width="2.8" height="5.6" rx="1.4"/>'
                '<path d="M9 11.4a3 3 0 0 0 6 0M12 14.4v1.8"/></g>'),
    'check': _geo('<path d="M8.6 12.2l2.4 2.4 4.4-4.6" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'),
    'lock': _geo('<g fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"><path d="M10.2 11.4v-1.2a1.8 1.8 0 0 1 3.6 0v1.2"/>'
                 '<rect x="9.2" y="11.4" width="5.6" height="4.2" rx=".8" fill="currentColor"/></g>'),
    'next': _geo('<path d="M15.4 12H8.8M11.4 9.4L8.8 12l2.6 2.6" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'),
    'prev': _geo('<path d="M8.6 12h6.6M12.6 9.4l2.6 2.6-2.6 2.6" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'),
}


def _line(d, w=1.7):
    return f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


LINE = {
    'play': _line('M8.5 6.2v11.6a1 1 0 0 0 1.5.86l9.3-5.8a1 1 0 0 0 0-1.72L10 5.34a1 1 0 0 0-1.5.86z'),
    'stop': _line('M7 8.5A1.5 1.5 0 0 1 8.5 7h7A1.5 1.5 0 0 1 17 8.5v7a1.5 1.5 0 0 1-1.5 1.5h-7A1.5 1.5 0 0 1 7 15.5z'),
    'mic': _line('M9.5 6a2.5 2.5 0 0 1 5 0v5a2.5 2.5 0 0 1-5 0zM6 11a6 6 0 0 0 12 0M12 17v3.5', 1.5),
    'check': _line('M5.5 12.5l4 4L18.5 7.5', 1.9),
    'lock': _line('M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5M6.5 10.5h11v9h-11zM12 14v2', 1.5),
    'next': _line('M18.5 12h-13M10 7.5L5.5 12l4.5 4.5', 1.7),
    'prev': _line('M5.5 12h13M14 7.5l4.5 4.5-4.5 4.5', 1.7),
}

# today's icons, for the side-by-side
NOW = {
    'play': '<path d="M8 5v14l11-7z" fill="currentColor"/>',
    'stop': '<rect x="6" y="6" width="12" height="12" rx="2" fill="currentColor"/>',
    'mic': '<g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></g>',
}

SETS = {'brass': BRASS, 'geo': GEO, 'line': LINE}
NAMES = {'brass': 'نحاس منقوش', 'geo': 'هندسي إسلامي', 'line': 'بسيط حديث'}
SIZES = {'play': 24, 'stop': 20, 'mic': 34}   # today's sizes in lesson.js


def svg(style, name, size=None):
    return _svg(SETS[style][name], size or SIZES.get(name, 24))


def app_svg(style, lens_uri):
    """The 512 px app icon: the site's dark olive, the brass magnifier, and the style's frame."""
    bg = '<rect width="512" height="512" fill="#2E2A1A"/>'
    lens = f'<image href="{lens_uri}" x="96" y="96" width="320" height="320" preserveAspectRatio="xMidYMid meet"/>'
    if style == 'brass':
        ticks = ''.join(f'<line x1="256" y1="40" x2="256" y2="{58 if k % 3 else 66}" stroke="{DARK}" stroke-width="4" transform="rotate({k * 10} 256 256)"/>' for k in range(36))
        frame = (f'<circle cx="256" cy="256" r="214" fill="none" stroke="{DARK}" stroke-width="34"/>'
                 f'<circle cx="256" cy="256" r="214" fill="none" stroke="{MID}" stroke-width="26"/>'
                 f'<circle cx="254" cy="254" r="224" fill="none" stroke="{LIGHT}" stroke-width="3" opacity=".8"/>' + ticks
                 + f'<circle cx="256" cy="256" r="196" fill="none" stroke="{DARK}" stroke-width="3" opacity=".7"/>')
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">{bg}{frame}{lens}</svg>'
    if style == 'geo':
        sq = lambda r, w, c: (f'<rect x="{256 - r}" y="{256 - r}" width="{2 * r}" height="{2 * r}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>'
                              f'<rect x="{256 - r}" y="{256 - r}" width="{2 * r}" height="{2 * r}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" transform="rotate(45 256 256)"/>')
        frame = sq(170, 12, '#D9A441') + sq(152, 4, '#8A6416')
        small = lens.replace('x="96" y="96" width="320" height="320"', 'x="151" y="151" width="210" height="210"')
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">{bg}{frame}{small}</svg>'
    # line: no picture, a gold magnifier drawn in lines
    glyph = ('<g fill="none" stroke="#D9A441" stroke-width="26" stroke-linecap="round">'
             '<circle cx="226" cy="226" r="112"/><path d="M308 308l100 100"/></g>'
             '<circle cx="226" cy="226" r="72" fill="#F6EAD0" opacity=".18"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">{bg}{glyph}</svg>'

# sizes in the lesson buttons per style (the star needs room to read)
SIZE = {'brass': {'play': 28, 'stop': 24, 'mic': 40},
        'geo': {'play': 34, 'stop': 30, 'mic': 48},
        'line': {'play': 26, 'stop': 22, 'mic': 36}}


def app_png(size):
    """The app icon in style C, drawn with PIL at 4x and scaled down: the same shapes as app_svg('line')."""
    from PIL import Image, ImageDraw
    k = 4 * size / 512
    im = Image.new('RGB', (4 * size, 4 * size), (46, 42, 26))
    d = ImageDraw.Draw(im, 'RGBA')
    c, r, w = 226 * k, 112 * k, 26 * k
    d.ellipse((c - 72 * k, c - 72 * k, c + 72 * k, c + 72 * k), fill=(246, 234, 208, 46))
    d.ellipse((c - r - w / 2, c - r - w / 2, c + r + w / 2, c + r + w / 2), outline=(217, 164, 65, 255), width=round(w))
    d.line((308 * k, 308 * k, 408 * k, 408 * k), fill=(217, 164, 65, 255), width=round(w))
    e = w / 2
    d.ellipse((408 * k - e, 408 * k - e, 408 * k + e, 408 * k + e), fill=(217, 164, 65, 255))
    return im.resize((size, size), Image.LANCZOS).convert('RGB')
