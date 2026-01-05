import asyncio
import websockets
import json
import sys
import os
from datetime import datetime
import time
# 存储当前连接的客户端
alive_connections = set()

# 存储AGV状态流任务（用于每个客户端的AGV状态推送）
agv_status_streams = {}

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入AGVAPIIntegrator
from controller_api.api_integration import AGVAPIIntegrator
from schedule.map_conversion import MapConversion
import controller_api.node_navigation as node_navigation
# 数据日志文件路径
DATA_LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agv_data_log.txt")
# 控制是否写入日志文件
ENABLE_FILE_LOGGING = True

# 外部调用接口事件
# 使用asyncio.Event来触发外部请求的处理
send_map_event = asyncio.Event()
send_task_complete_event = asyncio.Event()

# 存储外部请求的数据
external_requests = {
    "map_request": None,  # (websocket, map_filename, agv_ip)
    "task_complete": None,  # (websocket, task_data)
    "confirmation": None,  # (websocket, message)
}

async def handle_client(websocket, path=None, schedule_system=None):
    """
    处理客户端连接和消息
    参数:
        websocket: WebSocket连接对象
        path: 请求路径（可选，websockets库自动传入但我们不需要使用）
        schedule_system: 调度系统实例（可选）
    """
    try:
        # 添加客户端到活跃连接集合
        alive_connections.add(websocket)
        print(f"客户端已连接: {websocket.remote_address}")
        print(f"当前活跃连接数: {len(alive_connections)}")

        # 创建一个任务列表，包含所有需要并行处理的任务
        tasks = [
            asyncio.create_task(listen_for_messages(websocket, schedule_system)),
            asyncio.create_task(handle_external_requests(websocket))
        ]

        # 等待任一任务完成（通常是客户端断开连接）
        done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)

        # 取消剩余任务
        for task in pending:
            task.cancel()
            
    except Exception as e:
        print(f"处理客户端连接时出错: {e}")
    finally:
        # 停止AGV状态流（如果存在）
        if websocket in agv_status_streams:
            agv_status_streams[websocket].cancel()
            del agv_status_streams[websocket]
        
        # 从活跃连接集合中移除客户端
        if websocket in alive_connections:
            alive_connections.remove(websocket)
        print(f"WebSocket连接已关闭: {websocket.remote_address}")
        print(f"当前活跃连接数: {len(alive_connections)}")

async def listen_for_messages(websocket, schedule_system=None):
    """
    监听客户端发送的消息
    参数:
        websocket: WebSocket连接对象
        schedule_system: 调度系统实例（可选）
    """
    try:
        while True:
            # 接收客户端请求消息
            message = await websocket.recv()
            print(f"收到客户端请求: {message}")
            
            # 解析请求
            try:
                request = json.loads(message)
                # 根据消息类型分发处理
                await route_message(websocket, request, schedule_system)
            except json.JSONDecodeError:
                print("无效的JSON请求格式")
                await websocket.send(json.dumps({"error": "无效的JSON请求格式"}))
    except websockets.exceptions.ConnectionClosed:
        pass

async def handle_external_requests(websocket):
    """
    处理外部触发的请求
    参数:
        websocket: WebSocket连接对象
    """
    try:
        while True:
            # 检查是否有外部请求需要处理
            if send_map_event.is_set() and external_requests["map_request"]:
                # 处理三元组 (websocket, map_filename, agv_ip)
                if len(external_requests["map_request"]) == 3:
                    target_ws, map_filename, agv_ip = external_requests["map_request"]
                else:
                    # 兼容旧的二元组格式 (websocket, map_filename)
                    target_ws, map_filename = external_requests["map_request"]
                    agv_ip = None
                    
                if target_ws == websocket:
                    await send_map_data(websocket, map_filename, agv_ip)
                    send_map_event.clear()
                    external_requests["map_request"] = None
                    
            if send_task_complete_event.is_set() and external_requests["task_complete"]:
                target_ws, task_data = external_requests["task_complete"]
                if target_ws == websocket:
                    await send_task_complete_status(websocket, task_data)
                    send_task_complete_event.clear()
                    external_requests["task_complete"] = None
            
            # 检查确认信息请求
            if external_requests["confirmation"]:
                target_ws, confirm_message = external_requests["confirmation"]
                if target_ws == websocket:
                    await send_confirmation(websocket, confirm_message)
                    external_requests["confirmation"] = None
            
            await asyncio.sleep(0.1)  # 100ms检查一次
    except Exception as e:
        print(f"处理外部请求时出错: {e}")

async def route_message(websocket, request, schedule_system=None):
    """
    根据消息类型路由请求到相应的处理函数
    参数:
        websocket: WebSocket连接对象
        request: 解析后的请求对象
        schedule_system: 调度系统实例（可选）
    """
    message_type = request.get("type")
    
    # 发送信息请求（客户端请求服务器发送数据）
    if message_type == "get_map_data":
        await handle_map_data_request(websocket, request, schedule_system)
    elif message_type == "get_agv_status":
        await handle_get_agv_status(websocket, request, schedule_system)
    elif message_type == "AGV_Operation_Status":
        await handle_agv_operation_status(websocket, request, schedule_system)
    
    # 接收信息请求（客户端发送数据给服务器）
    elif message_type == "post_map":
        await handle_received_map(websocket, request)
    elif message_type == "set_agv_available":
        await handle_agv_available_status(websocket, request)
    
    # AGV控制命令
    elif message_type == "add_task":
        await handle_add_task(websocket, request)
    elif message_type == "lock_control":
        await handle_lock_control(websocket, request)
    elif message_type == "unlock_control":
        await handle_unlock_control(websocket, request)
    elif message_type == "pause_navigation":
        await handle_pause_navigation(websocket, request)
    elif message_type == "resume_navigation":
        await handle_resume_navigation(websocket, request)
    elif message_type == "soft_emc_on":
        await handle_soft_emc_on(websocket, request)
    elif message_type == "soft_emc_off":
        await handle_soft_emc_off(websocket, request)
    elif message_type == "confirm_relocation":
        await handle_confirm_relocation(websocket, request)
    elif message_type == "cancel_relocation":
        await handle_cancel_relocation(websocket, request)
    else:
        print(f"忽略未知请求类型: {message_type}")
        await websocket.send(json.dumps({"error": f"未知请求类型: {message_type}"}))

async def handle_map_data_request(websocket, request, schedule_system=None):
    """
    处理地图数据请求
    参数:
        websocket: WebSocket连接对象
        request: 解析后的请求对象
        schedule_system: 调度系统实例（可选）
    """
    map_filename = request.get("filename")
    agv_ip = request.get("agv_ip")
    await send_map_data(websocket, map_filename, agv_ip, schedule_system)
    print("已发送地图数据到客户端")

async def handle_get_agv_status(websocket, request, schedule_system=None):
    """
    处理AGV状态请求（单次响应）
    参数:
        websocket: WebSocket连接对象
        request: 解析后的请求对象
        schedule_system: 调度系统实例（可选）
    """
    try:
        # 从调度系统获取AGV状态信息
        agv_status = await get_agv_status_from_scheduler(schedule_system)
        
        # 发送AGV状态信息到客户端
        await websocket.send(json.dumps({
            "type": "agv_status",
            "data": agv_status
        }))
        
        # 将数据写入日志文件
        if ENABLE_FILE_LOGGING:
            try:
                with open(DATA_LOG_FILE, 'a', encoding='utf-8') as f:
                    f.write(f"\n===== AGV状态发送记录 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} =====\n")
                    f.write(json.dumps(agv_status, ensure_ascii=False, indent=2))
                    f.write("\n")
            except Exception as e:
                print(f"写入AGV状态日志失败: {e}")
                
        print(f"已发送AGV状态信息到客户端")
    except Exception as e:
        error_message = f"获取或发送AGV状态信息失败: {e}"
        print(error_message)
        await websocket.send(json.dumps({"error": error_message}))

async def handle_agv_operation_status(websocket, request, schedule_system=None):
    """
    处理AGV详细运行状态与性能监控信息请求
    参数:
        websocket: WebSocket连接对象
        request: 解析后的请求对象
        schedule_system: 调度系统实例（可选）
    """
    try:
        # 从客户端请求中提取AGV IP信息
        agv_ip_str = request.get("agv_ip")
        
        # 如果有AGV IP信息且调度系统可用，更新AGV配置
        if agv_ip_str and schedule_system:
            # 分割IP字符串，支持逗号分隔的多个IP
            agv_ips = [ip.strip() for ip in agv_ip_str.split(',')]
            
            for ip in agv_ips:
                print(f"接收到AGV IP信息: {ip}")
                schedule_system.update_agv_config_from_ip(ip)
        
        # 从调度系统获取AGV基础状态信息
        if schedule_system:
            scheduler_status = {}
            # 如果指定了IP，则逐个获取每个IP对应的AGV状态
            if agv_ip_str:
                # 分割IP字符串，支持逗号分隔的多个IP
                agv_ips = [ip.strip() for ip in agv_ip_str.split(',')]
                
                for ip in agv_ips:
                    single_agv_status = schedule_system.get_agv_status(ip)
                    scheduler_status.update(single_agv_status)
            else:
                # 没有指定IP，获取所有AGV状态
                scheduler_status = schedule_system.get_agv_status()
        
        # 整合所有AGV的详细状态
        agv_operation_status_list = []     
        for agv_id, scheduler_info in scheduler_status.items():
            # 初始化AGV状态字典
            agv_statuss = {
                "agv_id": agv_id,
                "device_ip": scheduler_info.get("current_ip", None),
                "device_status": "可接单" if scheduler_info.get("agv_available_status", False) else "不可接单",
                "current_task": scheduler_info.get("current_task", None),
                "task_status": "",
                "is_emergency_stop": False,
                "current_battery": "",
                "confidence": 0,
                "control_right_status": "",
                "positioning_status": "",
                "navigation_status": "",
                "map_status": scheduler_info.get("current_map", None),
                "current_load_weight": 0,
                "total_running_time": 0,
                "error_code": "",
                "error_message": "",
                "status_update_time": datetime.now().isoformat()
            }
            
            # 尝试从API获取更详细的状态信息
            try:
                # 从调度系统信息中获取当前AGV的IP
                current_agv_ip = scheduler_info.get("current_ip")
                
                if current_agv_ip:
                    # 创建API集成器实例
                    agv_api = AGVAPIIntegrator(current_agv_ip)
                    
                    # 获取机器人基本状态
                    basic_status = agv_api.get_robot_status()
                    if basic_status:
                        agv_statuss["confidence"] = basic_status.get("confidence", 0)
                        # 将数字定位状态转换为文本描述
                        positioning_status_map = {
                            0: "重定位初始化中",
                            1: "重定位成功",
                            2: "正在重定位"
                        }
                        agv_statuss["positioning_status"] = positioning_status_map.get(basic_status.get("reloc_status", 0), "未知状态")
                        # 将数字任务状态转换为文本描述
                        task_status_map = {
                            0: "NONE",
                            1: "WAITING",
                            2: "RUNNING",
                            3: "SUSPENDED",
                            4: "COMPLETED",
                            5: "FAILED",
                            6: "CANCELED"
                        }
                        agv_statuss["task_status"] = task_status_map.get(basic_status.get("task_status"), "UNKNOWN")
                        # 将数字导航状态转换为文本描述
                        navigation_status_map = {
                            0: "没有导航",
                            1: "自由导航到任意点",
                            2: "自由导航到站点",
                            3: "路径导航到站点",
                            7: "平动转动",
                            100: "其他"
                        }
                        agv_statuss["navigation_status"] = navigation_status_map.get(basic_status.get("task_type"), "未知导航类型")
                        agv_statuss["current_battery"] = basic_status.get("battery_level", 0)
                        agv_statuss["total_running_time"] = basic_status.get("today_odo", 0)

                        
                    # 获取急停状态
                    emergency_status = agv_api.get_robot_emergency_status()
                    if emergency_status :
                        agv_statuss["is_emergency_stop"] = emergency_status.get("emergency", False)
                        
                        
                    # 获取报警状态
                    # alarm_status = agv_api.get_robot_alarm_status()
                    # if alarm_status and "data" in alarm_status:
                    #     data = alarm_status["data"]
                    #     if data.get("alarm_count", 0) > 0:
                    #         alarms = data.get("alarms", [])
                    #         if alarms:
                    #             agv_statuss["error_code"] = alarms[0].get("code", "")
                    #             agv_statuss["error_message"] = alarms[0].get("message", "")
            except Exception as api_error:
                print(f"获取AGV {agv_id} 的API状态信息失败: {api_error}")
                # API调用失败不影响整体响应，继续使用调度系统的基本信息
            
            # 添加地图状态（从调度系统获取当前使用的地图）
            if schedule_system:
                agv_statuss["map_status"] = schedule_system.current_map_name if hasattr(schedule_system, "current_map_name") else "unknown"
            
            # 将AGV状态添加到列表
            agv_operation_status_list.append(agv_statuss)
        
        # 构造响应数据
        response = {
            "type": "AGV_Operation_Status",
            "data": {
                "agv_list": agv_operation_status_list,
                "timestamp": datetime.now().isoformat()
            }
        }
        
        # 发送响应到客户端
        await websocket.send(json.dumps(response, ensure_ascii=False))
        print("已发送AGV详细运行状态与性能监控信息到客户端")
        
        # 将数据写入日志文件
        if ENABLE_FILE_LOGGING:
            try:
                with open(DATA_LOG_FILE, 'a', encoding='utf-8') as f:
                    f.write(f"\n===== AGV详细运行状态发送记录 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} =====\n")
                    f.write(json.dumps(response["data"], ensure_ascii=False, indent=2))
                    f.write("\n")
            except Exception as e:
                print(f"写入AGV详细运行状态日志失败: {e}")
    except Exception as e:
        error_message = f"获取或发送AGV详细运行状态信息失败: {e}"
        print(error_message)
        await websocket.send(json.dumps({"error": error_message}))






async def send_map_data(websocket=None, map_filename=None, agv_ip=None, schedule_system=None):
    """
    从AGV控制器获取地图信息，转换为TXT格式并发送
    参数:
        websocket: WebSocket连接对象
        map_filename: 要发送的地图文件名（已废弃，保留兼容性）
        agv_ip: AGV机器人IP地址
        schedule_system: 调度系统实例（可选）
    """
    # 定义需要清理的临时文件路径
    smap_file_path = None
    txt_file_path = None
    
    try:
        # 如果没有提供AGV IP，返回错误
        if not agv_ip:
            error_message = "AGV IP地址不能为空"
            print(error_message)
            if websocket:
                await websocket.send(json.dumps({"error": error_message}))
            return
        
        print(f"开始从AGV控制器获取地图信息: {agv_ip}")
        
        # 创建AGVAPIIntegrator实例
        agv_api = AGVAPIIntegrator(agv_ip)
        
        # 从控制器获取地图数据
        # 使用download_map方法获取smap格式地图
        map_data = agv_api.download_map(map_name=map_filename)
        
        if not map_data:
            error_message = "从AGV控制器获取地图信息失败"
            print(error_message)
            if websocket:
                await websocket.send(json.dumps({"error": error_message}))
            return
        
        # 提取地图名称和内容
        # download_map返回的直接是smap格式地图数据
        map_name = map_filename if map_filename else f"map_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        smap_content = map_data
        
        if not smap_content:
            error_message = "从AGV控制器获取的地图数据为空"
            print(error_message)
            if websocket:
                await websocket.send(json.dumps({"error": error_message}))
            return
        
        # 创建maps目录保存SMAP文件（与调度系统共享）
        maps_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "schedule",
            "maps"
        )
        os.makedirs(maps_dir, exist_ok=True)
        smap_file_path = os.path.join(maps_dir, f"{map_name}.smap")
        
        # 将SMAP内容保存到临时文件
        with open(smap_file_path, 'w', encoding='utf-8') as f:
            json.dump(smap_content, f, ensure_ascii=False, indent=2)
        
        # 转换SMAP为TXT格式
        converter = MapConversion()
        
        # 转换为TXT格式
        txt_file_path = converter.smap_to_txt_format(smap_file_path)
        
        print(f"已将SMAP转换为TXT格式: {txt_file_path}")
        
        # 更新调度系统的当前地图信息（如果提供了调度系统实例）
        if schedule_system:
            # 从SMAP数据中提取地图名称和版本
            map_name = smap_content.get('header', {}).get('mapName', map_name)
            version = smap_content.get('header', {}).get('version', '1.0.0')
            
            # 更新调度系统的当前地图
            schedule_system.current_map_name = map_name
            schedule_system.current_smap_path = smap_file_path
            schedule_system.current_txt_path = txt_file_path
            
            print(f"已更新调度系统当前地图: {map_name}")
            print(f"当前SMAP路径: {smap_file_path}")
            print(f"当前TXT路径: {txt_file_path}")
            
            # 重新初始化调度系统的路径规划模块
            from schedule.route_navigation import MapLoader, AStarPlanner
            schedule_system.map_loader = MapLoader(txt_file_path)
            schedule_system.astar_planner = AStarPlanner(schedule_system.map_loader)
            print("已使用新地图重新初始化路径规划模块")
            
            # 重新初始化任务分配系统
            schedule_system._init_task_assignment()
            print("已使用新地图重新初始化任务分配系统")
            
            # 更新node_navigation模块的地图数据
            from controller_api.node_navigation import load_map_data
            load_map_data(txt_file_path)
            print("已更新node_navigation模块的地图数据")
        
        # 读取TXT文件内容
        with open(txt_file_path, 'r', encoding='utf-8') as f:
            raw_map_data = f.read()
        
        # 将地图数据包装为JSON格式并发送
        if websocket:
            map_data_response = {
                "type": "map_data",
                "filename": f"{map_name}.txt",
                "size": len(raw_map_data),
                "map_data": raw_map_data
            }
            await websocket.send(json.dumps(map_data_response))
            print(f"已发送JSON格式地图数据: {map_name}.txt，大小: {len(raw_map_data)} 字符")

        # 将数据写入txt文件
        if ENABLE_FILE_LOGGING:
            try:
                with open(DATA_LOG_FILE, 'a', encoding='utf-8') as f:
                    f.write(f"\n===== 地图数据发送记录 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} =====\n")
                    f.write(f"文件名: {map_name}.txt\n")
                    f.write(raw_map_data + "\n")
                    f.write("===== 地图数据发送记录结束 =====\n")
            except Exception as e:
                print(f"写入日志文件失败: {e}")
    except Exception as e:
        error_message = f"加载或发送地图数据失败: {e}"
        print(error_message)
        if websocket:
            await websocket.send(json.dumps({"error": error_message}))
        import traceback
        traceback.print_exc()
    finally:
        # 不再清理地图文件，保留供调度系统使用
        print(f"地图文件已保存到共享目录:")
        print(f"- SMAP文件: {smap_file_path}")
        print(f"- TXT文件: {txt_file_path}")
        print("文件保留供调度系统进行路径规划使用")

async def get_agv_status_from_scheduler(schedule_system=None):
    """
    从调度系统获取AGV状态信息
    参数:
        schedule_system: 调度系统实例（可选）
    返回:
        dict: AGV状态信息字典
    """
    try:
        # 使用传入的调度系统实例获取AGV状态信息
        if schedule_system:
            print("从调度系统实例获取AGV状态信息...")
            # 调用调度系统实例的方法获取实际AGV状态
            raw_status = schedule_system.get_agv_status()
        else:
            # 如果没有传入调度系统实例，返回空状态
            print("未提供调度系统实例，返回空AGV状态信息")
            raw_status = {}
        
        # 转换为前端需要的格式
        agv_list = []
        for agv_id, status in raw_status.items():
            position = status.get("position", {"x": 0, "y": 0, "theta": 0})
            agv_list.append({
                "agv_id": agv_id,
                "x": position.get("x", 0),
                "y": position.get("y", 0),
                "angle": position.get("theta", 0),
                "current_station": status.get("current_station", "unknown"),
                "battery_level": status.get("battery_level", 100),
                "charging": status.get("charging", False),
                "timestamp": datetime.now().isoformat()
            })
        
        return {"agv_list": agv_list}
    except Exception as e:
        print(f"从调度系统获取AGV状态失败: {e}")
        # 没有数据时返回空列表
        return {"agv_list": []}

async def send_task_to_scheduler(task_data):
    """
    将任务数据发送给调度系统进行解析和添加
    参数:
        task_data: 任务数据字典
    返回:
        dict: 处理结果字典
    """
    try:
        # 从main.py导入调度系统接口
        from schedule.main import add_task
        print(f"将任务数据发送给调度系统: {json.dumps(task_data, ensure_ascii=False)}")
        
        # 调用调度系统接口添加任务
        task_id = add_task(task_data)
        
        # 返回处理结果
        result = {
            "success": True,
            "task_id": task_id,
            "message": "任务已成功添加到调度系统",
            "timestamp": datetime.now().isoformat()
        }
        return result
    except Exception as e:
        print(f"将任务数据发送给调度系统失败: {e}")
        # 返回错误信息
        result = {
            "success": False,
            "error": str(e),
            "message": "任务添加失败",
            "timestamp": datetime.now().isoformat()
        }
        return result

async def handle_received_map(websocket, request):
    """
    处理客户端发送的地图信息
    参数:
        websocket: WebSocket连接对象
        request: 解析后的请求对象
    """
    try:
        # 获取地图数据
        map_data = request.get("data")
        map_name = request.get("name", "unknown_map")
        
        if not map_data:
            raise ValueError("地图数据不能为空")
        
        print(f"\n[接收到地图信息]")
        print(f"地图名称: {map_name}")
        
        # 调用调度系统的SMAP处理方法更新地图
        try:
            # 从main.py导入调度系统接口
            from schedule.main import update_smap_from_frontend
            
            # 调用调度系统更新地图
            success = update_smap_from_frontend(map_data, map_name)
            
            if success:
                print(f"成功通过调度系统更新地图 {map_name}")
            else:
                print(f"调度系统更新地图 {map_name} 失败")
        except Exception as e:
            print(f"调用调度系统更新地图失败: {e}")
        
        # 确定保存地图文件的路径
        maps_directory = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "schedule", "maps"
        )
        
        # 确保目录存在
        os.makedirs(maps_directory, exist_ok=True)
        
        # 生成带时间戳的地图文件名
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        map_file_path = os.path.join(maps_directory, f"{map_name}_{timestamp}.smap")
        
        # 保存地图数据到文件
        with open(map_file_path, 'w', encoding='utf-8') as f:
            json.dump(map_data, f, ensure_ascii=False, indent=2)
        
        print(f"地图数据已保存到文件: {map_file_path}")
        print(f"地图数据大小: {len(json.dumps(map_data))} 字节")
        
        # 验证保存的文件
        if os.path.exists(map_file_path):
            print(f"地图文件保存验证成功")
        
        # 解析地图基本信息
        if isinstance(map_data, dict):
            if "header" in map_data:
                print(f"地图版本: {map_data['header'].get('version', '未知')}")
                print(f"地图类型: {map_data['header'].get('mapType', '未知')}")
            if "normalPosList" in map_data:
                print(f"地图点数量: {len(map_data['normalPosList'])}")
        
        # 发送处理结果到客户端
        result = {
            "success": True,
            "message": "地图数据已成功接收并更新到系统",
            "map_name": map_name,
            "saved_file": os.path.basename(map_file_path),
            "timestamp": datetime.now().isoformat()
        }
        
        await websocket.send(json.dumps(result))
        print("已向客户端发送地图接收确认")
        
        # 将地图接收记录写入日志文件
        if ENABLE_FILE_LOGGING:
            try:
                with open(DATA_LOG_FILE, 'a', encoding='utf-8') as f:
                    f.write(f"\n===== 地图数据接收记录 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} =====\n")
                    f.write(f"地图名称: {map_name}\n")
                    f.write(f"保存路径: {map_file_path}\n")
                    f.write(f"数据大小: {len(json.dumps(map_data))} 字节\n")
                    if isinstance(map_data, dict):
                        if "header" in map_data:
                            f.write(f"地图版本: {map_data['header'].get('version', '未知')}\n")
                            f.write(f"地图类型: {map_data['header'].get('mapType', '未知')}\n")
                        if "normalPosList" in map_data:
                            f.write(f"地图点数量: {len(map_data['normalPosList'])}\n")
                    f.write("===== 地图数据接收记录结束 =====\n")
            except Exception as e:
                print(f"写入日志文件失败: {e}")
    except Exception as e:
        error_message = f"处理地图数据失败: {e}"
        print(error_message)
        await websocket.send(json.dumps({"error": error_message}))



async def send_task_complete_status(websocket, task_data):
    """
    发送任务完成状态信息
    参数:
        websocket: WebSocket连接对象
        task_data: 任务数据
    """
    try:
        # 构造任务完成消息
        message = json.dumps({
            "type": "task_complete",
            "data": task_data,
            "timestamp": datetime.now().isoformat()
        })
        
        # 发送消息到客户端
        await websocket.send(message)
        print(f"已发送任务完成状态信息: {json.dumps(task_data, ensure_ascii=False)}")
        
        # 将数据写入日志文件
        if ENABLE_FILE_LOGGING:
            try:
                with open(DATA_LOG_FILE, 'a', encoding='utf-8') as f:
                    f.write(f"\n===== 任务完成状态发送记录 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} =====\n")
                    f.write(json.dumps(task_data, ensure_ascii=False, indent=2) + "\n")
                    f.write("===== 任务完成状态发送记录结束 =====\n")
            except Exception as e:
                print(f"写入日志文件失败: {e}")
    except Exception as e:
        error_message = f"发送任务完成状态信息失败: {e}"
        print(error_message)

async def send_confirmation(websocket, message):
    """
    发送确认信息
    参数:
        websocket: WebSocket连接对象
        message: 确认消息内容
    """
    try:
        # 构造确认消息
        confirmation_message = json.dumps({
            "type": "confirmation",
            "message": message,
            "timestamp": datetime.now().isoformat()
        })
        
        # 发送消息到客户端
        await websocket.send(confirmation_message)
        print(f"已发送确认信息: {message}")
    except Exception as e:
        error_message = f"发送确认信息失败: {e}"
        print(error_message)

# 外部调用接口函数
def send_map_externally(websocket, map_filename, agv_ip=None):
    """
    外部调用：发送地图信息
    参数:
        websocket: WebSocket连接对象
        map_filename: 地图文件名（已废弃，保留兼容性）
        agv_ip: AGV机器人IP地址
    """
    external_requests["map_request"] = (websocket, map_filename, agv_ip)
    send_map_event.set()

async def send_task_complete_externally(websocket, task_data):
    """
    外部调用：发送任务完成状态信息
    参数:
        websocket: WebSocket连接对象
        task_data: 任务数据
    """
    await send_task_complete_status(websocket, task_data)

async def send_confirmation_externally(websocket, message):
    """
    外部调用：发送确认信息
    参数:
        websocket: WebSocket连接对象
        message: 确认消息内容
    """
    await send_confirmation(websocket, message)

async def main(host="192.168.100.195", port=5051, schedule_system=None):
    """
    启动WebSocket服务器
    
    Args:
        host: 监听地址，默认为0.0.0.0
        port: 监听端口，默认为5051
        schedule_system: 调度系统实例（可选）
    """
    try:
        # 初始化日志文件，添加时间戳
        if ENABLE_FILE_LOGGING:
            try:
                with open(DATA_LOG_FILE, 'w', encoding='utf-8') as f:
                    f.write(f"===== AGV数据日志开始 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} =====\n")
                print(f"已初始化数据日志文件: {DATA_LOG_FILE}")
            except Exception as e:
                print(f"初始化日志文件失败: {e}")
        
        # 启动WebSocket服务器，使用lambda传递schedule_system参数
        server = await websockets.serve(lambda *args, **kwargs: handle_client(*args, schedule_system=schedule_system, **kwargs), host, port)
        print(f"WebSocket服务器已启动，监听 ws://{host}:{port}")
        
        print("等待客户端连接和请求...")
        await asyncio.Future()  # 保持运行
    except Exception as e:
        print(f"启动WebSocket服务器失败: {e}")

# 添加一个函数，用于在后台启动WebSocket服务
def start_websocket_service(host="", port=5051, schedule_system=None):
    """
    在后台线程中启动WebSocket服务
    
    Args:
        host: 监听地址
        port: 监听端口
        schedule_system: 调度系统实例
    """
    import threading
    
    def run_server():
        try:
            asyncio.run(main(host, port, schedule_system))
        except Exception as e:
            print(f"WebSocket服务运行出错: {e}")
    
    # 创建并启动后台线程
    websocket_thread = threading.Thread(target=run_server, daemon=True)
    websocket_thread.start()
    print(f"WebSocket服务已在后台线程启动，监听 ws://{host}:{port}")
    return websocket_thread

async def handle_agv_available_status(websocket, request):
    """
    处理AGV接单状态设置
    参数:
        websocket: WebSocket连接对象
        request: 解析后的请求对象
    """
    try:
        # 从main.py导入调度系统接口
        from schedule.main import set_agv_available
        
        agv_id = request.get("agv_ip")
        available = request.get("available", False)
        
        if not agv_id:
            raise ValueError("AGV ID不能为空")
        
        # 调用调度系统接口设置AGV接单状态
        set_agv_available(agv_id, available)
        
        # 发送处理结果到客户端
        result = {
            "success": True,
            "message": f"AGV {agv_id} 接单状态已设置为 {'可接单' if available else '不可接单'}",
            "agv_id": agv_id,
            "available": available,
            "timestamp": datetime.now().isoformat()
        }
        
        await websocket.send(json.dumps(result))
        print(f"AGV {agv_id} 接单状态已设置为 {'可接单' if available else '不可接单'}")
        
    except Exception as e:
        error_message = f"设置AGV接单状态失败: {e}"
        print(error_message)
        await websocket.send(json.dumps({"error": error_message}))


# 新增：处理添加任务请求
async def handle_add_task(websocket, request):
    """
    处理添加任务请求
    参数:
        websocket: WebSocket连接对象
        request: 解析后的请求对象
    """
    try:
        print(f"收到添加任务请求: {json.dumps(request, ensure_ascii=False)}")
        
        # 解析请求数据（支持前端嵌套的数据格式）
        data = request.get("data", {})
        task_data = data.get("data", {})
        
        # 转换为调度系统需要的任务格式
        schedule_task = {
            "priority": task_data.get("priority", 1),
            "type": task_data.get("task_type", "transport"),
            "target_location": task_data.get("target_location"),
            "device_id": task_data.get("device_id"),
            "device_name": task_data.get("device_name"),
            "task_name": task_data.get("task_name"),
            "max_speed": task_data.get("max_speed", 0.5),
            "create_time": task_data.get("create_time"),
            "task_name": task_data.get("task_name"),
            "task_id": task_data.get("task_id")
        }
        
        # 调用send_task_to_scheduler函数
        result = await send_task_to_scheduler(schedule_task)
        
        # 将任务数据写入日志文件
        if ENABLE_FILE_LOGGING:
            try:
                with open(DATA_LOG_FILE, 'a', encoding='utf-8') as f:
                    f.write(f"\n===== 任务信息接收记录 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} =====\n")
                    f.write(json.dumps(schedule_task, ensure_ascii=False, indent=2) + "\n")
                    f.write(f"处理结果: {result}\n")
                    f.write("===== 任务信息接收记录结束 =====\n")
            except Exception as e:
                print(f"写入日志文件失败: {e}")
        
        # 返回处理结果
        await websocket.send(json.dumps({
            "type": "action_response",
            "result": result,
            "timestamp": datetime.now().isoformat()
        }))
        print(f"成功处理添加任务请求，任务已添加到队列")
    except Exception as e:
        error_message = f"处理添加任务请求时发生错误: {e}"
        print(error_message)
        await websocket.send(json.dumps({
            "type": "action_response",
            "error": error_message,
            "timestamp": datetime.now().isoformat()
        }))

# 新增：处理抢占控制权请求
async def handle_lock_control(websocket, request):
    """
    处理抢占控制权请求
    参数:
        websocket: WebSocket连接对象
        request: 解析后的请求对象
    """
    try:
        print(f"收到抢占控制权请求: {json.dumps(request, ensure_ascii=False)}")
        
        # 解析请求数据
        agv_ip = request.get("agv_ip")
        
        if not agv_ip:
            error_message = "AGV IP地址不能为空"
            print(f"抢占控制权请求处理失败: {error_message}")
            await websocket.send(json.dumps({
                "type": "action_response",
                "error": error_message,
                "timestamp": datetime.now().isoformat()
            }))
            return
        
        # 创建AGVAPIIntegrator实例
        agv_api = AGVAPIIntegrator(agv_ip)
        result = agv_api.lock_control(nick_name="schedule_client")
        
        await websocket.send(json.dumps({
            "type": "action_response",
            "result": {
                "success": True,
                "message": "成功抢占控制权",
                "data": result,
                "timestamp": datetime.now().isoformat()
            }
        }))
        print(f"成功抢占控制权: {agv_ip}")
    except Exception as e:
        error_message = f"抢占控制权失败: {e}"
        print(error_message)
        await websocket.send(json.dumps({
            "type": "action_response",
            "error": error_message,
            "timestamp": datetime.now().isoformat()
        }))

# 新增：处理释放控制权请求
async def handle_unlock_control(websocket, request):
    """
    处理释放控制权请求
    参数:
        websocket: WebSocket连接对象
        request: 解析后的请求对象
    """
    try:
        print(f"收到释放控制权请求: {json.dumps(request, ensure_ascii=False)}")
        
        # 解析请求数据
        agv_ip = request.get("agv_ip")
        
        if not agv_ip:
            error_message = "AGV IP地址不能为空"
            print(f"释放控制权请求处理失败: {error_message}")
            await websocket.send(json.dumps({
                "type": "action_response",
                "error": error_message,
                "timestamp": datetime.now().isoformat()
            }))
            return
        
        # 创建AGVAPIIntegrator实例
        agv_api = AGVAPIIntegrator(agv_ip)
        result = agv_api.unlock_control()
        
        await websocket.send(json.dumps({
            "type": "action_response",
            "result": {
                "success": True,
                "message": "成功释放控制权",
                "data": result,
                "timestamp": datetime.now().isoformat()
            }
        }))
        print(f"成功释放控制权: {agv_ip}")
    except Exception as e:
        error_message = f"释放控制权失败: {e}"
        print(error_message)
        await websocket.send(json.dumps({
            "type": "action_response",
            "error": error_message,
            "timestamp": datetime.now().isoformat()
        }))

# 新增：处理暂停导航请求
async def handle_pause_navigation(websocket, request):
    """
    处理暂停导航请求
    参数:
        websocket: WebSocket连接对象
        request: 解析后的请求对象
    """
    try:
        print(f"收到暂停导航请求: {json.dumps(request, ensure_ascii=False)}")
        
        # 解析请求数据
        agv_ip = request.get("agv_ip")
        
        if not agv_ip:
            error_message = "AGV IP地址不能为空"
            print(f"暂停导航请求处理失败: {error_message}")
            await websocket.send(json.dumps({
                "type": "action_response",
                "error": error_message,
                "timestamp": datetime.now().isoformat()
            }))
            return
        
        # 创建AGVAPIIntegrator实例
        agv_api = AGVAPIIntegrator(agv_ip)
        result = agv_api.pause_navigation()
        
        await websocket.send(json.dumps({
            "type": "action_response",
            "result": {
                "success": True,
                "message": "成功暂停导航",
                "data": result,
                "timestamp": datetime.now().isoformat()
            }
        }))
        print(f"成功暂停导航: {agv_ip}")
    except Exception as e:
        error_message = f"暂停导航失败: {e}"
        print(error_message)
        await websocket.send(json.dumps({
            "type": "action_response",
            "error": error_message,
            "timestamp": datetime.now().isoformat()
        }))

# 新增：处理继续导航请求
async def handle_resume_navigation(websocket, request):
    """
    处理继续导航请求
    参数:
        websocket: WebSocket连接对象
        request: 解析后的请求对象
    """
    try:
        print(f"收到继续导航请求: {json.dumps(request, ensure_ascii=False)}")
        
        # 解析请求数据
        agv_ip = request.get("agv_ip")
        
        if not agv_ip:
            error_message = "AGV IP地址不能为空"
            print(f"继续导航请求处理失败: {error_message}")
            await websocket.send(json.dumps({
                "type": "action_response",
                "error": error_message,
                "timestamp": datetime.now().isoformat()
            }))
            return
        
        # 创建AGVAPIIntegrator实例
        agv_api = AGVAPIIntegrator(agv_ip)
        result = agv_api.resume_navigation()
        
        await websocket.send(json.dumps({
            "type": "action_response",
            "result": {
                "success": True,
                "message": "成功继续导航",
                "data": result,
                "timestamp": datetime.now().isoformat()
            }
        }))
        print(f"成功继续导航: {agv_ip}")
    except Exception as e:
        error_message = f"继续导航失败: {e}"
        print(error_message)
        await websocket.send(json.dumps({
            "type": "action_response",
            "error": error_message,
            "timestamp": datetime.now().isoformat()
        }))

# 新增：处理软急停请求
async def handle_soft_emc_on(websocket, request):
    """
    处理软急停请求
    参数:
        websocket: WebSocket连接对象
        request: 解析后的请求对象
    """
    try:
        print(f"收到软急停请求: {json.dumps(request, ensure_ascii=False)}")
        
        # 解析请求数据
        agv_ip = request.get("agv_ip")
        
        if not agv_ip:
            error_message = "AGV IP地址不能为空"
            print(f"软急停请求处理失败: {error_message}")
            await websocket.send(json.dumps({
                "type": "action_response",
                "error": error_message,
                "timestamp": datetime.now().isoformat()
            }))
            return
        
        # 创建AGVAPIIntegrator实例
        agv_api = AGVAPIIntegrator(agv_ip)
        result = agv_api.soft_emc(status=True)
        
        await websocket.send(json.dumps({
            "type": "action_response",
            "result": {
                "success": True,
                "message": "成功触发软急停",
                "data": result,
                "timestamp": datetime.now().isoformat()
            }
        }))
        print(f"成功触发软急停: {agv_ip}")
    except Exception as e:
        error_message = f"触发软急停失败: {e}"
        print(error_message)
        await websocket.send(json.dumps({
            "type": "action_response",
            "error": error_message,
            "timestamp": datetime.now().isoformat()
        }))

# 新增：处理取消软急停请求
async def handle_soft_emc_off(websocket, request):
    """
    处理取消软急停请求
    参数:
        websocket: WebSocket连接对象
        request: 解析后的请求对象
    """
    try:
        print(f"收到取消软急停请求: {json.dumps(request, ensure_ascii=False)}")
        
        # 解析请求数据
        agv_ip = request.get("agv_ip")
        
        if not agv_ip:
            error_message = "AGV IP地址不能为空"
            print(f"取消软急停请求处理失败: {error_message}")
            await websocket.send(json.dumps({
                "type": "action_response",
                "error": error_message,
                "timestamp": datetime.now().isoformat()
            }))
            return
        
        # 创建AGVAPIIntegrator实例
        agv_api = AGVAPIIntegrator(agv_ip)
        result = agv_api.soft_emc(status=False)
        
        await websocket.send(json.dumps({
            "type": "action_response",
            "result": {
                "success": True,
                "message": "成功取消软急停",
                "data": result,
                "timestamp": datetime.now().isoformat()
            }
        }))
        print(f"成功取消软急停: {agv_ip}")
    except Exception as e:
        error_message = f"取消软急停失败: {e}"
        print(error_message)
        await websocket.send(json.dumps({
            "type": "action_response",
            "error": error_message,
            "timestamp": datetime.now().isoformat()
        }))

# 新增：处理确认定位请求
async def handle_confirm_relocation(websocket, request):
    """
    处理确认定位请求
    参数:
        websocket: WebSocket连接对象
        request: 解析后的请求对象
    """
    try:
        print(f"收到确认定位请求: {json.dumps(request, ensure_ascii=False)}")
        
        # 解析请求数据
        agv_ip = request.get("agv_ip")
        
        if not agv_ip:
            error_message = "AGV IP地址不能为空"
            print(f"确认定位请求处理失败: {error_message}")
            await websocket.send(json.dumps({
                "type": "action_response",
                "error": error_message,
                "timestamp": datetime.now().isoformat()
            }))
            return
        
        # 创建AGVAPIIntegrator实例
        agv_api = AGVAPIIntegrator(agv_ip)
        
        # Step1：获取机器人位置信息
        print("Step1：批量获取机器人状态信息...")
        status_info = agv_api.get_robot_status()
        if not status_info:
            error_message = "重定位失败，无法获取机器人位置信息"
            print(f"确认定位请求处理失败: {error_message}")
            await websocket.send(json.dumps({
                "type": "action_response",
                "error": error_message,
                "timestamp": datetime.now().isoformat()
            }))
            return
        
        # 提取关键位置和站点信息
        location_info = {
            "current_station": status_info.get("current_station"),
            "last_station": status_info.get("last_station"),
            "x": status_info.get("x"),
            "y": status_info.get("y")
        }
        
        print(f"  当前站点: {location_info['current_station'] if location_info['current_station'] else '无'}")
        print(f"  上一个站点: {location_info['last_station'] if location_info['last_station'] else '无'}")
        print(f"  当前坐标: (x={location_info['x']}, y={location_info['y']})" if location_info['x'] is not None and location_info['y'] is not None else "  当前坐标: 无")
        
        # Step2：检查是否有当前站点信息
        current_station = location_info["current_station"]
        
        if current_station:
            # 如果有当前站点信息，使用站点在NODE_COORD_MAP中对应的坐标进行重定位
            print(f"→ 有当前站点信息：{current_station}，使用站点坐标进行重定位")
            if current_station in node_navigation.NODE_COORD_MAP:
                coord = node_navigation.NODE_COORD_MAP[current_station]
                result = agv_api.relocate_robot(isAuto=False, x=coord["x"], y=coord["y"])
                time.sleep(2)
                await websocket.send(json.dumps({
                    "type": "action_response",
                    "result": {
                        "success": True,
                        "message": "成功确认定位",
                        "data": result,
                        "timestamp": datetime.now().isoformat()
                    }
                }))
                print(f"成功确认定位: {agv_ip}")
            else:
                error_message = f"当前站点{current_station}不在NODE_COORD_MAP中"
                print(f"确认定位请求处理失败: {error_message}")
                await websocket.send(json.dumps({
                    "type": "action_response",
                    "error": error_message,
                    "timestamp": datetime.now().isoformat()
                }))
                return
        else:
            # 如果没有当前站点信息，报错
            error_message = "重定位失败，机器人不在站点位置上，需要手动推动"
            print(f"确认定位请求处理失败: {error_message}")
            await websocket.send(json.dumps({
                "type": "action_response",
                "error": error_message,
                "timestamp": datetime.now().isoformat()
            }))
            return
    except Exception as e:
        error_message = f"确认定位失败: {e}"
        print(error_message)
        await websocket.send(json.dumps({
            "type": "action_response",
            "error": error_message,
            "timestamp": datetime.now().isoformat()
        }))

# 新增：处理取消定位请求
async def handle_cancel_relocation(websocket, request):
    """
    处理取消定位请求
    参数:
        websocket: WebSocket连接对象
        request: 解析后的请求对象
    """
    try:
        print(f"收到取消定位请求: {json.dumps(request, ensure_ascii=False)}")
        
        # 解析请求数据
        agv_ip = request.get("agv_ip")
        
        if not agv_ip:
            error_message = "AGV IP地址不能为空"
            print(f"取消定位请求处理失败: {error_message}")
            await websocket.send(json.dumps({
                "type": "action_response",
                "error": error_message,
                "timestamp": datetime.now().isoformat()
            }))
            return
        
        # 创建AGVAPIIntegrator实例
        agv_api = AGVAPIIntegrator(agv_ip)
        result = agv_api.cancel_relocate()
        
        await websocket.send(json.dumps({
            "type": "action_response",
            "result": {
                "success": True,
                "message": "成功取消定位",
                "data": result,
                "timestamp": datetime.now().isoformat()
            }
        }))
        print(f"成功取消定位: {agv_ip}")
    except Exception as e:
        error_message = f"取消定位失败: {e}"
        print(error_message)
        await websocket.send(json.dumps({
            "type": "action_response",
            "error": error_message,
            "timestamp": datetime.now().isoformat()
        }))

# 如果本模块被直接运行，则启动服务器
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nWebSocket服务器已停止")
    except Exception as e:
        print(f"运行WebSocket服务器时出错: {e}")