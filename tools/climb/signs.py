"""The icons of Summit Day, on a field of 24 by 24."""
import math; from PIL import Image,ImageDraw,ImageChops
K=40
def draw(n,z,c,level=.67):
    """A heart with a ridge for its beat, a boot print, an oxygen bottle for the battery, a drop, the sun at a peak."""
    m=Image.new('L',(24*K,24*K)); d=ImageDraw.Draw(m); P=lambda q:[(x*K,y*K) for x,y in q]
    def heart(s,o=0): return P([(12+s*16*math.sin(t)**3/16*10.4/1, 12.3+o-s*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/16*10.0) for t in [i*math.pi/90 for i in range(180)]])
    if n=='heart':
        d.polygon(heart(1),fill=255); d.polygon(heart(.76,-.1),fill=0)
        h=Image.new('L',m.size); ImageDraw.Draw(h).polygon(heart(.76,-.1),fill=255); r=Image.new('L',m.size); q=ImageDraw.Draw(r); q.polygon(P([(0,15.2),(7.2,13.6),(9.6,9.6),(11.4,12.2),(14.2,6.6),(17.2,12.6),(24,14.4),(24,24),(0,24)]),fill=255); m=ImageChops.lighter(m,ImageChops.multiply(h,r))
    elif n=='boot':
        d.ellipse(P([(5.6,.6),(18.4,15.8)])[0]+P([(18.4,15.8)])[0],fill=255); d.rounded_rectangle((7.2*K,14.4*K,16.8*K,23.4*K),3.6*K,fill=255)
        for y,h in ((4.6,1.7),(9.2,1.7)): d.polygon(P([(4,y+1.5),(12,y),(20,y+1.5),(20,y+1.5+h),(12,y+h),(4,y+1.5+h)]),fill=0)
        d.rectangle((0,14.2*K,24*K,16.4*K),fill=0); d.rectangle((0,0,1,1),fill=0); m=m.rotate(-14,Image.BICUBIC)
    elif n=='bottle':
        d.rounded_rectangle((5.6*K,5.8*K,18.4*K,23.6*K),5*K,fill=255); d.rounded_rectangle((8*K,8.2*K,16*K,21.2*K),3.2*K,fill=0); d.rectangle((10.3*K,3.6*K,13.7*K,7*K),fill=255); d.rounded_rectangle((7.4*K,1*K,16.6*K,3.9*K),1.3*K,fill=255); d.rounded_rectangle((16*K,1.6*K,20.2*K,3.4*K),.9*K,fill=255)
        f=Image.new('L',m.size); q=ImageDraw.Draw(f); q.rounded_rectangle((9.7*K,9.8*K,14.3*K,19.6*K),1.6*K,fill=255); q.rectangle((0,0,24*K,(19.6-9.8*level)*K),fill=0); m=ImageChops.lighter(m,f)
    elif n=='drop':   # SpO2: a drop with a snow top in it
        q=[(12+7.6*math.sin(t)*(1 if math.cos(t)<0 else (1-abs(math.cos(t)))**.55), 15.4-(7.6 if math.cos(t)<0 else 14.2)*math.cos(t)) for t in [i*math.pi/90 for i in range(180)]]
        d.polygon(P(q),fill=255); d.polygon(P([(12,10.4),(17,19.4),(7,19.4)]),fill=0); d.polygon(P([(12,13.4),(15,19.4),(9,19.4)]),fill=255)
    elif n in('rise','set'):   # the sun behind a peak, and which way it goes
        d.ellipse(P([(4.6,7.6),(17.6,20.6)])[0]+P([(17.6,20.6)])[0],fill=255); d.polygon(P([(0,24.8),(5.6,15.4),(8.4,18.4),(14.8,9.4),(24.6,24.8)]),fill=0); d.polygon(P([(1.4,23),(5.8,17.6),(8.6,20.8),(14.8,12.4),(22.6,23)]),fill=255)
        u=-1 if n=='rise' else 1; y=4.2; d.polygon(P([(15.6,y-3.2*u),(23.4,y-3.2*u),(19.5,y+3*u)]),fill=255)
    m=m.resize((z,z),Image.LANCZOS); im=Image.new('RGBA',(z,z),c); im.putalpha(m); return im
