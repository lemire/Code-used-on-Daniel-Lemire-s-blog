# Feature image, 1200x630. The twentyfifteen header keeps the center 825x510.
# No words: the title is set by WordPress. One loop crossing a page, nothing else.
from PIL import Image, ImageDraw

W, H = 1200, 630
CREAM = (255, 247, 239)
PAGE = (243, 224, 208)
NEXT = (228, 240, 238)
INK = (28, 36, 48)
ROSE = (225, 29, 72)

im = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(im)

# Keep the motif inside the center crop: x 188..1012, y 60..570.
d.rectangle((210, 70, 990, 315), fill=PAGE)
d.rectangle((210, 315, 990, 560), fill=NEXT)
d.line((170, 315, 1030, 315), fill=INK, width=7)

def pill(box):
    d.rounded_rectangle(box, radius=26, fill=ROSE)

pill((400, 175, 800, 285))
pill((400, 355, 800, 465))
pill((400, 490, 800, 555))

# The branch leaves the lowest instruction, crosses the page, and returns.
x0, y_lo, y_hi = 800, 522, 230
elbow = 900
d.line((x0, y_lo, elbow, y_lo), fill=ROSE, width=8)
d.line((elbow, y_lo, elbow, y_hi), fill=ROSE, width=8)
d.line((elbow, y_hi, x0 + 18, y_hi), fill=ROSE, width=8)
d.polygon([(x0 - 4, y_hi), (x0 + 28, y_hi - 16), (x0 + 28, y_hi + 16)], fill=ROSE)

im.save("cover.jpg", quality=92, subsampling=0)
# The header crop, for a local check. Not uploaded.
im.crop((187, 60, 1012, 570)).save("/tmp/cover-crop.jpg", quality=90)
