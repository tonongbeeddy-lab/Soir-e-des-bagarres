"""Relief des muscles du héros, décrit par des champs lisses (utilisé par build_heros.py)."""
import numpy as np
g=lambda d,s:np.exp(-(d/s)**2)
def st(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def bloc(x,y,x0,x1,y0,y1,p=3.2):
    """Coussin arrondi : 1 au centre, 0 au bord, flancs raides."""
    u=(2*x-x0-x1)/(x1-x0);v=(2*y-y0-y1)/(y1-y0);return np.clip(1-(np.abs(u)**p+np.abs(v)**p),0,1)**.55
def ligne(x,y,pts,s):
    """Sillon doux le long d'une ligne brisée."""
    d=np.full(len(x),9.)
    for (ax,ay),(bx,by) in zip(pts[:-1],pts[1:]):
        t=np.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2),0,1);d=np.minimum(d,np.hypot(x-ax-t*(bx-ax),y-ay-t*(by-ay)))
    return g(d,s)
def muscles(P,N,W,J,BI,bras):
    """Relief (le long de la normale, en dm) des muscles, écrit dans la pose de repos. bras : poids des bras."""
    x=np.abs(P[:,0]);y=P[:,1];z=P[:,2];h=np.zeros(len(P));av=st(-.05,.45,N[:,2]);ar=st(-.05,.45,-N[:,2]);cote=st(.25,.8,np.abs(N[:,0]))
    tr=np.clip(1-bras*1.6,0,1)
    # --- abdominaux : quatre rangées, légèrement décalées
    ab=0
    for i,(y0,y1,x1,k) in enumerate(((4.24,4.96,.74,.85),(3.55,4.30,.82,1),(2.86,3.61,.80,.95),(1.25,2.92,.70,.42))):
        sy=y+.07*np.sign(P[:,0])*(-1)**i-.10*x; u=(x-.42*x1/.8-.02)/(.40*x1/.8);v=(2*sy-y0-y1+.08)/(y1-y0)      # coussins ovales qui se touchent
        ab=np.maximum(ab,k*np.clip(1-(np.abs(u)**2.5+np.abs(v)**2.7)*.92,0,1)**.8)
    h+=av*tr*.115*ab*st(5.2,4.8,y)
    h-=av*tr*(.045*g(x,.12)*st(1.6,2.6,y)*st(6.5,5.7,y)+.065*ligne(x,y,[(.80,1.7),(.95,2.6),(.98,3.4),(.94,4.3),(.80,4.85)],.14))
    h-=av*tr*.10*np.exp(-((x/.10)**2+((y-2.80)/.09)**2))                          # nombril
    # --- V du bas-ventre et obliques
    h-=av*tr*.075*ligne(x,y,[(1.62,2.5),(1.25,1.95),(.75,1.15)],.15); h+=tr*.10*np.exp(-(((x-1.42)/.38)**2+((y-2.95)/.55)**2))*np.maximum(av,cote)
    # --- dentelés : doigts en biais sur les côtes
    for i,(cx,cy) in enumerate(((1.30,3.75),(1.44,4.16),(1.58,4.58),(1.70,4.98))):
        u=(x-cx)*.80+(y-cy)*.60;v=-(x-cx)*.60+(y-cy)*.80;h+=np.maximum(av,cote*.9)*tr*.075*np.exp(-((u/.34)**2+(v/.13)**2))
    # --- pectoraux : plaque épaisse, bord inférieur net, sillon au milieu
    lo=5.02+.10*st(.5,0,x)+.30*st(1.05,1.95,x)**1.3;pc=st(lo-.06,lo+.30,y)*st(6.75,6.0,y)*st(-.02,.42,x)*st(2.2,1.55,x)
    h+=av*(.155*pc+.07*np.exp(-(((x-1.0)/.6)**2+((y-5.45)/.42)**2)))*st(.75,.25,bras); h-=av*tr*.05*g(y-lo+.10,.13)*st(.15,.4,x)*st(1.9,1.5,x)
    h-=av*.055*ligne(x,y,[(1.62,6.55),(1.90,6.05),(2.02,5.55)],.10)                # pectoral / deltoïde
    h+=av*.055*ligne(x,y,[(.22,6.72),(.9,6.80),(1.75,6.88)],.09)                    # clavicules
    h-=av*.05*ligne(x,y,[(.35,6.95),(.9,7.02),(1.5,7.05)],.12)
    # --- cou : sterno-cléido-mastoïdiens et creux du sternum
    h+=st(0,.5,N[:,2])*.05*ligne(x,y,[(.14,6.85),(.62,8.0)],.10); h-=av*.07*np.exp(-((x/.12)**2+((y-6.85)/.13)**2))
    # --- dos : colonne, lombaires, omoplates, grands dorsaux
    h-=ar*tr*.075*g(x,.15)*st(1.7,2.4,y)*st(7.2,6.6,y); h+=ar*tr*.09*np.exp(-(((x-.42)/.26)**2))*st(1.9,2.6,y)*st(4.9,4.0,y)
    h+=ar*tr*.09*np.exp(-(((x-1.25)/.5)**2+((y-5.75)/.62)**2)); h-=ar*tr*.06*ligne(x,y,[(.62,6.4),(.72,5.6),(1.1,4.95),(1.75,5.0)],.2)
    h+=ar*tr*.08*np.exp(-(((x-1.45)/.5)**2+((y-4.3)/.8)**2)); h-=ar*tr*.05*ligne(x,y,[(.12,3.1),(.8,3.7),(1.6,3.2)],.24)
    h+=ar*tr*.07*np.exp(-(((x-.55)/.4)**2+((y-6.75)/.5)**2))
    # --- bras : avancée t le long de l'os, angle autour
    for s,sg in (('L',1),('R',-1)):
        A,E,H=(J[BI[b+s]] for b in('uarm','farm','hand'));m=P[:,0]*sg>0;a=(E-A)/np.linalg.norm(E-A);t=(P-A)@a/np.linalg.norm(E-A)
        f=np.array([0,0,1.])-a*a[2];f/=np.linalg.norm(f);o=np.cross(a,f)*(1 if np.cross(a,f)[0]*sg>0 else -1);r=P-A-((P-A)@a)[:,None]*a;r/=np.maximum(np.linalg.norm(r,axis=1,keepdims=True),1e-6);cf=r@f;co=r@o;w=m*st(.12,.55,bras)*st(1.12,.98,t)
        an=np.arctan2(co,cf)                                                          # 0 devant, +90° dehors
        d=lambda c,s_: np.exp(-(((an-np.radians(c)+np.pi)%(2*np.pi)-np.pi)/np.radians(s_))**2)
        h+=w*.13*d(62,75)*st(-.35,-.02,t)*st(.52,.28,t)                              # deltoïde
        h-=w*.085*(g(t-(.50-.16*np.abs(((an-np.radians(75)+np.pi)%(2*np.pi)-np.pi))),.055))*d(75,70)  # pointe du deltoïde en V
        h+=w*.17*d(-8,48)*np.exp(-((t-.66)/.20)**2); h+=w*.13*d(165,50)*np.exp(-((t-.52)/.22)**2)     # biceps, triceps
        h-=w*.065*(d(48,13)+d(-62,13))*st(.38,.52,t)*st(.98,.85,t)
        b=(H-E)/np.linalg.norm(H-E);t2=(P-E)@b/np.linalg.norm(H-E);w2=m*bras*st(-.05,.08,t2)*st(.9,.6,t2)
        f2=np.array([0,0,1.])-b*b[2];f2/=np.linalg.norm(f2);o2=np.cross(b,f2);o2*=np.sign(o2[0]*sg);r=P-E-((P-E)@b)[:,None]*b;r/=np.maximum(np.linalg.norm(r,axis=1,keepdims=True),1e-6);an=np.arctan2(r@o2,r@f2)
        h+=w2*.09*d(60,45)*np.exp(-((t2-.20)/.16)**2)+w2*.07*d(-60,50)*np.exp(-((t2-.26)/.18)**2)-w2*.045*(d(10,12)+d(115,12))*st(.05,.2,t2)*st(.7,.45,t2)
    return h
