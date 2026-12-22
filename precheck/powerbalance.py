"""0-D ignition check for a D-T stellarator (ISS04 confinement scaling, parabolic-type profiles). Order-of-magnitude tool, not a design code."""
import numpy as np
from scipy.optimize import brentq
E=1.602e-19
def sigv(T):
    """D-T reactivity m^3/s, Bosch & Hale 1992, T in keV"""
    BG,mc2=34.3827,1124656; C=[1.17302e-9,1.51361e-2,7.51886e-2,4.60643e-3,1.35e-2,-1.0675e-4,1.366e-5]
    th=T/(1-T*(C[1]+T*(C[3]+T*C[5]))/(1+T*(C[2]+T*(C[4]+T*C[6])))); xi=(BG**2/4/th)**(1/3)
    return C[0]*th*np.sqrt(xi/(mc2*T**3))*np.exp(-3*xi)*1e-6
def point(R,A,B,T0,n0,iota=0.42,Zeff=1.5,dil=0.82,floss=0.05):
    """T0 [keV], n0 [1e20/m3] on axis; n~(1-r^2)^0.35, T~(1-r^2)^1.2"""
    a=R/A; V=2*np.pi**2*R*a*a; r=np.linspace(0,.999,400); w=2*r/np.sum(2*r)
    n=n0*1e20*(1-r**2)**.35; T=T0*(1-r**2)**1.2+.05
    pf=(dil*n/2)**2*sigv(T)*17.6e3*E*1e3; Pfus=np.sum(w*pf)*V; Pal=Pfus/5*(1-floss)
    Pbr=np.sum(w*5.35e-37*Zeff*n**2*np.sqrt(T))*V; W=np.sum(w*1.5*(n+.9*n)*T*1e3*E)*V
    beta=np.sum(w*(1.9*n)*T*1e3*E)/(B**2/2/(4e-7*np.pi)); nl=np.mean(n)/1e19
    P=Pal-Pbr
    if P<=0: return None
    tISS=0.134*a**2.28*R**0.64*(P/1e6)**-0.61*nl**0.54*B**0.84*iota**0.41
    return dict(Pfus=Pfus/1e6,H=W/P/tISS,beta=beta*100,Pn_wall=Pfus*.8/1e6/(4*np.pi**2*R*a*1.15),a=a,nl=nl,sudo=nl/10/(0.25*np.sqrt(Pal/1e6*B/(a*a*R))*1)) # Sudo limit in 1e20
if __name__=="__main__":
    # sanity check against published design points
    print("R A B  T0 n0 -> Pfus[MW] beta% H_ISS04 wall MW/m2")
    for lab,(R,A,B,i,H) in dict(Helios=(8,4.5,6,.5,1.4),Stellaris=(12.7,9.8,9,.9,None)).items():
        for T0,n0 in ((14,2.),(14,3.),(16,2.5)):
            q=point(R,A,B,T0,n0,iota=i); print(lab,R,A,B,T0,n0,{k:round(float(v),2) for k,v in q.items()})
    print("--- QA, A=6: smallest H needed at beta<=5%, over T0,n0")
    for B in (6,7,8,9):
        for R in (8,9,10,11,12):
            best=None
            for T0 in np.arange(9,22,1.):
                for n0 in np.arange(.8,7,.1):
                    q=point(R,6,B,T0,n0)
                    if q and q['beta']<=5 and q['Pn_wall']<=2.5 and q['Pfus']<=2000 and (best is None or q['H']<best[0]['H']): best=(q,T0,n0)
            q=best[0]; print(B,R,"T0 %.0f n0 %.1f"%best[1:],{k:round(float(v),2) for k,v in q.items()})
