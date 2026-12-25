# Suite de build_tetes.py : la peau du visage, peinte par le code (aucune photo). 0,5 = teint exact du personnage, multiplié par le jeu.
# Couleur : sang sous la peau, pores, creux, lèvres striées, sourcils poil à poil, ras des cils. Relief : rouge et vert ; le bleu porte la brillance.
VIS=(.752,.383,.262);rng=np.random.default_rng(5)
def bruit(S,s):
    n=gaussian_filter(rng.normal(size=(S,S)),s,mode='wrap');return n/n.std()
def raster(tr,tu,attrs,S):
    """attributs interpolés pour chaque point de l'image (découpe VIS)"""
    uv=np.stack([(UV[tu][...,0]-VIS[0])/VIS[2],((1-UV[tu][...,1])-VIS[1])/VIS[2]],-1)*S;A=attrs[tr];out=np.zeros((S,S,A.shape[-1]));ok=np.zeros((S,S),bool)
    for t,a in zip(uv,A):
        x0,y0=np.floor(t.min(0)-1.5).astype(int);x1,y1=np.ceil(t.max(0)+1.5).astype(int);x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,S),min(y1,S)
        if x0>=x1 or y0>=y1:continue
        y,x=np.mgrid[y0:y1,x0:x1];p=np.stack([x+.5,y+.5],-1);d=(t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(t[1,1]-t[0,1])
        if abs(d)<1e-9:continue
        b=((p[...,0]-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(p[...,1]-t[0,1]))/d;c=((t[1,0]-t[0,0])*(p[...,1]-t[0,1])-(p[...,0]-t[0,0])*(t[1,1]-t[0,1]))/d;w=np.stack([1-b-c,b,c],-1)
        dedans=(w>-1e-6).all(-1);marge=(w>-.35).all(-1);q=w@a;sl=(slice(y0,y1),slice(x0,x1))
        m=marge&~ok[sl];out[sl][m]=q[m];out[sl][dedans]=q[dedans];ok[sl]|=dedans
    return out,ok
def occlusion(V,tr,pts,nr,n=96,portee=.55):
    """lumière du ciel reçue par chaque sommet : creux des yeux, narines, sous les lèvres et le menton"""
    t=BVHTree.FromPolygons([tuple(p) for p in V],[tuple(int(i) for i in q) for q in tr]);g=(1+5**.5)/2;k=np.arange(n);z=1-(k+.5)/n;r=np.sqrt(1-z*z);D=np.stack([r*np.cos(2*np.pi*k/g),r*np.sin(2*np.pi*k/g),z],1);o=np.zeros(len(pts));w=z
    for i,(p,m) in enumerate(zip(pts,nr)):
        a=np.array([0,1,0]) if abs(m[1])<.9 else np.array([1,0,0]);u=np.cross(a,m);u/=np.linalg.norm(u);v=np.cross(m,u);q=p+m*.006;s=0
        for d,c in zip(D,w):
            h=t.ray_cast(Vector(q),Vector(u*d[0]+v*d[1]+m*d[2]),portee)
            if h[0] is not None:s+=c*(1-(h[3]/portee)**.7)
        o[i]=1-s/w.sum()
    return o
LEV=[61,146,91,181,84,17,314,405,321,375,291,409,270,269,267,0,37,39,40,185]
LEI=[78,95,88,178,87,14,317,402,318,324,308,415,310,311,312,13,82,81,80,191]
OEL=[33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246];OER=[263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466]
def poly_dist(XY,pts,S=2400,lo=None,et=1.6):
    """distance signée (dm) à un contour fermé, négative dedans ; contour adouci par une courbe"""
    from scipy.interpolate import splprep,splev
    q=np.asarray(pts);tck,_=splprep(np.r_[q,q[:1]].T,s=0.0004*len(q)*.02,per=True);c=np.stack(splev(np.linspace(0,1,400,endpoint=False),tck),-1);k=cKDTree(c);d,_=k.query(XY.reshape(-1,2),distance_upper_bound=et);d[~np.isfinite(d)]=et;d=d.reshape(XY.shape[:2])
    x,y=XY[...,0],XY[...,1];ins=np.zeros(x.shape,bool);j=len(c)-1
    b=(x>c[:,0].min())&(x<c[:,0].max())&(y>c[:,1].min())&(y<c[:,1].max());X,Y=x[b],y[b];I=np.zeros(X.shape,bool)
    for i in range(len(c)):
        a0,a1=c[i],c[j];t=((a0[1]>Y)!=(a1[1]>Y))&(X<(a1[0]-a0[0])*(Y-a0[1])/(a1[1]-a0[1]+1e-12)+a0[0]);I^=t;j=i
    ins[b]=I;return np.where(ins,-d,d)
def peindre(V,an,st_,base=None,S=1024,ao=None):
    """an : 478 points du visage posés sur la peau (dm). Rend couleur (0.5 = teint exact), normale + brillance."""
    N=vnormals(V,btr);m=(HD[btr].mean(1)+WB[btr][...,BI['neck']].mean(1)>.3);tr,tu=btr[m],btu[m]
    for b_ in OEIL:
        if V is BODY[b_]:tr,tu=TRIS[b_];N=vnormals(V,tr)
    vv=np.unique(tr);o=np.ones(NV)
    if ao is None:o[vv]=occlusion(V,tr,V[vv],N[vv]);ao=o
    else:o=ao
    C=np.zeros(NV)  # courbure : arêtes claires, creux sombres
    ed=np.unique(np.sort(np.concatenate([bf[:,[1,2]],bf[:,[2,3]],bf[:,[3,4]],bf[:,[4,1]]]),1),axis=0);Q=np.zeros_like(V);n=np.zeros(NV)
    for i,j in((0,1),(1,0)):np.add.at(Q,ed[:,i],V[ed[:,j]]);np.add.at(n,ed[:,i],1)
    C=((V-Q/np.maximum(n,1)[:,None])*N).sum(1)
    A,ok=raster(tr,tu,np.concatenate([V,N,o[:,None],C[:,None],HD[:,None]],1),S);P,Nn,O,Cu,hd=A[...,:3],A[...,3:6],np.clip(A[...,6],0,1),A[...,7],A[...,8]
    e=oeil_(V);ip=2*e[0];x,y,z=P[...,0]/ip,(P[...,1]-e[1])/ip,(P[...,2]-e[2])/ip;ax=np.abs(x);dev=st(-.35,.15,z)*st(.0,.35,Nn[...,2]+.25)
    B={s:bruit(S,s*S/1024) for s in(.6,.9,1.4,2.5,5,14,34)}
    XY=P[...,:2]
    col=np.ones((S,S,3))*.5
    # --- zones du visage : sang sous la peau (joues, nez, oreilles, menton), front plus doré, contour des yeux plus sombre
    g=lambda cx,cy,sx,sy:np.exp(-((ax-cx)/sx)**2-((y-cy)/sy)**2)*dev
    R=st_
    rouge=g(.62,-.62,.34,.26)*.9+g(0,-.58,.16,.13)*1.0+g(.20,-.66,.10,.10)*.7+g(0,-1.48,.22,.14)*.45+st(1.05,1.25,ax)*st(-.95,-.6,y)*st(.35,.1,y)*.8
    dore=g(0,.75,.7,.35)*.8+g(.3,-1.15,.18,.3)*.3
    sombre=g(.50,-.20,.26,.10)*.55+g(.30,-.10,.10,.16)*.5+g(.52,.17,.32,.12)*.55
    tache=B[34]*.35+B[14]*.4+B[5]*.35
    col*=1+rouge[...,None]*np.array([.045,-.060,-.045])*R.get('sang',1)
    col*=1+dore[...,None]*np.array([.012,.012,-.03])
    col*=1-sombre[...,None]*np.array([.10,.125,.115])*R.get('cerne',1)
    col*=1+tache[...,None]*np.array([.010,.017,.017])+B[2.5][...,None]*np.array([.009,.013,.013])+B[.9][...,None]*.011
    # contour : sous les pommettes et côtés du front
    creux=(np.exp(-((y+.62+(ax-.75)*.75)/.13)**2)*st(.55,.85,ax)*st(1.35,1.05,ax)*.5+st(.75,1.05,ax)*st(.55,.9,y)*.35)*R.get('contour',.6);col*=1-creux[...,None]*np.array([.10,.13,.13])
    lum=(g(.55,-.36,.24,.09)*.6+np.exp(-(x/.055)**2)*st(-.62,-.4,y)*st(.05,-.1,y)*dev*.6+g(0,.5,.25,.2)*.3)*R.get('lumiere',.7);col*=1+lum[...,None]*np.array([.05,.05,.045])
    # grain : pores
    pz=(g(0,-.35,.62,.55)+g(0,.6,.6,.4)*.6)*dev;p1=np.clip(-(B[.9]*.75+B[1.4]*.65)-1.15,0,2)*.5;pores=p1*(.35+.65*np.clip(pz,0,1))*(hd>.4)
    col*=1-pores[...,None]*np.array([.09,.12,.12])*R.get('pores',1)
    # rares grains de beauté
    for _ in range(R.get('grains',7)):
        a,b=rng.uniform(-.9,.9),rng.uniform(-1.5,.9);d=np.hypot(x-a,y-b);r=rng.uniform(.008,.016);col*=1-(st(r*1.5,r*.5,d)*dev)[...,None]*np.array([.30,.42,.45])*rng.uniform(.4,1)
    # --- ombres douces de la géométrie (teintées : la lumière rougit dans les creux)
    oc=np.clip((O-.25)/.60,0,1);oc=gaussian_filter(oc,1.2*S/1024);fo=R.get('ao',1);oc=np.maximum(oc,.12);col*=np.stack([oc**(.30*fo),oc**(.50*fo),oc**(.52*fo)],-1);col*=1+np.clip(gaussian_filter(Cu,2*S/1024)*3.2,-.07,.05)[...,None]
    # --- lèvres
    lo=poly_dist(XY,an[LEV][:,:2]);w=.012;L=st(w,-w,lo+B[5]*.002)*dev;Le=st(.045,.0,np.abs(lo+.0))*dev*(lo<.02)
    li=an[LEI];ym=np.interp(P[...,0],np.sort(li[[0,4,5,6,10]][:,0]),li[[0,4,5,6,10]][np.argsort(li[[0,4,5,6,10]][:,0])][:,1]);dl=P[...,1]-ym   # >0 : lèvre du haut
    c=np.array(R['levre']);haut=st(-.01,.02,dl);Lc=c*(1-.16*haut)[...,None]
    rid=np.sin((P[...,0]*(1+.25*np.abs(dl)*4))*150+B[14]*1.6+B[5]*.7)*.5+B[1.4]*.45
    bord=st(.0,-.10,lo);Lc=Lc*(1+rid[...,None]*.040)*(1-(1-bord)[...,None]*np.array([.10,.13,.10])*R.get('ourlet',1))*(1-.42*bosse(dl,.020)[...,None])*(1+bosse(dl+.10,.05)[...,None]*.10)*(.72+.28*oc[...,None]**.7)
    k=L[...,None]*R.get('fond_levre',.92);col=col*(1-k)+Lc*k
    clair=bosse(lo-.03,.022)*st(.35,.1,ax)*(dl>0)*dev;col*=1+clair[...,None]*.05                # arc clair au-dessus de la lèvre
    # --- yeux : ras des cils, trait, coin interne rosé
    do=np.minimum(poly_dist(XY,an[OEL][:,:2]),poly_dist(XY,an[OER][:,:2]));yo=np.where(x>0,1,1)
    exL=an[263][:2];inL=an[362][:2]
    if exL[0]<0:exL=exL*[-1,1];inL=inL*[-1,1]
    ligne=inL[1]+(exL[1]-inL[1])*np.clip((np.abs(P[...,0])-inL[0])/(exL[0]-inL[0]),0,1);sup=st(-.02,.02,P[...,1]-ligne);proche=(np.abs(ax-.5)<.62)&(np.abs(y)<.4)
    pau=st(.17,.02,do)*proche*dev;col*=1-(pau*sup)[...,None]*np.array([.75,.90,.95])*R.get('fard',.18)
    rac=st(.026,.004,do)*proche*(.45+.55*sup);col*=1-rac[...,None]*np.array([.62,.72,.74])*R.get('cils',1)
    if R.get('trait'):
        t=np.clip((np.abs(P[...,0])-inL[0])/(exL[0]-inL[0]),-.2,1.6);ep=.010+.020*np.clip(t,0,1)**1.5;l1=st(ep*1.25,ep*.75,do)*sup*(t>0)*st(1.14,1.0,t)*proche
        # aile : petit trait qui prolonge vers la tempe
        a=np.array(exL);b=a+np.array([.105,.055])*R['trait'];q=np.stack([np.abs(P[...,0]),P[...,1]],-1);ab=b-a;h=np.clip(((q-a)@ab)/(ab@ab),0,1);da=np.linalg.norm(q-a-h[...,None]*ab,axis=-1);l2=st(.030,.016,da/(1.02-h*.98))*(dev>.05)
        l2=st(1.2,.75,da/np.maximum(.024*(1-h)+.002,1e-4));tr_=np.clip(np.maximum(l1,l2),0,1)*.93;col=col*(1-tr_[...,None])+np.array([.075,.06,.06])*tr_[...,None]
    coin=np.exp(-((np.abs(P[...,0])-inL[0]+.005)/.022)**2-((P[...,1]-inL[1])/.018)**2)*dev;col=col*(1-coin[...,None]*.5)+np.array([.62,.36,.34])*coin[...,None]*.5
    # --- sourcils poil à poil
    im=sourcils(P,x,y,z,dev,R,S);col=col*(1-im[...,None])+np.array(R.get('poil',[.085,.065,.06]))*im[...,None]
    # ombre de barbe rasée
    if R.get('rase'):
        ba=np.maximum(np.exp(-((y+1.42)/.42)**2)*st(1.25,.95,ax),np.exp(-((y+.86)/.10)**2)*st(.60,.42,ax))*st(.0,.03,lo)*st(.45,.75,np.hypot(ax*1.0,(y+.2)*.75))*dev*(1-.0*x);gr=np.clip(.62+B[.6]*.30+B[.9]*.2,0,1.3);col*=1-(ba*gr)[...,None]*np.array([.42,.40,.36])*R['rase']
    # le crâne, les tempes et les bords rejoignent la peau du corps
    if base is not None:
        lb=gaussian_filter(base@np.array([.3,.59,.11]),9*S/1024);cr=np.maximum(st(.41,.31,lb)*np.maximum(st(.35,.7,y),st(.92,1.12,ax)*st(-.35,.05,y)),st(1.12,1.38,y));cr=gaussian_filter(np.clip(cr,0,1),4*S/1024);yy,xx=np.mgrid[0:S,0:S]/S;bo=np.minimum.reduce([xx,yy,1-xx,1-yy]);cr=np.maximum(cr,st(.05,.012,bo));cr[~ok]=1;col=col*(1-cr[...,None])+base*cr[...,None]
    # duvet le long de la racine des cheveux
    col=np.clip(col,0,1);dd,nn=distance_transform_edt(~ok,return_indices=True);bord=~ok&(dd<16*S/1024);col[bord]=col[nn[0],nn[1]][bord];trou=~ok;trou[:int(.12*S)]=trou[int(.88*S):]=False;trou[:,:int(.2*S)]=trou[:,int(.75*S):]=False;col[trou]=col[nn[0],nn[1]][trou]*.62   # intérieur de la bouche et des paupières
    bou=trou&(np.abs(x)<.6);bou[:, :int(.5*S)]=False   # la bouche est à droite de l'image (visage couché)
    lev=distance_transform_edt(~bou);k=st(26*S/1024,8*S/1024,lev)[...,None];col=col*(1-k)+np.array([.27,.165,.16])*k   # l'intérieur des lèvres s'assombrit vers la bouche
    # --- relief et brillance
    h=-pores*.55+B[.6]*.03*(hd>.4)+B[1.4]*.035+L*rid*.10+im*.10-coin*.1;gy,gx=np.gradient(gaussian_filter(h,.5));f=2.2*R.get('relief',1);nx,ny=-gx*f,gy*f
    br=.50-.12*np.clip(g(0,-.35,.13,.38)+g(0,.6,.45,.3)*.8+g(.55,-.36,.22,.12)*.7+g(0,-1.5,.15,.1)*.5,0,1)+B[5]*.010+pores*.08;br=np.where(L>.5,.33+.05*rid*.4,br);br=np.where(im>.3,.62,br)
    no=np.stack([np.clip(nx*.5+.5,0,1),np.clip(ny*.5+.5,0,1),np.clip(br,0,.9)],-1);no[~ok]=[.5,.5,.52];no[bord]=no[nn[0],nn[1]][bord];kb=np.clip(k[...,0],0,1);no[...,2]=no[...,2]*(1-kb)+.8*kb;no[trou]=[.5,.5,.85]
    return col,no,dict(P=P,x=x,y=y,z=z,ok=ok,ao=ao,L=L,do=do,dev=dev)
def sourcils(P,x,y,z,dev,R,S):
    """chaque poil est un trait fin ; on les trace dans l'image, à travers la carte des positions"""
    b=R['sourcil'];K=3;im=Image.new('L',(S*K,S*K),0);d=ImageDraw.Draw(im);f=(dev>.2)&(y>.02)&(y<.75);iy,ix=np.where(f)
    k=cKDTree(np.stack([x[f],y[f]],1));cx=np.array(b['x']);cy=np.array(b['y']);ep=np.array(b['e']);r=np.random.default_rng(b.get('g',3))
    for s in(1,-1):
        for i in range(b.get('n',620)):
            t=r.uniform(0,1)**.92;px=np.interp(t,np.linspace(0,1,len(cx)),cx);py=np.interp(t,np.linspace(0,1,len(cy)),cy);e=np.interp(t,np.linspace(0,1,len(ep)),ep);v=r.uniform(-1,1);v=np.sign(v)*abs(v)**.8
            # direction : dressés à la naissance du sourcil, couchés vers la tempe
            a=np.radians(np.interp(t,[0,.12,.35,.7,1],[82,58,28,4,-22])+(-v*14)+r.normal()*6);l=b.get('l',.10)*np.interp(t,[0,.2,.8,1],[.75,1,.9,.6])*r.uniform(.75,1.2);p=np.array([px+r.normal()*.004,py+v*e]);pts=[]
            for j in range(6):
                pts.append(p.copy());a-=np.radians(6 if v>0 else -4);p=p+np.array([np.cos(a),np.sin(a)])*l/5
            pts=np.array(pts);pts[:,0]*=s;dd,q=k.query(pts)
            if dd.max()>.02:continue
            w=r.uniform(.8,1.5)*S/1024
            for j in range(5):
                a0,a1=q[j],q[j+1];d.line([((ix[a0]+.5)*K,(iy[a0]+.5)*K),((ix[a1]+.5)*K,(iy[a1]+.5)*K)],fill=int(255*r.uniform(.6,.95)),width=max(1,int(round(w*K*(1-.15*j)*.8))))
    a=np.asarray(im.resize((S,S),Image.BOX)).astype(float)/255;t=(np.abs(x)-cx[0])/(cx[-1]-cx[0]);yc=np.interp(t,np.linspace(0,1,len(cy)),cy);ec=np.interp(t,np.linspace(0,1,len(ep)),ep);fond=st(1.35,.5,np.abs(y-yc)/ec)*st(-.03,.10,t)*st(1.02,.92,t)*dev*b.get('fond',.45)
    return np.clip(1-(1-a*.95)*(1-fond),0,.96)
