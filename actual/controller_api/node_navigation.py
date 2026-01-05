import socket
import json
import time
import struct
import datetime
import heapq
import math
from typing import Dict, Optional, List, Tuple, Any

# ===================== 地图解析函数 =====================
def parse_map_txt(file_path: str) -> Tuple[Dict, Dict]:
    """
    从txt地图文件中解析节点坐标和双向路线信息
    
    :param file_path: txt地图文件路径
    :return: 包含节点坐标和双向路线的元组
             (node_coord_map, bi_directional_routes)
             - node_coord_map: 节点坐标字典，格式为 {节点名: {"x": x坐标, "y": y坐标, "yaw": 方向}}
             - bi_directional_routes: 双向路线字典，格式为 {节点名: [相邻节点列表]}
    """
    node_coord_map = {}
    bi_directional_routes = {}
    
    # 读取txt文件内容
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 解析状态标识
    parsing_nodes = False
    parsing_routes = False
    
    # 逐行解析文件内容
    for line in lines:
        line = line.strip()
        
        # 跳过空行
        if not line:
            continue
        
        # 检测章节标题，切换解析状态
        if line == '# ADVANCED NODES':
            parsing_nodes = True
            parsing_routes = False
            continue
        elif line == '# ADVANCED CURVES':
            parsing_nodes = False
            parsing_routes = True
            continue
        
        # 解析节点信息
        if parsing_nodes:
            parts = line.split(',')
            
            # 跳过标题行
            if len(parts) >= 7 and parts[3] == 'x':
                continue
            
            # 解析节点数据
            if len(parts) >= 7:
                try:
                    node_id = parts[1]
                    x_coord = float(parts[3])
                    y_coord = float(parts[4])
                    direction = float(parts[5])
                    
                    # 存储节点坐标
                    node_coord_map[node_id] = {
                        "x": x_coord,
                        "y": y_coord,
                        "yaw": direction
                    }
                    
                    # 初始化该节点的双向路线列表
                    bi_directional_routes[node_id] = []
                    
                except (ValueError, IndexError) as e:
                    # 记录解析错误，但继续处理其他节点
                    print(f"解析节点行时出错: {line}")
                    print(f"错误信息: {e}")
                    continue
        
        # 解析路线信息
        if parsing_routes:
            parts = line.split(',')
            
            # 跳过标题行
            if len(parts) >= 5 and parts[3] == 'start_x':
                continue
            
            # 解析路线数据
            if len(parts) >= 8:
                try:
                    route_name = parts[1]
                    
                    # 检查路线名称格式是否正确
                    if '-' in route_name:
                        start_node, end_node = route_name.split('-')
                        
                        # 添加双向路线
                        if start_node in bi_directional_routes and end_node not in bi_directional_routes[start_node]:
                            bi_directional_routes[start_node].append(end_node)
                        
                        if end_node in bi_directional_routes and start_node not in bi_directional_routes[end_node]:
                            bi_directional_routes[end_node].append(start_node)
                    
                except (ValueError, IndexError) as e:
                    # 记录解析错误，但继续处理其他路线
                    print(f"解析路线行时出错: {line}")
                    print(f"错误信息: {e}")
                    continue
    
    return node_coord_map, bi_directional_routes

# 导入地图信息模块
import sys
import os
# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入AGVGeneralClient
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from api_general import AGVGeneralClient

# ===================== 地图数据加载 =====================
# 初始化地图数据
NODE_COORD_MAP = {}
BI_DIRECTIONAL_ROUTES = {}

# 默认地图文件路径（当没有调度系统时使用）
DEFAULT_MAP_TXT_PATH = "e:/PycharmProjects/AGV_node/test/api_communication/20251120190243732_1.0.6.txt"

# 当前使用的地图文件路径
CURRENT_MAP_TXT_PATH = DEFAULT_MAP_TXT_PATH


def load_map_data(map_file_path=None):
    """
    加载地图数据
    
    :param map_file_path: 地图文件路径，如果为None则使用默认路径
    :return: 加载是否成功
    """
    global NODE_COORD_MAP, BI_DIRECTIONAL_ROUTES, CURRENT_MAP_TXT_PATH
    
    try:
        # 如果没有提供地图文件路径，使用默认路径
        if not map_file_path:
            map_file_path = DEFAULT_MAP_TXT_PATH
        
        CURRENT_MAP_TXT_PATH = map_file_path
        
        # 从txt文件加载地图数据
        print(f"正在从文件加载地图数据: {map_file_path}")
        NODE_COORD_MAP, BI_DIRECTIONAL_ROUTES = parse_map_txt(map_file_path)
        
        # 验证地图数据加载结果
        print(f"地图数据加载完成：")
        print(f"  - 节点数量: {len(NODE_COORD_MAP)}")
        print(f"  - 路线数量: {sum(len(routes) for routes in BI_DIRECTIONAL_ROUTES.values()) // 2}（双向）")
        
        return True
    except Exception as e:
        print(f"加载地图数据失败: {e}")
        return False


# 初始加载默认地图数据
load_map_data()

# ===================== 协议与API配置 =====================
PACK_FMT_STR = '!BBHLH6s'  # 机器人通信协议头格式
CORE_API_MAP = {
    # 控制权
    "robot_config_lock_req": (4005, 19207),    # 抢占控制权
    "robot_config_unlock_req": (4006, 19207), # 释放控制权
    # 状态查询类
    "robot_status_all1_req": (1100, 19204),    # 查询批量数据1（全量基础状态）
    "robot_status_reloc_req": (1021, 19204),# 查询定位状态（获取当前节点）
    # 重定位相关
    "robot_control_reloc_req": (2002, 19205),           # 重定位
    #   不需要了 "confirm_loc": (2003, 19205),     # 确认定位正确
    # 导航相关
    "robot_task_gotargetlist_req": (3066, 19206), # 3066单节点导航（每次仅发1个节点）
    "robot_status_task_req": (1020, 19204),# 查询导航状态
    # 顶升状态
    "robot_status_jack_req": (1027, 19204),# 查询顶升机构状态
    # 应急操作
    "robot_other_softemc_req": (6004, 19210),  # 软急停
}
# 节点ID→坐标映射表（从txt地图文件解析，包含实际地图的节点坐标）
# NODE_COORD_MAP 和 BI_DIRECTIONAL_ROUTES 已从txt地图文件加载
# 状态枚举（需根据机器人实际返回值调整）
LOC_STATUS_NORMAL = 0    # 定位正常
NAV_STATUS_EXECUTING = 1 # 导航执行中
NAV_STATUS_COMPLETED = 0 # 导航完成
NAV_STATUS_FAILED = 2    # 导航失败

# ===================== 工具函数（自动生成TaskID+路径规划） =====================
class TaskIDGenerator:
    """TaskID生成器：日期+递增序号，保证唯一"""
    def __init__(self):
        self.today = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        self.counter = 1  # 递增计数器
    
    def generate(self) -> str:
        """生成格式：YYYYMMDD+4位递增数字（如202512050001）"""
        task_id = f"{self.today}{self.counter:04d}"
        self.counter += 1
        return task_id

def heuristic(node1: str, node2: str) -> float:
    """
    启发函数：计算两个节点之间的欧几里得距离
    :param node1: 第一个节点名称
    :param node2: 第二个节点名称
    :return: 两个节点之间的欧几里得距离
    """
    # 检查节点是否存在于坐标映射中
    if node1 not in NODE_COORD_MAP or node2 not in NODE_COORD_MAP:
        return 0.0  # 如果节点不存在，返回0作为启发值
    
    coord1 = NODE_COORD_MAP[node1]
    coord2 = NODE_COORD_MAP[node2]
    # 计算欧几里得距离
    return math.sqrt((coord1["x"] - coord2["x"]) ** 2 + (coord1["y"] - coord2["y"]) ** 2)


def simulate_path_planning(start_node: str, end_node: str) -> List[str]:
    """
    模拟路径规划（基于A*算法和双向路线）
    :param start_node: 重定位后获取的当前节点
    :param end_node: 目标终点节点
    :return: 连续节点列表（如["LM1", "LM2", "AP1"]）
    """
    # 如果起点和终点相同，直接返回
    if start_node == end_node:
        return [start_node]
    
    # A*算法实现
    open_set = []  # 优先队列，存储(总代价, 当前代价, 当前节点, 路径)
    heapq.heappush(open_set, (0 + heuristic(start_node, end_node), 0, start_node, [start_node]))
    
    visited = {}  # 记录已访问节点及其最小代价
    visited[start_node] = 0
    
    while open_set:
        # 取出总代价最小的节点
        total_cost, current_cost, current_node, path = heapq.heappop(open_set)
        
        # 如果到达终点，返回路径
        if current_node == end_node:
            return path
        
        # 获取当前节点的相邻节点
        adjacent_nodes = BI_DIRECTIONAL_ROUTES.get(current_node, [])
        
        for neighbor in adjacent_nodes:
            # 计算从当前节点到邻居节点的代价（每段路径代价为1）
            neighbor_cost = current_cost + 1
            
            # 如果邻居节点未访问或找到更优路径
            if neighbor not in visited or neighbor_cost < visited[neighbor]:
                visited[neighbor] = neighbor_cost
                # 计算总代价：当前代价 + 启发值
                total_neighbor_cost = neighbor_cost + heuristic(neighbor, end_node)
                # 将邻居节点加入优先队列
                heapq.heappush(open_set, (total_neighbor_cost, neighbor_cost, neighbor, path + [neighbor]))
    
    # 若无路径，默认直连（仅起点+终点）
    return [start_node, end_node]

# ===================== 机器人API客户端类 =====================
class RobotAPIClient:
    def __init__(self, robot_ip: str="192.168.100.1", timeout: float = 5.0):
        self.robot_ip = robot_ip
        self.timeout = timeout
        self.task_id_generator = TaskIDGenerator()  # 初始化TaskID生成器
        # 使用AGVGeneralClient替代自己实现的TCP通信
        self.general_client = AGVGeneralClient(robot_ip=robot_ip, timeout=timeout)

    def send_request(self, api_name: str, params: Dict = {}) -> Optional[Dict]:
        """通用API请求方法"""
        if api_name not in CORE_API_MAP:
            print(f"错误：API[{api_name}]不存在")
            return None
        msg_type, port = CORE_API_MAP[api_name]
        
        print(f"\n发送请求 | API:{api_name} | 编码:{msg_type} | 端口:{port}")
        # 使用AGVGeneralClient发送请求
        return self.general_client.send_request(msg_type, port, params)

    # ---------------------- 核心业务方法 ----------------------
    def grab_control_if_needed(self) -> bool:
        """抢占控制权（失败则返回False）"""
        # 添加抢占者名称信息，标识是由调度系统srd-seer-mizhan抢占
        resp = self.send_request("robot_config_lock_req", {"nick_name": "schedule"})
        if resp and resp.get("code") == 0:
            print("抢占控制权成功")
            return True
        else:
            print("抢占控制权失败")
            return False

    def get_robot_status(self) -> Optional[Dict]:
        """获取机器人批量状态数据"""
        status_resp = self.send_request("robot_status_all1_req",{
                        "keys": [],
                        "return_laser": False,
                        "return_beams3D": False
                        })
        if not status_resp or status_resp.get("code") != 0:
            print("获取机器人状态失败")
            return None
        
        # 解析并返回状态信息
        status_info = {
            "current_station": status_resp.get("current_station"),
            "last_station": status_resp.get("last_station"),
            "x": status_resp.get("x"),
            "y": status_resp.get("y"),
            "angle": status_resp.get("angle"),
            "confidence": status_resp.get("confidence"),
            "battery_level": status_resp.get("battery_level"),
            "vx": status_resp.get("vx"),
            "vy": status_resp.get("vy"),
            "w": status_resp.get("w"),
            "task_status": status_resp.get("task_status"),
            "task_type": status_resp.get("task_type"),
            "target_id": status_resp.get("target_id"),
            "jack_state": status_resp.get("jack_state"),
            "jack_isFull": status_resp.get("jack_isFull"),
            "current_map": status_resp.get("current_map")
        }
        
        print(f"当前机器人状态：")
        for key, value in status_info.items():
            print(f"  {key}: {value}")
        
        return status_info
    
    def _get_robot_location_info(self) -> Optional[Dict[str, Any]]:
        """批量获取机器人状态信息并提取关键位置和站点信息"""
        # Step1：批量获取机器人状态信息
        print("Step1：批量获取机器人状态信息...")
        status_info = self.get_robot_status()
        if not status_info:
            print("批量获取状态信息失败，无法进行重定位")
            return None
        
        # Step2：提取关键位置和站点信息
        print("Step2：提取位置和站点信息...")
        location_info = {
            "current_station": status_info.get("current_station"),
            "last_station": status_info.get("last_station"),
            "x": status_info.get("x"),
            "y": status_info.get("y")
        }
        
        print(f"  当前站点: {location_info['current_station'] if location_info['current_station'] else '无'}")
        print(f"  上一个站点: {location_info['last_station'] if location_info['last_station'] else '无'}")
        print(f"  当前坐标: (x={location_info['x']}, y={location_info['y']})" if location_info['x'] is not None and location_info['y'] is not None else "  当前坐标: 无")
        
        return location_info
    
    def send_multi_node_nav(self, path_nodes: List[str], operation: str = None, jack_height: float = None) -> bool:
        """
        发送多节点导航指令（一次性发送所有节点）
        :param path_nodes: 路径节点列表，格式：["节点1", "节点2", "节点3", ...]
        :param operation: 最后一个节点的操作类型（JackHeight/JackDown/None）
        :param jack_height: 最后一个节点的顶升高度（仅operation=JackHeight时生效）
        :return: 指令下发是否成功
        """
        if len(path_nodes) < 2:
            print("错误：路径节点数必须≥2")
            return False
        
        # 1. 生成唯一TaskID列表
        task_ids = [self.task_id_generator.generate() for _ in path_nodes]
        
        # 2. 构造多节点导航参数
        nav_params = {
            "move_task_list": []
        }
        
        # 3. 为每个节点（从第二个开始）构造参数
        for i in range(1, len(path_nodes)):
            source_node = path_nodes[i-1]
            target_node = path_nodes[i]
            is_last_node = (i == len(path_nodes)-1)
            
            task_item = {
                "id": target_node,
                "source_id": source_node,
                "task_id": task_ids[i]
            }
            
            # 最后一个节点添加顶升/下降操作
            if is_last_node and operation and jack_height:
                task_item["operation"] = operation
                task_item["jack_height"] = jack_height
            
            nav_params["move_task_list"].append(task_item)
        # 4. 发送3066多节点指令
        print(f"发送3066多节点导航指令，节点数：{len(path_nodes)-1}")
        nav_resp = self.send_request("robot_task_gotargetlist_req", nav_params)
        if nav_resp and nav_resp.get("ret_code") == 0:
            print(f"✅ 3066多节点导航指令下发成功")
            return True
        else:
            print(f"❌ 3066多节点导航指令下发失败")
            return False

    def monitor_multi_node_nav_status(self, max_poll_times: int = 60, poll_interval: float = 2.0) -> bool:
        """
        监控多节点导航状态，直到所有节点完成/失败/超时
        基于robot_status_task_req API (编号: 1020, 0x03FC)
        """
        # API定义的task_status值
        TASK_STATUS = {
            0: "NONE",
            1: "WAITING",
            2: "RUNNING",
            3: "SUSPENDED",
            4: "COMPLETED",
            5: "FAILED",
            6: "CANCELED"
        }
        
        poll_count = 0
        while poll_count < max_poll_times:
            poll_count += 1
            
            # 构造请求参数，请求详细数据
            params = {"simple": False}
            nav_resp = self.send_request("robot_status_task_req", params)
            
            if not nav_resp:
                print(f"警告：第{poll_count}次查询导航状态失败，重试")
                time.sleep(poll_interval)
                continue

            # 获取导航状态信息
            task_status = nav_resp.get("task_status", 0)
            task_type = nav_resp.get("task_type", 0)
            target_id = nav_resp.get("target_id", "未知")
            finished_path = nav_resp.get("finished_path", [])
            unfinished_path = nav_resp.get("unfinished_path", [])
            
            # 打印详细的导航进度信息
            status_text = TASK_STATUS.get(task_status, f"未知({task_status})")
            progress_info = f"第{poll_count}次查询 | 导航状态：{status_text} | 目标站点：{target_id}"
            
            # 当为路径导航类型时，显示更详细的进度
            if task_type == 3:  # 3 = 路径导航到站点
                total_nodes = len(finished_path) + len(unfinished_path) + 1  # +1表示当前目标站点
                completed_nodes = len(finished_path)
                progress_percent = (completed_nodes / (total_nodes - 1) * 100) if total_nodes > 1 else 100
                
                progress_info += f" | 进度：{completed_nodes}/{total_nodes-1} ({progress_percent:.1f}%)"
                if finished_path:
                    progress_info += f" | 已过站点：{','.join(finished_path)}"
                if unfinished_path:
                    progress_info += f" | 未过站点：{','.join(unfinished_path)}"
            
            print(progress_info)

            # 根据task_status判断导航状态
            if task_status == 4:  # 4 = COMPLETED
                print("多节点导航全部完成")
                return True
            elif task_status == 5:  # 5 = FAILED
                print("多节点导航失败")
                return False
            elif task_status == 6:  # 6 = CANCELED
                print("多节点导航已取消")
                return False
            elif task_status in [2, 3]:  # 2 = RUNNING, 3 = SUSPENDED
                time.sleep(poll_interval)
                continue
            else:
                print(f"警告：未知导航状态：{task_status}")
                time.sleep(poll_interval)
                continue

        print(f"多节点导航监控超时（最大{max_poll_times}次）")
        return False

    def segmented_navigation(self, path_nodes, operation, jack_height=0, batch_size=3):
        """
        实现分段导航策略
        
        参数：
        - path_nodes: 完整的路径节点列表
        - operation: 操作类型
        - jack_height: 顶升高度
        - batch_size: 批次节点数
        
        返回：
        - bool: 导航是否成功
        """
        if not path_nodes or len(path_nodes) < 2:
            print("错误：路径节点列表无效")
            return False
        
        # 确保path_nodes是字符串列表而不是单个字符串
        if isinstance(path_nodes, str):
            # 如果是逗号分隔的字符串，转换为列表
            path_nodes = [node.strip() for node in path_nodes.split(',')]
        
        total_nodes = len(path_nodes)
        current_index = 0
        nav_success = True
        last_node = path_nodes[-1]  # 整个路径的最后一个节点
        
        print(f"\n===== 开始分段导航：{path_nodes[0]} → {path_nodes[-1]} =====")
        print(f"总节点数：{total_nodes}")
        
        try:
            # 三节点循环：每次发送三个节点，到达触发节点时发下一批
            while current_index < total_nodes:
                # 构建当前批次：从当前索引开始，取batch_size个节点
                current_batch = path_nodes[current_index:current_index + batch_size]
                print(f"\n下发批次 {current_index//1 + 1}: {current_batch}")
                
                # 检查当前批次是否包含最后一个节点
                is_final_batch = (last_node in current_batch)
                
                # 只在最后一个批次的最后一个节点执行操作
                current_operation = operation if is_final_batch else None
                current_jack_height = jack_height if is_final_batch else None
                
                # 确保节点名是完整的字符串，而不是字符列表
                # 检查是否需要处理单个字符节点
                if all(isinstance(node, str) and len(node) == 1 for node in current_batch):
                    # 如果所有节点都是单个字符，可能是整个路径被错误地拆分成了字符列表
                    # 尝试合并成原始字符串，然后按逗号分割
                    combined_string = ''.join(current_batch)
                    if ',' in combined_string:
                        # 如果合并后的字符串包含逗号，说明可能是被错误拆分的逗号分隔字符串
                        print(f"检测到字符列表，尝试恢复为原始字符串: {combined_string}")
                        current_batch = [node.strip() for node in combined_string.split(',')]
                        print(f"恢复后的节点列表: {current_batch}")
                
                # 发送导航指令（发送当前批次的所有节点）
                if not self.send_multi_node_nav(current_batch, current_operation, current_jack_height):
                    nav_success = False
                    break
                
                # 如果是最后一批节点，直接结束
                if is_final_batch:
                    print("已发送最后一批节点，等待导航完成")
                    nav_success = self.monitor_multi_node_nav_status()
                    break
                
                # 确定触发节点（当前批次的倒数第2个节点）
                trigger_node = current_batch[-2] if len(current_batch) >= 2 else current_batch[-1]
                
                print(f"等待到达触发节点：{trigger_node}")
                
                poll_count = 0
                max_poll = 100
                reached_trigger = False
                
                while poll_count < max_poll:
                    poll_count += 1
                    time.sleep(1.0)
                    
                    # 查询导航状态
                    params = {"simple": False}
                    nav_resp = self.send_request("robot_status_task_req", params)
                    
                    if nav_resp:
                        finished_path = nav_resp.get("finished_path", [])
                        task_status = nav_resp.get("task_status", 0)
                        
                        # 检查是否到达触发节点
                        if trigger_node in finished_path:
                            print(f"已到达触发节点：{trigger_node}")
                            reached_trigger = True
                            break
                        
                        # 检查导航是否提前结束
                        if task_status == 4:  # COMPLETED
                            print("导航已完成所有节点")
                            return True
                        elif task_status in [5, 6]:  # FAILED or CANCELED
                            print("导航失败或已取消")
                            return False
                
                if not reached_trigger:
                    print(f"超时未到达触发节点：{trigger_node}")
                    nav_success = False
                    break
                
                # 下一批起点是当前批次的最后一个节点
                # 查找最后一个节点在原始路径中的索引
                current_index = path_nodes.index(current_batch[-1])
                
                # 如果已经是最后一个节点，结束
                if current_index >= total_nodes - 1:
                    break
            
            # 如果还有剩余节点（理论上不会出现），直接发送最后一批
            if current_index < total_nodes:
                remaining_batch = path_nodes[current_index:]
                print(f"\n下发最后一批：{remaining_batch}")
                # 执行操作
                if not self.send_multi_node_nav(remaining_batch, operation, jack_height):
                    nav_success = False
                else:
                    nav_success = self.monitor_multi_node_nav_status()
            
        except Exception as e:
            print(f"分段导航发生异常：{str(e)}")
            nav_success = False
        
        return nav_success

    def check_jack_has_goods(self) -> bool:
        """查询顶升状态，返回是否有料"""
        jack_resp = self.send_request("robot_status_jack_req")
        if not jack_resp:
            print("警告：查询顶升状态失败，默认视为无料")
            return False
        
        # 根据API文档，jack_isFull是布尔值，直接表示是否有料
        has_goods = jack_resp.get("jack_isFull", False)
        
        # 打印顶升状态信息
        print(f"顶升状态：{'有料' if has_goods else '无料'}")
        print(f"  运行模式：{'自动' if jack_resp.get('jack_mode', False) else '手动'}")
        print(f"  运行状态：{jack_resp.get('jack_state')}")
        print(f"  顶升高度：{jack_resp.get('jack_height')}m")
        print(f"  是否启用：{'是' if jack_resp.get('jack_enable', False) else '否'}")
        print(f"  是否急停：{'是' if jack_resp.get('jack_emc', False) else '否'}")
        
        return has_goods

# ===================== 外部调用接口 =====================
def execute_api_navigation(robot_ip: str, path_nodes: List[str], operation: str = None, 
                          jack_height: float = None, timeout: float = 5.0) -> bool:
    """
    执行API导航，直接接收路径节点列表
    :param robot_ip: 机器人IP
    :param path_nodes: 路径节点列表，格式：["节点1", "节点2", "节点3", ...]
    :param operation: 操作类型（JackHeight/JackDown/None）
    :param jack_height: 顶升高度（仅operation=JackHeight时生效）
    :param timeout: 通信超时时间
    :return: 导航是否成功
    """
    # 初始化客户端
    client = RobotAPIClient(robot_ip=robot_ip, timeout=timeout)

    try:
        # Step1：抢占控制权
        if not client.grab_control_if_needed():
            return False

        # Step2：检查顶升状态（有料则拒绝新任务）
        if client.check_jack_has_goods():
            print("机器人当前有料，拒绝下发新导航任务")
            client.send_request("robot_config_unlock_req")
            return False

        # Step3：验证路径节点有效性
        if len(path_nodes) < 2:
            print("错误：路径节点数必须≥2")
            client.send_request("robot_config_unlock_req")
            return False

        # Step4：发送3066多节点导航（分段三节点传输方式）
        nav_success = True
        print(f"\n===== 发送分段导航：{path_nodes[0]} → {path_nodes[-1]} =====")
        # 发送3066分段多节点指令（三节点传输方式）
        if not client.segmented_navigation(
            path_nodes=path_nodes,
            operation=operation,
            jack_height=jack_height,
            batch_size=3
        ):
            nav_success = False

        # Step5：导航完成后校验状态
        if nav_success:
            print("\n===== 所有节点导航完成 =====")
            print("校验顶升状态...")
            client.check_jack_has_goods()
        else:
            print("\n===== 导航失败 =====")

        # Step6：释放控制权
        print("\n释放控制权")
        client.send_request("robot_config_unlock_req")

        return nav_success

    except KeyboardInterrupt:
        # 手动中断：应急操作
        print("\n手动中断，执行软急停+释放控制权")
        client.send_request("robot_other_softemc_req", {"status": True})
        client.send_request("robot_config_unlock_req")
        return False
    except Exception as e:
        # 未知异常：应急操作
        print(f"\n业务逻辑异常：{str(e)}")
        client.send_request("robot_other_softemc_req", {"status": True})
        client.send_request("robot_config_unlock_req")
        return False

# ===================== 示例调用 =====================
def main():
    """
    示例调用，展示如何使用execute_api_navigation函数
    """
    # =======================================================
    ROBOT_IP = "106.14.198.1"  # 机器人IP
    PATH_NODES = ["LM1", "LM2", "AP1"]  # 示例路径节点列表
    OPERATION = "JackHeight"   # 操作类型（JackHeight/JackDown/None）
    JACK_HEIGHT = 0.2          # 顶升高度（无操作则设为None）
    # =======================================================

    print("===== API导航示例调用 =====")
    print(f"机器人IP: {ROBOT_IP}")
    print(f"路径节点: {PATH_NODES}")
    print(f"操作类型: {OPERATION}")
    print(f"顶升高度: {JACK_HEIGHT}")
    print("==========================")

    # 执行API导航
    success = execute_api_navigation(
        robot_ip=ROBOT_IP,
        path_nodes=PATH_NODES,
        operation=OPERATION,
        jack_height=JACK_HEIGHT
    )

    print(f"\n导航结果: {'成功' if success else '失败'}")

if __name__ == "__main__":
    main()