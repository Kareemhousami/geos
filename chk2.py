import shapely
from shapely import from_wkt as w
def r(a,b): print(shapely.relate(w(a),w(b)),shapely.relate(w(b),w(a)),a,'|',b)
r('POINT(2 0)','MULTILINESTRING((6 0,2 5,6 0),(0 5,6 4))'); r('POINT(2 0)','MULTILINESTRING((6 0,2 5,6 0),(0 5,0 9))'); r('POINT(2 0)','MULTILINESTRING((0 5,0 9),(6 0,2 5,6 0))'); r('POINT(2 0)','MULTILINESTRING((6 0,2 5,6 5,6 0),(0 5,0 9))'); r('POINT(2 0)','MULTILINESTRING((0 5,0 9),(3 3,4 4))'); r('POLYGON((20 20,21 20,21 21,20 20))','MULTILINESTRING((6 0,2 5,6 0),(0 5,0 9))');r('LINESTRING(20 20,21 20)','MULTILINESTRING((6 0,2 5,6 5,6 0),(0 5,0 9))');r('LINESTRING(20 20,21 20)','MULTILINESTRING((0 5,0 9),(6 0,2 5,6 5,6 0))')
r('POINT(2 0)','LINESTRING(0 5,0 9)')
print('-- prepared nearest')
for a,b in(('POLYGON((0 0,10 0,10 10,0 10,0 0))','POINT(5 5)'),('POLYGON((0 0,10 0,10 10,0 10,0 0))','LINESTRING(4 5,6 5)'),('POLYGON((0 0,10 0,10 10,0 10,0 0))','POLYGON((4 4,6 4,5 6,4 4))'),('LINESTRING(4 5,6 5)','POLYGON((0 0,10 0,10 10,0 10,0 0))')):
    A,B=w(a),w(b); l0=shapely.shortest_line(A,B); d0=shapely.distance(A,B); shapely.prepare(A); print(a,b,'| plain',d0,l0,'| prepared',shapely.distance(A,B),shapely.shortest_line(A,B))
