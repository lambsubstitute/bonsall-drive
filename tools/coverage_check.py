import json,sys,numpy as np,tifffile,logging
logging.getLogger('tifffile').setLevel(50)
from scipy import ndimage
from shapely.geometry import Polygon,box
import shapely, pyproj
pyproj.network.set_network_enabled(True)
p=json.load(open('data/place.json')); e0,n0,e1,n1=p['tile']
A={k:tifffile.imread(f'data/{k}.tif') for k in('dtm','dsm','lz')}
T=pyproj.Transformer.from_crs(4326,27700,always_xy=True)
P=[]
for x in json.load(open('data/osm.json'))['elements']:
    if 'building' in x['tags'] and x['type']=='way' and len(x['geometry'])>3:
        g=x['geometry'];P.append(Polygon(list(zip(*T.transform([q['lon'] for q in g],[q['lat'] for q in g])))).buffer(0))
U=shapely.union_all(P).buffer(2.5)
h=A['lz']-A['dtm']; f=A['dsm']-A['lz']
gx=ndimage.sobel(A['lz'],0)/8;gy=ndimage.sobel(A['lz'],1)/8
rough=ndimage.generic_laplace(A['lz'],lambda i,a,o,m,c:ndimage.correlate1d(i,[1,-2,1],a))
m=(h>2.2)&(h<14)&(abs(f)<.4)&(ndimage.median_filter(abs(rough),5)<.35)
m=ndimage.binary_opening(m,np.ones((3,3)))
L,n=ndimage.label(m); r=[]
for i,s in enumerate(ndimage.find_objects(L),1):
    a=(L[s]==i).sum()
    if a<30: continue
    cy,cx=ndimage.center_of_mass(L==i) if 0 else ((s[0].start+s[0].stop)/2,(s[1].start+s[1].stop)/2)
    ys,xs=np.nonzero(L[s]==i); X=e0+xs+s[1].start+.5;Y=n1-ys-s[0].start-.5
    c=shapely.contains_xy(U,X,Y).mean()
    r.append((int(a),round(float(c),2),int(X.mean()),int(Y.mean()),round(float(np.median(h[s][L[s]==i])),1)))
print('roof-like patches',len(r),'covered by OSM',sum(q[1]>.3 for q in r)); u=sorted([q for q in r if q[1]<=.3],reverse=True); print(len(u),'uncovered:',u[:40])
b=[(h[int(n1-q.centroid.y),int(q.centroid.x-e0)]) for q in P if box(*p['tile']).contains(q.centroid)]
print('OSM buildings with height>2m:',np.mean(np.array(b)>2).round(2),'of',len(b)); print('nan/zero dtm',np.isnan(A['dtm']).sum(),A['dtm'].min(),A['dtm'].max())
