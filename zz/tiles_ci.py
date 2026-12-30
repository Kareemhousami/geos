# cut polygons into tiles with clip_by_rect; compare every tile with the exact/overlay area
import shapely,random,sys,time
from shapely.geometry import Polygon,box
R=random.Random(5); print(shapely.geos_version)
P=Polygon([(0,0),(4,0),(4,4),(0,4),(0,3),(3,1),(0,.9)])
for name,p,r in (('shell with a notch',Polygon([(0,0),(5,0),(5,5),(0,5),(0,2.5),(3,1),(0,1)] ),(1,0,4,2)),
 ('notch leaves at the corner',Polygon([(0,-1),(5,-1),(5,5),(0,5),(0,3),(3,1),(0,1.2)]),(1,-1,4,2.3333333333333335)),
 ('slit',Polygon([(-1,-1),(5,-1),(5,5),(-1,5),(-1,3),(1,1),(-1,2)]),(0,0,2,2))):
    print(name,p.is_valid,'got',shapely.clip_by_rect(p,*r).area,'want',p.intersection(box(*r)).area, shapely.clip_by_rect(p,*r))
for grid,label in ((1,'vertices on whole numbers'),(4,'quarter units'),(1000,'1/1000 units')):
    t=time.time(); tiles=bad=polys=badp=0
    while time.time()-t<60:
        import math
        n=R.randint(5,14); A=sorted(R.random()*2*math.pi for _ in range(n)); q=Polygon([(round((8+R.uniform(1,8)*math.cos(a))*grid)/grid,round((8+R.uniform(1,8)*math.sin(a))*grid)/grid) for a in A])
        if not q.is_valid or q.area==0: continue
        polys+=1; f=0
        for i in range(0,16,2):
            for j in range(0,16,2):
                tiles+=1; c=shapely.clip_by_rect(q,i,j,i+2,j+2)
                if abs(c.area-q.intersection(box(i,j,i+2,j+2)).area)>1e-6: bad+=1; f=1; ex=(q.wkt,(i,j,i+2,j+2),c.wkt,q.intersection(box(i,j,i+2,j+2)).area)
        badp+=f
    print(label,'polygons',polys,'with a wrong tile',badp,'| tiles',tiles,'wrong',bad, ex if bad else '')
