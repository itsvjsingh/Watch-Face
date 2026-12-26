"""The sea, half above and half below the water: waves by sums of many, sky and sun mirrored in them, sand and light under them.
No photo is used: every dot is worked out here."""
import numpy as np,math; from scipy.ndimage import gaussian_filter,map_coordinates
W=932; F=W/2/math.tan(math.radians(31))
CALM=.35  # how much of its dim shape the still edge has under the rolling water
def wave(x,slow=6.,k=None):
    """The water's edge on the glass. All but the slow part comes round every 148 dots, the step from digit to digit."""
    q=2*math.pi/148; k=CALM if k is None else k; return k*(slow*np.sin(x/118+1.2)+4.6*np.sin(q*x+.4)+1.3*np.sin(2*q*x+1.6)+.35*np.sin(5*q*x+2))
LOOP=3.  # seconds after which the sea comes round again
def ocean(n=1024,L=64.,wind=5.2,seed=3,amp=.115,t=0.):
    """Heights and slopes; most of the waves run towards the glass and to the right, as its edge does."""
    r=np.random.default_rng(seed); k=np.fft.fftfreq(n,L/n)*2*math.pi; kx,ky=np.meshgrid(k,k); K=np.hypot(kx,ky); K[0,0]=1; lw=wind**2/9.81; wx,wy=math.cos(2.45),math.sin(2.45)
    P=np.exp(-1/(K*lw)**2)/K**4*(.25+((kx*wx+ky*wy)/K)**2)*np.exp(-(K*.012)**2); P[0,0]=0; w0=2*math.pi/LOOP; z=(r.normal(size=(n,n))+1j*r.normal(size=(n,n)))*np.sqrt(P)*(.62+.38*(kx*wx+ky*wy)/K)*np.exp(1j*np.round(np.sqrt(9.81*K)/w0)*w0*t); h=np.fft.ifft2(z); s=amp/h.real.std(); g=lambda q:np.fft.ifft2(q).real*s
    return g(z),g(1j*kx*z),g(1j*ky*z),L/n
O=ocean()
def S(A,x,y,px): return map_coordinates(A,[(y/px)%A.shape[0],(x/px)%A.shape[1]],order=1,mode='grid-wrap')
def noise(sh,cell,seed=0,o=5):
    r=np.random.default_rng(seed); a=np.zeros(sh)
    for i in range(o): a+=gaussian_filter(r.normal(size=sh),[c/2**i for c in (cell if isinstance(cell,tuple) else (cell,cell))],mode='wrap')*[1,1][0]*(2**-i)*max(1,(np.mean(cell)/2**i)*3.5)
    return a/a.std()
CL=noise((512,1024),(14,60),5,6)
def d_(az,el): a,e=math.radians(az-272),math.radians(el); return np.array([math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)])   # the view looks west over the sea
def sky(d,sun,el,moon=None):
    e=np.clip(d[...,2],0,1)[...,None]; day=np.clip((el+7)/14,0,1); ca=np.clip(d@sun,0,1)[...,None]; warm=np.clip(1-abs(el-.5)/13,0,1)**.55 if moon is None else 0
    c=(np.array([.10,.24,.62])*np.exp(-e/.5)*.85+np.array([.36,.50,.66])*np.exp(-e/.10)*.75)*day*(1-.80*warm)
    c=c+warm*(np.array([1.,.34,.045])*np.exp(-e/.12)*(.36+.95*ca**7)+np.array([.60,.12,.15])*np.exp(-e/.24)*.40)+warm*np.array([1.,.52,.18])*(ca**260*1.1+6*np.clip((ca-.99972)/.00008,0,1))
    if moon is not None or el<-3: c=c+np.array([.010,.018,.040])*np.exp(-e/.5)+np.array([.012,.022,.040])*np.exp(-e/.08)
    u=np.arctan2(d[...,0],d[...,1])*420; v=300/(e[...,0]*9+.55); q=map_coordinates(CL,[(v)%512,(u+300)%1024],order=1,mode='grid-wrap'); m=(np.clip((q-.15)/1.7,0,1)**1.3*np.clip(e[...,0]/.05,0,1)*np.clip(1.25-e[...,0]*1.3,0,1))[...,None]*.75
    lit=np.array([.80,.82,.86])*day*(1-.90*warm)*.8+warm*np.array([1.,.30,.10])*(.30+.85*ca**4)+(0 if day>0 else np.array([.03,.04,.06])); return c*(1-m)+lit*m
def caustic(depth=2.2,n=1024):
    h,gx,gy,px=O; r=2 if n==1024 else 1; j,i=np.mgrid[0:n*r,0:n*r]/r; gx=map_coordinates(gx,[j,i],order=1,mode='grid-wrap'); gy=map_coordinates(gy,[j,i],order=1,mode='grid-wrap'); x=(i-gx*depth*.25*1.6/px*1.)%n; y=(j-gy*depth*.25*1.6/px)%n; H,_,_=np.histogram2d(y.ravel(),x.ravel(),bins=n,range=[[0,n],[0,n]]); return gaussian_filter(H/H.mean(),.9,mode='wrap')
CA=caustic(); SAND=noise((1024,1024),(3,16),8,3)*.5+noise((1024,1024),1.2,9,2)*.5; SH=noise((8,2048),(1,26),4,4)[0]
def aces(im): return np.clip((im*(2.51*im+.03))/(im*(2.43*im+.59)+.14),0,1)**(1/2.2)
def scene(Y,depth,az,el,moon=None,eye=.62,strip=62,t=0,rows=None):
    """Y: where the water meets the glass (dots from the top). Returns the picture above, the picture below, and the line; with rows only those rows of the picture above."""
    r0,r1=rows or (0,W)
    sun=d_(az,el) if moon is None else d_(255,34); hor=Y-strip; X,V=np.meshgrid((np.arange(W)+.5-W/2)/F,(hor-np.arange(r0,r1)-.5)/F); d=np.stack([X,np.ones_like(X),V],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True); up=sky(d*np.array([1,1,1]),sun,el,moon); h,gx,gy,px=O
    day=np.clip((el+7)/14,0,1) if moon is None else 0; T=np.exp(-np.array([.05,.13,.34])*min(11,1/max(.07,math.sin(math.radians(max(el,0)))+.05))*.55); sl=np.array([1,.96,.9])*T*np.clip((el+1)/2,0,1)*3.2 if moon is None else np.array([.55,.68,.9])*.10*moon
    # the sea towards the horizon
    y0=max(0,int(hor)-14-r0); y1=min(r1-r0,int(Y)+40-r0); q=d[y0:y1].reshape(-1,3); tt=np.full(len(q),1.2); act=np.arange(len(q)); hit=np.zeros(len(q),bool); pr=tt.copy()
    while len(act):
        z=eye+q[act,2]*tt[act]-S(h,q[act,0]*tt[act],q[act,1]*tt[act]+t,px); b=z<0; hit[act[b]]=1; act=act[~b]; pr[act]=tt[act]; tt[act]+=np.maximum(.03,z[~b]*.6)+tt[act]*.006; act=act[tt[act]<900]
    a,b=pr[hit],tt[hit]; k=q[hit]
    for _ in range(7): m=(a+b)/2; z=eye+k[:,2]*m-S(h,k[:,0]*m,k[:,1]*m+t,px); a=np.where(z>0,m,a); b=np.where(z>0,b,m)
    x,y=k[:,0]*b,k[:,1]*b+t; fade=1/(1+(b/60)**1.3); nx,ny=-S(gx,x,y,px)*fade,-S(gy,x,y,px)*fade; n=np.stack([nx,ny,np.ones_like(nx)],-1); n/=np.linalg.norm(n,axis=1,keepdims=True); c=np.clip(-(k*n).sum(1),.02,1); fr=(.02+.98*(1-c)**5)[:,None]; r=k+2*c[:,None]*n; r[:,2]=abs(r[:,2]); hv=sun+(-k); hv/=np.linalg.norm(hv,axis=1,keepdims=True); sp=np.clip((n*hv).sum(1),0,1)[:,None]; ro=260+900*fade[:,None]
    body=np.array([.012,.105,.135])*(.10+day*1.0)+np.array([.02,.20,.19])*np.clip(S(h,x,y,px)*3+.25,0,1)[:,None]*(day*.8+.02); col=body*(1-fr)+sky(r,sun,el,moon)*fr*.92+sl*(sp**ro)*2.6*fr**.35; fog=(1-np.exp(-b/420))[:,None]; hz=sky(np.stack([k[:,0],k[:,1],np.full(len(k),.004)],-1),sun,el,moon); col=col*(1-fog)+hz*fog*.8
    o=up[y0:y1].reshape(-1,3); o[hit]=col; up[y0:y1]=o.reshape(-1,W,3)
    if rows: return up
    # below
    xs=np.arange(W); line=Y+wave(xs); yy=np.arange(W)[:,None]; dep=(yy-line[None])/F; lum=(.055+.95*day) if moon is None else .035+.06*moon; w=1-.5*np.clip(1-abs(el-.5)/9,0,1) if moon is None else 1
    under=np.array([.018,.27,.40])*np.exp(-np.clip(dep,0,9)[...,None]*np.array([7.5,4.0,2.5]))*lum*w+np.array([.001,.010,.020])*(lum+.2)
    v=np.clip((yy-Y)/F,1e-3,None); D_=depth/v; vis=np.exp(-D_[...,None]*np.array([.42,.16,.15])); fx=X*D_; fy=np.broadcast_to(D_+t*.3,fx.shape); ca=map_coordinates(CA,[(fy/px*1.15)%1024,(fx/px*1.15)%1024],order=1,mode='grid-wrap'); sa=map_coordinates(SAND,[(fy/.022)%1024,(fx/.022)%1024],order=1,mode='grid-wrap'); blur=np.clip(D_/9,0,1); ca=ca*(1-blur)+blur
    fl=np.array([.58,.52,.38])*(1+.10*sa*(1-blur))[...,None]*(.35+.75*ca)[...,None]*np.array([.34,.80,.92])*lum*w*math.exp(-depth*.13)*.75; under=under*(1-vis*.75)+fl*vis*(yy>line[None])[...,None]
    cx=W*(.5+.25*np.clip(sun[0],-1,1)); ang=np.arctan2(np.arange(W)[None]-cx,yy-Y+260.); sh=np.interp((ang*620+1024)%2048,np.arange(2048),SH); ray=np.clip(sh*.55+.05,0,1.3)*np.exp(-np.clip(dep,0,9)*3.6); under+=ray[...,None]*np.array([.10,.36,.36])*lum*w*.30
    return up,under,line
