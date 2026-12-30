# how often does clip_by_rect return the wrong area, and what does it look like
import sys; src=open('fuzz2.py').read().split("OPS=[")[0]; sys.argv=['x','77','0']; exec(src)
import itertools
n=b=inv=0; best=None; kinds=collections.Counter(); t0=time.time()
while time.time()-t0<90:
    k=R.choice((2,3,4,6)); a=poly(k); (x,y),(u,v)=c(k),c(k)
    if x==u or y==v: continue
    r=box(min(x,u),min(y,v),max(x,u),max(y,v)); o=clip_by_rect(a,*r.bounds); w=clip(r,a); n+=1
    if abs(o.area-w)>1e-8:
        b+=1; tot=(r.bounds[2]-r.bounds[0])*(r.bounds[3]-r.bounds[1]); kinds['inverted' if abs(o.area-(tot-w))<1e-8 else 'other']+=1; kinds['holes' if a.interiors else 'no holes']+=1
        if best is None or len(a.wkt)<len(best[0].wkt): best=(a,r.bounds,o,w)
print(n,'clips',b,'wrong area',dict(kinds)); print(*best,sep='\n')
