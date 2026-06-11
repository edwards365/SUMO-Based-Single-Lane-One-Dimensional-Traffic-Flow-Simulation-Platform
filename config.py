# -*- coding: utf-8 -*-
"""
模块 1：全局物理与几何参数配置源
定义一维多车道流道的宏观物理尺度和离散网格精度
"""

# ─── 几何拓扑尺度 ───
ROAD_LENGTH = 2000      # 虚拟一维管道总长度 (meters)
LANE_NUM = 4            # 流道车道数 (4~6车道)
MAX_SPEED = 30       # 流体在无阻力状态下的极限自由流速 (m/s, 约120 km/h)

# ─── 空间连续介质离散化网格 ───
GRID_CELL_SIZE = 50     # 连续流体控制体元的纵向网格精细度 (meters)
NUM_CELLS = ROAD_LENGTH // GRID_CELL_SIZE  # 纵向总网格数 (单元格数量)

# ─── 路径配置 ───
CACHE_DIR = "geometry_cache"  # 所有静态解耦XML文件的物理缓存目录