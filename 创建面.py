import geopandas as gpd
from shapely.geometry import Polygon
import matplotlib.pyplot as plt

# 造一个面
my_polygon = Polygon([(0, 0), (0, 10), (10, 10), (10, 0)])

# 装进表格
gdf = gpd.GeoDataFrame(
    {"区名": ["A区"]},
    geometry=[my_polygon],
    crs="EPSG:4326"
)

print(gdf)

# 画出来（面通常需要设置颜色，并且画出边界线）
gdf.plot(color="lightblue", edgecolor="black")
plt.show()