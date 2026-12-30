import shapely
from shapely import from_wkt as w
def show(a,b,t=''):
    a,b=w(a),w(b); print(t,'| valid',a.is_valid,b.is_valid,'| relate(a,b)',shapely.relate(a,b),'relate(b,a)',shapely.relate(b,a),'| within',a.within(b),'overlaps',a.overlaps(b),'covered_by',a.covered_by(b),'| area of a outside b',shapely.difference(a,b).area)
sq='POLYGON((0 0,3 0,3 3,0 3,0 0),(0 1,2 1,1 2,0 1))'; B='POLYGON((0 0,3 0,3 4,0 4,0 0))'
show(sq,B,'hole touches left edge        ')
show('POLYGON((0 0,3 0,3 3,0 3,0 1,0 0),(0 1,2 1,1 2,0 1))',B,'same, node on shell            ')
show('POLYGON((0 0,3 0,3 3,0 3,0 0),(0.5 1,2 1,1 2,0.5 1))',B,'hole not touching              ')
show('POLYGON((0 0,30 0,30 30,0 30,0 0),(0 10,20 10,10 20,0 10))','POLYGON((0 0,30 0,30 40,0 40,0 0))','x10                            ')
show('POLYGON((500000 5000000,500030 5000000,500030 5000030,500000 5000030,500000 5000000),(500000 5000010,500020 5000010,500010 5000020,500000 5000010))','POLYGON((500000 5000000,500030 5000000,500030 5000040,500000 5000040,500000 5000000))','UTM metres                     ')
show('POLYGON((0 0,3 0,3 3,0 3,0 0),(0 1,2 1,1 2,0 1))','POLYGON((-1 -1,4 -1,4 4,-1 4,-1 -1))','b strictly larger              ')
show('POLYGON((0 0,3 0,3 3,0 3,0 0),(0 1,2 1,1 2,0 1))','POLYGON((0 0,3 0,3 3,0 3,0 0),(0 1,2 1,1 2,0 1))','equal                          ')
show('POLYGON((0 0,3 0,3 3,0 3,0 0),(0 1,2 1,1 2,0 1))','POLYGON((0 0,3 0,3 3,0 3,0 0))','b = shell of a                 ')
show('POINT(2 0)','MULTILINESTRING((6 0,2 5,6 0),(0 5,6 4))','line case')
