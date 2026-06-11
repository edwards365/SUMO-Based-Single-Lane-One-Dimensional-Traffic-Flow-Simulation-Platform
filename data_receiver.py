# -*- coding: utf-8 -*-
"""
模块 4：数据接收与连续场矩阵重构层
职责：通过独立传感器抓取离散状态，在时空上平均化，转化为流体力学专用的 2D NumPy 矩阵
"""
import numpy as np
import traci
import config

class TrafficDataReceiver:
    """全流场宏观状态场矩阵重构接收通道"""
    
    def __init__(self):
        self.lane_num = config.LANE_NUM
        self.num_cells = config.NUM_CELLS
        self.cell_size = config.GRID_CELL_SIZE

    def receive_fluid_fields(self):
        """
        从内存解耦传感器网格中实时抓取并充填 2D 连续场
        返回: 
            K_field: 密度场状态矩阵 (Lanes x Cells, 辆/km)
            U_field: 速度场状态矩阵 (Lanes x Cells, m/s)
        """
        K_field = np.zeros((self.lane_num, self.num_cells))
        U_field = np.zeros((self.lane_num, self.num_cells))
        
        for lane in range(self.lane_num):
            for idx, pos in enumerate(range(0, config.ROAD_LENGTH, self.cell_size)):
                det_id = f"det_L{lane}_P{pos}"
                
                # 1. 提取传感器微观车数 -> 时空平均化为宏观密度 K (辆/km)
                veh_count = traci.lanearea.getLastStepVehicleNumber(det_id)
                K_field[lane, idx] = (veh_count / float(self.cell_size)) * 1000.0
                
                # 2. 提取传感器内质点的平均速度 -> 映射为宏观速度场 U (m/s)
                mean_speed = traci.lanearea.getLastStepMeanSpeed(det_id)
                U_field[lane, idx] = mean_speed if mean_speed >= 0 else config.MAX_SPEED
                
        return K_field, U_field