import time
import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 使用绝对导入
from agv_scheduler import schedule_system


class AGVSchedulerAPI:
    """AGV调度系统外部API接口类"""
    
    @staticmethod
    def set_agv_available(agv_id: str, available: bool) -> None:
        """
        设置AGV接单状态
        
        Args:
            agv_id: AGV ID
            available: 是否可接单
        """
        schedule_system.set_agv_available(agv_id, available)
    
    @staticmethod
    def add_task(task_data: dict[str, object]) -> str:
        """
        添加新任务
        
        Args:
            task_data: 任务数据
        
        Returns:
            str: 任务ID
        """
        return schedule_system.add_task(task_data)
    
    @staticmethod
    def get_agv_status(agv_ip=None) -> dict[str, dict[str, object]]:
        """
        获取AGV状态信息
        
        Args:
            agv_ip: 可选，指定AGV的IP地址，如果提供则只返回该AGV的状态
            
        Returns:
            dict: AGV状态信息字典，如果提供了agv_ip则只包含该AGV的状态，否则包含所有AGV的状态
        """
        return schedule_system.get_agv_status(agv_ip)
    
    @staticmethod
    def update_smap_from_frontend(smap_data: dict, map_name: str) -> bool:
        """
        从前端接收新的SMAP地图数据并更新
        
        Args:
            smap_data: SMAP格式的地图数据
            map_name: 地图名称
            
        Returns:
            bool: 更新成功返回True，失败返回False
        """
        return schedule_system.update_smap_from_frontend(smap_data, map_name)


def run_scheduler() -> bool:
    """
    运行AGV调度系统
    
    Returns:
        bool: 系统是否成功启动和停止
    """
    # 初始化调度系统
    if not schedule_system.initialize():
        print("调度系统初始化失败，无法启动")
        return False
    
    print("=== AGV调度系统已启动 ===")
    
    # 保持系统运行，直到收到中断信号
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n=== 收到中断信号，正在停止AGV调度系统 ===")
        return True
    except Exception as e:
        print(f"\n=== 系统发生异常: {e} ===")
        return False


def main() -> None:
    """主函数入口"""
    _ = run_scheduler()  # 使用下划线忽略返回值


# 外部调用接口（保持向后兼容）
set_agv_available = AGVSchedulerAPI.set_agv_available
add_task = AGVSchedulerAPI.add_task
get_agv_status = AGVSchedulerAPI.get_agv_status
update_smap_from_frontend = AGVSchedulerAPI.update_smap_from_frontend


if __name__ == "__main__":
    main()

    ## 初始化的时候抢占控制权？？ 还是等前端发送地图数据后再抢占控制权？还是导航的时候抢占控制权 ？？还是前端发送控制权在抢占控制权？