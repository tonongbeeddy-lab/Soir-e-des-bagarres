# Suite de build_tetes.py : cheveux longs et lisses (mèches posées sur le crâne), cils modélisés un par un, iris.
from scipy.interpolate import CubicSpline
def nrm(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def cheveux_lisses(V,graine=2,niv=0):
    r=np.random.default_rng(graine);e=joints(V)[BI['eyeL']];ip=2*e[0];O=np.array([0,e[1],e[2]]);C=O+np.array([0,.25,-1.05])*ip
    tr=btr;m=(HD[tr].mean(1)+WB[tr][...,BI['neck']].mean(1)+WB[tr][...,[BI['chest'],BI['clavL'],BI['clavR'],BI['uarmL'],BI['uarmR'],BI['spine']]].sum(-1).mean(1)>.5);ear=np.abs(T('ears/l-ear-trans-vert-down')).sum(1)+np.abs(T('ears/r-ear-trans-vert-down')).sum(1)>.02
    corps=BVHTree.FromPolygons([tuple(p) for p in V],[tuple(int(i) for i in q) for q in tr[m]]);crane=BVHTree.FromPolygons([tuple(p) for p in V],[tuple(int(i) for i in q) for q in tr[(HD[tr].min(1)>.5)&~ear[tr].any(1)]])
    dir_=lambda el,az:np.array([np.sin(az)*np.cos(el),np.sin(el),np.cos(az)*np.cos(el)]);R=np.radians
    PO,UVs,FA_,SR=[],[],[],[];nv=0
    # couches : (nombre par côté, écart au crâne, largeur, longueur)
    couches=[(26,.035,2.4,1.0),(30,.115,1.5,1.03),(26,.165,1.15,.98),(16,.19,.5,1.0)] if niv==0 else [(13,.05,2.6,1.0),(12,.12,2.0,1.0)]
    ns=[17,9][min(niv,1)];global COUCHES;COUCHES=[c[0] for c in couches],ns
    for ci,(n,off,larg,lg) in enumerate(couches):
        for s in(1,-1):
            def guide(t,j=0.):
                """une mèche : racine sur la raie, tour du crâne, puis chute libre"""
                el=R(32+113*t);d0=np.array([.012*s,np.sin(el),np.cos(el)]);az=R(np.interp(t,[0,.25,.6,1],[47,80,130,178]))*s;d1=dir_(R(np.interp(t,[0,.3,1],[2,-4,-12])),az);P=[]
                for u in np.linspace(0,1,12):
                    w=np.arccos(np.clip(nrm(d0)@d1,-1,1));d=(np.sin((1-u)*w)*nrm(d0)+np.sin(u*w)*d1)/np.sin(w);d=nrm(d);q=crane.ray_cast(Vector(C+d*4*ip),Vector(-d),4*ip);rr=np.linalg.norm(np.array(q[0])-C) if q[0] is not None else 1.5*ip
                    ep=off*(.35+.65*st(0,.35,u))+.05*st(.1,.6,u)*(1-.3*t);P.append(C+d*(rr+ep*ip))
                b=np.array(P[-1]);L=(np.interp(t,[0,.3,1],[4.6,4.9,4.6])+e_[0]*.35)*lg*ip;k=10;v=nrm(np.array(P[-1])-np.array(P[-2]))
                for i in range(1,k+1):
                    f=i/k;v=nrm(v*.45+np.array([-.05*s*st(.0,.4,f)*(1-t*.6),-1,.10*(1-t)-.03])*.55);b=b+v*L/k
                    q=corps.find_nearest(Vector(b));p,nn=np.array(q[0]),np.array(q[1]);h=(b-p)@nn;mi=(off+.06)*ip
                    if h<mi and np.linalg.norm(b-p)<1.2*ip:b=b+nn*(mi-h)*np.array([1,.0,1])
                    P.append(b.copy())
                P=np.array(P)
                # adoucit la ligne
                for _ in range(3):P[1:-1]=P[1:-1]*.5+(P[:-2]+P[2:])*.25
                return P
            for i in range(n):
                t=(i+.5+(r.uniform(-.3,.3) if ci else 0))/n;t=t**1.12;e_=r.normal(size=4);dt=larg/n*.5
                A,B=guide(max(t-dt,0)),guide(min(t+dt,1));l=lambda P:np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
                q=np.linspace(0,1,ns)**.92;la,lb=l(A),l(B);A=np.stack([np.interp(q*la[-1],la,A[:,k]) for k in range(3)],1);B=np.stack([np.interp(q*lb[-1],lb,B[:,k]) for k in range(3)],1)
                M=(A+B)/2;D=(B-A)/2;pin=1-.55*st(.75,1,q)*(ci>0);on=(np.sin(q*7+e_[1]*3)*.022+np.sin(q*13+e_[2]*3)*.010)*st(.25,.6,q)*ip;ou=nrm(M-C)*[1,0,1]
                M=M+ou*(on*(.3 if ci==0 else 1))[:,None];D=D*pin[:,None]
                # couleur : colonne de l'image (0 noir, 1 sarcelle, 2 bleu nuit)
                c=0
                if s<0:c=1 if .03<t<.30 else (2 if .33<t<.42 else 0)
                else:c=1 if t<.075 else (2 if .11<t<.40 else 0)
                if c and ci and r.uniform()<.22:c=0
                if ci==3:c=c if r.uniform()<.6 else 0
                ma=.05 if ci==0 else .004;u0=c/3+ma;larg_u=1/3-2*ma
                f=r.uniform()<.5
                for k in range(ns):
                    for w,z in((-1,0),(1,1)):PO.append(M[k]+D[k]*w);UVs.append((u0+larg_u*((1-z) if f else z),q[k]));SR.append((q[k],t))
                for k in range(ns-1):a_=nv+k*2;FA_+=[(a_,a_+1,a_+2),(a_+1,a_+3,a_+2)] if s<0 else [(a_,a_+2,a_+1),(a_+1,a_+2,a_+3)]
                nv+=ns*2
    P=np.array(PO);F=np.array(FA_);N=nrm(vnormals(P,F)*.45+nrm((P-C)*[1,.55,1])*.8);return P,F,np.array(UVs),N,np.array(SR)
def image_cheveux(S=512,couleurs=((.105,.088,.082),(.045,.27,.28),(.07,.10,.40)),seed=8):
    r=np.random.default_rng(seed);im=np.zeros((S,S,4));w=S//3
    for c,co in enumerate(couleurs):
        x0=int(c/3*S);W=int((c+1)/3*S)-x0;x=np.arange(W);y=np.arange(S)/S
        f1=gaussian_filter(r.normal(size=(S,W)),(70,.7));f2=gaussian_filter(r.normal(size=(S,W)),(90,2.6));f1/=f1.std();f2/=f2.std();lu=np.clip(1+f1*.34+f2*.30,.25,2.4)
        rac=1-st(.10,.34,y+f2.mean(1)*0)[:,None]*np.ones((1,W));rac=np.clip(rac+f1*.10*(rac>0)*(rac<1),0,1);base=np.array(couleurs[0])*np.array([1.45,1.25,1.1]);col=(np.array(co)*(1-rac[...,None])+base*rac[...,None])*lu[...,None]
        # bords et pointes effilochés
        e=np.minimum(x,W-1-x)/W;d=gaussian_filter(r.normal(size=(1,W)),(0,.8))[0];d/=d.std();al=np.clip((e[None]*13-.35+f1*.55),0,1);long_=.93+d*.045;al*=np.clip((long_[None]-y[:,None])*26,0,1);al*=np.clip(1.25+f2*.35-.6*st(.55,1,y)[:,None]*(f1>.9),0,1)
        im[:,x0:x0+W,:3]=col;im[:,x0:x0+W,3]=al
    return im
def cils_(V,an,S5_=None,graine=6):
    """cils modélisés un par un, attachés au bord de la paupière"""
    r=np.random.default_rng(graine);m=HD[btr].min(1)>.5;tr=btr[m];t=BVHTree.FromPolygons([tuple(p) for p in V],[tuple(int(i) for i in q) for q in tr]);J=joints(V);RV,RW,OF,F=[],[],[],[];nv=0
    for s,ha,ba in((1,[263,466,388,387,386,385,384,398,362],[263,249,390,373,374,380,381,382,362]),(-1,[33,246,161,160,159,158,157,173,133],[33,7,163,144,145,153,154,155,133])):
        e=J[BI['eyeL' if s>0 else 'eyeR']]
        for haut,ids in((1,ha),(0,ba)):
            q=an[ids].copy();c=CubicSpline(np.arange(len(ids)),q[:,:2]);n=58 if haut else 30
            for i in range(n):
                u=(i+r.uniform(.2,.8))/n;u=u*.93;p2=c(u*(len(ids)-1))
                # point du bord : le plus avancé de la peau autour de l'œil
                d=np.array([p2[0],p2[1],e[2]])-e;rad=np.hypot(d[0],d[1]);k=(rad+.012)/rad;h=t.ray_cast(Vector((e[0]+d[0]*k,e[1]+d[1]*k,e[2]+1)),Vector((0,0,-1)),1.2)
                if h[0] is None:continue
                T_=tr[h[2]];A=V[T_];p=np.array(h[0]);v0,v1,v2=A[1]-A[0],A[2]-A[0],p-A[0];d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1;de=d00*d11-d01*d01;b=(d11*d20-d01*d21)/de;g=(d00*d21-d01*d20)/de;w=np.array([1-b-g,b,g])
                ext=1-u  # 1 : coin externe
                L=(.052+.062*st(.15,.85,ext)-.030*st(.9,1,ext)*0)*(1 if haut else .46)*r.uniform(.78,1.12)*(1.0 if haut else 1);lat=s*(np.interp(ext,[0,.35,1],[-.30,.05,.95])+r.normal()*.10);o=np.array([lat,.18 if haut else -.55,1.0]);o/=np.linalg.norm(o);up=np.array([lat*.4,1.0,.1]) if haut else np.array([lat*.4,-.35,.3])
                pts=[p-o*.006];dd=o.copy()
                for j in range(3):dd=nrm(dd+up*(.42 if haut else .16));pts.append(pts[-1]+dd*L/3)
                la=nrm(np.cross(dd,[0,0,1.0])+np.array([1e-3,0,0]));wd=np.array([.0044,.0040,.0026,.0003])*(1 if haut else .7)
                for j in range(4):
                    for z in(-1,1):RV.append(T_);RW.append(w);OF.append(pts[j]+la*wd[j]*z-p)
                for j in range(3):a=nv+j*2;F+=[(a,a+1,a+2),(a+1,a+3,a+2)]
                nv+=8
    return np.array(RV),np.array(RW),np.array(OF),np.array(F)

def oeil(n,ir,iris=(.23,.135,.075),clair=(.46,.30,.17)):
    """un œil vu de face : n pixels de large, iris de rayon ir (fraction du rayon)"""
    y,x=(np.mgrid[0:n,0:n]+.5)/n*2-1;r=np.hypot(x,y);a=np.arctan2(y,x);b=lambda s:(lambda q:q/q.std())(gaussian_filter(rng.normal(size=(n,n)),s))
    st=lambda a_,b_,v:(lambda t:t*t*(3-2*t))(np.clip((v-a_)/(b_-a_),0,1))
    scl=np.array([.68,.645,.62])*(1+b(n*.03)[...,None]*.012);rouge=st(.42,1.0,r);scl=scl*(1-rouge[...,None]*np.array([.10,.24,.26]))
    # veinules
    v=np.zeros((n,n))
    for _ in range(46):
        t=rng.uniform(0,6.283);R=rng.uniform(.75,1.0);p=np.array([np.cos(t),np.sin(t)])*R;d=-p/np.linalg.norm(p);L=int(rng.uniform(.12,.42)*n/2);f=rng.uniform(.25,.8)
        for k in range(L):
            d=d+rng.normal(size=2)*.16+(-p/np.linalg.norm(p))*.04;d/=np.linalg.norm(d);p=p+d*2/n;i,j=int((p[1]+1)/2*n),int((p[0]+1)/2*n)
            if 0<=i<n and 0<=j<n and np.hypot(*p)>ir*1.15:v[i,j]=max(v[i,j],f*(1-k/L))
    v=gaussian_filter(v,.0011*n+.35)*2.2;scl=scl*(1-np.clip(v,0,.7)[...,None]*np.array([.14,.42,.42]))
    # iris : fibres rayonnantes, collerette, anneau sombre
    q=r/ir;pu=.36;m=2048;ang=((a/(2*np.pi)+.5)*m).astype(int)%m;f1=gaussian_filter(rng.normal(size=m),1.6,mode='wrap');f2=gaussian_filter(rng.normal(size=m),5,mode='wrap');f1/=f1.std();f2/=f2.std()
    fib=f1[ang]*.55+f2[(ang+(q*18).astype(int))%m]*.45;fib=gaussian_filter(fib,.0016*n+.3)
    c0,c1=np.array(iris),np.array(clair);t=np.clip(.42+fib*.24+(1-np.abs(q-.55)/.30).clip(0,1)*.38-st(.72,1.0,q)*.5,0,1)[...,None];col=c0*(1-t)+c1*t
    col=col*(1-st(.80,1.02,q)*.78)[...,None];col=col*(1-st(pu+.07,pu-.01,q)*.97)[...,None]
    # la lumière traverse l'iris du côté opposé à la source (en haut) : bas plus clair
    col=col*(1+.42*np.clip(y/ir,-1,1)*st(.35,.7,q))[...,None]
    k=st(1.05,.95,q)[...,None];return scl*(1-k)+col*k
def planche(S=1024,**k):
    o=np.ones((S,S,3))*np.array([.60,.52,.50])
    # centres et rayons de la planche MakeHuman : deux yeux, iris de 0,115 de l'image
    for cx,cy in((.708,.298),(.291,.711)):
        n=int(.60*S)//2*2;e=oeil(n,.115/.30,**k);x0,y0=int(cx*S)-n//2,int(cy*S)-n//2;y,x=(np.mgrid[0:n,0:n]+.5)/n*2-1;m=np.hypot(x,y)<.99
        X0,Y0,X1,Y1=max(x0,0),max(y0,0),min(x0+n,S),min(y0+n,S);s=(slice(Y0,Y1),slice(X0,X1));u=(slice(Y0-y0,Y1-y0),slice(X0-x0,X1-x0));o[s]=np.where(m[u][...,None],e[u],o[s])
    return o
