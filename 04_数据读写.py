# -*- coding: utf-8 -*-
"""
练习 4：数据读写 —— 把 shp / GeoJSON / CSV 接上 geopandas

格式速查：
    .shp            Shapefile，ArcGIS 的老格式。一个图层其实是同名的 4~6 个文件
                    （.shp/.shx/.dbf/.prj…），必须放同一个文件夹；
                    字段名最长 10 个字符，中文属性要指定编码。
    .geojson        纯文本、UTF-8、一个文件搞定，最适合交换和交作业。
    .gpkg           GeoPackage，单文件可装多个图层，SQLite 内核，现在的主流推荐。
    .csv / .xlsx    只存属性表；如果有"经度/纬度"两列，也能变成点图层（见本例后半段）。

geopandas 1.x 默认用 pyogrio 引擎读写，比老的 fiona 快很多。
"""

from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

# 造一份小数据：3 个隐患点
points = gpd.GeoDataFrame(
    {
        "id": ["DZ001", "DZ002", "DZ003"],
        "name": ["新化县某滑坡", "冷水江市某崩塌", "涟源市某泥石流"],
        "type": ["滑坡", "崩塌", "泥石流"],
        "risk": [3, 2, 1],
    },
    geometry=[
        Point(111.3046, 27.7262),
        Point(111.4351, 27.6858),
        Point(111.6715, 27.6923),
    ],
    crs="EPSG:4326",
)


def main():
    # ---------- 1) 写 GeoJSON ----------
    print("=" * 64)
    p_json = OUT / "04_隐患点.geojson"
    points.to_file(p_json, driver="GeoJSON", engine="pyogrio")
    print("写出 GeoJSON :", p_json, f"({p_json.stat().st_size} 字节)")

    # ---------- 2) 写 GeoPackage（可以一个文件装多个图层） ----------
    p_gpkg = OUT / "04_隐患点.gpkg"
    points.to_file(p_gpkg, layer="hazard_points", driver="GPKG", engine="pyogrio")
    print("写出 GPKG    :", p_gpkg)
    print("GPKG 里的图层:", list(gpd.list_layers(p_gpkg)["name"]))

    # ---------- 3) 写 Shapefile：中文有坑，演示一下 ----------
    p_shp = OUT / "04_隐患点.shp"
    # 写成再读回来时，属性表里的中文要靠 encoding 参数，否则变乱码
    points.to_file(p_shp, driver="ESRI Shapefile", engine="pyogrio", encoding="utf-8")
    print("写出 Shapefile:", p_shp)
    print("  附带的文件 :", [f.name for f in OUT.glob("04_隐患点.*")])

    # ---------- 4) 读回来，比对是否一致 ----------
    print("=" * 64)
    for path, kw in [(p_json, {}), (p_gpkg, {"layer": "hazard_points"}), (p_shp, {"encoding": "utf-8"})]:
        g = gpd.read_file(path, engine="pyogrio", **kw)
        first = g.geometry.iloc[0]
        print(
            f"读回 {path.name:<20} 行数={len(g)}  列={list(g.columns)}  "
            f"坐标系={g.crs.to_epsg()}  首点=({first.x:.4f}, {first.y:.4f})"
        )

    # 注意：Shapefile 的字段名会被截断到 10 个字符以内、中文名可能变成乱码，
    #      所以自己存中间结果建议用 .gpkg 或 .geojson。

    # ---------- 5) 从普通 CSV 的经纬度列生成点图层 ----------
    print("=" * 64)
    csv_path = OUT / "04_城市.csv"
    pd.DataFrame(
        {
            "城市": ["娄底市", "邵阳市", "衡阳市"],
            "经度": [112.0085, 111.4676, 112.5719],
            "纬度": [27.7281, 27.2389, 26.8933],
        }
    ).to_csv(csv_path, index=False, encoding="utf-8-sig")
    print("写出 CSV     :", csv_path)

    # utf-8-sig 是为了让 Excel 双击打开不乱码；pandas 读的时候用 utf-8-sig 也能读回
    df = pd.read_csv(csv_path, encoding="utf-8-sig")
    gdf = gpd.GeoDataFrame(
        df,
        geometry=gpd.points_from_xy(df["经度"], df["纬度"]),
        crs="EPSG:4326",
    )
    print("CSV → 点图层  :", len(gdf), "个点；几何类型 =", gdf.geom_type.iloc[0])

    # 反过来：只要属性表不要几何，直接 .drop(columns="geometry")
    table = gdf.drop(columns="geometry")
    print("去掉几何列     :", list(table.columns))

    print("=" * 64)
    print("全部输出在：", OUT)


if __name__ == "__main__":
    main()
