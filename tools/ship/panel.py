"""The instrument panel of Deep Sea: glass, gauges, labels."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'akash'))
import math, numpy as np, scene2 as b
from scene import mf
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
F=Path(__file__).resolve().parents[1]/'fonts'; M=3; W=466*M
f=lambda s,n='chakra-petch-latin-700': ImageFont.truetype(str(next(F.glob(n+'-normal.woff*'))),round(s*M))
OR,RED,CY,GR='#ff9f43','#ff5d6c','#5fd0f5','#6fe3a1'
hx=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
yy,xx=np.mgrid[0:W,0:W]/M; rr=np.hypot(xx-233,yy-233); ang=np.degrees(np.arctan2(yy-233,xx-233))%360
def L(): m=Image.new('L',(W,W)); return m,ImageDraw.Draw(m)
def rnd_(m,r): a=np.array(m.filter(ImageFilter.GaussianBlur(r*M)),float); return Image.fromarray(((a-127.5)*M*1.6+127.5).clip(0,255).astype('u1'))          # rounds the corners of any shape
def shapes():
    inside=rr<206; out=[]
    for c in (inside&(yy>302)&(yy<404)&(xx<157+np.clip(yy-380,0,30)*.9), inside&(yy>302)&(yy<404)&(xx>309-np.clip(yy-380,0,30)*.9), (yy>302)&(yy<396)&(xx>167)&(xx<299)&((yy<372)|(abs(xx-233)<66-np.clip(yy-372,0,40)*.9))): out.append(rnd_(Image.fromarray((c*255).astype('u1')),4))
    return out
SH=shapes()
def glass(im,m,tint,dim):
    e=np.array(m,float)/255; inner=np.array(m.filter(ImageFilter.GaussianBlur(1.3*M)),float)/255; edge=(e*(1-inner)*2.6).clip(0,1); a=np.array(im,float)
    if dim: return Image.fromarray((a+hx(tint)*(edge*.62)[...,None]).clip(0,255).astype('u1'))
    bl=np.array(im.filter(ImageFilter.GaussianBlur(7*M)),float); g=((yy-302)/100).clip(0,1)[...,None]; body=bl*.42+np.array([10,30,46])*.62+np.array([34,60,78])*(1-g)*.55; a=a*(1-e[...,None])+body*e[...,None]; top=np.exp(-((yy-304)/1.6)**2)*e*.35
    return Image.fromarray((a+hx(tint)*(edge*(.75-.35*g[...,0]))[...,None]+255*top[...,None]*.5).clip(0,255).astype('u1'))
def grad(m,c0,c1): t=((xx-60)/340).clip(0,1)[...,None]; return Image.fromarray((hx(c0)*(1-t)+hx(c1)*t).astype('u1')),m
def arc(a0,a1,k,c0,c1,dim,n=20):
    """One gauge as a picture of its own; k = None: the empty one."""
    t=((ang-a0)/(a1-a0)); on=(t>=0)&(t<=1); seg=(t*n)%1; ring=np.clip(5.2-abs(rr-219.5),0,1)*on*((seg>.10)&(seg<.90)); out=np.zeros((W,W,4))
    if k is None: out[...,:3]=hx('#33485a' if not dim else '#1d2730'); out[...,3]=ring*190; return Image.fromarray(out.astype('u1'),'RGBA')
    lit=np.floor(t*n)<k; u=t.clip(0,1)[...,None]; out[...,:3]=hx(c0)*(1-u)+hx(c1)*u; gl=0 if dim else np.exp(-((rr-219.5)/8)**2)*on*lit*.30; out[...,3]=np.maximum(ring*lit*(1 if not dim else .8),gl)*255; return Image.fromarray(out.astype('u1'),'RGBA')
def base(pic,dim=False,night=False):
    """Ship, glass, labels and icons: all that never changes."""
    up=lambda q:q.resize((W,W),Image.LANCZOS).transform((W,W),Image.AFFINE,(1,0,0,0,1,12*M)); R=Path(__file__).resolve().parent/'render'
    if dim: d0=np.array(up(Image.open(R/'dim.webp').convert('RGBA')).transform((W,W),Image.AFFINE,(1,0,10*M,0,1,0)),float); im=Image.fromarray((((d0[...,:3]/255)**.88*1.12).clip(0,1)*d0[...,3:]).astype('u1'))
    else:
        a=np.array(up(Image.open(R/f'{pic}.jpg').convert('RGB')),float)*dict(night=.9,dawn=1.75,dusk=1.8).get(pic,1); a=255*np.tanh(a/255) if pic in ('dawn','dusk') else a; a[453*M:]=a[453*M-1-np.arange(W-453*M)]; a*=(1-.55*np.clip((yy-255)/70,0,1))[...,None]
        a*=(1-.42*np.exp(-(np.clip(abs(xx-162)-112,0,None)/16)**2-(np.clip(abs(yy-252)-26,0,None)/13)**2))[...,None]; im=Image.fromarray(a.astype('u1'))
    for m,c in zip(SH,('#ff963c','#ff5468','#50bef5') if dim else ('#8fb9d3',)*3): im=glass(im,m,c,dim)
    for q in (arc(171,117,None,0,0,dim),arc(9,63,None,0,0,dim)): im.paste(q,(0,0),q)
    d=ImageDraw.Draw(im); g='#b7cfdd' if not dim else '#8e9ba6'; T=lambda x,y,s,z,c,an='mm': d.text((x*M,y*M),s,font=f(z),fill=c,anchor=an); w='#ffffff' if not dim else '#e9edf0'
    def ic(k,x,y,s,c): im.paste(Image.new('RGB',(s*M,s*M),c),(int((x-s/2)*M),int((y-s/2)*M)),b.icons(k,s).resize((s*M,s*M)))
    [d.ellipse(((CO-7)*M,(y-7)*M,(CO+7)*M,(y+7)*M),fill='#ffffff') for y in (236,268)]
    d.rounded_rectangle((304*M,218*M,306.4*M,288*M),2*M,fill=OR); T(318,280,'WEEK',13,g,'lm')
    for x,s,c in ((109,'STEPS',OR),(357,'HEART',RED)):
        bx=((x-31)*M,309.5*M,(x+31)*M,326.5*M); d.rounded_rectangle(bx,5*M,**(dict(outline=c,width=M) if dim else dict(fill=c))); T(x,318,s,12.5,c if dim else '#07202f')
    d.line((84*M,364*M,154*M,364*M),fill='#4d6b80' if not dim else '#27323b',width=M); ic('flame',101,381,17,OR); ic('spo2',319,381,16,CY); ic('bolt',206,417,19,GR); T(198,384,'UV',13,g)
    for x,y,s,c,u in ((183,362,5,RED,1),(236,362,5,CY,0),(181,441,4.5,'#ffcf6b',1),(246,441,4.5,'#ff8a5c',0)): d.polygon([((x-s)*M,(y+(s if u else -s)*.9)*M),((x+s)*M,(y+(s if u else -s)*.9)*M),(x*M,(y-(s if u else -s)*.9)*M)],fill=c)
    return im
CO=162
