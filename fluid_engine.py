# -*- coding: utf-8 -*-
"""
模块 5：仿真总线驱动器
职责：管理守护进程、挂载通信套接字、连接三大层次，负责时间步演进
"""
import os
import sys
import config
from env_builder import FluidNetworkBuilder

class FluidSimulationEngine:
    """守护仿真进程与资源调度的核心引擎类"""
    
    def __init__(self):
        self.step = 0
        # 动态将 SUMO 的 tools 库注入 Python 搜索路径
        sumo_home = os.environ.get('SUMO_HOME')
        if sumo_home:
            sys.path.append(os.path.join(sumo_home, 'tools'))
        else:
            sys.exit("错误：请先配置系统的 SUMO_HOME 环境变量！")
        import traci
        self.traci = traci

    def boot(self, gui=True):
        """一键触发静态层构建，并点火拉起进程总线"""
        # 1. 驱动环境构建层，生成最新的静态解耦 XML 文件
        FluidNetworkBuilder.build_all()
        
        # 2. 调度总线，点火内核
        sumo_binary = "sumo-gui" if gui else "sumo"
        cfg_file = os.path.join(config.CACHE_DIR, "simulation.sumocfg")
        
        self.traci.start([sumo_binary, "-c", cfg_file])
        print("🚀 [Engine] SUMO 进程守护已挂载，双向控制套接字数据流已通畅。")


    #向前推进函数，是否可以修改？   
    def advance_one_second(self):
        """流场时间步向前推进 1 秒"""
        self.traci.simulationStep()
        self.step += 1

    def shutdown(self):
        """安全释放物理端口，倾倒内存，关闭流场"""
        self.traci.close()
        print("🏁 [Engine] 实验总线关闭，物理资源已安全释放。")