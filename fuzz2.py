import sys,re
src=open('fuzz.py').read(); exec(src[:src.index('while time.time()')])
from fractions import Fraction as Q
def area(g): return shapely.area(g)
def xarea(*gs):
    """exact area of the union of geometries (even-odd not needed), via analyse on pairs is limited to 2, so use slabs"""
    P=[G(g) for g in gs]; S=list({(min(s),max(s)) for p in P for s in p.all}); xs={p[0] for s in S for p in s}
    for i,s in enumerate(S):
        for t in S[:i]: xs|={p[0] for p in cross(s,t)}
    xs=sorted(xs); tot=Q(0)
    for x0,x1 in zip(xs,xs[1:]):
        xm=(x0+x1)/2; h=[]
        for a,b in S:
            if a[0]<=x0 and b[0]>=x1:
                f=lambda x:a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]); h.append((f(xm),f(x0),f(x1)))
        h.sort()
        for l,u in zip(h,h[1:]):
            if l[0]!=u[0] and any(p.loc((xm,(l[0]+u[0])/2))==0 for p in P): tot+=(u[1]-l[1]+u[2]-l[2])/2*(x1-x0)
    return float(tot)
def clip(rect,g): return float(analyse(g,rect)[1]['i'])
def ring_area_evenodd(cs):
    S=[(min(a,b),max(a,b)) for a,b in zip(cs,cs[1:]) if a!=b]; S=[((Q(a[0]),Q(a[1])),(Q(b[0]),Q(b[1]))) for a,b in S]; xs={p[0] for s in S for p in s}
    for i,s in enumerate(S):
        for t in S[:i]: xs|={p[0] for p in cross(s,t)}
    xs=sorted(xs); tot=Q(0)
    for x0,x1 in zip(xs,xs[1:]):
        h=[]
        for a,b in S:
            if a[0]<=x0 and b[0]>=x1:
                f=lambda x:a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]); h.append((f((x0+x1)/2),f(x0),f(x1)))
        h.sort()
        for l,u in zip(h[::2],h[1::2]): tot+=(u[1]-l[1]+u[2]-l[2])/2*(x1-x0)
    return float(tot)
OPS=['clip','makevalid','uunion','cov','buffer','hull','misc','setprec','simplify','lines','vor','offset','split']
if len(sys.argv)>3: OPS=sys.argv[3].split(',')
while time.time()-t0<secs:
    k=R.choice((2,3,4,6,9)); op=R.choice(OPS); n+=1; a=geom(k)
    if deg(a): continue
    try:
        if op=='clip':
            (x,y),(u,v)=c(k),c(k); 
            if x==u or y==v: continue
            r=box(min(x,u),min(y,v),max(x,u),max(y,v)); o=clip_by_rect(a,*r.bounds)
            if a.area:
                w=clip(r,a)
                if abs(o.area-w)>1e-8: rep('clip_by_rect area',a,r.bounds,'got',o.area,'want',w,o)
                if not o.is_valid: rep('clip_by_rect invalid',a,r.bounds,o)
        elif op=='makevalid':
            cs=[c(k) for _ in range(R.randint(3,8))]; p=Polygon(cs); w=ring_area_evenodd(cs+cs[:1])
            for m,kc in(('linework',True),('structure',True),('structure',False)):
                o=make_valid(p,method=m,keep_collapsed=kc)
                if not o.is_valid: rep('make_valid invalid '+m,p,o)
                if m=='linework' and abs(o.area-w)>1e-8: rep('make_valid area '+m,p,'got',o.area,'want',w,o)
            # validity itself
        elif op=='uunion':
            gs=[poly(k) for _ in range(R.randint(2,5))]; w=xarea(*gs)
            for nm,o in(('union_all',union_all(gs)),('unary_union coll',union_all([MultiPolygon(gs)])),('disjoint_subset',disjoint_subset_union_all(gs))):
                if abs(o.area-w)>1e-8: rep(nm+' area',GeometryCollection(gs),'got',o.area,'want',w,o)
                if not o.is_valid: rep(nm+' invalid',GeometryCollection(gs),o)
        elif op=='cov':
            pts=MultiPoint([c(k) for _ in range(R.randint(4,9))]); t=[g for g in delaunay_triangles(pts).geoms if g.area]
            if not t: continue
            if abs(sum(g.area for g in t)-pts.convex_hull.area)>1e-8: rep('delaunay area',pts,t)
            if any(not disjoint(MultiPoint(list(set(map(tuple,shapely.get_coordinates(pts).tolist()))-set(map(tuple,shapely.get_coordinates(g).tolist())))) or Point(),Point(g.centroid)) for g in t): pass
            R.shuffle(t); t=t[:R.randint(1,len(t))]
            if not coverage_is_valid(t): rep('coverage_is_valid false',GeometryCollection(t))
            o=coverage_union_all(t); w=xarea(*t)
            if abs(o.area-w)>1e-8: rep('coverage_union area',GeometryCollection(t),'got',o.area,'want',w,o)
            if not o.is_valid: rep('coverage_union invalid',GeometryCollection(t),o)
            s=coverage_simplify(t,R.choice((.5,1,2,5)))
            if not coverage_is_valid(s): rep('coverage_simplify breaks',GeometryCollection(t),GeometryCollection(list(s)))
            q=polygonize(shapely.boundary(t)) ; 
        elif op=='buffer':
            d=R.choice((.25,.5,1,1.5,2,-.25,-.5,-1)); o=a.buffer(d,quad_segs=8)
            if not o.is_valid: rep('buffer invalid',a,d,o)
            for _ in range(12):
                p=Point(R.uniform(-3,k+3),R.uniform(-3,k+3))
                if d>0: e=distance(p,a); ins=e<d*.98-1e-9; out=e>d*1.0000001
                else:
                    if not a.area: continue
                    e=distance(p,a.boundary) if contains(a,p) else -1; ins=e>-d*1.02+1e-9; out=e<-d*.9999999 
                if ins and not intersects(o,p): rep('buffer misses point'+(' neg' if d<0 else ''),a,d,p,'dist',e)
                if out and contains(o,p): rep('buffer has extra point'+(' neg' if d<0 else ''),a,d,p,'dist',e)
        elif op=='hull':
            h=a.convex_hull
            if h.area:
                if not covers(h.buffer(1e-9),a): rep('hull',a,h)
                m=minimum_rotated_rectangle(a)
                if not covers(m.buffer(1e-7),a): rep('min rect does not cover',a,m)
                cs=shapely.get_coordinates(h).tolist(); best=1e99
                for (x,y),(u,v) in zip(cs,cs[1:]):
                    L=math.hypot(u-x,v-y); ux,uy=(u-x)/L,(v-y)/L; s=[p[0]*ux+p[1]*uy for p in cs]; t=[p[1]*ux-p[0]*uy for p in cs]; best=min(best,(max(s)-min(s))*(max(t)-min(t)))
                if m.area>best*(1+1e-9)+1e-9: rep('min rect not minimal',a,'got',m.area,'best',best)
                b=minimum_bounding_radius(a); D=max(math.dist(p,q) for p in cs for q in cs)
                if b<D/2-1e-9 or b>D/math.sqrt(3)+1e-9: rep('min circle radius',a,b,D)
                ch=concave_hull(a,ratio=R.random(),allow_holes=False)
                if ch.area and (not ch.is_valid or not covers(ch.buffer(1e-9),MultiPoint(shapely.get_coordinates(a)))): rep('concave_hull',a,ch)
        elif op=='misc':
            p=a.representative_point()
            if not a.is_empty and not p.within(a) and not(a.length==0) and not p.intersects(a): rep('point_on_surface outside',a,p)
            if a.area:
                if G(a).loc((Q(p.x),Q(p.y)))!=0: rep('point_on_surface not interior',a,p)
                r,ctr=0,maximum_inscribed_circle(a,.001)
                if abs(ctr.length-distance(Point(ctr.coords[0]),a.boundary))>1e-6 or not covers(a,Point(ctr.coords[0])): rep('max inscribed circle',a,ctr)
                nn=a.normalize(); 
                if not equals(nn,a) or abs(nn.area-a.area)>1e-9: rep('normalize',a,nn)
                if not equals(remove_repeated_points(a),a): rep('remove_repeated',a)
            b=geom(k)
            if not deg(b):
                h=hausdorff_distance(a,b,densify=.05); s=hausdorff_distance(b,a,densify=.05)
                if abs(h-s)>1e-9: rep('hausdorff asymmetric',a,b,h,s)
                if a.geom_type==b.geom_type=='LineString':
                    f=frechet_distance(a,b)
                    if f<hausdorff_distance(a,b)-1e-9: rep('frechet<hausdorff',a,b,f)
        elif op=='setprec':
            s=affinity_scale(a) if False else shapely.transform(a,lambda x:x*.37+.11)
            for m in('valid_output','keep_collapsed'):
                o=set_precision(s,.5,mode=m)
                if not o.is_valid: rep('set_precision invalid '+m,s,o)
                if a.area and abs(o.area-s.area)>s.length*.8+1: rep('set_precision area '+m,s,s.area,o.area,o)
        elif op=='simplify':
            t=R.choice((0,.5,1,2,3))
            o=simplify(a,t,preserve_topology=True)
            if not o.is_valid: rep('simplify topo invalid',a,t,o)
            if o.is_empty and not a.is_empty or len(shapely.get_parts(o))!=len(shapely.get_parts(a)): rep('simplify topo loses part',a,t,o)
            if t==0 and not equals(o,a) and a.is_simple: rep('simplify 0 changes',a,o)
            if not o.is_empty and not a.is_empty and a.is_simple and hausdorff_distance(o,a)>t+1e-9 and a.geom_type=='LineString': rep('simplify too far',a,t,o,hausdorff_distance(o,a))
        elif op=='lines':
            ls=[LineString([c(k),c(k)]) for _ in range(R.randint(2,7))]; ls=[l for l in ls if l.length]
            if len(ls)<2: continue
            nd=node(MultiLineString(ls)); u=union_all(ls)
            if abs(nd.length-u.length)>1e-9 and not equals(nd,u): rep('node length',MultiLineString(ls),nd.length,u.length)
            m=line_merge(u)
            if abs(m.length-u.length)>1e-9: rep('line_merge length',u,m)
            ps=polygonize(list(shapely.get_parts(u))); fa=[g for g in ps.geoms]
            if fa:
                bu=union_all(fa); 
                if abs(sum(g.area for g in fa)-bu.area)>1e-8: rep('polygonize overlaps',u,ps)
            bl=build_area(u)
            sh=shared_paths(ls[0],ls[1])
        elif op=='vor':
            pts=MultiPoint(list({c(k) for _ in range(R.randint(3,8))}))
            if len(pts.geoms)<3: continue
            v=voronoi_polygons(pts,ordered=True)
            if len(v.geoms)!=len(pts.geoms): rep('voronoi count',pts,len(v.geoms)); continue
            for p,g in zip(pts.geoms,v.geoms):
                if not contains(g,p): rep('voronoi order/contain',pts,p,g)
            if abs(sum(g.area for g in v.geoms)-union_all(list(v.geoms)).area)>1e-6: rep('voronoi overlap',pts)
        elif op=='offset':
            l=LineString([c(k) for _ in range(R.randint(2,5))])
            if not l.length or not l.is_simple: continue
            d=R.choice((.5,1,-.5,-1,2)); o=offset_curve(l,d)
            if not o.is_empty and distance(o,l)<abs(d)*.95: rep('offset_curve too close',l,d,o,distance(o,l))
            if o.is_empty: rep('offset_curve empty',l,d)
        elif op=='split':
            from shapely.ops import split
            p=poly(k); l=LineString([c(k),c(k)])
            if l.length:
                o=split(p,l)
                if abs(sum(g.area for g in o.geoms)-p.area)>1e-8: rep('split area',p,l,o)
    except Exception as e: rep(f'EXC {op} '+repr(e)[:90],a,op)
print(json.dumps(dict(n=n,bad=bad)))
