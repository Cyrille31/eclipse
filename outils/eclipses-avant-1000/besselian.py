import math, numpy as np, ephem
RE=6378.137; K=1737.4/6378.137; RS=696000/6378.137
def elements_at(jd_ut, dt):
    """Elements de Besse a l'instant jd_ut (TU), dt = ΔT (s)."""
    jd_tt=jd_ut+dt/86400
    ps,pm,ee=ephem.apparent(jd_tt)
    S=ps/RE; M=pm/RE
    G=S-M; g=np.linalg.norm(G); ax=G/g
    a=math.atan2(ax[1],ax[0]); d=math.asin(ax[2])
    ex=np.array([-math.sin(a),math.cos(a),0])
    ey=np.array([-math.sin(d)*math.cos(a),-math.sin(d)*math.sin(a),math.cos(d)])
    x=M@ex; y=M@ey; z=M@ax
    sf1=(RS+K)/g; sf2=(RS-K)/g
    tf1=sf1/math.sqrt(1-sf1*sf1); tf2=sf2/math.sqrt(1-sf2*sf2)
    l1=z*tf1+K/math.sqrt(1-sf1*sf1)
    l2=z*tf2-K/math.sqrt(1-sf2*sf2)
    gast=ephem.gmst_deg(jd_ut)+math.degrees(ee)
    mu=(gast-math.degrees(a))%360
    return dict(x=x,y=y,d=math.degrees(d),mu=mu,l1=l1,l2=l2,tf1=tf1,tf2=tf2,
                dm=np.linalg.norm(pm),ds=np.linalg.norm(ps))
def fit(jd0, dt, span=3.0):
    """Polynomes cubiques en heures TU autour de jd0."""
    hs=np.linspace(-span,span,13)
    E=[elements_at(jd0+h/24,dt) for h in hs]
    out=[]
    for k in ('x','y','d','mu','l1','l2'):
        v=np.array([e[k] for e in E])
        if k=='mu': v=np.unwrap(np.radians(v)); v=np.degrees(v); v=v-360*math.floor(v[6]/360)
        c=np.polynomial.polynomial.polyfit(hs,v,3)
        out+=list(c)
    e0=elements_at(jd0,dt)
    return out+[e0['tf1'],e0['tf2']], e0
