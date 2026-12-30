# make_valid(structure) against the exact non-zero winding area
import sys; src=open('fuzz.py').read(); exec(src[:src.index('while time.time()')])
def nz(cs):
    E=[((Q(a[0]),Q(a[1])),(Q(b[0]),Q(b[1]))) for a,b in zip(cs,cs[1:]) if a!=b]; xs={p[0] for e in E for p in e}
    for i,s in enumerate(E):
        for t in E[:i]: xs|={p[0] for p in cross(s,t)}
    xs=sorted(xs); T=Q(0)
    for x0,x1 in zip(xs,xs[1:]):
        h=[]
        for a,b in E:
            w=1 if a[0]<b[0] else -1; l,r=min(a,b),max(a,b)
            if l[0]<=x0 and r[0]>=x1:
                f=lambda x:l[1]+(r[1]-l[1])*(x-l[0])/(r[0]-l[0]); h.append((f((x0+x1)/2),f(x0),f(x1),w))
        h.sort(); w=0
        for l,u in zip(h,h[1:]):
            w+=l[3]
            if w: T+=(u[1]-l[1]+u[2]-l[2])/2*(x1-x0)
    return float(T)
while time.time()-t0<secs:
    k=R.choice((2,3,4,6,9,20)); cs=[c(k) for _ in range(R.randint(3,14))]
    if R.random()<.4:
        x=y=0; cs=[(0,0)]
        for _ in range(R.randint(5,16)):
            if R.random()<.5: x+=R.choice((-2,-1,1,2))
            else: y+=R.choice((-2,-1,1,2))
            cs.append((x,y))
    cs.append(cs[0]); n+=1; p=Polygon(cs); w=nz(cs); o=make_valid(p,method='structure',keep_collapsed=False)
    if not o.is_valid: rep('invalid',p,o)
    if abs(o.area-w)>1e-7*(1+w): rep('area',p,o.area,w,o)
    if o.geom_type not in('Polygon','MultiPolygon'): rep('type',p,o)
print(json.dumps(dict(n=n,bad=bad)))
