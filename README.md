# geo-python · 用 Python 处理地理数据

记录我从零开始学 **GeoPandas**（Python 里最常用的地理数据处理库）的过程。
目标很明确：把 ArcGIS 里点几下能做的事，用代码写出来，最后能独立处理真实的湘中地区数据。

每天写一个或几个小脚本，就提交一次。**看提交记录就能看出进度。**

> 起点：2026-11-27，第一个脚本是 `01_第一个GeoDataFrame.py`（一个北京的点）。

## 一、环境

| 项 | 值 |
| --- | --- |
| Python | 3.10（conda 环境名 `geo`） |
| geopandas | 1.1.4（shapely 2.1.2 / pyproj 3.7.1 / pyogrio 0.11.1 / matplotlib 3.10.9） |

```bash
# 装依赖
pip install -r requirements.txt
```

Windows 上装 geopandas 有坑（PROJ 数据库、matplotlib DLL），我踩完写成了一份记录：
👉 [docs/环境搭建踩坑记.md](docs/环境搭建踩坑记.md)。它还能帮你判断自己的环境是不是好的。

## 二、文件

| 文件 | 里面是什么 | 谁写的 |
| --- | --- | --- |
| `01_第一个GeoDataFrame.py` | 一个点 → `GeoDataFrame` → 打印出来 → `plot()` 出图 | 我自己写的 |
| `创建面.py` | `Polygon` 造一个面 → 填色 + 边框画出来 | 我自己写的 |
| `03_空间分析与空间连接.py` | 裁剪 / 缓冲 / 空间连接 / 叠加求交 的写法示例 | 参考模板 |
| `04_数据读写.py` | shp、GeoJSON、GPKG、CSV 之间互转 | 参考模板 |
| `tools/环境自检.py` | 一次性检查解释器、PROJ、中文字体是否正常 | 工具 |
| `docs/环境搭建踩坑记.md` | 环境搭建踩过的坑与修法 | 我自己写的 |

> 编号是学习顺序，中间有跳号（02 那个脚本被我删了，准备自己重新写一版）。

## 三、怎么跑

- **PyCharm**：右键文件 → `Run 'xxx'`。
- **命令行**：

```bash
python 01_第一个GeoDataFrame.py
```

小贴士：

- `plt.show()` 会弹出窗口，关掉窗口脚本才结束；
- 想把图存下来，把 `plt.show()` 换成 `fig.savefig("output/xxx.png", dpi=150)`；
- 中文标题变方框的话，加两行：

```python
from matplotlib import rcParams
rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
rcParams["axes.unicode_minus"] = False
```

## 四、学习路线

已点亮：

- [x] 点几何：`Point` → `GeoDataFrame` → `crs="EPSG:4326"`
- [x] 面几何：`Polygon` → 填色 + 边框
- [x] 把仓库建起来，代码进 GitHub

接下来：

- [ ] 线几何 / 多点（`LineString`、`MultiPoint`）
- [ ] 属性表操作：增删列、按条件筛选、分组统计
- [ ] 坐标系与投影：`to_crs()`，经纬度和投影坐标的区别，CGCS2000 3 度带（EPSG:4525）
- [ ] 量算：面积、长度、两点距离（必须先投影，单位才是米）
- [ ] 缓冲区 `buffer()`、裁剪 `clip()`
- [ ] 空间连接 `sjoin()`：点落在哪个行政区里
- [ ] 读真实数据：shp / GeoJSON / GPKG
- [ ] 用湘中地区的灾害隐患点数据做一张专题图

## 五、提交习惯

每次学完就提交一次，提交信息写"这次做了什么"，例如：

```
01: 补上注释，改成存图而不是弹窗
新增: 线几何练习（LineString）
修复: 投影后面积单位不对（应该用投影坐标系算）
```

命令：

```bash
git add -A
git commit -m "新增: 线几何练习"
git push
```

详细的手把手步骤见 [学习日志.md](学习日志.md)。
