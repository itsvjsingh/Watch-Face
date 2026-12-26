"""Orca, turtle and fish for the water of Tide, flamingos and egrets for its sky: solid bodies made of points, swimming, lit from above.
No photo or bought model is used. x runs to the nose, y towards the eye, z up; an animal is one long."""
import math, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.interpolate import PchipInterpolator as P
g=lambda a,b,n:np.linspace(a,b,n); mix=lambda a,b,t:a*(1-t)+b*t; st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def loft(s,top,bot,wid,n=1300,m=900,sq=1.):
    """A body from its outline seen from the side and from above. Returns points and (s, angle, height)."""
    u=g(0,1,n)**1.25; a=g(0,2*math.pi,m); U,A=np.meshgrid(u,a,indexing='ij'); t,b,w=(P(s,q)(U) for q in (top,bot,wid)); c=np.cos(A); z=np.where(c>0,t,-b)*np.sign(c)*abs(c)**sq; return np.stack([1-U,w*np.sin(A),z],-1),U,A
def blade(root,tip,chord0,chord1,sweep,thick,up,n=420,m=260,bend=0.):
    """A fin: from root to tip, wide at the root, leaning back; up = the way its thin side faces."""
    v,c=np.meshgrid(g(0,1,n),g(0,2*math.pi,m),indexing='ij'); root,tip,up=(np.array(q,float) for q in (root,tip,up)); up/=np.linalg.norm(up); ch=(chord0+(chord1-chord0)*v)*np.sqrt(np.clip(1-v**5,0,1)); q=(np.cos(c)+1)/2; prof=np.sin(c)*np.sqrt(q+.02)*thick*(1-.75*v); return root+(tip-root)*v[...,None]+np.array([-1.,0,0])*(ch*(1-q)+sweep*v**2)[...,None]+up*(prof+bend*v**2)[...,None],v,q
def normals(p):
    a=np.gradient(p,axis=0); b=np.gradient(p,axis=1); n=np.cross(a,b); return n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-12)
def rot(p,ax,an):
    c,s=math.cos(an),math.sin(an); i,j=[(1,2),(2,0),(0,1)][ax]; q=p.copy(); q[...,i]=p[...,i]*c-p[...,j]*s; q[...,j]=p[...,i]*s+p[...,j]*c; return q
def orca(t):
    s=[0,.012,.04,.09,.16,.26,.38,.5,.62,.75,.86,.94,1]; body,U,A=loft(s,[0,.020,.036,.058,.082,.102,.112,.106,.086,.056,.031,.017,.011],[-0.0,-.016,-.030,-.048,-.068,-.090,-.104,-.098,-.076,-.046,-.025,-.015,-.011],[0,.020,.036,.056,.078,.098,.106,.096,.073,.043,.021,.011,.008])
    z=body[...,2]; side=np.cos(A); k=.030*np.ones(z.shape); low=st(-.30,-.46,side)
    white=low*st(.60,.55,U)*(1-st(.20,.24,U)*st(.36,.32,U)*st(-.80,-.66,side)); white=np.maximum(white,st(-.05,-.2,side-.9*(U-.60)*3)*st(.50,.54,U)*st(.76,.70,U)*st(-.0,-.12,side-(U-.60)*2.2)); white=np.maximum(white,st(.10,.04,side)*st(.012,.03,U)*st(.17,.12,U)*st(.1,-.1,side))
    e=((U-.150)/.036)**2+((side-.46-(U-.15)*1.6)/.155)**2; white=np.maximum(white,st(1.15,.8,e)); saddle=st(.55,.58,U)*st(.70,.64,U)*st(.38,.7,side)*.34; col=np.repeat((k+white*.80+saddle*.5)[...,None],3,-1); parts=[(body,col)]
    f,v,q=blade((.60,0,.098),(.50,0,.235),.135,.022,.028,.011,(0,1,0)); parts.append((f,np.full(f.shape,.030)))
    for y in (1,-1):
        f,v,q=blade((.755,.060*y,-.055),(.665,.175*y,-.125-.012*math.sin(t+1)),.105,.075,.02,.012,(0,-.5*y,1)); parts.append((f,np.full(f.shape,.030)))
        f,v,q=blade((.055,0,0),(.0,.175*y,0),.095,.018,.045,.008,(0,0,1)); parts.append((f,np.full(f.shape,.034)))
    out=[]
    for p,c in parts: q=p.copy(); b=1-p[...,0]; q[...,2]+=(.004+.055*np.clip(b-.25,0,2)**1.8)*np.sin(t-b*3.6); out.append((q,c))
    return out
def turtle(t):
    r=np.random.default_rng(5); a,b=np.meshgrid(g(0,1,620),g(0,2*math.pi,900),indexing='ij'); rr=np.sin(a*math.pi/2); ex=np.cos(b); w=.292*(1-.20*(-ex)**2*(ex<0)-.10*ex*(ex>0)); parts=[]
    X=.50+rr*ex*np.where(ex>0,.315,.375); Y=rr*np.sin(b)*w; top=np.sqrt(np.clip(1-rr**2.3,0,1))*.135
    c=[(.72,0),(.55,0),(.38,0),(.235,0),(.66,.135),(.50,.155),(.34,.135),(.66,-.135),(.50,-.155),(.34,-.135)]+[(.50+.345*math.cos(q)*(1 if math.cos(q)<0 else .85),.268*math.sin(q)) for q in g(0,2*math.pi,25)[:-1]]; d=np.sort(np.stack([np.hypot(X-i,(Y-j)*1.05) for i,j in c],-1),-1); seam=np.exp(-((d[...,1]-d[...,0])/.011)**2); near=np.argmin(np.stack([np.hypot(X-i,(Y-j)*1.05) for i,j in c],-1),-1); ray=.5+.5*np.sin(np.arctan2(Y-np.array(c)[near][...,1],X-np.array(c)[near][...,0]-.03)*11+near*2.); z=top+.004*(1-seam)*(rr<.985)
    col=np.array([.17,.105,.045])*(.55+.75*ray*st(0,.05,d[...,0]))[...,None]; col=mix(col,np.array([.40,.31,.15]),(seam*.8)[...,None]); parts.append((np.stack([X,Y,z],-1),col)); pl=np.stack([X,Y*.985,-np.sqrt(np.clip(1-rr**4,0,1))*.052],-1); parts.append((pl[:,::-1],np.full(pl.shape,1.)*np.array([.62,.55,.34])))
    def skin(p,seed):
        q=p*52; n=np.stack([np.sin(q[...,0]*1.1+2*np.sin(q[...,1]*.7+seed)),np.sin(q[...,1]*1.3+2*np.sin(q[...,0]*.6))],-1).prod(-1); return mix(np.array([.50,.43,.24]),np.array([.105,.085,.045]),st(-.35,.05,abs(n)*1.-.25)[...,None])
    h,U,A=loft([0,.05,.2,.45,.7,1],[0,.030,.056,.062,.050,.045],[0,-.022,-.040,-.045,-.042,-.040],[0,.024,.044,.054,.044,.046],300,260); h=h*np.array([.27,1,1])+np.array([.735,0,.012]); hc=skin(h*1.4,1); eye=np.hypot((U-.27)*.27,(h[...,2]-.030))<.0085; hc=np.where(eye[...,None],.01,hc); parts.append((h,hc))
    fl=math.sin(t); fl2=math.sin(t-.9)
    for y in (1,-1):
        f,v,q=blade((.745,.17*y,.0),(.60-.05*math.cos(t),(.17+.40*math.cos(.62*fl))*y,.36*math.sin(.75*fl+.12)),.115,.045,.12,.014,(.25*math.cos(t),0,1),420,200,.11*fl2); parts.append((f,skin(f,2)))
        f,v,q=blade((.20,.14*y,-.005),(.045,.235*y,-.01+.03*math.sin(t+2)),.09,.055,.03,.009,(0,0,1)); parts.append((f,skin(f,3)))
    f,v,q=blade((.14,0,0),(.09,0,-.0),.05,.01,.0,.01,(0,0,1),60,60); parts.append((f,skin(f,4))); dz=-.018*math.sin(t-.5); return [(p+np.array([-.02*math.cos(t),0,dz]),c) for p,c in parts]
def fish(t):
    s=[0,.03,.1,.2,.34,.5,.66,.8,.9,1]; body,U,A=loft(s,[0,.040,.088,.128,.150,.142,.105,.055,.026,.024],[0,-.030,-.070,-.108,-.132,-.128,-.094,-.048,-.024,-.024],[0,.016,.036,.052,.060,.055,.040,.022,.010,.004],1000,700); body[...,0]=.18+.82*body[...,0]; c=np.cos(A)
    col=mix(np.array([.56,.62,.64]),np.array([.045,.085,.10]),st(.25,.75,c)[...,None]); col=mix(col,np.array([.62,.50,.16]),(np.exp(-((c-.42)/.10)**2)*.7*st(.18,.3,U))[...,None]); gill=np.exp(-((U-.235-.03*c**2)/.007)**2)*.5*(abs(c)<.8); col=col*(1-gill[...,None]); e=np.hypot((U-.105)*.82,(body[...,2]-.030)); col=np.where((e<.020)[...,None],.75,col); col=np.where((e<.0125)[...,None],.01,col); parts=[(body,col)]
    fc=np.array([.40,.36,.17]); 
    for z in (1,-1): f,v,q=blade((.215,0,.004*z),(.05,0,.165*z),.05,.015,.075,.004,(0,1,0),360,160); parts.append((f,np.full(f.shape,1.)*fc)); f,v,q=blade((.62 if z>0 else .50,0,.100*z),(.48 if z>0 else .40,0,(.215 if z>0 else .19)*z),.30 if z>0 else .20,.03,.05,.004,(0,1,0),300,160); parts.append((f,np.full(f.shape,1.)*fc*.8))
    f,v,q=blade((.745,.052,-.03),(.63,.085,-.075),.05,.012,.02,.003,(0,1,.3),80,50); parts.append((f,np.full(f.shape,1.)*fc)); out=[]
    for p,c_ in parts: q=p.copy(); b=1-p[...,0]; q[...,1]+=(.006+.085*b**2)*np.sin(t-b*4.2); out.append((q,c_))
    return out
def tube(pts,rad,n=260,m=70,flat=1.):
    """A neck, a bill or a leg: a round body along a curve through these points."""
    pts=np.array(pts,float); k=g(0,1,len(pts)); u=g(0,1,n); q=np.stack([P(k,pts[:,i])(u) for i in range(3)],-1); R=P(g(0,1,len(rad)),rad)(u); d=np.gradient(q,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); a=np.cross(d,[0,1.,0]); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(d,a); c=g(0,2*math.pi,m); return q[:,None]+(a[:,None]*np.cos(c)[None,:,None]*flat+b[:,None]*np.sin(c)[None,:,None])*R[:,None,None],np.repeat(u[:,None],m,1),np.repeat(c[None],n,0)
def wing(t,y0,x0,z0,span,chord,side,n=620,m=420):
    """A wing in two halves: the hand follows the arm. Returns points, place along it (0 body, 1 tip) and across it (1 front, 0 back)."""
    v=g(0,1,n); up=.10+.60*math.sin(t); hand=.02+.74*math.sin(t-.75); an=up+(hand-up)*st(.32,.62,v); dv=span/n; y=np.cumsum(np.cos(an))*dv; z=np.cumsum(np.sin(an))*dv; fold=.10*max(0,math.cos(t))*st(.4,1,v); lead=.055*np.sin(np.clip(v/.45,0,1)*math.pi/2)-.17*st(.42,1.,v)**1.3-fold; ch=chord*(.92+.16*np.sin(np.clip(v/.5,0,1)*math.pi)-.20*st(.5,.9,v))*np.sqrt(np.clip(1-st(.72,1.02,v)**1.5,0,1)); c=g(0,2*math.pi,m); q=(np.cos(c)+1)/2
    V,Q=np.meshgrid(v,q,indexing='ij'); fing=1-.16*st(.62,.9,V)*(.5+.5*np.sin(V*95+Q*3))*(1-Q)**2-.035*(.5+.5*np.sin(V*150))*(1-Q)**4; x=x0+lead[:,None]-ch[:,None]*(1-Q)*fing; th=np.sin(c)[None]*np.sqrt(Q+.01)*.013*(1-.8*V)+.028*np.sin(Q*math.pi)*(1-.6*V); w=np.stack([x,side*(y0+y[:,None]-np.sin(an)[:,None]*th),z0+z[:,None]+np.cos(an)[:,None]*th],-1); return w,V,Q
def flamingo(t):
    bob=-.018*math.sin(t-.3); pink=np.array([.95,.40,.38]); pale=np.array([1.,.66,.60]); coral=np.array([.95,.13,.12]); dark=np.array([.022,.018,.022]); parts=[]
    b,U,A=loft([0,.06,.2,.42,.65,.85,1],[0,.026,.050,.058,.044,.024,.004],[0,-.028,-.052,-.060,-.044,-.020,-.004],[0,.024,.046,.052,.040,.024,.010],500,300); b=b*np.array([.31,1,1])+np.array([.345,0,0]); parts.append((b,mix(pale,pink,st(.2,1,U)[...,None])))
    n,u,c=tube([(.61,0,.0),(.70,0,-.018),(.79,0,-.016),(.87,0,.004),(.925,0,.012)],[.026,.016,.0125,.0125,.015]); parts.append((n,np.ones(n.shape)*pale))
    h,U,A=loft([0,.2,.5,.8,1],[0,.018,.023,.017,.010],[0,-.018,-.022,-.018,-.011],[0,.015,.019,.015,.010],160,120); h=h*np.array([.062,1,1])+np.array([.905,0,.012]); eye=np.hypot(h[...,0]-.944,h[...,2]-.018)<.0045; parts.append((h,np.where(eye[...,None],.02,np.ones(h.shape)*pale)))
    q,u,c=tube([(.955,0,.008),(.978,0,.004),(.992,0,-.012),(.990,0,-.033)],[.014,.0135,.011,.003],160,60); parts.append((q,mix(np.array([.95,.60,.50]),dark,st(.45,.6,u)[...,None])))
    for y in (.011,-.011): l,u,c=tube([(.385,y,-.012),(.25,y,-.020),(.12,y*1.1,-.022),(.045,y*1.2,-.020),(.0,y*1.5,-.030)],[.0095,.0072,.0092,.0065,.010],240,50); parts.append((l,np.ones(l.shape)*np.array([.90,.22,.24])))
    for side in (1,-1): w,V,Q=wing(t,.030,.585,.022,.56,.205,side); k=st(.50,.42,Q+.10*st(.45,1,V)*-1+.06); k=np.maximum(k,st(.60,.72,V)*st(.93,.80,Q)); c=mix(np.broadcast_to(mix(pink,coral,st(.45,.7,Q)[...,None]),w.shape),dark,k[...,None]); parts.append((w,c))
    return [(p+np.array([0,0,bob]),c) for p,c in parts]
def egret(t):
    bob=-.020*math.sin(t-.3); white=np.array([.93,.94,.92]); parts=[]
    b,U,A=loft([0,.05,.16,.34,.6,.84,1],[0,.030,.050,.056,.042,.020,.006],[0,-.036,-.066,-.062,-.042,-.018,-.006],[0,.026,.044,.048,.038,.022,.014],500,300); b=b*np.array([.40,1,1])+np.array([.33,0,0]); parts.append((b,np.ones(b.shape)*white))
    n,u,c=tube([(.66,0,-.025),(.735,0,-.060),(.755,0,-.022),(.735,0,.020),(.775,0,.036)],[.036,.027,.021,.018,.017]); parts.append((n,np.ones(n.shape)*white))
    h,U,A=loft([0,.2,.5,.8,1],[0,.014,.022,.020,.012],[0,-.014,-.020,-.018,-.012],[0,.013,.018,.016,.010],160,120); h=h*np.array([.085,1,1])+np.array([.755,0,.034]); eye=np.hypot(h[...,0]-.812,h[...,2]-.040)<.0045; parts.append((h,np.where(eye[...,None],.02,np.ones(h.shape)*white)))
    q,u,c=tube([(.832,0,.034),(.88,0,.031),(.925,0,.026)],[.011,.007,.0015],160,50); parts.append((q,np.ones(q.shape)*np.array([.92,.56,.05])))
    for y in (.011,-.011): l,u,c=tube([(.40,y,-.022),(.27,y,-.026),(.14,y,-.026),(.05,y*1.2,-.024),(.0,y*1.6,-.030)],[.0095,.0072,.0088,.0065,.009],240,50); parts.append((l,np.ones(l.shape)*np.array([.035,.032,.03])))
    for side in (1,-1): w,V,Q=wing(t,.026,.655,.024,.60,.245,side); parts.append((w,np.ones(w.shape)*white*(1-.10*(.5+.5*np.sin(V*150))*(1-Q)**2)[...,None]))
    return [(p+np.array([0,0,bob]),c) for p,c in parts]
CAU=None
def over(out,q,x,y):
    H,W=out.shape[:2]; h,w=q.shape[:2]; x0=round(np.clip(x-w/2,0,W-w)); y0=round(np.clip(y-h/2,0,H-h)); o=out[y0:y0+h,x0:x0+w]; a=q[...,3:]; z=a+o[...,3:]*(1-a); o[...,:3]=(q[...,:3]*a+o[...,:3]*o[...,3:]*(1-a))/np.maximum(z,1e-4); o[...,3:]=z
KINDS=dict(fish=(236,82,12,1),turtle=(150,112,16,3),orca=(250,112,16,2),flamingo=(262,112,16,1),egret=(240,112,16,1))   # width, height, pictures, how many beats each stays
LIGHT=dict(d=(1.,(.002,.105,.215)),l=(.50,(.001,.050,.105)),n=(.16,(.0004,.0045,.013)))   # sun up, sun low, night: light, colour of the water
FLOCK=dict(flamingo=[(.50,.42,.0),(.70,.30,1.1),(.30,.60,2.0),(.88,.20,3.2),(.13,.80,4.1)],egret=[(.62,.36,.0),(.82,.24,1.4),(.40,.58,2.6),(.19,.78,3.9)])
def picture(kind,light,f):
    """One moment of an animal as it goes into the face."""
    W,H,n,_=KINDS[kind]; t=2*math.pi*f/n; k,wat=LIGHT[light]
    if kind=='orca': return render(orca(t),205,W,H,-.42,.10,light=k,water=wat,t=t)
    if kind=='turtle': return render(turtle(t),112,W,H,-.42,-.40,light=k,water=wat,t=t,haze=.12)
    if kind in FLOCK:
        out=np.zeros((H,W,4)); make,px=(flamingo,76) if kind=='flamingo' else (egret,70)
        for i,(x,y,ph) in enumerate(FLOCK[kind]): z=px*(1-.05*i); over(out,render(make(t+ph),z,round(z)+14,round(z),-.30,.24,light=1.,water=(.17,.27,.42) if light=='d' else (.10,.055,.075),haze=.07+.03*i,ss=5,air=1 if light=='d' else 2),x*W,y*H+1.5*math.sin(t+ph))
        return out
    r=np.random.default_rng(3); out=np.zeros((H,W,4)); S=sorted([(r.uniform(0,1),30+i%6*35+r.uniform(-9,9),15+(i*37%53)+r.uniform(-4,4),r.uniform(0,6.28)) for i in range(12)])
    for d,x,y,ph in S:
        px=round(30+26*d); q=render(fish(t+ph),px,px+8,round(px*.62)+4,-.30-.15*d,.04,light=k,water=wat,t=t,haze=.42-.32*d,shine=.2,ss=4); over(out,q,x+1.5*math.sin(t+ph),y+1.2*math.sin(t+ph*2))
    return out
def render(parts,px,W,H,yaw,pitch,roll=0.,ss=3,dist=3.6,light=1.,water=(.002,.105,.215),haze=.16,t=0.,shine=.09,air=0):
    """The body as a picture with its own edge: px dots to its length."""
    global CAU
    if CAU is None: import sea; CAU=sea.CA
    w,h=W*ss,H*ss; Z=np.full(w*h,-1e9); C=np.zeros((w*h,3)); wat=np.array(water)
    for p,c in parts:
        n=normals(p); n=n*(1 if ((p-p.reshape(-1,3).mean(0))*n).sum(-1).mean()>0 else -1); q=rot(rot(rot(p-np.array([.5,0,0]),0,roll),2,yaw),0,pitch); m=rot(rot(rot(n,0,roll),2,yaw),0,pitch); eye=np.array([0,dist,0])-q; eye/=np.linalg.norm(eye,axis=-1,keepdims=True); face=(m*eye).sum(-1)>-.02; wn=rot(rot(n,0,roll),2,yaw)
        up=wn[...,2]; wp=rot(rot(p,0,roll),2,yaw); ci,cj=(wp[...,0]*300+wp[...,2]*90+40*math.sin(t)).astype(int)%1024,(wp[...,1]*300+wp[...,2]*60+40*math.cos(t)).astype(int)%1024; ca=np.clip(CAU[cj,ci],0,3.2); dif=np.clip(up*.75+.25,0,1)**1.2*(.50+.62*ca*np.clip(up+.15,0,1)); amb=.30+.16*up; half=eye+np.array([.1,.25,1.]); half/=np.linalg.norm(half,axis=-1,keepdims=True); sp=np.clip((wn*half).sum(-1),0,1)**22*shine*(.4+.6*ca)
        rim=(1-np.clip((m*eye).sum(-1),0,1))**3; L=np.array([.62,.95,1.])*dif[...,None]*1.7+np.array([.06,.34,.50])*amb[...,None]*1.1; k=c*L*light+(sp[...,None]*np.array([.6,.95,1.])+rim[...,None]*np.array([.05,.25,.30])*.5)*light; 
        if air: d=np.array([-.30,.55,.78]); sun=np.clip((wn*d).sum(-1),0,1)[...,None]; L=(np.array([1.,.93,.80])*sun*2.1+np.array([.42,.55,.75])*(.62+.30*up)[...,None]) if air==1 else (np.array([1.,.42,.20])*(sun*.18+np.clip(wn[...,:1],0,1)*.10)+np.array([.20,.13,.20])*.42); k=c*L*light
        hz=np.clip(haze-q[...,1]*.22,0,.95)[...,None]; k=k*(1-hz)+wat*hz
        s=dist/(dist-q[...,1])*px*ss; ix=(w/2+q[...,0]*s).round().astype(int).ravel(); iy=(h/2-q[...,2]*s).round().astype(int).ravel(); ok=face.ravel()&(ix>=0)&(ix<w)&(iy>=0)&(iy<h); i=(iy*w+ix)[ok]; z=q[...,1].ravel()[ok]; k=k.reshape(-1,3)[ok]; o=np.argsort(z,kind='stable'); i,z,k=i[o],z[o],k[o]; keep=z>=Z[i]-1e-3; Z[i[keep]]=z[keep]; C[i[keep]]=k[keep]
    a=(Z>-1e8).reshape(h,w).astype(float); C=C.reshape(h,w,3); a2=gaussian_filter(a,.8); C=gaussian_filter(C*a[...,None],(.8,.8,0))/np.maximum(a2,1e-3)[...,None]; a=a2.reshape(H,ss,W,ss).mean((1,3)); C=(C*a2[...,None]).reshape(H,ss,W,ss,3).mean((1,3))/np.maximum(a,1e-3)[...,None]; C=np.clip(C,0,None); C=C/(C+.75)*1.55; return np.dstack([np.clip(C,0,1)**(1/2.2),np.clip(a,0,1)])
