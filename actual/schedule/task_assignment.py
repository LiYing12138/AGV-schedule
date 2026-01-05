import json
import asyncio
import requests
import math
import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple, Any
class Task:
    """
    任务数据模型
    """
    def __init__(self, task_info: Dict):
        # 解析前端传来的任务信息
        data = task_info.get("data", {}).get("data", {})
        self.task_id = data.get("task_id")
        self.task_name = data.get("task_name")
        self.task_type = data.get("task_type")  # "pick" 或其他类型
        self.target_location = data.get("target_location")
        self.status = data.get("status", "等待中")
        self.priority = data.get("priority", 1)
        self.max_speed = data.get("max_speed", 0.5)
        self.create_time = data.get("create_time", datetime.now().isoformat())
        self.device_id = data.get("device_id")  # 可选，指定AGV
        self.seal = data.get("seal")  # "是" 或 "否"
        
        # 任务起点，这里假设从当前位置或特定位置出发
        self.start_location = "Current"
        
    def to_dict(self) -> Dict:
        """
        转换为字典格式
        """
        return {
            "task_id": self.task_id,
            "task_name": self.task_name,
            "task_type": self.task_type,
            "target_location": self.target_location,
            "status": self.status,
            "priority": self.priority,
            "max_speed": self.max_speed,
            "create_time": self.create_time,
            "device_id": self.device_id,
            "seal": self.seal,
            "start_location": self.start_location
        }

class AGVStatus:
    """
    AGV状态数据模型
    """
    def __init__(self, agv_info: Dict):
        self.agv_id = agv_info.get("agv_id")
        self.position = agv_info.get("position", {"x": 0, "y": 0})
        self.runtime = agv_info.get("runtime", 0)
        self.mileage = agv_info.get("mileage", 0)
        self.jack_is_full = agv_info.get("jack_isFull", False)
        self.battery = agv_info.get("battery", 100)
        self.status = agv_info.get("status", "idle")  # idle, running, charging, etc.
        self.current_task = agv_info.get("current_task")
        self.task_status = agv_info.get("task_status", 0)  # 0 = NONE, 1 = WAITING, 2 = RUNNING, 3 = SUSPENDED, 4 = COMPLETED, 5 = FAILED, 6 = CANCELED
        self.task_type = agv_info.get("task_type", 0)  # 0 = 没有导航, 1 = 自由导航到任意点, 2 = 自由导航到站点, 3 = 路径导航到站点, 7 = 平动转动, 100 = 其他
        
    def is_available(self, battery_threshold: int = 20) -> bool:
        """
        检查AGV是否可用
        参数:
            battery_threshold: 最低电量阈值(%)
        返回:
            bool: 是否可用
        条件:
            - 状态必须为idle
            - 顶升必须无料(jack_is_full=False)
            - 电量必须高于阈值
            - 任务状态必须为NONE(0)或COMPLETED(4)
            - 没有当前执行的任务(current_task=None)
        """
        return (
            self.status == "idle" and 
            not self.jack_is_full and 
            self.battery >= battery_threshold and
            self.task_status in [0, 4] and  # 0 = NONE, 4 = COMPLETED
            self.current_task is None  # 确保AGV没有当前任务
        )

class TaskAssignmentSystem:
    """
    任务分配系统
    """
    def __init__(self, map_file_path: Optional[str] = None, agv_api_integrators: Optional[Dict[str, Any]] = None):
        self.battery_threshold = 0  # 最低电量阈值(%)
        self.location_coordinates = self._load_location_coordinates(map_file_path)  # 位置坐标映射
        self.agv_api_integrators = agv_api_integrators  # AGV API集成器字典
    
    def _load_location_coordinates(self, map_file_path: Optional[str] = None) -> Dict[str, Tuple[float, float]]:
        """
        加载位置坐标映射
        参数:
            map_file_path: 地图文件路径，优先使用传入的路径，否则使用默认路径
        返回:
            Dict[str, Tuple[float, float]]: 位置名到坐标的映射
        """
        location_coordinates = {}
        
        # 使用传入的地图文件路径，如果没有则使用默认路径
        if not map_file_path or not os.path.exists(map_file_path):
            # 默认地图文件路径
            map_file_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "maps",
                "20251120190243731_1.0.6.txt"
            )
        
        try:
            with open(map_file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 解析TXT内容，提取节点信息
            sections = content.split('# ')
            
            for section in sections:
                if not section.strip():
                    continue
                
                lines = section.split('\n')
                section_name = lines[0].strip()
                
                if section_name == 'ADVANCED NODES':
                    if len(lines) > 1 and lines[1].strip():
                        # 解析节点数据
                        for line in lines[2:]:
                            if not line.strip():
                                continue
                            values = line.strip().split(',')
                            if len(values) >= 5:
                                node_name = values[1].strip()
                                x = float(values[3])
                                y = float(values[4])
                                location_coordinates[node_name] = (x, y)
            
            print(f"成功从地图文件加载位置坐标映射，共 {len(location_coordinates)} 个位置")
            
        except FileNotFoundError:
            print(f"警告：地图文件不存在: {map_file_path}")
        except Exception as e:
            print(f"警告：加载位置坐标映射失败: {e}")
        
        return location_coordinates
    
    async def get_agv_status_list(self) -> List[AGVStatus]:
        """
        从控制器API获取AGV状态列表
        返回:
            List[AGVStatus]: AGV状态列表
        """
        try:
            agv_status_list = []
            
            # 如果没有提供AGV API集成器，则返回空列表
            if not self.agv_api_integrators:
                print("警告：没有提供AGV API集成器")
                return []
            
            # 遍历所有AGV API集成器，获取每个AGV的状态
            for agv_id, api_integrator in self.agv_api_integrators.items():
                # 获取机器人状态
                print(f"正在获取AGV {agv_id} 的状态信息")
                robot_status = api_integrator.get_robot_status()
                # print(f"AGV {agv_id} 的原始状态信息: {robot_status}")
                if robot_status:
                    # 转换为AGVStatus需要的格式
                    agv_info = {
                        "agv_id": agv_id,
                        "position": {
                            "x": robot_status.get("x", 0),
                            "y": robot_status.get("y", 0),
                            "theta": robot_status.get("theta", 0)
                        },
                        "current_station": robot_status.get("current_station"),
                        "runtime": robot_status.get("time", 0),
                        "mileage": robot_status.get("today_odo", 0),
                        "jack_isFull": robot_status.get("jack_isFull", False),
                        "battery": robot_status.get("battery_level", 0),
                        "task_status": robot_status.get("task_status", 0),
                        "task_type": robot_status.get("task_type", 0),
                        "current_task": None  # 当前任务信息需要从其他地方获取，这里暂时设为None
                    }
                    
                    # 创建AGVStatus对象并添加到列表
                    agv_status_list.append(AGVStatus(agv_info))
                    print(f"成功获取AGV {agv_id} 的状态信息")
                else:
                    print(f"获取AGV {agv_id} 的状态信息失败")
            
            return agv_status_list
            
        except Exception as e:
            print(f"获取AGV状态失败: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def calculate_distance(self, point1: Dict[str, float], point2: Tuple[float, float]) -> float:
        """
        计算两点之间的距离
        参数:
            point1: 第一个点坐标 {"x": float, "y": float}
            point2: 第二个点坐标 (float, float)
        返回:
            float: 距离
        """
        return math.sqrt(
            (point1["x"] - point2[0]) ** 2 + 
            (point1["y"] - point2[1]) ** 2
        )
    
    def get_location_coordinates(self, location_name: str) -> Tuple[float, float]:
        """
        获取位置坐标
        参数:
            location_name: 位置名称
        返回:
            Tuple[float, float]: 坐标
        """
        return self.location_coordinates.get(location_name, (0.0, 0.0))
    
    def filter_available_agvs(self, agv_list: List[AGVStatus]) -> List[AGVStatus]:
        """
        过滤可用的AGV
        参数:
            agv_list: AGV状态列表
        返回:
            List[AGVStatus]: 可用AGV列表
        """
        return [agv for agv in agv_list if agv.is_available(self.battery_threshold)]
    
    def assign_by_distance(self, task: Task, available_agvs: List[AGVStatus]) -> Optional[AGVStatus]:
        """
        按距离分配任务
        参数:
            task: 任务对象
            available_agvs: 可用AGV列表
        返回:
            Optional[AGVStatus]: 分配的AGV或None
        """
        if not available_agvs:
            return None
        
        # 获取任务目标位置坐标
        target_coords = self.get_location_coordinates(task.target_location)
        
        # 计算每个AGV到目标位置的距离并排序
        agv_distances = [
            (agv, self.calculate_distance(agv.position, target_coords))
            for agv in available_agvs
        ]
        
        # 按距离升序排序
        sorted_agvs = sorted(agv_distances, key=lambda x: x[1])
        
        return sorted_agvs[0][0]
    
    def assign_by_utilization(self, task: Task, available_agvs: List[AGVStatus]) -> Optional[AGVStatus]:
        """
        按利用率分配任务（选择运行时间和里程最少的）
        参数:
            task: 任务对象
            available_agvs: 可用AGV列表
        返回:
            Optional[AGVStatus]: 分配的AGV或None
        """
        if not available_agvs:
            return None
        
        # 计算综合利用率分数（运行时间+里程，值越小利用率越低）
        agv_utilization = [
            (agv, agv.runtime + agv.mileage)
            for agv in available_agvs
        ]
        
        # 按利用率分数升序排序
        sorted_agvs = sorted(agv_utilization, key=lambda x: x[1])
        
        return sorted_agvs[0][0]
    
    def assign_by_route(self, task: Task, available_agvs: List[AGVStatus], ongoing_tasks: List[Dict]) -> Optional[AGVStatus]:
        """
        顺路分配任务
        参数:
            task: 任务对象
            available_agvs: 可用AGV列表
            ongoing_tasks: 正在进行的任务列表
        返回:
            Optional[AGVStatus]: 分配的AGV或None
        """
        if not available_agvs or not ongoing_tasks:
            # 如果没有正在进行的任务，回退到距离分配
            return self.assign_by_distance(task, available_agvs)
        
        target_coords = self.get_location_coordinates(task.target_location)
        best_agv = None
        min_detour = float('inf')
        
        for agv in available_agvs:
            if agv.current_task not in ongoing_tasks:
                continue
            
            # 获取AGV当前任务的路径信息
            current_task = next(t for t in ongoing_tasks if t["task_id"] == agv.current_task)
            current_task_end = self.get_location_coordinates(current_task["target_location"])
            
            # 计算当前任务路径长度
            current_path_length = self.calculate_distance(agv.position, current_task_end)
            
            # 计算绕道执行新任务的路径长度
            detour_path_length = (
                self.calculate_distance(agv.position, target_coords) +
                self.calculate_distance(target_coords, current_task_end)
            )
            
            # 计算绕道路径增加的距离
            detour_increase = detour_path_length - current_path_length
            
            if detour_increase < min_detour:
                min_detour = detour_increase
                best_agv = agv
        
        return best_agv or self.assign_by_distance(task, available_agvs)
    
    async def assign_task(self, task_info: Dict, strategy: str = "distance") -> Dict:
        """
        分配任务
        参数:
            task_info: 任务信息字典
            strategy: 分配策略 (distance, utilization, route)
        返回:
            Dict: 分配结果
        """
        # 解析任务信息
        task = Task(task_info)
        
        # 获取AGV状态列表
        agv_list = await self.get_agv_status_list()
        print(agv_list)
        # 过滤可用AGV
        available_agvs = self.filter_available_agvs(agv_list)
        print(available_agvs)
        
        if not available_agvs:
            return {
                "success": False,
                "message": "没有可用的AGV",
                "task_id": task.task_id
            }
        
        # 检查是否指定了AGV
        if task.device_id:
            assigned_agv = next((agv for agv in available_agvs if agv.agv_id == task.device_id), None)
            if assigned_agv:
                # 设置AGV的当前任务为任务ID
                assigned_agv.current_task = task.task_id
                return {
                    "success": True,
                    "message": "任务已分配到指定AGV",
                    "task_id": task.task_id,
                    "assigned_agv": assigned_agv.agv_id,
                    "strategy": "specified",
                    "agv_info": {
                        "agv_id": assigned_agv.agv_id,
                        "position": assigned_agv.position,
                        "battery": assigned_agv.battery,
                        "mileage": assigned_agv.mileage,
                        "current_task": assigned_agv.current_task
                    }
                }
            else:
                return {
                    "success": False,
                    "message": "指定的AGV不可用",
                    "task_id": task.task_id
                }
        
        # 按策略分配任务
        ongoing_tasks = []  # 实际项目中应该从数据库或其他存储获取
        
        if strategy == "distance":
            assigned_agv = self.assign_by_distance(task, available_agvs)
        elif strategy == "utilization":
            assigned_agv = self.assign_by_utilization(task, available_agvs)
        elif strategy == "route":
            assigned_agv = self.assign_by_route(task, available_agvs, ongoing_tasks)
        else:
            # 默认使用距离策略
            assigned_agv = self.assign_by_distance(task, available_agvs)
        
        if assigned_agv:
            # 设置AGV的当前任务为任务ID
            assigned_agv.current_task = task.task_id
            
            return {
                "success": True,
                "message": "任务分配成功",
                "task_id": task.task_id,
                "assigned_agv": assigned_agv.agv_id,
                "strategy": strategy,
                "agv_info": {
                    "agv_id": assigned_agv.agv_id,
                    "position": assigned_agv.position,
                    "battery": assigned_agv.battery,
                    "mileage": assigned_agv.mileage,
                    "current_task": assigned_agv.current_task
                }
            }
        else:
            return {
                "success": False,
                "message": "任务分配失败",
                "task_id": task.task_id
            }

# 接口使用示例：
# 初始化任务分配系统
# assignment_system = TaskAssignmentSystem()
# 
# 分配任务（从前端接收的任务信息）
# task_info = {前端传来的任务信息}
# result = await assignment_system.assign_task(task_info, strategy="distance")
# print(json.dumps(result, ensure_ascii=False, indent=2))