# -*- coding: utf-8 -*-
"""
环境自检：确认 PyCharm 用的解释器就是这个 geo 环境，并且地理相关功能都正常。

在 PyCharm 里右键 → Run 跑一遍，所有行都以 ✓ 开头就说明环境完全正常。
（如果出现 ✗，把输出整段发给 AI / 贴到对话里即可）
"""

import platform
import sys
from pathlib import Path

PROJ_DB = Path(sys.prefix) / "Library" / "share" / "proj" / "proj.db"


def line(ok, label, detail=""):
    print(f"{'✓' if ok else '✗'} {label:<28} {detail}")
    return ok


def main():
    problems = 0
    print("=" * 70)
    print("解释器            :", sys.executable)
    line(sys.version_info[:2] == (3, 10), "Python 版本", platform.python_version())
    line("envs\\geo" in sys.executable.lower(), "是否 geo 环境", sys.prefix)
    print("-" * 70)

    try:
        import geopandas, shapely, pyproj, pandas
        import matplotlib, pyogrio

        line(True, "geopandas", geopandas.__version__)
        line(True, "shapely", shapely.__version__)
        line(True, "pyproj", pyproj.__version__)
        line(True, "pandas", pandas.__version__)
        line(True, "pyogrio（读写引擎）", pyogrio.__version__)
        line(True, "matplotlib", matplotlib.__version__)
    except Exception as e:  # noqa: BLE001
        problems += 1
        line(False, "import 依赖包", repr(e))
        print("\n有包缺失，先修这个再往下走。")
        return

    print("-" * 70)
    # 关键：PROJ 数据库能不能用。用不了的话任何坐标系操作都会报错
    import pyproj.datadir

    data_dir = pyproj.datadir.get_data_dir()
    line(PROJ_DB.exists(), "PROJ 数据库文件存在", str(PROJ_DB))
    line(Path(data_dir) == PROJ_DB.parent, "pyproj 正在用这份 PROJ 数据", data_dir)

    from shapely.geometry import Point

    try:
        g = geopandas.GeoDataFrame(
            {"a": [1]}, geometry=[Point(112.0085, 27.7281)], crs="EPSG:4326"
        )
        x, y = g.to_crs(4525).geometry.iloc[0].x, g.to_crs(4525).geometry.iloc[0].y
        line(True, "坐标系换算 4326→4525", f"x={x:,.1f} y={y:,.1f} 米")
    except Exception as e:  # noqa: BLE001
        problems += 1
        line(False, "坐标系换算 4326→4525", repr(e))

    # 中文显示需要的字体
    from matplotlib import font_manager, rcParams

    names = {f.name for f in font_manager.fontManager.ttflist}
    ok_font = "Microsoft YaHei" in names
    line(ok_font, "中文字体 Microsoft YaHei", "出图不会出现方框" if ok_font else "需要换字体名")
    rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
    rcParams["axes.unicode_minus"] = False

    print("=" * 70)
    if problems == 0 and PROJ_DB.exists():
        print("环境正常，可以开始练了：先跑 01_第一个GeoDataFrame.py")
    else:
        print("有问题，别急着练，先把上面 ✗ 的行解决掉。")


if __name__ == "__main__":
    main()
