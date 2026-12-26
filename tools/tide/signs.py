"""The icons of Tide, on a field of 24 by 24."""
import math, numpy as np
from PIL import Image,ImageDraw,ImageChops
def sign(n,z,c,level=.67):
    K=40; m=Image.new('L',(24*K,24*K)); d=ImageDraw.Draw(m); R=lambda *q:[v*K for v in q]
    if n=='heart':
        p=[(12+11*math.sin(t)**3,12-10*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/16) for t in np.linspace(0,6.283,200)]; d.polygon([(a*K,b*K) for a,b in p],fill=255); w=[(x,12.4+1.5*math.sin(x*.85)) for x in np.linspace(0,24,90)]; d.line([(a*K,b*K) for a,b in w],fill=0,width=int(2*K),joint='curve')
    elif n=='foot':   # a bare foot in the sand
        d.ellipse(R(6.6,7.4,16.2,16.6),fill=255); d.ellipse(R(8.6,13.4,15.6,23.6),fill=255); d.polygon([(a*K,b*K) for a,b in ((7,12),(8.7,18.5),(15.5,18.5),(15.9,12))],fill=255)
        for x,y,q in ((7.6,4.2,2.3),(11.3,2.9,1.75),(14.4,4.1,1.5),(16.6,6.3,1.35),(18,8.9,1.2)): d.ellipse(R(x-q,y-q*1.12,x+q,y+q*1.12),fill=255)
    elif n=='batt':   # a glass with the sea in it
        d.rounded_rectangle(R(4.6,3.4,19.4,23.4),4.4*K,fill=255); d.rounded_rectangle(R(6.8,5.6,17.2,21.2),2.6*K,fill=0); d.rounded_rectangle(R(8.6,.6,15.4,3),1*K,fill=255); f=Image.new('L',m.size); ImageDraw.Draw(f).rounded_rectangle(R(8.2,7,15.8,19.8),1.6*K,fill=255); q=Image.new('L',m.size); y=19.8-12.8*level; ImageDraw.Draw(q).polygon([(x*K,(y+.9*math.sin(x*.95))*K) for x in np.linspace(0,24,80)]+R(24)*0+[(24*K,24*K),(0,24*K)],fill=255); m=ImageChops.lighter(m,ImageChops.multiply(f,q))
    elif n=='up' or n=='down': s=1 if n=='up' else -1; d.polygon([(a*K,(12+s*(b-12))*K) for a,b in ((12,3),(21.5,14),(2.5,14))],fill=255); [d.line([(x*K,(12+s*(18.6-12)+1.5*math.sin(x*.9))*K) for x in np.linspace(2.5,21.5,60)],fill=255,width=int(2.4*K))]
    m=m.resize((z,z),Image.LANCZOS); o=Image.new('RGBA',(z,z),c); o.putalpha(m); return o
