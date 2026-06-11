# -*- coding: utf-8 -*-
"""
模块 6：用户学术实验与操作空间
职责：利用暴露的高层变参数接口，执行针对一维多车道黏性系统的具体测试方案
"""
import config
import traci
import os
import numpy as np
from fluid_engine import FluidSimulationEngine
from control_interfaces import TrafficControlInterface
from data_receiver import TrafficDataReceiver
import traci

"""
def run_academic_experiment():
    # 1. 初始化并点火引擎层
    engine = FluidSimulationEngine()
    engine.boot(gui=True)  # 若在无界面服务器做超长矩阵扫描，可改为 False
    
    # 2. 实例化控制层接口与数据接收层通道
    controller = TrafficControlInterface()
    receiver = TrafficDataReceiver()

    # 3.存放每一秒的K和U
    density_history = []
    velocity_history = []
    
    print("\n🧪 [Workspace] 变参数一体化测试实验正式开始推进...")
    
    try:
        while engine.step < 1000:
            t = engine.step
            
            # ─── 操纵接口演示 1：构造车道间横向剪切流（非对称通量边界条件） ───
            if t < 60:
                # 前300秒：0、1车道属于高压射流区 (1700辆/h)，2、3车道为低压区 (400辆/h)
                controller.set_boundary_flux(step=t, lane_id=0, flux_q_vph=1700)
                controller.set_boundary_flux(step=t, lane_id=1, flux_q_vph=1700)
                controller.set_boundary_flux(step=t, lane_id=2, flux_q_vph=400)
                controller.set_boundary_flux(step=t, lane_id=3, flux_q_vph=400)
            else:
                # 300秒后：全车道阶跃至超饱和流状态，强制激发出宏观拥堵激波
                for lane in range(4):
                    controller.set_boundary_flux(step=t, lane_id=lane, flux_q_vph=2100)

            '''
            # ─── 操纵接口演示 2：根据流场状态，动态更改介质宏观黏性阻尼 ───
            if t < 500:
                # 保持理想的小松弛时间（低黏度流体，对流占绝对主导）
                controller.adjust_viscosity_parameters(tau_relaxation=0.7, sigma_diffuse=0.1)
            else:
                # 500秒后：突然放大系统迟滞松弛时间（相当于强行提高流体的内摩擦阻尼）
                controller.adjust_viscosity_parameters(tau_relaxation=1.9, sigma_diffuse=0.1)
                
            # ─── 操纵接口演示 3：在400-500秒间，在流道1000米处施加瞬态管道局部阻力 ───
            if 400 <= t <= 500:
                controller.inject_local_resistance(lane_id=0, start_pos=1000, end_pos=1050, bottleneck_speed=2.0)
            '''
            
            # 3. 推动内核演进
            engine.advance_one_second()
            '''
            # ─── 数据接收层演示：每隔 50 秒抽取完整的全流场 2D 连续状态矩阵 ───
            if t % 50 == 0:
                K_matrix, U_matrix = receiver.receive_fluid_fields()
                
                # 此时 K_matrix 与 U_matrix 是完美的 4 x 40 NumPy 二维矩阵
                print(f"⏱️  [数据接收反馈 t={t}s]:")
                print(f"   -> 0号车道纵向网格密度场切片 (辆/km): {K_matrix[0, 8:16].astype(int)}")
                print(f"   -> 当前流场全局最大密度: {np.max(K_matrix):.1f} 辆/km | 最低流速: {np.min(U_matrix):.2f} m/s")
            '''

            # 4. 必须保持每一秒（或定期）的数据高频采集 ───
            # 如果 receiver 内部有历史堆叠机制，这一步是在往内存 List 里疯狂塞入时空流场粒子
            # receiver.receive_fluid_fields()
            K_field, U_field = receiver.receive_fluid_fields()
            density_history.append(K_field)
            velocity_history.append(U_field)

    # ────── 💾 【黄金位置】当 1000 秒安全、完整地跑完，在这里执行落盘 ──────
        print("\n🏁 1000秒仿真圆满完成！开始构建宏观连续介质时空矩阵...")
        
        # 从接收器中导出积累好的完整高维矩阵
        K_matrix = np.array(density_history) 
        U_matrix = np.array(velocity_history)
        
        # 创建绝对安全的本地存储路径
        output_dir = os.path.join(os.path.dirname(__file__), "channel_outputs")
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            print(f"📁 成功创建数据存盘目录: {output_dir}")
            
        # 安全落盘
        np.save(os.path.join(output_dir, "density_matrix.npy"), K_matrix)
        np.save(os.path.join(output_dir, "velocity_matrix.npy"), U_matrix)
        print(f"✅ [数据落盘成功] 宏观流场矩阵已安全写入: {output_dir}")

    except Exception as e:
        print(f"❌ 仿真中途遭遇意外崩溃: {e}")
        raise e
                
    finally:
        # 妥善断开守护总线
        # 无论成功还是失败，都必须释放 SUMO 占用的系统端口，但它不再干涉数据存储逻辑
        print("🔌 正在安全关闭 SUMO 守护进程总线...")
        try:
            engine.shutdown()
            print("✅ SUMO 总线已优雅释放。")
        except Exception:
            # 如果用户已经手动把窗口关了，TraCI 本来就死了，直接跳过报错，不污染终端
            print("⚠️ SUMO 窗口已被提前关闭或总线已断开，释放跳过。")

if __name__ == "__main__":
    run_academic_experiment()
"""

"""
def run_baseline_experiment():
    # 1. 初始化并点火引擎层
    engine = FluidSimulationEngine()
    engine.boot(gui=True)  # 建议开 GUI 亲眼观察刹车红尾灯和激波回传
    
    # 2. 实例化控制层接口
    controller = TrafficControlInterface()

    # ─── 📊 核心数据桶：用来疯狂倾倒所有车辆的时空轨迹点 ───
    # 结构: [时间t, 车辆ID, 车道, 位置x, 速度v]
    space_time_data = []
    target_vehicle = None
    
    print("\n🧪 [Baseline] IDM 基准扰动实验正式开始推进...")
    
    try:
        import traci  # 确保能直接调用 TraCI 核心状态
        
        while engine.step < 1000:
            t = engine.step
            
            # 1. 🛠️ 持续高密度放车：全车道阶跃至 2000 辆/h 的高饱和流状态，确保车流密集
            for lane in range(config.LANE_NUM):
                controller.set_boundary_flux(step=t, lane_id=lane, flux_q_vph=2000)

            # 2. 🚨 精准减速扰动：在第 100 秒，让马路中间的某一辆车减速到 20m/s，持续 2 秒
            if t == 100:
                target_lane_index = 0 # 明确指向扰动车道

                #进行过滤，仅选择零号车道上的车辆
                all_vehs = traci.vehicle.getIDList()
                active_vehs = [v for v in all_vehs if traci.vehicle.getLaneIndex(v) == target_lane_index]
                if len(active_vehs) > 0:
                    # 抓住当前马路中游的一辆车（选中间的车能更清晰看到前后车的对比）
                    # 排序：按照车辆距离起点的绝对纵向位置 x (getLanePosition) 从后往前排序
                    # 这样列表正中间的元素，就是物理空间上真正处于马路中游的车
                    active_vehs.sort(key=lambda v: traci.vehicle.getLanePosition(v))
                    
                    target_vehicle = active_vehs[len(active_vehs) // 2] 
                    # 强行将其速度卡死在 20.0 m/s
                    traci.vehicle.setSpeed(target_vehicle, 20.0)
                    print(f"\n⚠️ [t={t}s] 🎯 成功对车道上的车辆 {target_vehicle} 注入减速扰动 (30 -> 20 m/s)")
            
            # 持续 2 秒后（t=102），准时恢复控制权
            if t == 102 and target_vehicle:
                if target_vehicle in traci.vehicle.getIDList():
                    # 传入 -1 表示撤销强行限速，把控制权还给底层 IDM 模型，车辆将自发加速恢复 30m/s
                    traci.vehicle.setSpeed(target_vehicle, -1.0)
                    print(f"✅ [t={t}s] 扰动注入结束，车辆 {target_vehicle} 恢复自主 IDM 控车。\n")

            # 3. 推动 SUMO 内核演进 1 秒
            engine.advance_one_second()
            
            # 4. 📈 瞬时全量收集时空图（Space-Time Diagram）原子数据
            current_vehs = traci.vehicle.getIDList()
            for veh_id in current_vehs:
                x_pos = traci.vehicle.getLanePosition(veh_id)  # 距离车道起点的纵向米数
                speed = traci.vehicle.getSpeed(veh_id)         # 当前微观瞬时速度
                lane_id = traci.vehicle.getLaneIndex(veh_id)   # 所在车道
                
                # 塞入历史轨迹池
                space_time_data.append([t, veh_id, lane_id, x_pos, speed])

        # ────── 💾 数据打包落盘 ──────
        print("\n🏁 1000秒仿真圆满完成！开始打包时空轨迹大矩阵...")
        trajectory_matrix = np.array(space_time_data, dtype=object)
        
        output_dir = os.path.join(os.path.dirname(__file__), "baseline_outputs")
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        # 存为 npy 二进制文件，之后可以用 Matplotlib 轻松绘制完美的一维条纹状时空图
        np.save(os.path.join(output_dir, "baseline_trajectory.npy"), trajectory_matrix)
        print(f"✅ 基准实验时空数据已安全写入: {os.path.join(output_dir, 'baseline_trajectory.npy')}")

    except Exception as e:
        print(f"❌ 仿真中途遭遇意外崩溃: {e}")
        raise e
                
    finally:
        print("🔌 正在安全关闭 SUMO 守护进程总线...")
        try:
            engine.shutdown()
        except Exception:
            pass

if __name__ == "__main__":
    run_baseline_experiment()
"""

# -*- coding: utf-8 -*-
"""
核心仿真动力学演进主控程序
课题：单通道一维黏性连续介质理论可行性研究
"""

# 假设以下为你的工程自定义导入模块
# from engine_module import FluidSimulationEngine
# from control_module import TrafficControlInterface
# from receiver_module import TrafficDataReceiver
# import config


def run_simulation_experiment(EXP_MODE="MACRO_CONTINUUM"):
    """
    #运行交通流动力学仿真实验
    #:param EXP_MODE: "BASELINE" (微观基准扰动实验) 或 "MACRO_CONTINUUM" (宏观黏性连续介质实验)
    """
    # ==========================================
    # 0. 基础组件初始化与点火
    # ==========================================
    engine = FluidSimulationEngine()
    engine.boot(gui=True)  # 打开 SUMO GUI 界面
    
    controller = TrafficControlInterface()
    receiver = TrafficDataReceiver()  # 用于重构宏观流场 [K, U]

    # 根据实验类型，初始化完全不同的“数据存储桶”
    if EXP_MODE == "BASELINE":
        # 实验一数据桶：微观变长原子轨迹池 [t, veh_id, lane_id, x, v]
        space_time_data = []
        target_vehicle = None  # 扰动目标车句柄
        print("\n🧪 [Mode: BASELINE] 启动微观 IDM 基准扰动实验...")
        
    elif EXP_MODE == "MACRO_CONTINUUM":
        # 实验二数据桶：定长致密 3D 物理场演化时空矩阵
        density_history = []   # 收集连续密度场 K
        velocity_history = []  # 收集连续速度场 U
        print("\n🧪 [Mode: MACRO_CONTINUUM] 启动宏观一维黏性连续介质变参数实验...")
    else:
        raise ValueError(f"未知的实验模式: {EXP_MODE}")

    # ==========================================
    # 核心演进大循环（确保物理时间轴 1000 秒绝对完整）
    # ==========================================
    try:
        while engine.step < 1000:
            t = engine.step  # 捕获当前绝对物理时钟
            
            # ──────────────────────────────────────────────────
            # 结构分流 A：微观基准扰动实验内部循环结构
            # ──────────────────────────────────────────────────
            if EXP_MODE == "BASELINE":
                # A1. 入口边界约束：全车道常态化高饱和微观流注入
                for lane in range(4):
                    controller.set_boundary_flux(step=t, lane_id=lane, flux_q_vph=2000)
                
                # A2. 瞬态微观扰动注入：在第 100 秒精准卡死中游单辆车
                if t == 100:
                    target_lane_index = 0
                    all_vehs = traci.vehicle.getIDList()
                    # 过滤出当前正行驶在 0 号车道上的所有车辆
                    active_vehs = [v for v in all_vehs if traci.vehicle.getLaneIndex(v) == target_lane_index]
                    if len(active_vehs) > 0:
                        # 依照距离起点的纵向坐标 x 从小到大排序
                        active_vehs.sort(key=lambda v: traci.vehicle.getLanePosition(v))
                        # 锁定物理空间上处于最中游的那辆车
                        target_vehicle = active_vehs[len(active_vehs) // 2] 
                        traci.vehicle.setSpeed(target_vehicle, 20.0)
                        print(f"⚠️ [t={t}s] 成功截获中游车辆 {target_vehicle}，强行实施限速扰动(20m/s)")
                
                # A3. 扰动释放机制：持续 2 秒后（第 102 秒）撤销控制权
                if t == 102 and target_vehicle:
                    if target_vehicle in traci.vehicle.getIDList():
                        traci.vehicle.setSpeed(target_vehicle, -1.0)  # -1.0 代表交还控制权给底层 IDM
                        print(f"✅ [t={t}s] 扰动窗口关闭，车辆 {target_vehicle} 恢复自主跟车行为")

                # A4. 推动 SUMO 物理内核向前演进 1 秒
                engine.advance_one_second()

                # A5. 微观原子轨迹全量高频抽取（穿透内核抓取所有质点）
                current_vehs = traci.vehicle.getIDList()
                for veh_id in current_vehs:
                    x_pos = traci.vehicle.getLanePosition(veh_id)
                    speed = traci.vehicle.getSpeed(veh_id)
                    lane_id = traci.vehicle.getLaneIndex(veh_id)
                    # 塞入变长轨迹矩阵
                    space_time_data.append([t, veh_id, lane_id, x_pos, speed])

            # ──────────────────────────────────────────────────
            # 结构分流 B：宏观连续流场变参数实验内部循环结构
            # ──────────────────────────────────────────────────
            elif EXP_MODE == "MACRO_CONTINUUM":
                # B1. 入口边界约束：构造前 300 秒强横向剪切流（非对称输入）
                if t < 300:
                    controller.set_boundary_flux(step=t, lane_id=0, flux_q_vph=1800)
                    controller.set_boundary_flux(step=t, lane_id=1, flux_q_vph=1800)
                    controller.set_boundary_flux(step=t, lane_id=2, flux_q_vph=300)
                    controller.set_boundary_flux(step=t, lane_id=3, flux_q_vph=300)
                else:
                    # 300 秒后全车道阶跃至超饱和流，为下游积压提供充足流体介质
                    for lane in range(4):
                        controller.set_boundary_flux(step=t, lane_id=lane, flux_q_vph=1600)
                
                # B2. 施加长期宏观瓶颈（模拟中游事故区）：在 400 ~ 700 秒持续拦截 0 号车道
                if 400 <= t <= 700:
                    controller.inject_local_resistance(lane_id=0, start_pos=1000, end_pos=1050, bottleneck_speed=2.0)

                # B3. 推动 SUMO 物理内核向前演进 1 秒
                engine.advance_one_second()

                # B4. 空间平均化重构：通过虚设控制体网格，提取当前秒的宏观连续场 2D 切片
                K_field, U_field = receiver.receive_fluid_fields()

                # B5. 🧠 状态自适应宏观黏性阻尼调节（取代硬编码时间触发，实现闭环反馈）
                # 实时捕获 0 号车道全线 40 个网格中的最大宏观密度
                lane_0_max_density = np.max(K_field[0, :])
                
                if lane_0_max_density < 70:
                    # 畅通流状态：低延时、低黏度，系统对流占绝对主导
                    controller.adjust_viscosity_parameters(tau_relaxation=0.6, sigma_diffuse=0.1)
                else:
                    # 拥堵流状态：驾驶员迟滞放大，强内摩擦阻尼起支配作用，用于平滑激波面梯度
                    controller.adjust_viscosity_parameters(tau_relaxation=2.3, sigma_diffuse=0.15)

                # B6. 将定长的 2D 连续流场切片[4, 40]追加到历史时间大桶中
                density_history.append(K_field)
                velocity_history.append(U_field)

    except Exception as e:
        print(f"❌ 仿真中途遭遇意外崩溃: {e}")
        raise e
        
    # ==========================================
    # 💾 核心数据打包落盘与退出阶段（完全不漏掉任何文件写入）
    # ==========================================
    finally:
        print("\n📥 正在执行数据序列化与物理总线解绑...")
        
        # 结构分流 A 的落盘逻辑
        if EXP_MODE == "BASELINE":
            output_dir = os.path.join(os.path.dirname(__file__), "baseline_outputs")
            if not os.path.exists(output_dir):
                os.makedirs(output_dir)
            
            trajectory_matrix = np.array(space_time_data, dtype=object)
            file_path = os.path.join(output_dir, "baseline_trajectory.npy")
            np.save(file_path, trajectory_matrix)
            print(f"✅ 基准实验微观轨迹矩阵打包完成！安全写入 -> {file_path}")
            
        # 结构分流 B 的落盘逻辑
        elif EXP_MODE == "MACRO_CONTINUUM":
            output_dir = os.path.join(os.path.dirname(__file__), "channel_outputs")
            if not os.path.exists(output_dir):
                os.makedirs(output_dir)
            
            # 将列表转换为标准 NumPy 三维矩阵，形状固化为 [1000, 4, 40]
            density_matrix = np.array(density_history, dtype=np.float64)
            velocity_matrix = np.array(velocity_history, dtype=np.float64)
            
            np.save(os.path.join(output_dir, "density_matrix.npy"), density_matrix)
            np.save(os.path.join(output_dir, "velocity_matrix.npy"), velocity_matrix)
            print(f"✅ 宏观连续流场变参数矩阵打包完成！")
            print(f"   📊 密度矩阵维度: {density_matrix.shape} -> channel_outputs/density_matrix.npy")
            print(f"   📊 速度矩阵维度: {velocity_matrix.shape} -> channel_outputs/velocity_matrix.npy")

        # 安全关闭 SUMO 守护进程
        try:
            engine.shutdown()
            print("🔌 SUMO 引擎总线安全释放。")
        except Exception:
            pass

if __name__ == "__main__":
    # 在这里一键切换实验类型，即可自动跑通对应的完整 while 结构
    run_simulation_experiment(EXP_MODE="MACRO_CONTINUUM")

# -*- coding: utf-8 -*-
"""
核心仿真动力学演进主控程序 - 时变周期波动态响应实验扩展
课题：单通道一维黏性连续介质理论可行性研究 - 波动耗散验证
"""

'''
import os
import numpy as np
import traci
from fluid_engine import FluidSimulationEngine
from control_interfaces import TrafficControlInterface
from data_receiver import TrafficDataReceiver
import config

def run_periodic_wave_experiment():
    """
    运行交通流时变周期正弦波传输与连续黏性耗散实验
    """
    # ==========================================
    # 1. 基础动力学组件初始化与点火
    # ==========================================
    engine = FluidSimulationEngine()
    engine.boot(gui=True)  # 打开 SUMO GUI 界面，可直观观察马路呈现“疏密相间”的周期条带
    
    controller = TrafficControlInterface()
    receiver = TrafficDataReceiver()  # 用于重构宏观时空物理场

    # 初始化 3D 物理场演化时空数据桶
    density_history = []   # 收集连续密度场 K, 形状最终为 [1000, 4, 40]
    velocity_history = []  # 收集连续速度场 U, 形状最终为 [1000, 4, 40]
    
    # 实验参数定义
    q_baseline = 1300.0   # 基准流量 (veh/h/lane)
    amplitude = 500.0     # 扰动振幅 (veh/h/lane)
    period = 120.0        # 简谐震荡周期 (s)

    print("\n🧪 [Mode: DYNAMIC_PERIODIC] 启动时变周期正弦波边界传输与黏性耗散实验...")

    # ==========================================
    # 2. 核心演进大循环（物理时间轴 1000 秒绝对完整）
    # ==========================================
    try:
        while engine.step < 1000:
            t = engine.step  # 捕获当前绝对物理时钟
            
            # ─── 核心边界机制：构造对称的连续交流正弦流输入 ───
            # 计算当前时刻的简谐输入通量
            current_flux = q_baseline + amplitude * np.sin(2 * np.pi * t / period)
            
            # 4车道同步注入，消除横向剪切流，聚焦一维纵向波动传导
            for lane in range(4):
                controller.set_boundary_flux(step=t, lane_id=lane, flux_q_vph=current_flux)
            
            # ─── 推动 SUMO 物理内核向前演进 1 秒 ───
            engine.advance_one_second()

            # ─── 空间平均化重构：提取当前秒的宏观连续场 2D 切片 [4, 40] ───
            K_field, U_field = receiver.receive_fluid_fields()

            # ─── 状态自适应宏观黏性阻尼调节 ───
            # 为了在中游清晰捕捉到由于流动变密而引起的黏性内摩擦力放大效应
            lane_0_max_density = np.max(K_field[0, :])
            if lane_0_max_density < 65:
                # 相对稀疏区：低黏度，对流主导，波形保持良好
                controller.adjust_viscosity_parameters(tau_relaxation=0.5, sigma_diffuse=0.08)
            else:
                # 强行拉高高密度区的内摩擦阻尼，用于模拟驾驶员对波动前沿的迟滞平滑响应
                controller.adjust_viscosity_parameters(tau_relaxation=2.0, sigma_diffuse=0.22)

            # 将定长的 2D 切片追加到历史时间大桶中
            density_history.append(K_field)
            velocity_history.append(U_field)
            
            # 定期在终端打印波动状态快照
            if t % 60 == 0:
                print(f"⏱️ [t={t}s] 入口通量: {current_flux:.1f} veh/h | 全局最大密度: {np.max(K_field):.1f} veh/km")

    except Exception as e:
        print(f"❌ 仿真中途遭遇意外崩溃: {e}")
        raise e
        
    # ==========================================
    # 3. 数据序列化打包落盘与总线释放
    # ==========================================
    finally:
        print("\n📥 正在执行数据序列化与物理总线解绑...")
        
        output_dir = os.path.join(os.path.dirname(__file__), "periodic_outputs")
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # 将列表转换为标准 NumPy 三维矩阵，形状固化为 [1000, 4, 40]
        density_matrix = np.array(density_history, dtype=np.float64)
        velocity_matrix = np.array(velocity_history, dtype=np.float64)
        
        np.save(os.path.join(output_dir, "density_matrix.npy"), density_matrix)
        np.save(os.path.join(output_dir, "velocity_matrix.npy"), velocity_matrix)
        
        print(f"✅ 【时变周期波实验】数据打包完成！")
        print(f"   📊 3D时空密度矩阵维度: {density_matrix.shape} -> periodic_outputs/density_matrix.npy")
        print(f"   📊 3D时空速度矩阵维度: {velocity_matrix.shape} -> periodic_outputs/velocity_matrix.npy")

        # 安全关闭 SUMO 守护进程
        try:
            engine.shutdown()
            print("🔌 SUMO 引擎总线安全释放。")
        except Exception:
            pass

if __name__ == "__main__":
    run_periodic_wave_experiment()
'''