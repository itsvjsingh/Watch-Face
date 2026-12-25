"""Sun, moon and weather as solid things: 29 pictures in the watch's own weather order. The clouds are cut from a photo, the Moon is the real one (render/, see CREDITS.md). S = side of the picture; the ball is 2/3 of it."""
import math, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
H=Path(__file__).resolve().parent / 'render'; S=420
Y,X=np.mgrid[0:S,0:S]+.5
def noise(cell,o=5,seed=1,g=.55):
    r=np.random.default_rng(seed); t=np.zeros((S,S)); a=1; k=0
    for _ in range(o): n=max(3,int(S/cell)+3); t+=a*np.asarray(Image.fromarray(r.random((n,n)).astype('float32')).resize((S,S),Image.BICUBIC)); k+=a; a*=g; cell=max(1.2,cell/2)
    return t/k
sm=lambda q:np.clip(q,0,1)**2*(3-2*np.clip(q,0,1)); C=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
def ball(cx,cy,R): x,y=(X-cx)/R,(Y-cy)/R; q=np.hypot(x,y); z=np.sqrt(np.clip(1-q*q,0,1)); return x,y,q,z,np.clip((1-q)*R/1.2+.5,0,1)
def rgba(c,a): return Image.fromarray(np.dstack([c.clip(0,255),(a*255).clip(0,255)]).astype('u1'),'RGBA')
def sun(cx=S/2,cy=S/2,R=S/3,glow=1):
    x,y,q,z,m=ball(cx,cy,R); n=.55*noise(46,5,3)+.45*noise(14,4,8); t=sm(z*1.05); c=C('#e0560a')*(1-t)[...,None]+C('#ffc21f')*t[...,None]; k=sm((z-.45)/.6+(n-.5)*1.1)[...,None]; c=c*(1-k*.55)+C('#ffe37a')*k*.55; c*=(.90+.36*(n-.35))[...,None]
    hl=np.exp(-((x-.30)**2+(y+.38)**2)/.055)+.45*np.exp(-((x-.30)**2+(y+.38)**2)/.32); c=c*(1-np.clip(hl,0,1)[...,None]*.85)+C('#fffbe6')*np.clip(hl,0,1)[...,None]*.85
    g=np.exp(-np.clip(q-1,0,None)*5.2)*.62*glow; g=g*np.clip((S/2-np.maximum(abs(X-S/2),abs(Y-S/2)))/(S*.10),0,1); a=np.maximum(m,g); o=c*m[...,None]+C('#ff9a1f')*(1-m)[...,None]; return rgba(o,a)
_B=None
def moon(cx=S/2,cy=S/2,R=S/3,phase=.56):
    """The real Moon (USGS / Clementine map on a sphere), lit for its phase: 0 new, .5 full, 1 new."""
    global _B
    if _B is None: c=np.array(Image.open(H/'moon.png'),float); _B=c[...,:3],np.array(Image.open(H/'moon_relief.png'),float)/127.5-1,c[...,3]/255
    c,b,al=_B; n=c.shape[0]; y,x=np.mgrid[0:n,0:n]+.5; x,y=(x-n/2)/(n/2-2),-(y-n/2)/(n/2-2); z=np.sqrt(np.clip(1-x*x-y*y,0,1)); lat=np.arcsin(np.clip(y,-1,1)); lon=np.arctan2(x,z)
    E=np.dstack([np.cos(lon),0*lon,-np.sin(lon)]); N=np.dstack([-np.sin(lat)*np.sin(lon),np.cos(lat),-np.sin(lat)*np.cos(lon)]); a=2*np.pi*phase; L=np.array([np.sin(a),.12,-np.cos(a)]); L/=np.linalg.norm(L)
    v=np.dstack([x,y,z])*b[...,2:]+(E*b[...,:1]+N*b[...,1:2])*1.3; v/=np.maximum(np.linalg.norm(v,axis=2,keepdims=True),1e-6); d=np.clip(v@L,0,1)**.55*(1+.75*abs(math.cos(math.pi*phase))**1.2)
    t=np.clip((c/255-.24)/.52,0,1.15)**1.2*255*(d*1.18+.075)[...,None]*np.array([1,.98,.94]); i=rgba(t,al).resize((round(2*R),)*2,Image.LANCZOS)
    q=np.hypot(X-cx,Y-cy)/R; g=np.exp(-np.clip(q-1,0,None)*6)*.34*(.25+.75*math.sin(math.pi*phase)**2)*np.clip((S/2-np.maximum(abs(X-S/2),abs(Y-S/2)))/(S*.10),0,1); g[q<.99]=0; o=rgba(np.full((S,S,3),[196,212,240.]),g); o.alpha_composite(i,(round(cx-R),round(cy-R))); return o
def put(o,i): o.alpha_composite(i); return o
def cloud(k,w,cx,cy,n=0):
    """A real cloud, cut from a sky photo (cut.py)."""
    i=Image.open(H/f'k{n}.png').convert('RGBA'); a=np.array(i,float); a[...,3]=255*sm((a[...,3]/255-.30)/.62); u=np.linspace(0,1,a.shape[0])[:,None]; l=a[...,:3].mean(2)/255; l=l*(1-.30*sm((u-.35)/.65))
    lo,hi=dict(white=('#7d8ea3','#ffffff'),dark=('#2f3946','#a9b5c2'),night=('#2c3b55','#c3d2ea'))[k]; t=sm((l-.42)/.55)[...,None]; a[...,:3]=C(lo)*(1-t)+C(hi)*t; i=Image.fromarray(a.clip(0,255).astype('u1'),'RGBA'); i=i.crop(i.getbbox()); s=w*S/i.width; i=i.resize((round(i.width*s),round(i.height*s)),Image.LANCZOS)
    o=Image.new('RGBA',(S,S)); sh=Image.new('RGBA',i.size,(5,12,24,0)); sh.putalpha(i.split()[3].point(lambda v:int(v*.30))); p=(round(cx*S-i.width/2),round(cy*S-i.height/2)); o.paste(sh,(p[0],p[1]+7)); o=o.filter(ImageFilter.GaussianBlur(10)); o.alpha_composite(i,(max(0,p[0]),max(0,p[1]))); return o
def drops(n,s,kind='rain'):
    """Rain as fine slanting streaks, snow as soft flakes out of focus."""
    r=np.random.default_rng(n*7+(kind=='snow')); o=Image.new('RGBA',(S,S)); d=ImageDraw.Draw(o)
    for i in range(n):
        x=.20+.62*(i+.5+r.uniform(-.3,.3))/n; y=.60+.30*((i*.618)%1)
        if kind=='rain':
            L=s*r.uniform(.8,1.2)
            for j in range(10): t=j/10; d.line(((x*S-L*.28*t),(y*S+L*t),(x*S-L*.28*(t+.1)),(y*S+L*(t+.1))),fill=(176,222,255,int(60+195*t)),width=max(6,round(9*(.55+.45*t))))
        else: q=s*r.uniform(.7,1.25); d.ellipse((x*S-q,y*S-q,x*S+q,y*S+q),fill=(248,252,255,255))
    return o.filter(ImageFilter.GaussianBlur(1.2 if kind=='rain' else 2.6))
def bolt():
    r=np.random.default_rng(5); o=Image.new('RGBA',(S,S)); d=ImageDraw.Draw(o)
    def run(x,y,x1,y1,w,k=9):
        p=[(x+(x1-x)*t+(r.uniform(-.035,.035) if 0<t<1 else 0),y+(y1-y)*t) for t in np.linspace(0,1,k)]
        for i in range(k-1): d.line([(a*S,b*S) for a,b in p[i:i+2]],fill='#fffbe0',width=max(4,round(w*(1-.6*i/k))))
        return p
    p=run(.56,.50,.45,.97,15); run(*p[3],.68,.80,8,6); run(*p[5],.30,.86,7,5); g=o.filter(ImageFilter.GaussianBlur(15)); a=np.array(g,float); a[...,:3]=[255,196,70]; a[...,3]=np.clip(a[...,3]*2.4,0,235); return Image.alpha_composite(Image.fromarray(a.astype('u1'),'RGBA'),o)
def fog():
    o=Image.new('RGBA',(S,S)); i=cloud('white',.98,.5,.5,1); i=i.crop(i.getbbox())
    for x,y,w,h,a in ((.52,.60,.92,.20,.85),(.44,.76,.80,.17,.75),(.56,.90,.70,.13,.6)): k=i.resize((round(w*S),round(h*S)),Image.LANCZOS).filter(ImageFilter.GaussianBlur(5)); k.putalpha(k.split()[3].point(lambda v:int(v*a))); o.alpha_composite(k,(round(x*S-w*S/2),round(y*S-h*S/2)))
    return o
def make(i,phase=.56):
    e=Image.new('RGBA',(S,S)); day=lambda: sun(S*.63,S*.34,S*.235,.8); night=lambda: moon(S*.63,S*.34,S*.235,phase); c=lambda k='white',y=.38: cloud(k,.92,.5,y)
    if i==3: return sun()
    if i==28: return moon(phase=phase)
    if i==0: return put(put(e,day()),cloud('white',.86,.45,.62))
    if i==26: return put(put(e,night()),cloud('night',.86,.45,.62))
    if i==1: return put(put(put(e,day()),drops(5,54)),cloud('white',.80,.45,.50))
    if i==27: return put(put(put(e,night()),drops(5,54)),cloud('night',.80,.45,.50))
    if i==2: return put(put(put(e,day()),drops(6,11,'snow')),cloud('white',.80,.45,.50))
    if i in (4,25): return put(put(e,cloud('dark',.80,.60,.38,1)),cloud('white',.84,.45,.60))
    if i in (5,): return put(drops(5,54),c())
    if i==7: return put(drops(7,62),c())
    if i in (10,18,21,24): return put(drops(10,74),c('dark'))
    if i==6: return put(drops(6,11,'snow'),c())
    if i in (8,9,16): return put(drops(9 if i==8 else 12,12,'snow'),c('white' if i==8 else 'dark'))
    if i==12: return put(put(drops(4,58),drops(5,11,'snow')),c('dark'))
    if i in (15,20): return put(put(drops(6,60),bolt()),c('dark'))
    if i==19: return put(put(drops(6,62),drops(5,9,'snow')),c('dark'))
    if i in (13,14): return put(put(e,cloud('white',.74,.5,.32)),fog())
    if i in (11,17,22,23): return put(sun(S*.5,S*.38,S*.25,.7),fog())
    return c()
