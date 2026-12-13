"""Traces a partir des elements de Besse (memes formules que besCirc de l'appli)."""
import numpy as np, math
R=math.pi/180; F=0.99664719; RE=6371.0
class Bes:
    def __init__(s,be): s.b=np.array(be,float)
    def p(s,k,h):
        b=s.b; return b[1+4*k]+b[2+4*k]*h+b[3+4*k]*h*h+b[4+4*k]*h*h*h
    def circ(s,lat,lon,h):
        x,y,dd,mu,l1,l2=(s.p(k,h) for k in range(6))
        u=np.arctan(F*np.tan(lat*R)); rs=F*np.sin(u); rc=np.cos(u)
        th=(mu+lon)*R; D=dd*R
        xi=rc*np.sin(th); eta=rs*np.cos(D)-rc*np.sin(D)*np.cos(th)
        ze=rs*np.sin(D)+rc*np.cos(D)*np.cos(th)
        return np.hypot(x-xi,y-eta), l2-ze*s.b[26], ze
    def central(s,h):
        """Point de la ligne centrale a l'instant h (heures), NaN si l'axe manque la Terre."""
        x,y,dd,mu=(s.p(k,h) for k in range(4)); D=dd*R
        e2=1-F*F; w=1/np.sqrt(1-e2*np.cos(D)**2)
        y1=w*y; b1=w*np.sin(D); b2=F*w*np.cos(D)
        B2=1-x*x-y1*y1; B=np.sqrt(np.where(B2>=0,B2,np.nan))
        ph1=np.arcsin(B*b1+y1*b2); H=np.arctan2(x,B*b2-y1*b1)
        lat=np.degrees(np.arctan(np.tan(ph1)/F)); lon=np.degrees(H)-mu
        lon=(lon+540)%360-180
        return lon,lat,B2
def dest(lat,lon,brg,dist):
    p1=lat*R;l1=lon*R;b=brg*R;dr=dist/RE
    p2=np.arcsin(np.sin(p1)*np.cos(dr)+np.cos(p1)*np.sin(dr)*np.cos(b))
    l2=l1+np.arctan2(np.sin(b)*np.sin(dr)*np.cos(p1),np.cos(dr)-np.sin(p1)*np.sin(p2))
    return np.degrees(p2),(np.degrees(l2)+540)%360-180
def bearing(la1,lo1,la2,lo2):
    p1,p2=la1*R,la2*R; dl=(lo2-lo1)*R
    return np.degrees(np.arctan2(np.sin(dl)*np.cos(p2),np.cos(p1)*np.sin(p2)-np.sin(p1)*np.cos(p2)*np.cos(dl)))
def gcd(la1,lo1,la2,lo2):
    p1,p2=la1*R,la2*R
    c=np.sin(p1)*np.sin(p2)+np.cos(p1)*np.cos(p2)*np.cos((lo2-lo1)*R)
    return RE*np.arccos(np.clip(c,-1,1))
GR=(math.sqrt(5)-1)/2
def best(bes,lat,lon,h0,win=0.35,it=40):
    """max sur tau de (-L2' - m) Soleil leve ; vectorise. > 0 : le lieu voit la totalite."""
    def f(t):
        m,L2,ze=bes.circ(lat,lon,t); return np.where(ze>0,-L2-m,-1.0)
    a=h0-win+0*lat; b=h0+win+0*lat
    for _ in range(it):
        c=b-GR*(b-a); d=a+GR*(b-a); g=f(c)>f(d)
        b=np.where(g,d,b); a=np.where(g,a,c)
    return f((a+b)/2)
def duration(bes,lat,lon,h):
    """Duree de totalite (s) au lieu fixe, autour de h ; vectorise."""
    def g(t):
        m,L2,ze=bes.circ(lat,lon,t); return np.where(ze>0,m+L2,1.0)  # <0 : totalite (L2'<0)
    ok=g(h)<0
    def edge(sign):
        a=np.array(h,float); b=h+sign*0.5
        for _ in range(40):
            mid=(a+b)/2; inn=g(mid)<0; a=np.where(inn,mid,a); b=np.where(inn,b,mid)
        return a
    return np.where(ok,(edge(1)-edge(-1))*3600,0.0)
