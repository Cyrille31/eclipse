"""Ephemeride DE406 (format jplephem 1.x, fichiers .npy) — Soleil et Lune
geocentriques apparents, equateur et equinoxe vrais de la date."""
import numpy as np, math
import os
D=os.environ.get('DE406_DIR', os.path.dirname(os.path.abspath(__file__))+'/de406/')+'/'
_C={n.decode().strip():v for n,v in np.load(D+'constants.npy',allow_pickle=False)}
EMRAT=_C['EMRAT']; AU=_C['AU']; CL=_C['CLIGHT']
J0=625360.5; REC=64.0
_A={b:np.load(D+'jpl-%s.npy'%b,allow_pickle=False,mmap_mode='r') for b in ('moon','earthmoon','sun')}
_SUB={'moon':8,'earthmoon':2,'sun':1}
def _cheb(body,jd):
    a=_A[body]; n=_SUB[body]; L=REC/n
    k=int((jd-J0)//L); k=min(max(k,0),a.shape[0]-1)
    t=2*(jd-(J0+k*L))/L-1
    c=a[k]; m=c.shape[1]
    T=np.empty(m); T[0]=1; T[1]=t
    for i in range(2,m): T[i]=2*t*T[i-1]-T[i-2]
    D_=np.empty(m); D_[0]=0; D_[1]=1
    for i in range(2,m): D_[i]=2*T[i-1]+2*t*D_[i-1]-D_[i-2]
    return c@T, (c@D_)*2/L   # km, km/jour
def moon_geo(jd): return _cheb('moon',jd)
def earth_bary(jd):
    emb,vemb=_cheb('earthmoon',jd); m,vm=_cheb('moon',jd)
    return emb-m/(1+EMRAT), vemb-vm/(1+EMRAT)
def sun_bary(jd): return _cheb('sun',jd)

AS=math.pi/180/3600
def _rx(a):c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,s],[0,-s,c]])
def _rz(a):c,s=math.cos(a),math.sin(a);return np.array([[c,s,0],[-s,c,0],[0,0,1]])
def prec_nut(jd_tt):
    """Matrice ICRF -> equateur/equinoxe vrais de la date (IAU 2006 + nutation
    IAU 1980 abregee), et equation des equinoxes (radians)."""
    t=(jd_tt-2451545.0)/36525
    zeta=(2.650545+2306.083227*t+0.2988499*t*t+0.01801828*t**3-0.000005971*t**4-0.0000003173*t**5)*AS
    z=(-2.650545+2306.077181*t+1.0927348*t*t+0.01826837*t**3-0.000028596*t**4-0.0000002904*t**5)*AS
    th=(2004.191903*t-0.4294934*t*t-0.04182264*t**3-0.000007089*t**4-0.0000001274*t**5)*AS
    eps0=(84381.406-46.836769*t-0.0001831*t*t+0.00200340*t**3-0.000000576*t**4-0.0000000434*t**5)*AS
    P=_rz(-z)@np.array([[math.cos(th),0,-math.sin(th)],[0,1,0],[math.sin(th),0,math.cos(th)]])@_rz(-zeta)
    # nutation (Meeus ch. 22, termes principaux, ~0.5")
    Om=math.radians(125.04452-1934.136261*t+0.0020708*t*t+t**3/450000)
    Ls=math.radians(280.4665+36000.7698*t); Lm=math.radians(218.3165+481267.8813*t)
    dpsi=(-17.20*math.sin(Om)-1.32*math.sin(2*Ls)-0.23*math.sin(2*Lm)+0.21*math.sin(2*Om))*AS
    deps=(9.20*math.cos(Om)+0.57*math.cos(2*Ls)+0.10*math.cos(2*Lm)-0.09*math.cos(2*Om))*AS
    eps=eps0+deps
    N=_rx(-eps)@_rz(-dpsi)@_rx(eps0)
    return N@P, dpsi*math.cos(eps)
def apparent(jd_tt):
    """Positions geocentriques apparentes (km) du Soleil et de la Lune,
    repere vrai de la date."""
    E,vE=earth_bary(jd_tt)
    # Soleil : temps de lumiere
    S=sun_bary(jd_tt)[0]
    for _ in range(3):
        tau=np.linalg.norm(S-E)/CL/86400; S=sun_bary(jd_tt-tau)[0]
    ps=S-E
    M=moon_geo(jd_tt)[0]
    for _ in range(2):
        tau=np.linalg.norm(M)/CL/86400; M=moon_geo(jd_tt-tau)[0]+(earth_bary(jd_tt-tau)[0]-E)
    pm=M
    # aberration annuelle (vitesse barycentrique de la Terre)
    v=vE/86400/CL
    def ab(p):
        u=p/np.linalg.norm(p); return np.linalg.norm(p)*(u+v-u*(u@v))
    R,ee=prec_nut(jd_tt)
    return R@ab(ps), R@ab(pm), ee
def gmst_deg(jd_ut):
    T=(jd_ut-2451545.0)/36525
    return (280.46061837+360.98564736629*(jd_ut-2451545.0)+0.000387933*T*T-T**3/38710000)%360
