# AGV调度系统实现细节分析

## 一、核心模块设计

### 1. 调度系统主类

`AGVScheduleSystem`是整个调度系统的核心类，负责协调各个子模块的工作：

```python
class AGVScheduleSystem:
    def __init__(self):
        # 系统初始化标志
        self.initialized: bool = False
        
        # AGV相关配置
        self.agv_configs: dict[str, dict[str, object]] = {
            "AGV001": {"ip": "192.168.1.100", "port": 19204},
            "AGV002": {"ip": "192.168.1.101", "port": 19204},
            "AGV003": {"ip": "192.168.1.102", "port": 19204}
        }
        
        # 模块实例
        self.agv_clients: dict[str, AGVAPIClient] = {}
        self.map_clients: dict[str, MapAPIClient] = {}
        self.task_assignment: TaskAssignmentSystem | None = None
        self.map_loader: MapLoader | None = None
        self.astar_planner: AStarPlanner | None = None
        self.obstacle_avoidance: NodeBasedObstacleAvoidance | None = None
        self.robot_api_clients: dict[str, RobotAPIClient] = {}
        
        # 地图相关
        self.maps_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps")
        self.current_smap_path = ""
        self.current_txt_path = ""
        self.current_map_name = ""
        self.map_converter = MapConversion()
```

### 2. 系统初始化流程

```python
def initialize(self):
    try:
        # 1. 初始化AGV接单状态
        self._init_agv_available_status()
        
        # 2. 初始化AGV状态API客户端
        self._init_agv_clients()
        
        # 3. 初始化地图API客户端
        self._init_map_clients()
        
        # 4. 初始化任务分配系统
        self._init_task_assignment()
        
        # 5. 初始化路径规划模块
        self._init_path_planning()
        
        # 6. 初始化避障系统
        self._init_obstacle_avoidance()
        
        # 7. 初始化机器人API客户端
        self._init_robot_api_clients()
        
        # 8. 启动WebSocket服务器
        self._start_websocket_server()
        
        # 9. 从机器人拉取初始地图
        self._pull_initial_maps()
        
        self.initialized = True
        print("=== AGV调度系统初始化完成 ===")
        return True
    except Exception as e:
        print(f"错误：初始化调度系统失败 - {e}")
        return False
```

## 二、地图管理实现

### 1. 地图拉取机制

```python
def pull_map_from_robot(self, agv_id: str) -> bool:
    """
    从指定机器人拉取地图
    """
    try:
        # 检查地图客户端是否存在
        if agv_id not in self.map_clients:
            print(f"错误：AGV {agv_id} 的地图客户端不存在")
            return False
        
        # 从机器人拉取SMAP地图
        map_data = self.map_clients[agv_id].pull_map()
        if not map_data:
            print(f"错误：从AGV {agv_id} 拉取地图失败")
            return False
        
        # 保存SMAP文件
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        map_name = map_data.get('header', {}).get('mapName', f"unknown_map_{timestamp}")
        version = map_data.get('header', {}).get('version', '1.0.0')
        
        smap_file_path = os.path.join(self.maps_dir, f"{map_name}_{version}.smap")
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
        
        print(f"成功从AGV {agv_id} 拉取地图并转换为TXT格式")
        return True
    except Exception as e:
        print(f"错误：从机器人拉取地图失败 - {e}")
        return False
```

### 2. 地图上传机制

```python
def upload_map_to_robot(self, agv_id: str) -> bool:
    """
    将当前地图上传到指定机器人
    """
    try:
        # 检查当前是否有可用地图
        if not self.current_smap_path or not os.path.exists(self.current_smap_path):
            print(f"错误：当前没有可用的地图文件")
            return False
        
        # 检查地图客户端是否存在
        if agv_id not in self.map_clients:
            print(f"错误：AGV {agv_id} 的地图客户端不存在")
            return False
        
        # 读取SMAP文件内容
        with open(self.current_smap_path, 'r', encoding='utf-8') as f:
            smap_data = json.load(f)
        
        # 上传地图到机器人
        result = self.map_clients[agv_id].upload_map(smap_data)
        if result:
            print(f"成功将地图上传到AGV {agv_id}")
            return True
        else:
            print(f"错误：将地图上传到AGV {agv_id} 失败")
            return False
    except Exception as e:
        print(f"错误：上传地图到机器人失败 - {e}")
        return False
```

## 三、任务分配与执行

### 1. 任务分配策略

任务分配系统支持多种分配策略，包括：
- 距离优先：选择距离起点最近的可用AGV
- 电量优先：选择电量最高的可用AGV
- 负载均衡：根据任务执行历史分配

```python
def _assign_task(self, task_info: dict[str, object], strategy: str = "distance") -> dict[str, object]:
    """
    根据策略分配任务给最合适的AGV
    """
    # 调用TaskAssignmentSystem进行任务分配
    result = self.task_assignment.assign_task(task_info, strategy)
    
    if result and result["success"]:
        agv_id = result["agv_id"]
        task_id = result["task_id"]
        
        # 创建任务对象
        task = {
            "task_id": task_id,
            "agv_id": agv_id,
            "task_info": task_info,
            "status": "assigned",
            "assigned_time": datetime.now().isoformat(),
            "start_time": None,
            "end_time": None,
            "result": None
        }
        
        # 添加到运行任务列表
        self.running_tasks[task_id] = task
        
        # 创建线程执行任务
        task_thread = threading.Thread(target=self._execute_task, args=(task,))
        task_thread.daemon = True
        task_thread.start()
        
    return result
```

### 2. 任务执行流程

```python
def _execute_task(self, task):
    """
    执行具体任务
    """
    try:
        agv_id = task["agv_id"]
        task_id = task["task_id"]
        task_info = task["task_info"]
        
        # 获取起点和终点
        start_location = task_info.get("start_location")
        target_location = task_info.get("target_location")
        
        # 1. 获取AGV当前节点
        start_node = self.get_agv_current_node(agv_id)
        if not start_node:
            self.update_task_status(task_id, "failed", "无法获取AGV当前位置")
            return
        
        # 2. 规划路径
        path = self.planning_path(start_node, target_location)
        if not path:
            self.update_task_status(task_id, "failed", "路径规划失败")
            return
        
        # 3. 注册路径用于避障
        if not self.register_path_for_obstacle_avoidance(agv_id, path):
            self.update_task_status(task_id, "failed", "路径注册失败")
            return
        
        # 4. 执行导航命令
        if not self.execute_navigation(agv_id, path, task):
            self.update_task_status(task_id, "failed", "导航执行失败")
            return
        
        # 5. 更新任务状态为完成
        self.update_task_status(task_id, "completed", "任务执行成功")
        
        # 6. 通知前端任务完成
        self._notify_frontend_task_complete(task)
        
    except Exception as e:
        print(f"错误：执行任务 {task.get('task_id')} 失败 - {e}")
        self.update_task_status(task.get('task_id'), "failed", str(e))
```

## 四、WebSocket通信实现

### 1. 服务器启动

```python
def start_websocket_service():
    """
    在后台线程中启动WebSocket服务
    """
    import threading
    
    def run_server():
        try:
            asyncio.run(main())
        except Exception as e:
            print(f"WebSocket服务运行出错: {e}")
    
    # 创建并启动后台线程
    websocket_thread = threading.Thread(target=run_server, daemon=True)
    websocket_thread.start()
    print("WebSocket服务已在后台线程启动")
    return websocket_thread
```

### 2. 消息路由处理

```python
async def route_message(websocket, request):
    """
    根据消息类型分发处理
    """
    message_type = request.get("type") or request.get("action")
    
    # 发送信息请求（客户端请求服务器发送数据）
    if message_type == "get_map_data":
        await handle_map_data_request(websocket, request)
    elif message_type == "get_agv_status":
        await handle_get_agv_status(websocket, request)
    
    # 接收信息请求（客户端发送数据给服务器）
    elif message_type == "send_task" or message_type == "add_task":
        await handle_task_request(websocket, request)
    elif message_type == "post_map":
        await handle_received_map(websocket, request)
    elif message_type == "set_agv_available":
        await handle_agv_available_status(websocket, request)
    else:
        print(f"忽略未知请求类型: {message_type}")
        await websocket.send(json.dumps({"error": f"未知请求类型: {message_type}"}))
```

## 五、技术栈与依赖

| 技术/依赖 | 用途 | 版本要求 |
|---------|-----|---------|
| Python | 主要开发语言 | 3.9+ |
| asyncio | 异步编程支持 | 内置 |
| threading | 多线程支持 | 内置 |
| websockets | WebSocket通信 | 10.0+ |
| json | 数据序列化 | 内置 |
| os | 文件系统操作 | 内置 |
| sys | 系统相关操作 | 内置 |
| datetime | 时间处理 | 内置 |

## 六、系统性能优化

### 1. 异步与多线程设计

- WebSocket服务采用异步IO设计，提高并发处理能力
- 任务执行采用多线程设计，避免阻塞主线程
- API调用采用同步设计，确保操作的原子性

### 2. 数据缓存策略

- 地图数据缓存：避免频繁IO操作
- AGV状态缓存：减少对机器人的实时查询
- 路径规划结果缓存：相同起点终点的路径复用

### 3. 错误处理与重试机制

- 网络请求超时处理
- 操作失败自动重试
- 详细的错误日志记录

## 七、系统部署与运行

### 1. 部署架构

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   前端应用      │     │   调度系统       │     │   AGV机器人     │
│  Web Browser    │────▶│  Python Server   │────▶│  TCP/IP Server  │
└─────────────────┘     └─────────────────┘     └─────────────────┘
        ▲                        │
        │                        ▼
        └────────────────────────┘
              WebSocket通信
```

### 2. 运行方式

```bash
# 直接运行
python main.py

# 或作为模块运行
cd e:\PycharmProjects\AGV_node\test\actual\schedule
python -m main
```

## 八、监控与维护

### 1. 日志系统

系统使用控制台打印日志，主要包括：
- 系统初始化日志
- AGV状态变化日志
- 任务执行日志
- 地图操作日志
- 错误异常日志

### 2. 常见问题排查

| 问题现象 | 可能原因 | 解决方案 |
|---------|---------|---------|
| WebSocket连接失败 | 端口被占用 | 检查5051端口是否被占用，或修改端口配置 |
| 地图拉取失败 | 网络连接问题 | 检查AGV网络连接和IP配置 |
| 任务分配失败 | 没有可用AGV | 检查AGV状态和接单设置 |
| 路径规划失败 | 地图数据错误 | 重新拉取或上传正确的地图数据 |

## 九、未来扩展方向

1. **集群化部署**：支持多调度节点协同工作
2. **智能调度算法**：引入机器学习优化任务分配
3. **可视化监控**：增强实时监控和数据分析功能
4. **故障预测**：基于历史数据预测AGV故障
5. **多类型AGV支持**：支持不同型号和功能的AGV协同工作
6. **云平台集成**：支持云端监控和远程管理

## 十、总结

AGV调度系统采用模块化设计，实现了任务分配、路径规划、避障、地图管理等核心功能。系统通过WebSocket与前端通信，通过TCP/IP与AGV机器人通信，形成了完整的AGV调度生态。

系统具有良好的可扩展性和可维护性，支持多种任务分配策略和地图格式转换，可以根据实际需求进行定制和扩展。

通过合理的性能优化和错误处理机制，系统能够稳定运行，处理多AGV协同工作场景，满足工业自动化的需求。