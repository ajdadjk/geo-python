# -*- coding: utf-8 -*-
"""
练习 3：空间分析三件套 —— 裁剪(clip) / 缓冲(buffer) / 空间连接(sjoin)

演练场景：湘中三个市的"地质灾害隐患点"点位，按照行政区统计数量，
        并找出离城区 15 公里内的隐患点。这正好是你论文里要做的活儿。

ArcGIS 对照：
    clip          → 裁剪（把点裁到某个面里）
    buffer        → 缓冲区
    Spatial Join  → 空间连接（按位置把两个图层的属性拼起来）
    Intersect     → 叠加求交（overlay）

注意：本脚本里的行政区是"示意用的矩形"，不是真实行政边界；
     真实数据换成 shp/GeoJSON 读进来就行（见 04_数据读写.py）。
"""

from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import Point, box

ROOT = Path(__file__).resolve().parent

# 示意用的"行政区"（娄底 / 邵阳 / 衡阳，粗略矩形）
DISTRICTS = gpd.GeoDataFrame(
    {
        "行政区": ["娄底市", "邵阳市", "衡阳市"],
        "代码": ["431300", "430500", "430400"],
    },
    geometry=[
        box(111.30, 27.30, 112.45, 28.20),
        box(110.60, 26.30, 111.95, 27.35),
        box(112.05, 26.35, 113.30, 27.25),
    ],
    crs="EPSG:4326",
)

# 示范用的隐患点（在湘中范围里随机撒 120 个，固定种子保证每次结果一样）
rng = np.random.RandomState(2026)
n = 120
lons = rng.uniform(110.7, 113.2, n)
lats = rng.uniform(26.4, 28.1, n)
POINTS = gpd.GeoDataFrame(
    {
        "编号": [f"DZ{i:03d}" for i in range(1, n + 1)],
        "隐患类型": rng.choice(["滑坡", "崩塌", "泥石流", "地面塌陷"], n),
        "规模": rng.choice(["小型", "中型", "大型"], n, p=[0.6, 0.3, 0.1]),
    },
    geometry=gpd.points_from_xy(lons, lats),
    crs="EPSG:4326",
)


def main():
    # ---------- 1) 裁剪：只保留落在三个市范围内的点 ----------
    print("=" * 64)
    inside = gpd.clip(POINTS, DISTRICTS)
    print(f"全部隐患点 {len(POINTS)} 个，落在示意行政区内的 {len(inside)} 个")

    # ---------- 2) 空间连接：给每个点贴上所属行政区 ----------
    print("=" * 64)
    joined = gpd.sjoin(inside, DISTRICTS, how="left", predicate="within")
    joined = joined.drop(columns=["index_right"])
    print("空间连接后前 5 行：")
    print(joined[["编号", "隐患类型", "规模", "行政区"]].head().to_string(index=False))

    print("\n按行政区统计隐患点数量：")
    stat = (
        joined.groupby("行政区")
        .agg(隐患点数=("编号", "size"), 大型=("规模", lambda s: (s == "大型").sum()))
        .reset_index()
        .sort_values("隐患点数", ascending=False)
    )
    print(stat.to_string(index=False))

    # ---------- 3) 缓冲区 + 空间连接：离城区 15 km 内的点 ----------
    print("=" * 64)
    city = gpd.GeoDataFrame(
        {"城市": ["娄底", "邵阳", "衡阳"]},
        geometry=[Point(112.0085, 27.7281), Point(111.4676, 27.2389), Point(112.5719, 26.8933)],
        crs="EPSG:4326",
    )
    # 缓冲区必须在平面坐标系里做，所以先投影到 4525（单位：米）
    city_buf = city.to_crs(4525).copy()
    city_buf["geometry"] = city_buf.buffer(15_000)  # 15 km
    city_buf = city_buf.to_crs(4326)

    near = gpd.sjoin(POINTS, city_buf, how="inner", predicate="within")
    print(f"落在「城区 15 km 缓冲区内」的隐患点：{len(near)} 个")
    print(near.groupby("城市回填" if "城市回填" in near else "城市").size().to_string())

    # ---------- 4) 叠加求交（overlay）：缓冲区与行政区求交 ----------
    print("=" * 64)
    inter = gpd.overlay(city_buf, DISTRICTS, how="intersection")
    inter["面积km2"] = inter.to_crs(4525).area / 1e6
    print("缓冲区与行政区求交后的面积：")
    print(
        inter[["城市", "行政区", "面积km2"]]
        .sort_values("面积km2", ascending=False)
        .to_string(index=False)
    )

    # ---------- 5) 存一份结果，方便在 QGIS / ArcGIS 里打开核对 ----------
    out = ROOT / "output"
    out.mkdir(exist_ok=True)
    path = out / "03_隐患点_带行政区.geojson"
    joined.to_file(path, driver="GeoJSON")
    print("\n结果已保存：", path)


if __name__ == "__main__":
    main()
