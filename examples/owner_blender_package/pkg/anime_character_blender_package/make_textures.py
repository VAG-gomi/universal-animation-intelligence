from PIL import Image, ImageDraw, ImageFilter
import random, math, os
OUT=os.path.join(os.path.dirname(__file__),'textures'); os.makedirs(OUT,exist_ok=True)
S=1024

# Seamless blue-grey school plaid: broad grey-blue fields, fine white lines, muted red overchecks.
im=Image.new('RGB',(S,S),(105,119,128)); p=im.load()
for y in range(S):
    for x in range(S):
        n=((x*17+y*29)%13)-6
        p[x,y]=(max(0,min(255,105+n)),max(0,min(255,119+n)),max(0,min(255,128+n)))
d=ImageDraw.Draw(im)
# plaid intervals repeat twice across tile; multiple line weights
for k in range(0,S,256):
    d.rectangle((k-3,0,k+3,S),fill=(190,197,195)); d.rectangle((0,k-3,S,k+3),fill=(190,197,195))
    d.rectangle((k+12,0,k+13,S),fill=(224,225,218)); d.rectangle((0,k+12,S,k+13),fill=(224,225,218))
    d.rectangle((k+42,0,k+44,S),fill=(145,157,159)); d.rectangle((0,k+42,S,k+44),fill=(145,157,159))
    d.rectangle((k+74,0,k+77,S),fill=(112,91,91)); d.rectangle((0,k+74,S,k+77),fill=(112,91,91))
    d.rectangle((k+76,0,k+77,S),fill=(178,119,119)); d.rectangle((0,k+76,S,k+77),fill=(178,119,119))
    d.rectangle((k+116,0,k+117,S),fill=(211,216,211)); d.rectangle((0,k+116,S,k+117),fill=(211,216,211))
im.save(os.path.join(OUT,'plaid_bluegrey_red.png'))

# cardigan woven knit texture, subtle warm beige with fine crosshatch
im=Image.new('RGB',(S,S),(216,195,164)); d=ImageDraw.Draw(im)
for y in range(0,S,6):
    for x in range(0,S,6):
        v=random.Random(x*1009+y*917).randint(-5,5)
        col=(max(0,min(255,216+v)),max(0,min(255,195+v)),max(0,min(255,164+v)))
        d.line((x,y,x+3,y+3),fill=col,width=1)
        d.line((x+3,y,x,y+3),fill=(min(255,col[0]+4),min(255,col[1]+4),min(255,col[2]+4)),width=1)
im=im.filter(ImageFilter.GaussianBlur(.25)); im.save(os.path.join(OUT,'cardigan_knit.png'))

# Hair texture: near-black blue base with fine cool sheen streaks; seamless tile
im=Image.new('RGB',(S,S),(24,31,42)); d=ImageDraw.Draw(im)
for x in range(0,S,9):
    val=35+(x*7)%21
    d.line((x,0,x+2,S),fill=(val,val+6,val+14),width=2)
for x in range(4,S,31):
    d.line((x,0,x+1,S),fill=(55,68,83),width=1)
im=im.filter(ImageFilter.GaussianBlur(.7)); im.save(os.path.join(OUT,'hair_blueblack.png'))

# subtle skin texture
im=Image.new('RGB',(S,S),(244,211,198)); d=ImageDraw.Draw(im)
for i in range(22000):
    x=random.randrange(S); y=random.randrange(S); r=random.choice([1,1,2])
    v=random.randrange(-3,4); d.ellipse((x-r,y-r,x+r,y+r),fill=(244+v,211+v,198+v))
im.save(os.path.join(OUT,'skin_soft.png'))

# shoe canvas
im=Image.new('RGB',(S,S),(225,225,218)); d=ImageDraw.Draw(im)
for y in range(0,S,8): d.line((0,y,S,y),fill=(218,219,213),width=1)
for x in range(0,S,8): d.line((x,0,x,S),fill=(232,232,225),width=1)
im.save(os.path.join(OUT,'trainer_canvas.png'))

# cardigan ribbing texture
im=Image.new('RGB',(S,S),(197,174,145)); d=ImageDraw.Draw(im)
for x in range(0,S,5): d.line((x,0,x,S),fill=(211,190,160),width=2)
im.save(os.path.join(OUT,'rib_knit.png'))
print('Wrote textures to',OUT)
