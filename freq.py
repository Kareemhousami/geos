import random,shapely
from shapely import *
R=random.Random(5)
def test(name,make,N):
    b=n=ex=0; first=None
    for _ in range(N):
        p=make()
        if p.is_valid or p.is_empty: continue
        n+=1; o=make_valid(p,method='structure',keep_collapsed=False)
        if not o.is_valid:
            b+=1
            if first is None or len(p.wkt)<len(first[0].wkt): first=(p,o)
            try: union_all([o,box(0,0,1,1)]); intersection(o,box(0,0,5,5))
            except Exception as e: ex+=1
    print(f'{name}: {n} invalid inputs, {b} still invalid after repair ({100*b/max(n,1):.1f}%), later overlay fails: {ex}'); 
    if first: print('    ',first[0].wkt[:230],'\n     ->',first[1].wkt[:230], shapely.is_valid_reason(first[1]))
def walk():  # outline on a pixel grid, as from raster/vector work, with one wrong turn
    x=y=0; c=[(0,0)]
    for _ in range(R.randint(8,24)):
        if R.random()<.5: x+=R.choice((-2,-1,1,2))
        else: y+=R.choice((-2,-1,1,2))
        c.append((x,y))
    c.append((0,y)); return Polygon(c)
def digit():  # digitised outline, back-tracks along an edge it has already drawn, then crosses
    import math
    n=R.randint(8,30); c=[(500000+100*math.cos(2*math.pi*i/n)*R.uniform(.6,1.2),4e6+100*math.sin(2*math.pi*i/n)*R.uniform(.6,1.2)) for i in range(n)]
    i=R.randrange(2,n-3); return Polygon(c[:i+2]+[c[i]]+c[i+1:i+2]+[c[i-2]]+c[i+2:])
def swap():  # two vertices in the wrong order: common in imports
    import math
    n=R.randint(5,30); c=[(500000+100*math.cos(2*math.pi*i/n)*R.uniform(.6,1.2),4e6+100*math.sin(2*math.pi*i/n)*R.uniform(.6,1.2)) for i in range(n)]
    i,j=R.sample(range(n),2); c[i],c[j]=c[j],c[i]; return Polygon(c)
test('grid outlines',walk,6000); test('digitised, edge drawn twice',digit,3000); test('swapped vertices',swap,3000)
def simp():
    p=walk().buffer(0)
    return p
b=n=0
for _ in range(4000):
    p=simp()
    if p.geom_type!='Polygon' or p.is_empty: continue
    n+=1; s=simplify(p,R.choice((1,2,3)),preserve_topology=False); b+=not s.is_valid
print('simplify(preserve_topology=False) of valid polygons gives invalid:',b,'of',n)
