import numpy as np, math
from paths import *
def central_span(bes):
    hs=np.arange(-5,5,1/240); _,_,B2=bes.central(hs)
    i0=int(np.argmin(np.abs(hs))); 
    if not B2[i0]>=0:
        ok=np.where(B2>=0)[0]
        if len(ok)==0: return None
        i0=ok[np.argmin(np.abs(hs[ok]))]
    i=i0
    while i>0 and B2[i-1]>=0: i-=1
    j=i0
    while j<len(hs)-1 and B2[j+1]>=0: j+=1
    def refine(lo,hi):  # lo dedans, hi dehors
        for _ in range(50):
            m=(lo+hi)/2
            if bes.central(m)[2]>=0: lo=m
            else: hi=m
        return lo
    return refine(hs[i],hs[i]-1/240), refine(hs[j],hs[j]+1/240)
def limits(bes,lon,lat,h,brg):
    """Distances aux limites nord et sud, perpendiculairement a la trace."""
    out=[]
    for side in (-90,90):
        b=brg+side
        S=np.array([0,2,5,10,20,40,70,110,160,230,320,450,650,900,1300,2000,3000.])
        vals=np.array([best(bes,*dest(lat,lon,b,np.full_like(lat,s)),h) for s in S])  # (nS,n)
        lo=np.zeros_like(lat); hi=np.full_like(lat,S[-1])
        for k in range(len(S)-1):
            sw=(vals[k]>0)&(vals[k+1]<=0)&(lo==0)&(hi==S[-1])
            lo=np.where(sw,S[k],lo); hi=np.where(sw,S[k+1],hi)
        for _ in range(22):
            m=(lo+hi)/2; v=best(bes,*dest(lat,lon,b,m),h)
            lo=np.where(v>0,m,lo); hi=np.where(v>0,hi,m)
        out.append((lo+hi)/2)
    return out  # (gauche, droite) par rapport a la marche
def path(bes, step=15/3600):
    sp=central_span(bes)
    if sp is None: return None
    h0,h1=sp
    hs=np.arange(h0,h1,step); hs=np.append(hs,h1)
    lon,lat,_=bes.central(hs)
    dur=duration(bes,lat,lon,hs)
    tot=dur>0
    runs=[]; i=0
    while i<len(hs):
        if not tot[i]: i+=1; continue
        j=i
        while j+1<len(hs) and tot[j+1]: j+=1
        idx=list(range(i,j+1)); runs.append(idx); i=j+1
    res=[]
    for idx in runs:
        H=list(hs[idx])
        # bord hybride : ajouter l'instant exact ou la duree s'annule
        def zero(a,b):
            for _ in range(40):
                m=(a+b)/2; lo,la,_=bes.central(m)
                if duration(bes,np.array([la]),np.array([lo]),m)[0]>0: a=m
                else: b=m
            return a
        if idx[0]>0: H.insert(0,zero(hs[idx[0]],hs[idx[0]-1]))
        if idx[-1]<len(hs)-1: H.append(zero(hs[idx[-1]],hs[idx[-1]+1]))
        H=np.array(H); lo,la,_=bes.central(H)
        # decimation : tout garder a moins de 120 s des extremites de la ligne centrale,
        # sinon un point tous les 200 km
        keep=[0]
        for k in range(1,len(H)):
            near=(H[k]-h0)*3600<=120+1e-6 or (h1-H[k])*3600<=120+1e-6
            last=keep[-1]
            if k==len(H)-1 or near or gcd(la[last],lo[last],la[k],lo[k])>=200: keep.append(k)
        H=H[keep]; lo=lo[keep]; la=la[keep]
        d=duration(bes,la,lo,H)
        dl=1/3600*5
        l0,a0,_=bes.central(np.clip(H-dl,h0,h1)); l1,a1,_=bes.central(np.clip(H+dl,h0,h1))
        brg=bearing(a0,l0,a1,l1)
        L,Rr=limits(bes,lo,la,H,brg)
        nl=dest(la,lo,brg-90,L); sl=dest(la,lo,brg+90,Rr)   # (lat,lon)
        res.append(dict(h=H,lon=lo,lat=la,dur=d,t=(H-h0)*3600,N=nl,S=sl))
    return res
