import geopandas as gpd
from shapely.geometry import Point
import matplotlib.pyplot as plt
point=Point(116.4,39.9)
print(point)

#创造一个类似于excel的表，这个表横轴为城市和坐标
gfl=gpd.GeoDataFrame(
    {'城市':["北京"]},
    geometry=[point],
    crs="EPSG:4326"
)
print(gfl)
#把点画出来
gfl.plot(color='black',markersize=100)
plt.show()
