# heightcheck.py CODE LAT LON : reads 200 x 200 m of official heights around a point abroad: is there data, how fine, any holes?  CODE = at ch fr de-by cz no us nl be-vl ca.  Needs: pip install rasterio
import sys,os,json,re,urllib.request
os.environ.update(GDAL_HTTP_TIMEOUT='40',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_USERAGENT='generic-map-reader/1.0')
import numpy as np,rasterio
from rasterio.warp import transform; from rasterio.io import MemoryFile; from rasterio.windows import Window
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'generic-map-reader/1.0'}),timeout=45).read()
def xy(la,lo,e): x,y=transform('EPSG:4326','EPSG:%d'%e,[lo],[la]); return x[0],y[0]
def box(la,lo,e): x,y=xy(la,lo,e); return x-100,y-100,x+100,y+100
def cog(u,la,lo):      # only the needed part of a big file on the server is read
    with rasterio.open('/vsicurl/'+u) as d: x,y=transform('EPSG:4326',d.crs,[lo],[la]); r,c=d.index(x[0],y[0]); n=int(100/d.res[0]); return d.read(1,window=Window(c-n,r-n,2*n,2*n)).astype(float),d.res[0],d.nodata,u
def mem(u):
    b=get(u); i=min([k for k in(b.find(b'II*\0'),b.find(b'MM\0*')) if k>=0],default=-1)
    if i<0: raise RuntimeError(re.sub(rb'<[^>]+>|\s+',b' ',b)[:200].decode('utf8','replace'))
    with MemoryFile(b[i:]) as m,m.open() as d: return d.read(1).astype(float),d.res[0],d.nodata,u
def wcs(u,la,lo,e,cov): a,b,c,d=box(la,lo,e); return mem(u+'?service=WCS&version=2.0.1&request=GetCoverage&coverageId=%s&format=image/tiff&subset=x(%d,%d)&subset=y(%d,%d)'%(cov,a,c,b,d))
def at(la,lo):      # 50 km tiles, one folder per yearly edition: not every tile is in every one
    x,y=xy(la,lo,3035)
    for d in('20240915','20230915','20220915','20210401'):
        try: return cog('https://data.bev.gv.at/download/ALS/DTM/%s/ALS_DTM_CRS3035RES50000mN%dE%d.tif'%(d,y//50000*50000,x//50000*50000),la,lo)
        except rasterio.errors.RasterioIOError as e: err=e
    raise err
def ch(la,lo):
    j=json.loads(get('https://data.geo.admin.ch/api/stac/v0.9/collections/ch.swisstopo.swissalti3d/items?bbox=%f,%f,%f,%f'%(lo,la,lo+1e-5,la+1e-5))); return cog(sorted(a['href'] for f in j['features'] for a in f['assets'].values() if '_0.5_' in a['href'] and a['href'].endswith('.tif'))[-1],la,lo)
def us(la,lo): j=json.loads(get('https://tnmaccess.nationalmap.gov/api/v1/products?datasets=Digital%%20Elevation%%20Model%%20(DEM)%%201%%20meter&bbox=%f,%f,%f,%f&max=1'%(lo-.001,la-.001,lo+.001,la+.001))); return cog(j['items'][0]['downloadURL'],la,lo)
def ca(la,lo):
    j=get('https://datacube.services.geo.ca/stac/api/search?collections=hrdem-mosaic-1m&bbox=%f,%f,%f,%f'%(lo-.001,la-.001,lo+.001,la+.001)).decode(); return cog(re.findall(r'https?://[^"]+dtm\.tif',j)[0],la,lo)
def by(la,lo): x,y=xy(la,lo,25832); return cog('https://download1.bayernwolke.de/a/dgm/dgm1/%d_%d.tif'%(x//1000,y//1000),la,lo)
C={'at':at,'ch':ch,'us':us,'ca':ca,'de-by':by,
 'fr':lambda a,o:mem('https://data.geopf.fr/wms-r?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=IGNF_LIDAR-HD_MNT_ELEVATION.ELEVATIONGRIDCOVERAGE.LAMB93&STYLES=&CRS=EPSG:2154&BBOX=%d,%d,%d,%d&WIDTH=400&HEIGHT=400&FORMAT=image/geotiff'%box(a,o,2154)),
 'cz':lambda a,o:mem('https://ags.cuzk.gov.cz/arcgis2/rest/services/dmr5g/ImageServer/exportImage?bbox=%d,%d,%d,%d&bboxSR=5514&imageSR=5514&size=200,200&format=tiff&pixelType=F32&f=image'%box(a,o,5514)),
 'no':lambda a,o:mem('https://wcs.geonorge.no/skwms1/wcs.hoyde-dtm-nhm-25833?service=WCS&version=1.0.0&request=GetCoverage&coverage=nhm_dtm_topo_25833&crs=EPSG:25833&bbox=%d,%d,%d,%d&width=200&height=200&format=GeoTIFF'%box(a,o,25833)),
 'nl':lambda a,o:wcs('https://service.pdok.nl/rws/ahn/wcs/v1_0',a,o,28992,'dtm_05m'),'be-vl':lambda a,o:wcs('https://geo.api.vlaanderen.be/DHMV/wcs',a,o,31370,'DHMVII_DTM_1m')}
if __name__=='__main__':
    if len(sys.argv)<4 or sys.argv[1] not in C: sys.exit('heightcheck.py CODE LAT LON   codes: '+' '.join(C))
    a,res,nd,u=C[sys.argv[1]](float(sys.argv[2]),float(sys.argv[3])); ok=np.isfinite(a)&(a>-400)&(a<9000)
    if nd is not None: ok&=a!=nd
    print('source',u); print('grid %.2f m | filled %d %% | '%(res,100*ok.mean())+('heights %.1f to %.1f m'%(a[ok].min(),a[ok].max()) if ok.any() else 'NO DATA here'))
