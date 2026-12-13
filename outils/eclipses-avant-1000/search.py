import numpy as np, math, json, sys
import ephem, besselian
from gen import *
from paths import Bes, gcd, R
# ---- ΔT : table de Morrison & Stephenson (2004) interpolee lineairement, parabole
#      -20+32u^2 avant -500 (convention du canon Espenak-Meeus), et correction pour
#      l'acceleration seculaire de la Lune de DE406 : -0.000012932 (y-1955)^2.
TAB=[(-500,17190),(-400,15530),(-300,14080),(-200,12790),(-100,11640),(0,10580),(100,9600),
     (200,8640),(300,7680),(400,6700),(500,5710),(600,4740),(700,3810),(800,2960),(900,2200),
     (1000,1570),(1100,1090)]
def deltat(y):
    if y<-500: v=-20+32*((y-1820)/100)**2
    else:
        for (y0,v0),(y1,v1) in zip(TAB,TAB[1:]):
            if y0<=y<=y1: v=v0+(v1-v0)*(y-y0)/(y1-y0); break
    return v-0.000012932*(y-1955)**2
def jd2cal(jd):
    z=math.floor(jd+0.5); f=jd+0.5-z; a=z
    if z>=2299161:
        al=math.floor((z-1867216.25)/36524.25); a=z+1+al-math.floor(al/4)
    b=a+1524; c=math.floor((b-122.1)/365.25); d=math.floor(365.25*c); e=math.floor((b-d)/30.6001)
    day=b-d-math.floor(30.6001*e)+f; mo=e-1 if e<14 else e-13
    return (c-4716 if mo>2 else c-4715), mo, int(day)
def year_of(jd):
    y,m,d=jd2cal(jd); return y+(m-0.5)/12
def gamma_at(jd,dt):
    e=besselian.elements_at(jd,dt); return math.hypot(e['x'],e['y']),e
def golden(f,a,b,it=40):
    g=(math.sqrt(5)-1)/2
    for _ in range(it):
        c=b-g*(b-a); d=a+g*(b-a)
        if f(c)<f(d): b=d
        else: a=c
    return (a+b)/2
def sep(jd):
    ps,pm,_=ephem.apparent(jd)
    return math.acos(np.clip(ps@pm/np.linalg.norm(ps)/np.linalg.norm(pm),-1,1))
def lunation(k):
    """Nouvelle lune moyenne numero k (Meeus 49.1), puis conjonction vraie (TT)."""
    T=k/1236.85
    jde=2451550.09766+29.530588861*k+0.00015437*T*T-0.000000150*T**3+0.00000000073*T**4
    jt=golden(sep,jde-1.2,jde+1.2,36)
    return jt, math.degrees(sep(jt))
def build(jt_tt):
    y=year_of(jt_tt); dt=deltat(y)
    jd=jt_tt-dt/86400
    t0=golden(lambda j:gamma_at(j,dt)[0], jd-0.25, jd+0.25, 44)
    gam,e0=gamma_at(t0,dt)
    if gam>1.02: return None
    be,_=besselian.fit(t0,dt)
    be=[round(t0-2415020,6)]+[round(v,8) for v in be]
    bes=Bes(be); res=path(bes)
    if not res: return None
    return t0,dt,be,bes,res,e0
def enc(pts,f):
    out=[]; px=py=0
    for x,y in pts:
        ix=int(round(x*f)); iy=int(round(y*f))
        for v in (ix-px,iy-py):
            v=~(v<<1) if v<0 else v<<1
            while v>=0x20: out.append(chr((0x20|(v&0x1f))+63)); v>>=5
            out.append(chr(v+63))
        px,py=ix,iy
    return ''.join(out)
def entry(t0,dt,be,bes,res,e0):
    # point le plus favorable : duree centrale maximale (convention de l'appli)
    def dcen(h):
        lo,la,B2=bes.central(np.atleast_1d(h))
        return np.where(B2>=0,duration(bes,la,lo,np.atleast_1d(h)),0.0)
    allh=np.concatenate([r['h'] for r in res]); dd=dcen(allh); k=int(np.argmax(dd))
    a_=allh[max(k-1,0)]; b_=allh[min(k+1,len(allh)-1)]
    hm=golden(lambda h:-float(dcen(h)[0]),a_,b_,40)
    lo,la,_=bes.central(np.array([hm])); lo=float(lo[0]); la=float(la[0])
    g=[round(lo,2),round(la,2)]; dur=float(dcen(hm)[0])
    dl=5/3600; l0,a0,_=bes.central(hm-dl); l1,a1,_=bes.central(hm+dl)
    brg=bearing(a0,l0,a1,l1)
    L,Rr=limits(bes,np.array([lo]),np.array([la]),np.array([hm]),np.array([brg]))
    w=float(L[0]+Rr[0])
    t_g=t0+hm/24
    # hybride : une partie de la ligne centrale n'est pas totale
    h0,h1=central_span(bes)
    first=res[0]['h'][0]; last=res[-1]['h'][-1]
    hyb=(len(res)>1) or (first-h0)*3600>1 or (h1-last)*3600>1
    C=[];M=[];Bd=[]
    for r in res:
        C.append(enc(list(zip(r['lon'],r['lat'])),50))
        M.append(enc(list(zip(np.round(r['t']),np.round(r['dur']))),1))
        Nn=list(zip(r['N'][1],r['N'][0])); Ss=list(zip(r['S'][1],r['S'][0]))
        if np.mean(r['N'][0])<np.mean(r['S'][0]): Nn,Ss=Ss,Nn
        Bd.append([enc(Nn,50),enc(Ss,50)])
    y,mo,d=jd2cal(t_g)
    # distances topocentriques depuis le point de plus grande eclipse
    if True:
        import ephem as E
        jtt=t_g+dt/86400; ps,pm,ee=E.apparent(jtt)
        th=math.radians(E.gmst_deg(t_g)+math.degrees(ee)+g[0]); ph=math.radians(g[1])
        u=math.atan(0.99664719*math.tan(ph)); RE=6378.137
        o=RE*np.array([math.cos(u)*math.cos(th),math.cos(u)*math.sin(th),0.99664719*math.sin(u)])
        dm=round(float(np.linalg.norm(pm-o))); ds=round(float(np.linalg.norm(ps-o))/1000)
    return {"d":"%s%04d-%02d-%02d"%('-' if y<0 else '',abs(y),mo,d),"dur":int(round(dur)),"w":int(round(w)),
            "g":g,"hy":bool(hyb),"t0":round(t0,6),"c":C,"m":M,"b":Bd,"dt":int(round(dt)),"dm":dm,"ds":ds,"be":be}
if __name__=='__main__':
    k0,k1=int(sys.argv[1]),int(sys.argv[2])
    out=[]
    for k in range(k0,k1):
        jt,s=lunation(k)
        if s>1.6: continue
        b=build(jt)
        if b is None: continue
        out.append(entry(*b))
        print(out[-1]['d'],out[-1]['dur'],out[-1]['w'],out[-1]['hy'],flush=True,file=sys.stderr)
    json.dump(out,open(sys.argv[3],'w'))
