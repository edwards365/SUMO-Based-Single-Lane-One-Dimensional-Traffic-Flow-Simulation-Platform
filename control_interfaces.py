# -*- coding: utf-8 -*-
"""
模块 3：高级动态控制接口
职责：向研究人员暴露高度灵活的、具有流体力学物理意义的操纵阀门
"""
import traci

class TrafficControlInterface:
    """流场动态干预与边界条件改写 API 包装器"""
    
    def __init__(self):
        pass

    def set_boundary_flux(self, step, lane_id, flux_q_vph):
        """
        接口 1：边界通量注入控制
        flux_q_vph: 目标车道的注入流量 (辆/小时)，支持随时间动态变流量
        """
        if flux_q_vph <= 0:
            return
        # 连续通量转换为离散发射步长周期
        step_interval = 3600.0 / flux_q_vph
        if step % max(1, int(step_interval)) == 0:
            particle_id = f"p_L{lane_id}_S{step}"
            try:
                traci.vehicle.add(
                    vehID=particle_id, 
                    routeID="full_path", 
                    typeID="p_fluid", 
                    departLane=str(lane_id),
                    departSpeed="max"
                )
            except traci.TraCIException:
                pass

    def adjust_viscosity_parameters(self, tau_relaxation=1.0, sigma_diffuse=0.5):
        """
        接口 2：流体宏观微观“交互物性”动态改写
        tau_relaxation: 微观反应时间(s) -> 越大对应宏观连续介质模型的迟滞阻尼/黏性越强
        sigma_diffuse: 驾驶不确定度 -> 映射为流体的微观自发扰动与扩散项
        """
        for veh_id in traci.vehicle.getIDList():
            try:
                traci.vehicle.setTau(veh_id, tau_relaxation)
                traci.vehicle.setImperfection(veh_id, sigma_diffuse)
            except traci.TraCIException:
                pass

    def inject_local_resistance(self, lane_id, start_pos, end_pos, bottleneck_speed):
        """
        接口 3：局部瞬态外部扰动源注入
        在管道任意特定区间施加阻力（局部限速），强行拦截车流以激发出向上传播的交通激波
        """
        for veh_id in traci.vehicle.getIDList():
            try:
                c_lane = traci.vehicle.getLaneIndex(veh_id)
                c_pos = traci.vehicle.getLanePosition(veh_id)
                if c_lane == lane_id and start_pos <= c_pos <= end_pos:
                    traci.vehicle.setSpeed(veh_id, bottleneck_speed)
            except traci.TraCIException:
                pass