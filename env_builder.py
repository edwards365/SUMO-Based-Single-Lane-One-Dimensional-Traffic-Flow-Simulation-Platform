# -*- coding: utf-8 -*-
"""
模块 2：静态环境构建器
职责：严格将“几何道路拓扑”与“网格检测器”完全解耦输出到不同 XML 文件中
作为静态道路数据，暂时可以无需改动
"""
import os
import subprocess
import config

class FluidNetworkBuilder:
    """自动化场景与采集器离散化编译引擎"""
    
    @staticmethod
    def build_all():
        """一键生成所有解耦的 XML 静态基础层配置"""
        print("🛠️  [EnvBuilder] 正在独立构建解耦场景与传感器网格...")
        os.makedirs(config.CACHE_DIR, exist_ok=True)
        
        # 1. 独立构建纯几何节点 (边界坐标)
        nod_path = os.path.join(config.CACHE_DIR, "highway.nod.xml")
        with open(nod_path, "w", encoding="utf-8") as f:
            f.write(f'<nodes>\n'
                    f'    <node id="in" x="0" y="0" type="priority"/>\n'
                    f'    <node id="out" x="{config.ROAD_LENGTH}" y="0" type="priority"/>\n'
                    f'</nodes>')
            
        # 2. 独立构建多车道流道几何拓扑 (无微观换道限制的理想一维流道)
        edg_path = os.path.join(config.CACHE_DIR, "highway.edg.xml")
        with open(edg_path, "w", encoding="utf-8") as f:
            f.write(f'<edges>\n'
                    f'    <edge id="channel" from="in" to="out" numLanes="{config.LANE_NUM}" speed="{config.MAX_SPEED}"/>\n'
                    f'</edges>')
            
        # 3. 调用 SUMO 核心网络编译器 netconvert 生成独立场景网格
        net_path = os.path.join(config.CACHE_DIR, "highway.net.xml")
        sumo_home = os.environ.get('SUMO_HOME')
        if not sumo_home:
            raise EnvironmentError("环境变量 SUMO_HOME 未配置，无法编译路网！")
            
        subprocess.run([
            os.path.join(sumo_home, 'bin', 'netconvert'),
            "-n", nod_path, "-e", edg_path, "-o", net_path
        ], check=True, stdout=subprocess.DEVNULL)
        
        # 4. 【核心解耦】生成完全独立的连续网格传感器文件 (驻留内存模式 file="NUL")
        det_path = os.path.join(config.CACHE_DIR, "grid_sensors.det.xml")
        with open(det_path, "w", encoding="utf-8") as f:
            f.write("<additional>\n")
            for lane in range(config.LANE_NUM):
                for pos in range(0, config.ROAD_LENGTH, config.GRID_CELL_SIZE):
                    det_id = f"det_L{lane}_P{pos}"
                    f.write(f'    <laneAreaDetector id="{det_id}" lane="channel_{lane}" '
                            f'pos="{pos}" length="{config.GRID_CELL_SIZE}" freq="1" file="NUL"/>\n')
            f.write("</additional>\n")
            
        # 5. 生成纯粹的流体质点路径骨架
        rou_path = os.path.join(config.CACHE_DIR, "routes.rou.xml")
        with open(rou_path, "w", encoding="utf-8") as f:
            '''
            f.write('<routes>\n'
                    f'    <vType id="p_fluid" accel="3.0" decel="4.5" sigma="0.5" length="5.0"/>\n'
                    f'    <route id="full_path" edges="channel"/>\n'
                    f'</routes>')
            '''
            '''
            f.write('<routes>\n'
                    # ─── 📍 核心修改：直接让 p_fluid 粒子加载 IDM 模型参数 ───
                    f'    <vType id="p_fluid" carFollowModel="IDM" accel="2.6" decel="4.5" sigma="0" length="5.0"/>\n'
                    f'    <route id="full_path" edges="channel"/>\n'
                    f'</routes>')
            '''
            
            f.write('<routes>\n'
                    # ─── 📍 核心修改：将车辆跟驰模型切换为标准的Krauss模型 ───
                    # carFollowModel="Krauss": 激活标准的 Krauss 算法
                    # accel="2.6" / decel="4.5": 车辆的最大加速度与舒适减速度
                    # tau="1.0": 显式定义 Krauss 模型的核心物理参数——期望车头时距/反应时间（单位：秒）
                    # sigma="0.5": 驾驶员随机减速系数（0~1），代表人类驾驶的不确定性，是激发局域激波的灵魂参数！
                    f'    <vType id="p_fluid" carFollowModel="Krauss" accel="2.6" decel="4.5" tau="1.0" sigma="0.5" length="5.0"/>\n'
                    f'    <route id="full_path" edges="channel"/>\n'
                    f'</routes>')
            '''
            f.write('<routes>\n'
                    # ─── 📍 切换为标准的 Wiedemann 模型 ───
                    # carFollowModel="Wiedemann": 激活心理-生理阈值模型
                    # securityTime="1.0": 对应Wiedemann中的关键安全时间参数（通常代表BX参数的控制因子）
                    f'    <vType id="p_fluid" carFollowModel="Wiedemann" securityTime="1.0" length="5.0"/>\n'
                    f'    <route id="full_path" edges="channel"/>\n'
                    f'</routes>')
            '''
            
        # 6. 生成总控总线配置文件，通过配置将解耦的场景与检测器绑定
        cfg_path = os.path.join(config.CACHE_DIR, "simulation.sumocfg")
        with open(cfg_path, "w", encoding="utf-8") as f:
            f.write(f'''<configuration>
    <input>
        <net-file value="highway.net.xml"/>
        <route-files value="routes.rou.xml"/>
        <additional-files value="grid_sensors.det.xml"/>
    </input>
    <time><begin value="0"/><end value="3600"/></time>
</configuration>''')
        print("✅ [EnvBuilder] 静态几何路网与独立传感器 XML 文件编译组装完毕。")