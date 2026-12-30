"""Exact relate / overlay measures for small geometries, by building the arrangement of all segments with fractions."""
from fractions import Fraction as Q
import shapely
def parts(g):
    P,L,A=[],[],[]
    def rec(g):
        t=g.geom_type
        if g.is_empty: return
        if t=='Point': P.append((Q(g.x),Q(g.y)))
        elif t in('LineString','LinearRing'): L.append([(Q(x),Q(y)) for x,y in shapely.get_coordinates(g).tolist()])
        elif t=='Polygon': A.append([[(Q(x),Q(y)) for x,y in shapely.get_coordinates(r).tolist()] for r in [g.exterior,*g.interiors]])
        else:
            for h in g.geoms: rec(h)
    rec(g); return P,L,A
def segs(rs): return [(a,b) for r in rs for a,b in zip(r,r[1:]) if a!=b]
def orient(a,b,c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def onseg(p,a,b): return min(a[0],b[0])<=p[0]<=max(a[0],b[0]) and min(a[1],b[1])<=p[1]<=max(a[1],b[1]) and orient(a,b,p)==0
class G:
    def __init__(s,g):
        s.P,s.L,s.A=parts(g); s.ls=segs(s.L); s.ps=[segs(p) for p in s.A]; s.all=s.ls+[e for p in s.ps for e in p]
        end={}
        for l in s.L:
            if l[0]!=l[-1]:
                for q in(l[0],l[-1]): end[q]=end.get(q,0)+1
        s.end={q for q,n in end.items() if n%2}; s.deg=[l[0] for l in s.L if len(set(l))==1]
    def loc(s,p):
        """0 interior 1 boundary 2 exterior, union semantics of valid homogeneous geometries"""
        bd=False
        for es in s.ps:
            on=False; c=False
            for a,b in es:
                if onseg(p,a,b): on=True; break
                if (a[1]>p[1])!=(b[1]>p[1]):
                    if p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]: c=not c
            if on: bd=True
            elif c: return 0
        if bd: return 1
        for a,b in s.ls:
            if onseg(p,a,b): return 1 if p in s.end else 0
        return 0 if p in s.P or p in s.deg else 2
def cross(s,t):
    (a,b),(c,d)=s,t; r=[p for p in(c,d) if onseg(p,a,b)]+[p for p in(a,b) if onseg(p,c,d)]
    o1,o2,o3,o4=orient(a,b,c),orient(a,b,d),orient(c,d,a),orient(c,d,b)
    if (o1>0)!=(o2>0) and (o3>0)!=(o4>0) and o1*o2*o3*o4!=0 and o1!=o2:
        k=o3/(o3-o4); r.append((a[0]+k*(b[0]-a[0]),a[1]+k*(b[1]-a[1])))
    return r
def analyse(ga,gb):
    A,B=G(ga),G(gb); S=list({(min(s),max(s)) for s in A.all+B.all}); cut={s:{s[0],s[1]} for s in S}
    for i,s in enumerate(S):
        for t in S[:i]:
            for p in cross(s,t): cut[s].add(p); cut[t].add(p)
        for p in A.P+B.P+A.deg+B.deg:
            if onseg(p,*s): cut[s].add(p)
    M=[[-1]*3 for _ in range(3)]; M[2][2]=2
    def put(p,d):
        i,j=A.loc(p),B.loc(p); M[i][j]=max(M[i][j],d); return i,j
    V={p for c in cut.values() for p in c}|set(A.P)|set(B.P)|set(A.deg)|set(B.deg)
    for p in V: put(p,0)
    E={(a,b) for c in cut.values() for a,b in zip(sorted(c),sorted(c)[1:])}; ln=dict(i=0.,u=0.,d=0.,e=0.)
    for a,b in E:
        i,j=put(((a[0]+b[0])/2,(a[1]+b[1])/2),1)
    # areas: vertical slabs between all vertices
    xs=sorted({p[0] for p in V}); ar=dict(i=Q(0),u=Q(0),d=Q(0),e=Q(0))
    for x0,x1 in zip(xs,xs[1:]):
        xm=(x0+x1)/2; h=[]
        for a,b in E:
            if a[0]<=x0 and b[0]>=x1:
                f=lambda x:a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]); h.append((f(xm),f(x0),f(x1)))
        h.sort()
        for l,u in zip(h,h[1:]):
            if l[0]==u[0]: continue
            i,j=put((xm,(l[0]+u[0])/2),2); q=(u[1]-l[1]+u[2]-l[2])/2*(x1-x0); ia,ib=i==0,j==0
            if ia and ib: ar['i']+=q
            if ia or ib: ar['u']+=q
            if ia and not ib: ar['d']+=q
            if ia!=ib: ar['e']+=q
    return ''.join('F' if v<0 else str(v) for r in M for v in r),ar
def dist2(ga,gb):
    A,B=G(ga),G(gb)
    pa=A.P+A.deg+[p for s in A.all for p in s]; pb=B.P+B.deg+[p for s in B.all for p in s]
    if any(B.loc(p)<2 for p in pa) or any(A.loc(p)<2 for p in pb) or any(cross(s,t) for s in A.all for t in B.all): return Q(0)
    def ps(p,s):
        a,b=s; dx,dy=b[0]-a[0],b[1]-a[1]; t=max(Q(0),min(Q(1),((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy))); return (a[0]+t*dx-p[0])**2+(a[1]+t*dy-p[1])**2
    c=[(p[0]-q[0])**2+(p[1]-q[1])**2 for p in pa for q in pb]+[ps(p,s) for p in pa for s in B.all]+[ps(p,s) for p in pb for s in A.all]
    return min(c)
