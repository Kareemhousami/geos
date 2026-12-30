import sys,random,time,math,collections,json,shapely,warnings
from shapely import *
from shapely.geometry import *
from exact import *
warnings.simplefilter('ignore')
seed,secs=int(sys.argv[1]),float(sys.argv[2]); R=random.Random(seed); t0=time.time(); n=0; bad=collections.OrderedDict()
def c(k): return (R.randint(0,k),R.randint(0,k))
def poly(k):
    for _ in range(60):
        r=R.random()
        if r<.35: p=Polygon([c(k) for _ in range(R.randint(3,6))])
        elif r<.55: (x,y),(u,v)=c(k),c(k); p=box(min(x,u),min(y,v),max(x,u)+1,max(y,v)+1)
        elif r<.75: p=MultiPoint([c(k) for _ in range(R.randint(4,9))]).convex_hull
        else:
            p=box(0,0,k+R.randint(0,2),k+R.randint(0,2)); hs=[]
            for _ in range(R.randint(1,3)):
                h=Polygon([c(k) for _ in range(R.randint(3,4))])
                if h.is_valid and not h.is_empty: hs.append(list(h.exterior.coords))
            p=Polygon(p.exterior.coords,hs)
        if p.geom_type=='Polygon' and p.is_valid and not p.is_empty: return p
    return box(0,0,1,1)
def geom(k):
    r=R.random()
    if r<.42: return poly(k)
    if r<.52:
        for _ in range(20):
            m=MultiPolygon([poly(k) for _ in range(R.randint(2,3))])
            if m.is_valid: return m
        return poly(k)
    if r<.72: return LineString([c(k) for _ in range(R.randint(2,5))])
    if r<.82: return MultiLineString([[c(k) for _ in range(R.randint(2,4))] for _ in range(R.randint(2,3))])
    if r<.9: return Point(c(k))
    return MultiPoint([c(k) for _ in range(R.randint(2,4))])
def deg(g):
    return any(len(set(map(tuple,shapely.get_coordinates(l).tolist())))<2 for l in shapely.get_parts(g) if l.geom_type=='LineString')
def rep(k,*a):
    b=bad.setdefault(k,[0,None,10**9]); b[0]+=1; s=sum(len(str(x)) for x in a)
    if s<b[2]: b[1]=' | '.join(map(str,a)); b[2]=s
def mt(m,pat): return all(p=='*' or (p=='T' and x!='F') or p==x for x,p in zip(m,pat))
def tol(x): return 1e-9*(1+abs(x))
while time.time()-t0<secs:
    k=R.choice((2,3,4,6,9)); a,b=geom(k),geom(k)
    if deg(a) or deg(b): continue
    n+=1
    try: m,ar=analyse(a,b)
    except Exception as e: rep('ORACLE '+repr(e)[:60],a,b); continue
    try:
        g=relate(a,b)
        if g!=m: rep('relate',a,b,'got '+g,'want '+m)
        da,db=a.is_empty or shapely.get_dimensions(a),shapely.get_dimensions(b)
        W=dict(intersects=not mt(m,'FF*FF****'),disjoint=mt(m,'FF*FF****'),contains=mt(m,'T*****FF*'),within=mt(m,'T*F**F***'),covers=any(mt(m,p) for p in('T*****FF*','*T****FF*','***T**FF*','****T*FF*')),covered_by=any(mt(m,p) for p in('T*F**F***','*TF**F***','**FT*F***','**F*TF***')),equals=mt(m,'T*F**FFF*'),touches=not(da==0 and db==0) and any(mt(m,p) for p in('FT*******','F**T*****','F***T****')),
          crosses=mt(m,'T*T******') if da<db else mt(m,'T*****T**') if da>db else (mt(m,'0********') if da==1 else False),overlaps=da==db and mt(m,'1*T***T**' if da==1 else 'T*T***T**'),contains_properly=mt(m,'T**FF*FF*'))
        pa=from_wkb(to_wkb(a)); shapely.prepare(pa)
        for f,w in W.items():
            for nm,x in((f,a),('prepared '+f,pa)):
                v=bool(getattr(shapely,f)(x,b))
                if v!=w: rep(nm,a,b,'got',v,'want',w,m)
        d=math.sqrt(dist2(a,b)); 
        for nm,v in(('distance',shapely.distance(a,b)),('prepared distance',shapely.distance(pa,b)),('shortest_line',shapely.length(shortest_line(a,b))),('prepared shortest_line',shapely.length(shortest_line(pa,b)))):
            if abs(v-d)>1e-9: rep(nm,a,b,'got',v,'want',d)
        for e,w in((d*1.0001+1e-9,True),(d*.9999-1e-9,False)):
            if e>=0:
                for nm,x in(('dwithin',a),('prepared dwithin',pa)):
                    if bool(dwithin(x,b,e))!=w: rep(nm,a,b,e,'want',w)
        for op,key in((intersection,'i'),(union,'u'),(difference,'d'),(symmetric_difference,'e')):
            o=op(a,b)
            if not o.is_valid: rep(op.__name__+' invalid',a,b,o)
            if da==2 or db==2 or 1:
                if abs(shapely.area(o)-float(ar[key]))>1e-8: rep(op.__name__+' area',a,b,'got',shapely.area(o),'want',float(ar[key]),o)
            for gs in(1.0,):
                q=op(a,b,grid_size=gs)
                if not q.is_valid: rep(op.__name__+' grid invalid',a,b,q)
                if abs(shapely.area(q)-float(ar[key]))>12*k: rep(op.__name__+' grid area',a,b,shapely.area(q),float(ar[key]),q)
        o=shapely.length(intersection(a,b)) 
    except Exception as e: rep('EXC '+repr(e)[:90],a,b)
print(json.dumps(dict(n=n,bad=bad)))
