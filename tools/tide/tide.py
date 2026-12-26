"""The tide off Mumbai from ten waves. Main values: Admiralty Tide Tables as quoted in Current Science (phases in Indian time); the small ones by the usual ratios."""
import math; from datetime import datetime,timedelta
D=math.pi/180; Z0=2.51
C=dict(M2=(1.23,345),S2=(.48,25),K1=(.42,55),O1=(.20,52)); C['N2']=(.24*1.23,345-16-2.99); C['K2']=(.272*.48,25+.45); C['P1']=(.30*.42,55-.45); C['Q1']=(.2*.20,50)
SP=dict(M2=28.9841042,S2=30.,K1=15.0410686,O1=13.9430356,N2=28.4397295,K2=30.0821373,P1=14.9589314,Q1=13.3986609)
def height(t):   # t in Indian time
    u=t-timedelta(hours=5.5); T=(u-datetime(2000,1,1,12)).total_seconds()/86400/36525; hr=u.hour+u.minute/60+u.second/3600
    s=218.3164477+481267.88123421*T; h=280.46646+36000.76983*T; p=83.3532465+4069.0137287*T; N=(125.04452-1934.136261*T)*D; lst=15*hr
    V=dict(M2=2*lst-2*s+2*h,S2=2*lst,N2=2*lst-3*s+2*h+p,K2=2*lst+2*h,K1=lst+h+90,O1=lst-2*s+h+270,P1=lst-h+270,Q1=lst-3*s+h+p+270)
    # node
    f=dict(M2=1-.037*math.cos(N),K1=1.006+.115*math.cos(N),O1=1.009+.187*math.cos(N),K2=1.024+.286*math.cos(N),S2=1,P1=1); uu=dict(M2=-2.1*math.sin(N),K1=-8.9*math.sin(N),O1=10.8*math.sin(N),K2=-17.7*math.sin(N),S2=0,P1=0)
    f['N2']=f['M2'];uu['N2']=uu['M2'];f['Q1']=f['O1'];uu['Q1']=uu['O1']
    return Z0+sum(f[k]*H*math.cos((V[k]+uu[k]-(g-5.5*SP[k]))*D) for k,(H,g) in C.items())
def turns(a,b,step=2):
    o=[];t=a; y=[height(t-timedelta(minutes=step)),height(t)]
    while t<b:
        n=height(t+timedelta(minutes=step)); 
        if (y[1]-y[0])*(n-y[1])<0: o.append((t,round(y[1],2),'HIGH' if y[1]>n else 'LOW'))
        y=[y[1],n]; t+=timedelta(minutes=step)
    return o
if __name__=='__main__':
    for x in turns(datetime(2026,12,24),datetime(2026,12,28)): print(*x)
