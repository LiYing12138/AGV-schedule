import asyncio
import json
from pickle import NONE
import time
import threading
from datetime import datetime
import os
import sys

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
# 添加controller_api目录到Python路径
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "controller_api"))

# 导入各个模块
from controller_api.api_integration import AGVAPIIntegrator
from controller_api.node_navigation import RobotAPIClient
from actual.front_ws.websocket import start_websocket_service, alive_connections, external_requests, send_task_complete_event
from actual.schedule.task_assignment import TaskAssignmentSystem
from actual.schedule.route_navigation import MapLoader, AStarPlanner
from actual.schedule.obstacle_avoidance import NodeBasedObstacleAvoidance
from actual.schedule.map_conversion import MapConversion

class AGVScheduleSystem:
    def __init__(self):
        # 系统初始化标志
        self.initialized: bool = False
        
        # AGV相关配置
        self.agv_configs: dict[str, dict[str, object]] = {}
        
        # WebSocket配置
        self.websocket_config = {
            "host": "192.168.100.222",  # 监听所有接口
            "port": 5051         # 默认端口
        }
        
        # AGV接单状态管理
        self.agv_available_status: dict[str, bool] = {}
        
        # AGV状态信息
        self.agv_status: dict[str, dict[str, object]] = {}
        
        # 重定位状态管理：跟踪已经重定位过的AGV
        self.relocated_agvs: set[str] = set()
        
        # 任务列表
        self.task_queue: list[dict[str, object]] = []
        self.running_tasks: dict[str, dict[str, object]] = {}
        
        # 模块实例
        self.task_assignment: TaskAssignmentSystem | None = None
        self.map_loader: MapLoader | None = None
        self.astar_planner: AStarPlanner | None = None
        self.obstacle_avoidance: NodeBasedObstacleAvoidance | None = None
        self.agv_api_integrators: dict[str, RobotAPIClient] = {}  # 新增API集成客户端
        
        # WebSocket服务器相关
        self.websocket_server = None
        
        # 地图文件路径
        self.maps_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "maps"
        )
        # 确保maps目录存在
        os.makedirs(self.maps_dir, exist_ok=True)
        
        # 当前地图文件路径
        self.current_smap_path = ""
        self.current_txt_path = ""
        self.current_map_name = ""
        
        # 地图转换工具
        self.map_converter = MapConversion()
        
        print("=== AGV调度系统初始化开始 ===")
    
    def initialize(self):
        """
        初始化所有模块
        """
        try:
            # 1. 初始化AGV接单状态
            self._init_agv_available_status()
            
            # 2. 初始化任务分配系统
            self._init_task_assignment()
            
            # 3. 初始化路径规划模块
            self._init_path_planning()
            
            # 4. 初始化避障系统
            self._init_obstacle_avoidance()
            
            # 5. 初始化AGV API集成客户端
            self._init_agv_api_integrators()
             
            # 6. 启动WebSocket服务器
            self._start_websocket_server()
            
            # 7. 注意：不再自动拉取初始地图，改为等待前端请求
            # self._pull_initial_maps()
            print("等待前端请求拉取地图...")
            
            self.initialized = True
            print("=== AGV调度系统初始化完成 ===")
            return True
        except Exception as e:
            print(f"错误：初始化调度系统失败 - {e}")
            return False
    
    def _init_agv_available_status(self):
        """
        初始化AGV接单状态
        """
        for agv_id in self.agv_configs:
            self.agv_available_status[agv_id] = True
        print(f"初始化AGV接单状态：{self.agv_available_status}")
    

    def _init_task_assignment(self):
        """
        初始化任务分配系统
        """
        # 使用当前地图文件路径（如果存在），否则使用默认地图
        map_file_path = self.current_txt_path if self.current_txt_path and os.path.exists(self.current_txt_path) else None
        
        # 如果没有当前地图，尝试使用默认地图
        if not map_file_path:
            default_map = os.path.join(self.maps_dir, "20251120190243731_1.0.6.txt")
            if os.path.exists(default_map):
                map_file_path = default_map
                # 更新当前地图信息
                self.current_map_name = "default_map"
                self.current_txt_path = default_map
                print(f"任务分配系统使用默认地图：{default_map}")
        
        self.task_assignment = TaskAssignmentSystem(
            map_file_path=map_file_path,
            agv_api_integrators=self.agv_api_integrators
        )
        print("初始化任务分配系统完成")
    
    def _init_path_planning(self):
        """
        初始化路径规划模块
        """
        # 首先尝试使用当前地图（如果已设置）
        if self.current_txt_path and os.path.exists(self.current_txt_path):
            self.map_loader = MapLoader(self.current_txt_path)
            self.astar_planner = AStarPlanner(self.map_loader)
            print(f"使用当前地图初始化路径规划模块：{self.current_txt_path}")
        else:
            # 如果没有当前地图，使用默认地图
            default_map = os.path.join(self.maps_dir, "20251120190243731_1.0.6.txt")
            if os.path.exists(default_map):
                # 设置为默认地图
                self.current_map_name = "default_map"
                self.current_txt_path = default_map
                
                self.map_loader = MapLoader(default_map)
                self.astar_planner = AStarPlanner(self.map_loader)
                print(f"使用默认地图初始化路径规划模块：{default_map}")
            else:
                self.map_loader = None
                self.astar_planner = None
                print("未找到默认地图，路径规划模块将在地图拉取后初始化")
    
    def _init_obstacle_avoidance(self):
        """
        初始化避障系统
        """
        self.obstacle_avoidance = NodeBasedObstacleAvoidance()
        print("初始化避障系统完成")
    
    # 旧的机器人API客户端初始化方法已移除，现在使用新的AGVAPIIntegrator
     
    def _init_agv_api_integrators(self):
         """
         初始化AGV API集成客户端（新API）
         """
         for agv_id, config in self.agv_configs.items():
             self.agv_api_integrators[agv_id] = RobotAPIClient(config["ip"])
         print(f"初始化AGV API集成客户端：{list(self.agv_api_integrators.keys())}")
      
    def _start_websocket_server(self):
        """
        启动WebSocket服务器
        """
        # 使用配置的host和port启动WebSocket服务
        self.websocket_server = start_websocket_service(
            host=self.websocket_config["host"],
            port=self.websocket_config["port"],
            schedule_system=self  # 传递调度系统实例给WebSocket服务
        )
        print(f"WebSocket服务器启动完成，监听 ws://{self.websocket_config['host']}:{self.websocket_config['port']}")
    
    def _pull_initial_maps(self):
        """
        从机器人拉取初始地图
        """
        # 从第一个AGV拉取地图
        if self.agv_configs:
            first_agv_id = next(iter(self.agv_configs.keys()))
            if self.pull_map_from_robot(first_agv_id):
                print(f"成功从AGV {first_agv_id} 拉取初始地图")
            else:
                print(f"从AGV {first_agv_id} 拉取初始地图失败")
    
    def pull_map_from_robot(self, agv_id: str) -> bool:
        """
        从指定机器人拉取地图
        
        Args:
            agv_id: AGV ID
            
        Returns:
            bool: 拉取成功返回True，失败返回False
        """
        try:
            # 检查AGV配置是否存在
            if agv_id not in self.agv_configs:
                print(f"错误：AGV {agv_id} 的配置不存在")
                return False
            
            # 获取AGV API集成器
            if agv_id not in self.agv_api_integrators:
                config = self.agv_configs[agv_id]
                agv_ip = config.get("ip")
                if not agv_ip:
                    print(f"错误：AGV {agv_id} 的IP地址未配置")
                    return False
                self.agv_api_integrators[agv_id] = RobotAPIClient(agv_ip)
            
            # 从机器人下载SMAP地图
            client = self.agv_api_integrators[agv_id]
            map_name = f"map_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            map_data = client.download_map(map_name)
            if not map_data:
                print(f"错误：从AGV {agv_id} 下载地图失败")
                return False
            
            # 保存SMAP文件
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            map_name = map_data.get('header', {}).get('mapName', f"unknown_map_{timestamp}")
            version = map_data.get('header', {}).get('version', '1.0.0')
            
            # 生成文件名（包含版本号）
            smap_filename = f"{map_name}_{version}.smap"
            smap_file_path = os.path.join(self.maps_dir, smap_filename)
            
            # 保存SMAP文件
            with open(smap_file_path, 'w', encoding='utf-8') as f:
                json.dump(map_data, f, ensure_ascii=False, indent=2)
            
            # 使用MapConversion类转换为TXT格式
            try:
                txt_file_path = self.map_converter.smap_to_txt_format(smap_file_path)
                print(f"成功将SMAP转换为TXT文件：{txt_file_path}")
            except Exception as e:
                print(f"错误：将SMAP转换为TXT失败 - {e}")
                return False
            
            # 更新当前地图信息
            self.current_map_name = map_name
            self.current_smap_path = smap_file_path
            self.current_txt_path = txt_file_path
            
            # 重新初始化路径规划模块
            self.map_loader = MapLoader(txt_file_path)
            self.astar_planner = AStarPlanner(self.map_loader)
            print("使用新地图重新初始化路径规划模块")
            
            # 重新初始化任务分配系统
            self._init_task_assignment()
            print("使用新地图重新初始化任务分配系统")
            
            print(f"成功从AGV {agv_id} 拉取地图并转换为TXT格式")
            print(f"当前使用地图名称: {self.current_map_name}")
            print(f"当前SMAP文件路径: {self.current_smap_path}")
            print(f"当前TXT文件路径: {self.current_txt_path}")
            return True
        except Exception as e:
            print(f"错误：从机器人拉取地图失败 - {e}")
            return False
    
    def upload_map_to_robot(self, agv_id: str) -> bool:
        """
        将当前地图上传到指定机器人
        
        Args:
            agv_id: AGV ID
            
        Returns:
            bool: 上传成功返回True，失败返回False
        """
        try:
            # 检查当前是否有可用地图
            if not self.current_smap_path or not os.path.exists(self.current_smap_path):
                print(f"错误：当前没有可用的地图文件")
                return False
            
            # 检查AGV配置是否存在
            if agv_id not in self.agv_configs:
                print(f"错误：AGV {agv_id} 的配置不存在")
                return False
            
            # 获取AGV API集成器
            if agv_id not in self.agv_api_integrators:
                config = self.agv_configs[agv_id]
                agv_ip = config.get("ip")
                if not agv_ip:
                    print(f"错误：AGV {agv_id} 的IP地址未配置")
                    return False
                self.agv_api_integrators[agv_id] = AGVAPIIntegrator(agv_ip)
            
            # 读取SMAP文件内容
            with open(self.current_smap_path, 'r', encoding='utf-8') as f:
                smap_data = json.load(f)
            
            # 上传地图到机器人
            client = self.agv_api_integrators[agv_id]
            result = client.upload_map(smap_data)
            if result:
                print(f"成功将地图上传到AGV {agv_id}")
                return True
            else:
                print(f"错误：将地图上传到AGV {agv_id} 失败")
                return False
        except Exception as e:
            print(f"错误：上传地图到机器人失败 - {e}")
            return False
    
    def update_map_from_frontend(self, txt_file_content: str, map_name: str) -> bool:
        """
        从前端接收新的TXT地图文件并更新
        
        Args:
            txt_file_content: TXT文件内容
            map_name: 地图名称
            
        Returns:
            bool: 更新成功返回True，失败返回False
        """
        try:
            # 保存TXT文件
            txt_file_path = os.path.join(self.maps_dir, f"{map_name}.txt")
            with open(txt_file_path, 'w', encoding='utf-8') as f:
                f.write(txt_file_content)
            
            # 使用MapConversion类转换为SMAP格式
            try:
                self.current_smap_path = self.map_converter.txt_to_smap_format(txt_file_path)
                print(f"成功将TXT转换为SMAP文件：{self.current_smap_path}")
            except Exception as e:
                print(f"错误：将前端TXT转换为SMAP失败 - {e}")
                return False
            
            # 更新当前地图信息
            self.current_map_name = map_name
            self.current_txt_path = txt_file_path
            
            # 重新初始化路径规划模块
            self.map_loader = MapLoader(txt_file_path)
            self.astar_planner = AStarPlanner(self.map_loader)
            print("使用新地图重新初始化路径规划模块")
            
            # 上传到所有机器人
            for agv_id in self.agv_configs:
                if not self.upload_map_to_robot(agv_id):
                    print(f"警告：上传地图到AGV {agv_id} 失败，但继续处理其他AGV")
            
            print(f"成功更新地图 {map_name} 并上传到机器人")
            return True
            
        except Exception as e:
            print(f"错误：从前端更新地图失败 - {e}")
            return False
    
    def update_smap_from_frontend(self, smap_data: dict, map_name: str) -> bool:
        """
        从前端接收新的SMAP地图数据并更新
        
        Args:
            smap_data: SMAP格式的地图数据
            map_name: 地图名称
            
        Returns:
            bool: 更新成功返回True，失败返回False
        """
        try:
            # 生成带时间戳的地图文件名
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            
            # 保存SMAP文件
            smap_file_path = os.path.join(self.maps_dir, f"{map_name}_{timestamp}.smap")
            with open(smap_file_path, 'w', encoding='utf-8') as f:
                json.dump(smap_data, f, ensure_ascii=False, indent=2)
            
            # 使用MapConversion类转换为TXT格式
            try:
                txt_file_path = self.map_converter.smap_to_txt_format(smap_file_path)
                print(f"成功将SMAP转换为TXT文件：{txt_file_path}")
            except Exception as e:
                print(f"错误：将前端SMAP转换为TXT失败 - {e}")
                return False
            
            # 更新当前地图信息
            self.current_map_name = map_name
            self.current_smap_path = smap_file_path
            self.current_txt_path = txt_file_path
            
            # 重新初始化路径规划模块
            self.map_loader = MapLoader(txt_file_path)
            self.astar_planner = AStarPlanner(self.map_loader)
            print("使用新地图重新初始化路径规划模块")
            
            # 上传到所有机器人
            for agv_id in self.agv_configs:
                if not self.upload_map_to_robot(agv_id):
                    print(f"警告：上传地图到AGV {agv_id} 失败，但继续处理其他AGV")
            
            print(f"成功更新地图 {map_name} 并上传到机器人")
            return True
            
        except Exception as e:
            print(f"错误：从前端更新SMAP地图失败 - {e}")
            return False
    
    def set_agv_available(self, agv_id: str, available: bool) -> None:
        """
        设置AGV接单状态
        
        Args:
            agv_id: AGV ID
            available: 是否可接单
        """
        if agv_id in self.agv_available_status:
            self.agv_available_status[agv_id] = available
            print(f"AGV {agv_id} 接单状态已设置为: {'可接单' if available else '不可接单'}")
            
            # 如果设置为可接单，开始接收该AGV的状态信息
            if available:
                self.start_receive_agv_status(agv_id)
            else:
                # 如果设置为不可接单，停止接收该AGV的状态信息
                pass
    
    def get_agv_status(self, agv_ip=None) -> dict[str, dict[str, object]]:
        """
        获取AGV状态信息
        
        Args:
            agv_ip: 可选，指定AGV的IP地址，如果提供则只返回该AGV的状态
            
        Returns:
            dict: AGV状态信息字典，如果提供了agv_ip则只包含该AGV的状态，否则包含所有AGV的状态
        """
        if agv_ip:
            # 只获取指定IP的AGV状态
            for agv_id, config in self.agv_configs.items():
                if config.get("ip") == agv_ip:
                    # 创建API集成器实例
                    api_integrator = AGVAPIIntegrator(robot_ip=agv_ip)
                    status_data = api_integrator.get_robot_status()
                    if status_data:
                        # 更新AGV状态信息
                        if agv_id not in self.agv_status:
                            self.agv_status[agv_id] = {}
                        self.agv_status[agv_id].update(status_data)
                        # 确保状态中包含current_ip字段
                        self.agv_status[agv_id]["current_ip"] = agv_ip
                        print(f"成功更新AGV {agv_id} 的状态信息")
                    # 返回单个AGV的状态
                    return {agv_id: self.agv_status.get(agv_id, {})}
            # 如果没有找到匹配的AGV IP，返回空字典
            return {}
        else:
            # 获取所有AGV的最新状态
            for agv_id, config in self.agv_configs.items():
                agv_ip = config.get("agv_ip")
                if agv_ip:
                    try:
                        # 创建API集成器实例
                        api_integrator = AGVAPIIntegrator(robot_ip=agv_ip)
                        status_data = api_integrator.get_robot_status()
                        if status_data:
                            # 更新AGV状态信息
                            if agv_id not in self.agv_status:
                                self.agv_status[agv_id] = {}
                            self.agv_status[agv_id].update(status_data)
                            # 确保状态中包含current_ip字段
                            self.agv_status[agv_id]["current_ip"] = agv_ip
                            print(f"成功更新AGV {agv_id} 的状态信息")
                    except Exception as e:
                        print(f"获取AGV {agv_id} 状态失败: {e}")
                        # 即使获取失败，也要确保返回的字典中包含该AGV的基本信息
                        if agv_id not in self.agv_status:
                            self.agv_status[agv_id] = {
                                "current_ip": agv_ip,
                                "error": f"获取状态失败: {str(e)}"
                            }
            # 返回所有AGV的状态
            return self.agv_status
    
    def start_receive_agv_status(self, agv_id: str) -> None:
        """
        开始接收AGV状态信息
        
        Args:
            agv_id: AGV ID
        """
        # 检查AGV ID是否存在
        if agv_id not in self.agv_configs:
            print(f"错误：AGV {agv_id} 不存在于配置中")
            return
        
        # 获取AGV的IP地址
        agv_ip = self.agv_configs[agv_id].get("ip")
        if not agv_ip:
            print(f"错误：AGV {agv_id} 的IP地址未配置")
            return
        
        print(f"开始接收AGV {agv_id} 的状态信息（IP: {agv_ip}）")
        
        # 创建API集成器实例
        api_integrator = AGVAPIIntegrator(robot_ip=agv_ip)
        
        def receive_status():
            """接收AGV状态的内部函数"""
            while self.agv_available_status.get(agv_id, False):
                try:
                    # 调用API获取AGV状态
                    status_data = api_integrator.get_robot_status()
                    if status_data:
                        # 更新AGV状态信息
                        if agv_id not in self.agv_status:
                            self.agv_status[agv_id] = {}
                        self.agv_status[agv_id].update(status_data)
                        print(f"成功更新AGV {agv_id} 的状态信息")
                    else:
                        print(f"警告：获取AGV {agv_id} 状态信息失败")
                except Exception as e:
                    print(f"错误：接收AGV {agv_id} 状态信息时发生异常：{str(e)}")
                
                # 间隔1秒后再次获取
                time.sleep(30)
        
        # 启动状态接收线程
        status_thread = threading.Thread(target=receive_status, daemon=True)
        status_thread.start()
        
        # 记录线程信息（可选）
        if not hasattr(self, "status_threads"):
            self.status_threads = {}
        self.status_threads[agv_id] = status_thread
    
    def add_task(self, task_data: dict[str, object]) -> str:
        """
        添加新任务到任务队列
        
        Args:
            task_data: 任务数据
            
        Returns:
            str: 任务ID
        """
        try:
            # 生成任务ID
            task_id = task_data.get("task_id")
            
            # 创建任务对象
            task = {
                "task_id": task_data.get("task_id"),
                "task_data": task_data,
                "priority": task_data.get("priority", 1),  # 默认优先级为1
                "status": "pending",
                "created_time": task_data.get("create_time"),
            }
            
            # 添加到任务队列
            self.task_queue.append(task)
            print(f"任务 {task_id} 已添加到任务队列，当前队列长度: {len(self.task_queue)}")
            
            # 如果任务调度器未启动，启动调度器
            if not hasattr(self, "task_scheduler_running") or not self.task_scheduler_running:
                self._start_task_scheduler()
            
            return task_id
        except Exception as e:
            print(f"错误：添加任务到队列失败 - {e}")
            return ""
    
    def _assign_task(self, task_info: dict[str, object], strategy: str = "distance") -> dict[str, object]:
        """
        根据策略分配任务给最合适的AGV
        
        Args:
            task_info: 任务信息
            strategy: 分配策略（distance, battery, load_balance）
            
        Returns:
            dict: 分配结果
        """
        try:
            # 调用TaskAssignmentSystem进行任务分配（异步方法）
            import asyncio
            result = asyncio.run(self.task_assignment.assign_task(task_info, strategy))
            
            if result and isinstance(result, dict) and result.get("success"):
                # 生成任务ID
                task_id = task_info.get("task_id")
                agv_id = result.get("assigned_agv", result.get("agv_id"))
                
                # 创建任务对象
                task = {
                    "task_id": task_id,
                    "agv_id": agv_id,
                    "task_info": task_info,
                    "status": "assigned",
                    "assigned_time": datetime.now().isoformat(),
                    "start_time": task_info.get("create_time"),
                    "end_time": None,
                    "result": None
                }
                # 添加到运行任务列表
                self.running_tasks[task_id] = task
                
                # 创建线程执行任务
                task_thread = threading.Thread(target=self._execute_task, args=(task,))
                task_thread.daemon = True
                task_thread.start()
                
                # 返回带有任务ID的结果
                result["task_id"] = task_id
                result["agv_id"] = agv_id
            elif not isinstance(result, dict):
                # 如果返回结果不是字典，创建一个错误结果
                result = {
                    "success": False,
                    "message": f"任务分配返回无效结果类型: {type(result).__name__}",
                    "task_id": ""
                }
        except Exception as e:
            print(f"错误：任务分配失败 - {e}")
            result = {
                "success": False,
                "message": str(e),
                "task_id": ""
            }
        
        return result
    
    def _execute_task(self, task):
        """
        执行具体任务
        
        Args:
            task: 任务对象
        """
        try:
            agv_id = task["agv_id"]
            task_id = task["task_id"]
            
            # 从running_tasks中获取完整任务信息
            if task_id in self.running_tasks:
                full_task = self.running_tasks[task_id]
                if not full_task["task_data"]:
                    task_info = task["task_info"]
                else:
                    task_info = full_task["task_data"]
            else:
                task_info = task["task_info"]
            
            # 获取起点和终点
            target_location = task_info.get("target_location")
            
            # 1. 获取AGV当前节点
            start_node = self.get_agv_current_node(agv_id)
            if not start_node:
                error_msg = "无法获取AGV当前位置"
                self.update_task_status(task_id, "failed", error_msg)
                # 从running_tasks中移除任务
                if task_id in self.running_tasks:
                    del self.running_tasks[task_id]
                return
            # start_node = "AP17"
            # 2. 规划路径
            path = self.planning_path(start_node, target_location)
            if not path:
                error_msg = "路径规划失败"
                self.update_task_status(task_id, "failed", error_msg)
                # 从running_tasks中移除任务
                if task_id in self.running_tasks:
                    del self.running_tasks[task_id]
                return
            
            # 3. 注册路径用于避障
            if not self.register_path_for_obstacle_avoidance(agv_id, path):
                error_msg = "路径注册失败"
                self.update_task_status(task_id, "failed", error_msg)
                # 从running_tasks中移除任务
                if task_id in self.running_tasks:
                    del self.running_tasks[task_id]
                return
            
            # 4. 执行导航命令
            if not self.execute_navigation(agv_id, path, task):
                error_msg = "导航执行失败"
                self.update_task_status(task_id, "failed", error_msg)
                # 从running_tasks中移除任务
                if task_id in self.running_tasks:
                    del self.running_tasks[task_id]
                return
            
            # 5. 更新任务状态为完成
            self.update_task_status(task_id, "completed", "任务执行成功")
            
            # 6. 通知前端任务完成
            self._notify_frontend_task_complete(task)
            
            # 7. 从running_tasks中移除任务
            if task_id in self.running_tasks:
                del self.running_tasks[task_id]
            
        except Exception as e:
            task_id = task.get('task_id')
            error_msg = str(e)
            print(f"错误：执行任务 {task_id} 失败 - {error_msg}")
            self.update_task_status(task_id, "failed", error_msg)
            # 从running_tasks中移除任务
            if task_id in self.running_tasks:
                del self.running_tasks[task_id]
    
    def get_agv_current_node(self, agv_id: str):
        """
        获取AGV当前节点
        
        Args:
            agv_id: AGV ID
            
        Returns:
            str: 当前节点ID
        """
        try:
            # 优先使用新的API集成客户端
            if agv_id in self.agv_api_integrators:
                integrator = self.agv_api_integrators[agv_id]
                location_info = integrator.get_robot_status()
                    # current_station = "AP17"
                current_station = location_info["current_station"]
                # 检查是否需要进行重定位（仅首次调用时执行）
                if agv_id not in self.relocated_agvs:
                    print("=== 开始重定位流程 ===")
                    
                    if current_station:
                        print(f"→ 有当前站点信息：{current_station}，使用站点坐标进行重定位")
                        # 导入node_navigation模块以访问NODE_COORD_MAP
                        from controller_api.node_navigation import NODE_COORD_MAP
                        if current_station in NODE_COORD_MAP:
                            coord = NODE_COORD_MAP[current_station]
                    # 重定位
                    reloc_result = integrator.relocate_robot(isAuto=False, x=coord["x"], y=coord["y"])
                    time.sleep(2)
                    if reloc_result and reloc_result.get("ret_code") == 0:
                        print("→ 重定位成功")
                    else:
                        print(f"→ 重定位失败: {reloc_result.get('msg', '未知错误') if reloc_result else '请求失败'}")
                    
                    # 标记为已重定位，避免重复执行
                    self.relocated_agvs.add(agv_id)
                    print("=== 重定位流程完成 ===")
                # 使用新API获取机器人当前位置信息
                return current_station
        except Exception as e:
            print(f"错误：获取AGV {agv_id} 当前节点失败 - {e}")
            return None
    
    def planning_path(self, start_node, end_node):
        """
        规划路径
        
        Args:
            start_node: 起点节点
            end_node: 终点节点
            
        Returns:
            list: 路径节点列表
        """
        try:
            if self.astar_planner:
                success, path, length = self.astar_planner.plan(start_node, end_node)
                if success:
                    return path
            return None
        except Exception as e:
            print(f"错误：路径规划失败 - {e}")
            return None
    
    def register_path_for_obstacle_avoidance(self, agv_id: str, path) -> bool:
        """
        注册路径用于避障
        
        Args:
            agv_id: AGV ID
            path: 路径节点列表
            
        Returns:
            bool: 注册成功返回True，失败返回False
        """
        try:
            if self.obstacle_avoidance:
                return self.obstacle_avoidance.register_agv_path(agv_id, path)
            return False
        except Exception as e:
            print(f"错误：注册路径用于避障失败 - {e}")
            return False
    
    def execute_navigation(self, agv_id: str, path, task) -> bool:
        """
        执行导航命令
        
        Args:
            agv_id: AGV ID
            path: 路径节点列表
            task: 任务对象
            
        Returns:
            bool: 执行成功返回True，失败返回False
        """
        try:
            # 检查是否存在该AGV的API集成器
            if agv_id in self.agv_api_integrators:
                client = self.agv_api_integrators[agv_id]
                
                # 执行导航
                success = client.segmented_navigation(path, None, 0)
                return success
            # 如果没有集成器，尝试从配置中获取IP创建新的集成器
            elif agv_id in self.agv_configs:
                config = self.agv_configs[agv_id]
                agv_ip = config.get("ip")
                if agv_ip:
                    client = RobotAPIClient(agv_ip)
                    self.agv_api_integrators[agv_id] = client
                    success = client.segmented_navigation(path, None, 0)
                    return success
            
            print(f"错误：找不到AGV {agv_id} 的API客户端")
            return False
        except Exception as e:
            print(f"错误：执行导航命令失败 - {e}")
            return False
    
    def update_task_status(self, task_id: str, status: str, message: str = None):
        """
        更新任务状态
        
        Args:
            task_id: 任务ID
            status: 任务状态
            message: 状态信息
        """
        if task_id in self.running_tasks:
            self.running_tasks[task_id]["status"] = status
            if message:
                self.running_tasks[task_id]["result"] = message
            
            if status == "completed":
                self.running_tasks[task_id]["end_time"] = datetime.now().isoformat()
            elif status == "running" and not self.running_tasks[task_id]["start_time"]:
                self.running_tasks[task_id]["start_time"] = datetime.now().isoformat()
            
            print(f"任务 {task_id} 状态更新为: {status}")
    
    def _start_task_scheduler(self):
        """
        启动任务调度器
        """
        # 设置调度器运行标志
        self.task_scheduler_running = True
        
        # 创建并启动调度器线程
        self.task_scheduler_thread = threading.Thread(target=self._task_scheduler, daemon=True)
        self.task_scheduler_thread.start()
        print("任务调度器已启动")
    
    def _task_scheduler(self):
        """
        任务调度器主逻辑
        """
        while self.task_scheduler_running:
            try:
                # 检查任务队列是否为空
                if not self.task_queue:
                    time.sleep(1)  # 队列为空时，休眠1秒
                    continue
                
                # 按照优先级从高到低排序任务队列
                self.task_queue.sort(key=lambda x: -x["priority"])
                
                # 获取当前可用的AGV数量
                available_agvs = [agv_id for agv_id, available in self.agv_available_status.items() if available]
                
                # 检查是否有可用AGV
                if not available_agvs:
                    print("没有可用的AGV，任务调度暂停")
                    time.sleep(2)  # 没有可用AGV时，休眠2秒
                    continue
                
                # 获取正在运行的任务数量
                running_tasks_count = len(self.running_tasks)
                
                # 计算可分配的任务数量（每个AGV最多执行1个任务）
                max_tasks = len(available_agvs) - running_tasks_count
                
                if max_tasks <= 0:
                    time.sleep(1)  # 所有AGV都在执行任务，休眠1秒
                    continue
                
                # 分配任务
                tasks_to_process = min(len(self.task_queue), max_tasks)
                for _ in range(tasks_to_process):
                    # 获取第一个任务（优先级最高）
                    task = self.task_queue.pop(0)
                    
                    # 更新任务状态为"assigned"
                    task["status"] = "assigned"
                    task["assigned_time"] = datetime.now().isoformat()
                    
                    # 调用_assign_task分配任务
                    result = self._assign_task(task["task_data"])
                    
                    if result and result["success"]:
                        # 任务分配成功，更新任务信息
                        task["agv_id"] = result["agv_id"]
                        task["start_time"] = datetime.now().isoformat()
                        task["status"] = "running"
                        
                        # 添加到运行任务列表
                        self.running_tasks[task["task_id"]] = task
                        print(f"任务 {task['task_id']} 已分配给AGV {task['agv_id']}")
                    else:
                        # 任务分配失败，将任务重新添加到队列末尾
                        task["status"] = "pending"
                        task["priority"] += 1  # 提高优先级
                        self.task_queue.append(task)
                        print(f"任务 {task['task_id']} 分配失败，将重新添加到队列末尾")
                
                # 调度间隔
                time.sleep(0.5)
            except Exception as e:
                print(f"任务调度器错误：{e}")
                time.sleep(1)
    
    def _notify_frontend_task_complete(self, task):
        """
        通知前端任务完成
        
        Args:
            task: 任务对象
        """
        try:
            # 检查是否有活跃的 WebSocket 连接
            if alive_connections:
                # 获取第一个活跃连接作为目标连接（可根据实际需求选择特定连接）
                target_ws = next(iter(alive_connections))
                
                # 构造任务完成数据
                task_data = {
                    "task_id": task['task_id'],
                    "status": "completed",
                    "completion_time": datetime.now().isoformat(),
                    "agv_id": task.get('agv_id', ''),
                    "agv_name": task.get('agv_name', ''),
                    "task_type": task.get('type', ''),
                    "target_location": task.get('target_location', '')
                }
                
                # 设置外部请求数据
                external_requests["task_complete"] = (target_ws, task_data)
                
                # 触发任务完成事件
                send_task_complete_event.set()
                
                print(f"已触发任务 {task['task_id']} 完成通知发送")
            else:
                print(f"没有活跃的 WebSocket 连接，无法通知前端任务 {task['task_id']} 完成")
        except Exception as e:
            print(f"错误：通知前端任务完成失败 - {e}")
    
    def update_agv_config_from_ip(self, agv_ip):
        """
        根据AGV IP获取AGV信息并更新配置
        
        Args:
            agv_ip: AGV的IP地址
        """
        try:
            print(f"正在根据IP {agv_ip} 更新AGV配置...")
            
            # 创建AGVAPIIntegrator实例
            agv_api = AGVAPIIntegrator(agv_ip)
            
            # 获取机器人信息
            robot_info = agv_api.get_robot_info()
            
            if robot_info :
                # 提取AGV ID
                agv_id = str(robot_info.get("vehicle_id", ""))
                
                if agv_id:
                    # 更新AGV配置
                    self.agv_configs[agv_id] = {
                        "ip": agv_ip,
                        "agv_id": agv_id,
                        "robot_info": robot_info
                    }
                    
                    # 创建并存储AGVAPIIntegrator实例
                    self.agv_api_integrators[agv_id] = agv_api
                    
                    # 初始化AGV接单状态
                    if agv_id not in self.agv_available_status:
                        self.agv_available_status[agv_id] = True
                    
                    print(f"成功更新AGV配置: ID={agv_id}, IP={agv_ip}")
                  
                else:
                    print(f"无法从AGV信息中提取ID: {robot_info}")
            else:
                print(f"获取AGV信息失败: {robot_info}")
        except Exception as e:
            print(f"更新AGV配置时出错: {e}")

    def shutdown(self):
        """
        关闭AGV调度系统，释放资源
        """
        try:
            # 停止任务调度线程
            self.scheduling_thread_running = False
            if hasattr(self, 'scheduling_thread') and self.scheduling_thread:
                self.scheduling_thread.join(timeout=2)
                print("任务调度线程已停止")
            
            # 关闭WebSocket服务器（如果有）
            if hasattr(self, 'websocket_server') and self.websocket_server:
                # 这里可以添加WebSocket服务器的关闭逻辑
                print("WebSocket服务器已关闭")
            
            print("AGV调度系统资源已释放")
        except Exception as e:
            print(f"错误：关闭调度系统时发生异常 - {e}")

# 创建全局调度系统实例
schedule_system = AGVScheduleSystem()


if __name__ == "__main__":
    """
    主函数：启动AGV调度系统
    """
    # 初始化调度系统
    if schedule_system.initialize():
        print("AGV调度系统已成功启动")
        print("等待前端请求...")
        
        try:
            # 保持程序运行
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n收到中断信号，正在关闭AGV调度系统...")
            schedule_system.shutdown()
            print("AGV调度系统已关闭")
    else:
        print("AGV调度系统初始化失败")