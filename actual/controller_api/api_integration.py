import json
import time
from typing import Optional, Dict, Any, List
from .api_general import AGVGeneralClient
from .api_error_codes import check_response_error, format_error_message


class AGVAPIIntegrator:
    """
    AGV API集成器，定义API交互的根本逻辑
    清晰定义每个接口的输入参数和输出数据格式
    """
    def __init__(self, robot_ip: str, timeout: float = 5.0):
        """
        初始化AGV API集成器
        
        :param robot_ip: 机器人IP地址
        :param timeout: 通信超时时间，默认5秒
        """
        self.robot_ip: str = robot_ip
        self.timeout: float = timeout
        # 初始化通用客户端
        self.general_client: AGVGeneralClient = AGVGeneralClient(robot_ip=robot_ip, timeout=timeout)
    
    # ===================== API接口定义 =====================
    
    def get_robot_status(self, 
                        keys: Optional[list] = None, 
                        return_laser: bool = False,
                        return_beams3D: bool = False,
                        return_mid360: bool = False,
                        timeout: Optional[int] = None,
                        language: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        获取机器人状态数据
        
        【输入参数】
        :param keys: 指定要查询的状态键列表，如["x", "y", "battery_level"]，默认返回所有数据
        :param return_laser: 是否返回激光数据，默认False
        :param return_beams3D: 是否返回多线激光数据，默认False
        :param return_mid360: 是否返回mid360数据，默认False
        :param timeout: 距离下次请求的超时时间，单位毫秒
        :param language: 请求语言，如"zh"或"en"
        
        【输出数据】
        :return: 包含机器人状态数据的字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {
            "return_laser": return_laser,
            "return_beams3D": return_beams3D,
            "return_mid360": return_mid360
        }
        
        # 添加可选参数
        if keys:
            params["keys"] = keys
        if timeout is not None:
            params["timeout"] = timeout
        if language:
            params["language"] = language
        
        # 发送请求：查询批量数据1（全量基础状态）
        return self.general_client.send_request(1100, 19204, params)
    
    def get_bins_status(self) -> Optional[Dict[str, Any]]:
        """
        查询机器人能看到的库位状态信息
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含库位状态信息的字典，请求失败返回None
        """
        # 发送请求：查询机器人能看到的库位状态信息
        return self.general_client.send_request(1803, 19204, {})
    
    def get_robot_info(self) -> Optional[Dict[str, Any]]:
        """
        查询机器人信息
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含机器人信息的字典，请求失败返回None
        """
        # 发送请求：查询机器人信息
        return self.general_client.send_request(1000, 19204, {})
    
    def get_robot_run_status(self) -> Optional[Dict[str, Any]]:
        """
        查询机器人运行状态信息
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含机器人运行状态信息的字典，请求失败返回None
        """
        # 发送请求：查询机器人运行状态信息
        return self.general_client.send_request(1002, 19204, {})
    
    def get_robot_location(self) -> Optional[Dict[str, Any]]:
        """
        查询机器人位置
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含机器人位置信息的字典，请求失败返回None
        """
        # 发送请求：查询机器人位置
        return self.general_client.send_request(1004, 19204, {})
    
    def get_robot_speed(self) -> Optional[Dict[str, Any]]:
        """
        查询机器人速度
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含机器人速度信息的字典，请求失败返回None
        """
        # 发送请求：查询机器人速度
        return self.general_client.send_request(1005, 19204, {})
    
    def get_robot_block_status(self) -> Optional[Dict[str, Any]]:
        """
        查询机器人的被阻挡状态
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含机器人被阻挡状态信息的字典，请求失败返回None
        """
        # 发送请求：查询机器人的被阻挡状态
        return self.general_client.send_request(1006, 19204, {})
    
    def get_robot_battery_status(self, simple: bool = False) -> Optional[Dict[str, Any]]:
        """
        查询机器人电池状态
        
        【输入参数】
        :param simple: 是否只返回简单数据, true = 是，false = 否，默认False
        
        【输出数据】
        :return: 包含机器人电池状态信息的字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {
            "simple": simple
        }
        
        # 发送请求：查询机器人电池状态
        return self.general_client.send_request(1007, 19204, params)
    
    def get_robot_slam_status(self, return_resultmap: bool = False) -> Optional[Dict[str, Any]]:
        """
        查询机器人当前的扫图状态
        
        【输入参数】
        :param return_resultmap: 是否返回构建完的地图
        
        【输出数据】
        :return: 包含机器人扫图状态信息的字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {
            "return_resultmap": return_resultmap
        }
        
        # 发送请求：查询机器人当前的扫图状态
        return self.general_client.send_request(1025, 19204, params)
    
    def get_robot_area_info(self) -> Optional[Dict[str, Any]]:
        """
        查询机器人当前所在的区域信息
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含机器人所在区域信息的字典，请求失败返回None
        """
        # 发送请求：查询机器人当前所在的区域信息
        return self.general_client.send_request(1011, 19204, {})
    
    def get_robot_emergency_status(self) -> Optional[Dict[str, Any]]:
        """
        查询机器人急停按钮的状态
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含机器人急停按钮状态信息的字典，请求失败返回None
        """
        # 发送请求：查询机器人急停按钮的状态
        return self.general_client.send_request(1012, 19204, {})
    
    def get_robot_task_status(self, simple: bool = False) -> Optional[Dict[str, Any]]:
        """
        查询机器人当前的导航状态、导航站点、导航相关路径等
        
        【输入参数】
        :param simple: 是否只返回简单数据, true = 是，false = 否，默认False
        
        【输出数据】
        :return: 包含机器人导航状态信息的字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {
            "simple": simple
        }
        
        # 发送请求：查询机器人当前的导航状态
        return self.general_client.send_request(1020, 19204, params)
    
    def get_robot_task_status_package(self, task_ids: Optional[List[str]] = None) -> Optional[Dict[str, Any]]:
        """
        查询机器人任务状态
        
        【输入参数】
        :param task_ids: 数组中指定所需查询的任务 task_id。如果数组为空，则响应也为空；如果缺省该字段，则返回机器人最近已完成的一个任务状态和所有未完成的任务状态
        
        【输出数据】
        :return: 包含机器人任务状态信息的字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {}
        if task_ids is not None:
            params["task_ids"] = task_ids
        
        # 发送请求：查询机器人任务状态
        return self.general_client.send_request(1110, 19204, params)
    
    def get_robot_relocation_status(self) -> Optional[Dict[str, Any]]:
        """
        查询机器人当前的定位状态
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含机器人定位状态信息的字典，请求失败返回None
        """
        # 发送请求：查询机器人当前的定位状态
        return self.general_client.send_request(1021, 19204, {})
    
    def get_robot_map_load_status(self) -> Optional[Dict[str, Any]]:
        """
        查询机器人当前地图载入状态
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含机器人地图载入状态信息的字典，请求失败返回None
        """
        # 发送请求：查询机器人当前地图载入状态
        return self.general_client.send_request(1022, 19204, {})
    
    def get_robot_jack_status(self) -> Optional[Dict[str, Any]]:
        """
        查询顶升机构状态
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含顶升机构状态信息的字典，请求失败返回None
        """
        # 发送请求：查询顶升机构状态
        return self.general_client.send_request(1027, 19204, {})
    
    def get_robot_alarm_status(self) -> Optional[Dict[str, Any]]:
        """
        查询机器人当前的报警状态
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含机器人报警状态信息的字典，请求失败返回None
        """
        # 发送请求：查询机器人当前的报警状态
        return self.general_client.send_request(1050, 19204, {})
    
    def get_robot_current_lock(self) -> Optional[Dict[str, Any]]:
        """
        查询当前控制权所有者
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含当前控制权所有者信息的字典，请求失败返回None
        """
        # 发送请求：查询当前控制权所有者
        return self.general_client.send_request(1060, 19204, {})
    
    def get_robot_map_info(self) -> Optional[Dict[str, Any]]:
        """
        查询机器人载入的地图以及储存的地图
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含机器人地图信息的字典，请求失败返回None
        """
        # 发送请求：查询机器人载入的地图以及储存的地图
        return self.general_client.send_request(1300, 19204, {})
    
    def get_robot_station_info(self) -> Optional[Dict[str, Any]]:
        """
        查询机器人当前载入地图中的站点信息
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含机器人站点信息的字典，请求失败返回None
        """
        # 发送请求：查询机器人当前载入地图中的站点信息
        return self.general_client.send_request(1301, 19204, {})
    
    def get_path_between_points(self, source_id: str, target_id: str) -> Optional[Dict[str, Any]]:
        """
        查询任意两点之间的路径
        
        【输入参数】
        :param source_id: 线路的起点
        :param target_id: 线路的终点
        
        【输出数据】
        :return: 包含两点之间路径信息的字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {
            "source_id": source_id,
            "target_id": target_id
        }
        
        # 发送请求：查询任意两点之间的路径
        return self.general_client.send_request(1303, 19204, params)
    
    def get_robot_params(self, plugin: Optional[str] = None, param: Optional[Any] = None) -> Optional[Dict[str, Any]]:
        """
        查询机器人参数信息
        
        【输入参数】
        :param plugin: 参数所属的插件名, 如果缺省, 表示查询所有插件的所有参数
        :param param: 参数名, 如果 plugin 存在，但 param 缺省，代表查询该插件的所有参数。
                      否则查询该插件的指定参数。可以为单独的参数或者参数数组。
        
        【输出数据】
        :return: 包含机器人参数信息的字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {}
        if plugin is not None:
            params["plugin"] = plugin
        if param is not None:
            params["param"] = param
        
        # 发送请求：查询机器人参数信息
        return self.general_client.send_request(1400, 19204, params)
    
    def get_station_bin_locations(self, stations: List[str]) -> Optional[Dict[str, Any]]:
        """
        查询站点绑定的库位信息
        
        【输入参数】
        :param stations: 站点列表，必填
        
        【输出数据】
        :return: 包含站点绑定库位信息的字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {
            "stations": stations
        }
        
        # 发送请求：查询站点绑定的库位信息
        return self.general_client.send_request(1310, 19204, params)
    
    def get_robot_client_info(self) -> Optional[Dict[str, Any]]:
        """
        查询TCP客户端信息
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含TCP客户端信息的字典，请求失败返回None
        """
        # 发送请求：查询TCP客户端信息
        return self.general_client.send_request(1001, 19204, {})
    
    def get_robot_obstacle_info(self) -> Optional[Dict[str, Any]]:
        """
        查询障碍物信息
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含障碍物信息的字典，请求失败返回None
        """
        # 发送请求：查询障碍物信息
        return self.general_client.send_request(1019, 19204, {})
    
    def get_robot_task_list(self) -> Optional[Dict[str, Any]]:
        """
        查询机器人任务列表
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含机器人任务列表的字典，请求失败返回None
        """
        # 发送请求：查询机器人任务列表
        return self.general_client.send_request(1026, 19204, {})
    
    def get_robot_lock_history(self) -> Optional[Dict[str, Any]]:
        """
        查询历史控制权信息
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含历史控制权信息的字典，请求失败返回None
        """
        # 发送请求：查询历史控制权信息
        return self.general_client.send_request(1061, 19204, {})
    
    def navigate_to_target_list(self, move_task_list: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """
        指定路径导航 - 向机器人发送一组站点序列，机器人会按照此序列进行导航（不再自主规划路径）
        
        【输入参数】
        :param move_task_list: 任务列表，每个任务包含以下字段：
            - id: 线路的终点
            - source_id: 线路的起点
            - task_id: 任务的唯一编号（必填）
            - operation: 可选，执行脚本
            - [其他operation相关参数]: 如jack_height等
            
        【输出数据】
        :return: 包含ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {
            "move_task_list": move_task_list
        }
        
        # 发送请求
        return self.general_client.send_request(3066, 19206, params)
    
    def translate_robot(self, dist: float, vx: Optional[float] = None, vy: Optional[float] = None, mode: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """
        平动 - 以固定速度直线运动固定距离
        
        【输入参数】
        :param dist: 直线运动距离, 绝对值, 单位: m
        :param vx: 机器人坐标系下 X 方向运动的速度, 正为向前, 负为向后, 单位: m/s (可选)
        :param vy: 机器人坐标系下 Y 方向运动的速度, 正为向左, 负为向右, 单位: m/s (可选)
        :param mode: 0=里程模式, 1=定位模式, 缺省则默认为里程模式 (可选)
        
        【输出数据】
        :return: 包含ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {
            "dist": dist
        }
        
        # 添加可选参数
        if vx is not None:
            params["vx"] = vx
        if vy is not None:
            params["vy"] = vy
        if mode is not None:
            params["mode"] = mode
        
        # 发送请求
        return self.general_client.send_request(3055, 19206, params)
    
    def turn_robot(self, angle: float, vw: float, mode: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """
        转动 - 以固定角速度旋转固定角度
        
        【输入参数】
        :param angle: 转动的角度(机器人坐标系), 绝对值, 单位 rad, 可以大于 2π
        :param vw: 转动的角速度(机器人坐标系), 正为逆时针转, 负为顺时针转, 单位 rad/s
        :param mode: 0=里程模式, 1=定位模式, 缺省则默认为里程模式 (可选)
        
        【输出数据】
        :return: 包含ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {
            "angle": angle,
            "vw": vw
        }
        
        # 添加可选参数
        if mode is not None:
            params["mode"] = mode
        
        # 发送请求
        return self.general_client.send_request(3056, 19206, params)
    
    def circular_move_robot(self, rot_radius: Optional[float] = None, rot_degree: Optional[float] = None, 
                          rot_speed: Optional[float] = None, mode: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """
        圆弧运动
        
        【输入参数】
        :param rot_radius: 旋转半径, 单位m; 圆心在机器人坐标系左边为正, 右边为负 (可选)
        :param rot_degree: 旋转角度, 单位度 (可选)
        :param rot_speed: 旋转速度, 单位为 rad/s, 如果是负数, 则说明是顺时针走 (可选)
        :param mode: 0=里程模式, 1=定位模式, 缺省则默认为里程模式 (可选)
        
        【输出数据】
        :return: 包含ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {}
        
        # 添加可选参数
        if rot_radius is not None:
            params["rot_radius"] = rot_radius
        if rot_degree is not None:
            params["rot_degree"] = rot_degree
        if rot_speed is not None:
            params["rot_speed"] = rot_speed
        if mode is not None:
            params["mode"] = mode
        
        # 发送请求
        return self.general_client.send_request(3058, 19206, params)
    
    def path_management(self, disable_path: Optional[Dict[str, str]] = None, 
                       enable_path: Optional[Dict[str, str]] = None, 
                       query_disable_path: Optional[List[str]] = None) -> Optional[Dict[str, Any]]:
        """
        线路管理 - 启用和禁用线路
        
        【输入参数】
        :param disable_path: 禁用的线路，格式为{"id": "线路名称"} (可选)
        :param enable_path: 启用的线路，格式为{"id": "线路名称"} (可选)
        :param query_disable_path: 查询禁用线路，格式为["getDisablePath"] (可选)
        
        【输出数据】
        :return: 响应字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {}
        
        # 添加参数
        if disable_path is not None:
            params["disablePath"] = disable_path
        if enable_path is not None:
            params["enablePath"] = enable_path
        if query_disable_path is not None:
            params = query_disable_path
        
        # 发送请求
        return self.general_client.send_request(3059, 19206, params)
    
    def spin_tray(self, increase_spin_angle: Optional[float] = None, 
                 robot_spin_angle: Optional[float] = None, 
                 global_spin_angle: Optional[float] = None, 
                 spin_direction: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """
        托盘旋转 - 对托盘进行旋转操作
        
        注意:
        1. 3055 (平动), 3056(转动), 3057 (托盘旋转), 3058 (圆弧运动) 不能同时进行
        2. 托盘旋转所有角度都是 "弧度"制
        3. 托盘在非随动的情况下，机器人导航前会根据顶升状态自动调整托盘角度
        
        【输入参数】
        :param increase_spin_angle: 在当前托盘角度基础上增加一个角度, 角度为正数则逆时针旋转, 为负数顺时针旋转 (可选)
        :param robot_spin_angle: 将托盘的角度转到机器人坐标系下的一个角度 (可选)
        :param global_spin_angle: 将托盘的角度转到世界坐标系下的一个角度 (可选)
        :param spin_direction: 旋转方向：0=就近转, 1=逆时针转, -1=顺时针转 (可选)
        
        【输出数据】
        :return: 包含ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {}
        
        # 添加可选参数
        if increase_spin_angle is not None:
            params["increase_spin_angle"] = increase_spin_angle
        if robot_spin_angle is not None:
            params["robot_spin_angle"] = robot_spin_angle
        if global_spin_angle is not None:
            params["global_spin_angle"] = global_spin_angle
        if spin_direction is not None:
            params["spin_direction"] = spin_direction
        
        # 发送请求
        return self.general_client.send_request(3057, 19206, params)
    
    def pause_navigation(self) -> Optional[Dict[str, Any]]:
        """
        暂停当前导航
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 发送请求：暂停当前导航
        return self.general_client.send_request(3001, 19206, {})
    
    def resume_navigation(self) -> Optional[Dict[str, Any]]:
        """
        继续当前导航
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 发送请求：继续当前导航
        return self.general_client.send_request(3002, 19206, {})
    
    def cancel_navigation(self) -> Optional[Dict[str, Any]]:
        """
        取消当前导航
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 发送请求：取消当前导航
        return self.general_client.send_request(3003, 19206, {})
    
    def get_target_path(self, id: str, return_stations: Optional[bool] = None) -> Optional[Dict[str, Any]]:
        """
        获取路径导航的路径
        
        【输入参数】
        :param id: 目标站点的id
        :param return_stations: 返回站点绑定的库位信息，可选
        
        【输出数据】
        :return: 包含path、ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 构造请求参数
        params = {"id": id}
        if return_stations is not None:
            params["return_stations"] = return_stations
        
        # 发送请求：获取路径导航的路径
        return self.general_client.send_request(3053, 19206, params)
    
    def clear_targetlist(self) -> Optional[Dict[str, Any]]:
        """
        清除指定导航路径
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 发送请求：清除指定导航路径
        return self.general_client.send_request(3067, 19206, {})
    
    def safe_clear_movements(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        根据任务id清除指定导航路径
        
        【输入参数】
        :param task_id: 3066 api中的task_id任务号
        
        【输出数据】
        :return: 包含ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 构造请求参数
        params = {"task_id": task_id}
        
        # 发送请求：根据任务id清除指定导航路径
        return self.general_client.send_request(3068, 19206, params)
    
    def get_tasklist_status(self, task_list_name: Optional[str] = None, with_robot_status: bool = False) -> Optional[Dict[str, Any]]:
        """
        查询机器人任务链
        
        【输入参数】
        :param task_list_name: 需要查询的任务链名称，该任务链为最近一次执行过（执行中）的任务链
        :param with_robot_status: 如果为true，返回机器人状态数据，目前状态数据里，只有电量信息
        
        【输出数据】
        :return: 包含任务链状态、机器人状态、ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 构造请求参数
        params = {}
        if task_list_name is not None:
            params["task_list_name"] = task_list_name
        params["with_robot_status"] = with_robot_status
        
        # 发送请求：查询机器人任务链
        return self.general_client.send_request(3101, 19206, params)
    
    def get_all_tasklists(self) -> Optional[Dict[str, Any]]:
        """
        查询机器人所有任务链
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含任务链列表、ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 发送请求：查询机器人所有任务链
        return self.general_client.send_request(3115, 19206, {})
    
    def execute_tasklist(self, name: str) -> Optional[Dict[str, Any]]:
        """
        执行预存任务链
        
        【输入参数】
        :param name: 预存的任务链的名称(使用Roboshop上传)
        
        【输出数据】
        :return: 包含ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 发送请求：执行预存任务链
        return self.general_client.send_request(3106, 19206, {"name": name})
    
    def stop_robot(self) -> Optional[Dict[str, Any]]:
        """
        停止开环运动
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含停止开环运动响应的字典，请求失败返回None
        """
        # 发送请求：停止开环运动
        return self.general_client.send_request(2000, 19205, {})
    
    def relocate_robot(self, isAuto: bool = False, x: Optional[float] = None, 
                       y: Optional[float] = None, angle: Optional[float] = None, 
                       length: Optional[float] = None, home: bool = False) -> Optional[Dict[str, Any]]:
        """
        重定位
        
        【输入参数】
        :param isAuto: 是否为自动重定位，当存在该字段且值为true，忽略以下所有字段
        :param x: 世界坐标系中的x坐标, 单位m
        :param y: 世界坐标系中的y坐标, 单位m
        :param angle: 世界坐标系中的角度, 单位rad
        :param length: 重定位区域半径，单位m
        :param home: 在RobotHome重定位(若为true, 前三个参数无效)
        
        【输出数据】
        :return: 包含重定位响应的字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {
            "isAuto": isAuto,
            "home": home
        }
        
        # 只有当isAuto为false且home为false时，才添加x、y、angle参数
        if not isAuto and not home:
            if x is None or y is None:
                print("错误：重定位需要x和y参数")
                return None
            params["x"] = x
            params["y"] = y
            if angle is not None:
                params["angle"] = angle
            if length is not None:
                params["length"] = length
        
        # 发送请求：重定位
        return self.general_client.send_request(2002, 19205, params)
    
    def cancel_relocate(self) -> Optional[Dict[str, Any]]:
        """
        取消重定位
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含取消重定位响应的字典，请求失败返回None
        """
        # 发送请求：取消重定位
        return self.general_client.send_request(2004, 19205, {})
    
    def soft_emc(self, status: bool) -> Optional[Dict[str, Any]]:
        """
        软急停 - 通过软件方式控制机器人控制器是否输出急停信号
        
        【输入参数】
        :param status: true为输出急停, false为不输出急停
        
        【输出数据】
        :return: 包含软急停响应的字典，请求失败返回None
        """
        # 构造请求参数
        params = {"status": status}
        
        # 发送请求：软急停
        return self.general_client.send_request(6004, 19210, params)
    
    def jack_load(self) -> Optional[Dict[str, Any]]:
        """
        顶升机构上升
        
        注意：
        该指令会立即返回, 需通过 1027 或 1100 指令中的 jack_state 来查询顶升状态
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含顶升机构上升响应的字典，请求失败返回None
        """
        # 发送请求：顶升机构上升
        return self.general_client.send_request(6070, 19210, {})
    
    def jack_unload(self) -> Optional[Dict[str, Any]]:
        """
        顶升机构下降
        
        注意：
        该指令会立即返回, 需通过 1027 或 1100 指令中的 jack_state 来查询顶升状态
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含顶升机构下降响应的字典，请求失败返回None
        """
        # 发送请求：顶升机构下降
        return self.general_client.send_request(6071, 19210, {})
    
    def jack_stop(self) -> Optional[Dict[str, Any]]:
        """
        顶升机构停止
        
        【输入参数】
        无
        
        【输出数据】
        :return: 包含顶升机构停止响应的字典，请求失败返回None
        """
        # 发送请求：顶升机构停止
        return self.general_client.send_request(6072, 19210, {})
    
    def jack_set_height(self, height: float) -> Optional[Dict[str, Any]]:
        """
        顶升调整至固定高度
        
        注意：
        该指令会立即返回, 需通过 1027 或 1100 指令中的 jack_state 来查询顶升状态
        
        【输入参数】
        :param height: 顶升的高度, 单位 m
        
        【输出数据】
        :return: 包含顶升调整高度响应的字典，请求失败返回None
        """
        # 构造请求参数
        params = {"height": height}
        
        # 发送请求：顶升调整至固定高度
        return self.general_client.send_request(6073, 19210, params)
    
    def load_map(self, map_name: str) -> Optional[Dict[str, Any]]:
        """
        切换载入的地图
        
        【输入参数】
        :param map_name: 要切换的地图名(不能包含中文等非法字符, 只能使用 0-9, a-z, A-Z, -, _)
        
        【输出数据】
        :return: 包含切换地图响应的字典，请求失败返回None
        """
        # 验证地图名格式
        import re
        if not re.match(r'^[a-zA-Z0-9_-]+$', map_name):
            print("错误：地图名只能包含0-9, a-z, A-Z, -, _字符")
            return None
        
        # 构造请求参数
        params: Dict[str, Any] = {
            "map_name": map_name
        }
        
        # 发送请求：切换载入的地图
        return self.general_client.send_request(2022, 19205, params)
    
    def upload_and_load_map(self, map_data: Any) -> Optional[Dict[str, Any]]:
        """
        上传并切换载入地图
        
        【输入参数】
        :param map_data: 地图数据，2D地图为JSON格式的地图数据，3D地图为zip压缩包数据
        
        【输出数据】
        :return: 包含上传并切换地图响应的字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {
            "map_data": map_data
        }
        
        # 发送请求：上传并切换载入地图
        return self.general_client.send_request(2025, 19205, params)
    
    def upload_map(self, map_data: Any) -> Optional[Dict[str, Any]]:
        """
        上传地图到机器人
        
        【输入参数】
        :param map_data: 地图数据，为JSON格式的地图数据
        
        【输出数据】
        :return: 包含ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {
            "map_data": map_data
        }
        
        # 发送请求：上传地图到机器人
        return self.general_client.send_request(4010, 19207, params)
    
    def lock_control(self, nick_name: str) -> Optional[Dict[str, Any]]:
        """
        抢占控制权
        
        【输入参数】
        :param nick_name: 控制权抢占者名称
        
        【输出数据】
        :return: 包含ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {
            "nick_name": nick_name
        }
        
        # 发送请求：抢占控制权
        return self.general_client.send_request(4005, 19207, params)
    
    def unlock_control(self) -> Optional[Dict[str, Any]]:
        """
        释放控制权
        
        【输出数据】
        :return: 包含ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {}
        
        # 发送请求：释放控制权
        return self.general_client.send_request(4006, 19207, params)
    
    def remove_map(self, map_name: str) -> Optional[Dict[str, Any]]:
        """
        删除机器人上的地图
        
        【输入参数】
        :param map_name: 地图名(不能包含中文等非法字符, 只能使用 0-9, a-z, A-Z, -, _)
        
        【输出数据】
        :return: 包含ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {
            "map_name": map_name
        }
        
        # 发送请求：删除机器人上的地图
        return self.general_client.send_request(4012, 19207, params)
    
    def download_map(self, map_name: str) -> Optional[Dict[str, Any]]:
        """
        从机器人下载地图
        
        【输入参数】
        :param map_name: 地图名(不能包含中文等非法字符, 只能使用 0-9, a-z, A-Z, -, _)
        
        【输出数据】
        :return: 包含地图数据的响应字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {
            "map_name": map_name
        }
        
        # 发送请求：从机器人下载地图
        return self.general_client.send_request(4011, 19207, params)
    
    def clear_all_errors(self, map_name: str) -> Optional[Dict[str, Any]]:
        """
        清除机器人上的所有错误
        
        【输入参数】
        :param map_name: 地图名(不能包含中文等非法字符, 只能使用 0-9, a-z, A-Z, -, _)
        
        【输出数据】
        :return: 包含ret_code、create_on和err_msg的响应字典，请求失败返回None
        """
        # 构造请求参数
        params: Dict[str, Any] = {
            "map_name": map_name
        }
        
        # 发送请求：清除机器人上的所有错误
        return self.general_client.send_request(4009, 19207, params)
    
    def close(self) -> None:
        """
        关闭API客户端连接
        """
        self.general_client.close()


# 简单请求客户端 - 提供极简接口
class SimpleAGVClient:
    """
    简单AGV客户端，提供最简洁的请求响应接口
    适合快速调用API，无需了解复杂内部逻辑
    
    API类型分类：
    - status: 状态API，查询机器人各种状态信息
    - control: 控制API，控制机器人的各种动作
    - navigate: 导航API，控制机器人导航相关功能
    - configure: 配置API，配置机器人参数
    - other: 其他API
    """
    def __init__(self, robot_ip: str):
        """
        初始化简单AGV客户端
        
        :param robot_ip: 机器人IP地址
        """
        self.integrator: AGVAPIIntegrator = AGVAPIIntegrator(robot_ip=robot_ip)
    
    def request(self, api_name: str, params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """
        最简请求方法，直接输入API名称和参数，返回响应
        
        :param api_name: API名称，格式：[类型前缀]_[功能名称]，目前支持：
                        # 状态API (status_)
                        - "status_all1": 查询批量数据1（全量基础状态）
                        - "status_bins": 查询机器人能看到的库位状态信息
                        - "status_info": 查询机器人信息
                        - "status_run": 查询机器人运行状态信息
                        - "status_loc": 查询机器人位置
                        - "status_speed": 查询机器人速度
                        - "status_block": 查询机器人的被阻挡状态
                        - "status_battery": 查询机器人电池状态
                        - "status_slam": 查询机器人当前的扫图状态
                        - "status_area": 查询机器人当前所在的区域信息
                        - "status_emergency": 查询机器人急停按钮的状态
                        - "status_task": 查询机器人当前的导航状态
                        - "status_task_status_package": 查询机器人任务状态
                        - "status_reloc": 查询机器人当前的定位状态
                        - "status_loadmap": 查询机器人当前地图载入状态
                        - "status_jack": 查询顶升机构状态
                        - "status_alarm": 查询机器人当前的报警状态
                        - "status_current_lock": 查询当前控制权所有者
                        - "status_map": 查询机器人载入的地图以及储存的地图
                        - "status_station": 查询机器人当前载入地图中的站点信息
                        - "status_get_path": 查询任意两点之间的路径
                        - "status_params": 查询机器人参数信息
                        - "status_station_bin_locations": 查询站点绑定的库位信息
                        - "status_client": 查询TCP客户端信息
                        - "status_obstacle": 查询障碍物信息
                        - "status_tasklist": 查询机器人任务列表
                        - "status_lock_history": 查询历史控制权信息
                        
                        # 控制API (control_)
                        - "control_stop": 停止开环运动
                        - "control_reloc": 重定位
                        - "control_cancel_reloc": 取消重定位
                        - "control_loadmap": 切换载入的地图
                        - "control_upload_and_loadmap": 上传并切换载入地图
                        
                        # 导航API (navigate_)
                        # - "navigate_gotargetlist": 指定路径导航 - 向机器人发送一组站点序列，机器人会按照此序列进行导航
                        #   参数: {"move_task_list": [{"id": "LM2", "source_id": "LM1", "task_id": "12344321"}]}
                        # - "navigate_translate": 平动 - 以固定速度直线运动固定距离
                        #   参数: {"dist": 5.0, "vx": 0.5, "vy": 0.5, "mode": 0}
                        # - "navigate_turn": 转动 - 以固定角速度旋转固定角度
                        #   参数: {"angle": 3.14, "vw": 1.6, "mode": 0}
                        # - "navigate_circular": 圆弧运动
                        #   参数: {"rot_radius": 1, "rot_degree": 360, "rot_speed": 0.5, "mode": 0}
                        # - "navigate_path": 线路管理 - 启用、禁用或查询线路
                        #   参数: 
                        #     - 禁用线路: {"disablePath": {"id": "LM1-LM2"}}
                        #     - 启用线路: {"enablePath": {"id": "LM1-LM2"}}
                        #     - 查询线路: {"query_disable_path": true}
                        # - "navigate_spin": 托盘旋转 - 对托盘进行旋转操作
                        #   参数: 
                        #     - 增量旋转: {"increase_spin_angle": 1.57}
                        #     - 机器人坐标系旋转: {"robot_spin_angle": -1.57, "spin_direction": 0.0}
                        #     - 世界坐标系旋转: {"global_spin_angle": -1.57, "spin_direction": 0.0}
                        # - "navigate_pause": 暂停当前导航
                        #   参数: 无
                        # - "navigate_resume": 继续当前导航
                        #   参数: 无
                        # - "navigate_cancel": 取消当前导航
                        #   参数: 无
                        # - "navigate_tasklist_status": 查询机器人任务链
                        #   参数: 
                        #     - 查询指定任务链: {"task_list_name": "task_20210428203859635", "with_robot_status": false}
                        #     - 查询所有任务链: {}
                        # - "navigate_tasklist_list": 查询机器人所有任务链
                        #   参数: 无
                        # - "navigate_tasklist_execute": 执行预存任务链
                        #   参数: {"name": "task_666"}
                        # - "navigate_target_path": 获取路径导航的路径
                        #   参数: 
                        #     - 查询去AP25的路径: {"id": "AP25"}
                        #     - 查询去LM2的路径并返回库位信息: {"id": "LM2", "return_stations": true}
                        # - "navigate_cleartargetlist": 清除指定导航路径
                        #   参数: 无
                        # - "navigate_safeclearmovements": 根据任务id清除指定导航路径
                        #   参数: {"task_id": "12344321"}
                        
                        # 配置API (configure_)
                        # - "configure_uploadmap": 上传地图到机器人
                        #   参数: {"map_data": 地图JSON数据}
                        # - "configure_lock": 抢占控制权
                        #   参数: {"nick_name": 控制权抢占者名称}
                        # - "configure_unlock": 释放控制权
                        #   参数: 无
                        # - "configure_removemap": 删除机器人上的地图
                        #   参数: {"map_name": 地图名(不能包含中文等非法字符, 只能使用 0-9, a-z, A-Z, -, _)}
                        # - "configure_downloadmap": 从机器人下载地图
                        #   参数: {"map_name": 地图名(不能包含中文等非法字符, 只能使用 0-9, a-z, A-Z, -, _)}
        :param params: API请求参数，根据不同API名称有所不同
        :return: 响应数据，如果请求失败返回None
        """
        # 默认参数为空字典
        if params is None:
            params = {}
        
        # 向后兼容：支持旧的API名称格式
        if api_name.startswith("robot_status_"):
            # 旧格式：robot_status_xxx_req -> 新格式：status_xxx
            api_name = api_name.replace("robot_status_", "status_").replace("_req", "")
        elif api_name.startswith("robot_control_"):
            # 旧格式：robot_control_xxx_req -> 新格式：control_xxx
            api_name = api_name.replace("robot_control_", "control_").replace("_req", "")
            
            # 特殊处理特定API名称的转换
            if api_name == "control_cancelreloc":
                api_name = "control_cancel_reloc"  # 转换为带下划线的格式
            elif api_name == "control_reloc":
                api_name = "control_reloc"  # 保持不变
            elif api_name == "control_loadmap":
                api_name = "control_loadmap"  # 保持不变
            elif api_name == "control_upload_and_loadmap":
                api_name = "control_upload_and_loadmap"  # 保持不变
        elif api_name.startswith("robot_task_"):
            # 旧格式：robot_task_xxx_req -> 新格式：navigate_xxx
            api_name = api_name.replace("robot_task_", "navigate_").replace("_req", "")
            
            # 特殊处理特定API名称的转换
            if api_name == "navigate_gotargetlist":
                api_name = "navigate_gotargetlist"  # 保持不变
        elif api_name.startswith("robot_config_"):
            # 旧格式：robot_config_xxx_req -> 新格式：configure_xxx
            api_name = api_name.replace("robot_config_", "configure_").replace("_req", "")
        elif api_name.startswith("robot_other_"):
            # 旧格式：robot_other_xxx_req -> 新格式：control_xxx
            api_name = api_name.replace("robot_other_", "control_").replace("_req", "")
        
        # 根据API类型和名称调用对应的集成器方法
        response = None
        if api_name.startswith("status_"):
            response = self.status(api_name[7:], params)
        elif api_name.startswith("control_"):
            response = self.control(api_name[8:], params)
        elif api_name.startswith("navigate_"):
            response = self.navigate(api_name[9:], params)
        elif api_name.startswith("configure_"):
            response = self.configure(api_name[10:], params)
        else:
            print(f"错误：不支持的API名称[{api_name}]")
            return None
        
        # 错误码处理：检查响应中是否包含错误码
        if response is not None:
            ret_code = response.get("ret_code")
            if ret_code is not None and ret_code != 0:
                # 如果有错误码且不为0，打印错误信息
                error_info = format_error_message(ret_code)
                print(f"API请求失败[{api_name}]：{error_info}")
        
        return response
    
    def status(self, api_name: str, params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """
        状态API请求方法，用于查询机器人各种状态信息
        
        :param api_name: 状态API名称（不含"status_"前缀）
        :param params: API请求参数
        :return: 响应数据，如果请求失败返回None
        """
        if params is None:
            params = {}
            
        # 根据API名称调用对应的集成器方法
        if api_name == "all1":
            # 对于状态请求，提取特定参数
            return self.integrator.get_robot_status(
                keys=params.get("keys"),
                return_laser=params.get("return_laser", False),
                return_beams3D=params.get("return_beams3D", False),
                return_mid360=params.get("return_mid360", False),
                timeout=params.get("timeout"),
                language=params.get("language")
            )
        elif api_name == "bins":
            return self.integrator.get_bins_status()
        elif api_name == "info":
            return self.integrator.get_robot_info()
        elif api_name == "run":
            return self.integrator.get_robot_run_status()
        elif api_name == "loc":
            return self.integrator.get_robot_location()
        elif api_name == "speed":
            return self.integrator.get_robot_speed()
        elif api_name == "block":
            return self.integrator.get_robot_block_status()
        elif api_name == "battery":
            # 提取简单数据参数
            simple = params.get("simple", False)
            return self.integrator.get_robot_battery_status(simple=simple)
        elif api_name == "slam":
            # 提取是否返回地图参数
            return_resultmap = params.get("return_resultmap", False)
            return self.integrator.get_robot_slam_status(return_resultmap=return_resultmap)
        elif api_name == "area":
            return self.integrator.get_robot_area_info()
        elif api_name == "emergency":
            return self.integrator.get_robot_emergency_status()
        elif api_name == "task":
            # 提取是否返回简单数据参数
            simple = params.get("simple", False)
            return self.integrator.get_robot_task_status(simple=simple)
        elif api_name == "task_status_package":
            # 提取任务ID列表参数
            task_ids = params.get("task_ids")
            return self.integrator.get_robot_task_status_package(task_ids=task_ids)
        elif api_name == "reloc":
            return self.integrator.get_robot_relocation_status()
        elif api_name == "loadmap":
            return self.integrator.get_robot_map_load_status()
        elif api_name == "jack":
            return self.integrator.get_robot_jack_status()
        elif api_name == "alarm":
            return self.integrator.get_robot_alarm_status()
        elif api_name == "current_lock":
            return self.integrator.get_robot_current_lock()
        elif api_name == "map":
            return self.integrator.get_robot_map_info()
        elif api_name == "station":
            return self.integrator.get_robot_station_info()
        elif api_name == "get_path":
            # 提取起点和终点参数
            source_id = params.get("source_id")
            target_id = params.get("target_id")
            if source_id is None or target_id is None:
                print("错误：查询路径需要source_id和target_id参数")
                return None
            return self.integrator.get_path_between_points(source_id=source_id, target_id=target_id)
        elif api_name == "params":
            # 提取插件和参数信息
            plugin = params.get("plugin")
            param = params.get("param")
            return self.integrator.get_robot_params(plugin=plugin, param=param)
        elif api_name == "station_bin_locations":
            # 提取站点列表
            stations = params.get("stations")
            if stations is None or not isinstance(stations, list):
                print("错误：查询站点绑定库位信息需要stations参数，且必须是字符串数组")
                return None
            return self.integrator.get_station_bin_locations(stations=stations)
        elif api_name == "client":
            # 查询TCP客户端信息，不需要参数
            return self.integrator.get_robot_client_info()
        elif api_name == "obstacle":
            # 查询障碍物信息，不需要参数
            return self.integrator.get_robot_obstacle_info()
        elif api_name == "tasklist":
            # 查询机器人任务列表，不需要参数
            return self.integrator.get_robot_task_list()
        elif api_name == "lock_history":
            # 查询历史控制权信息，不需要参数
            return self.integrator.get_robot_lock_history()
        else:
            print(f"错误：不支持的状态API名称[{api_name}]")
            return None
    
    def control(self, api_name: str, params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """
        控制API请求方法，用于控制机器人的各种动作
        
        :param api_name: 控制API名称（不含"control_"前缀）
        :param params: API请求参数
        :return: 响应数据，如果请求失败返回None
        """
        if params is None:
            params = {}
            
        # 根据API名称调用对应的集成器方法
        if api_name == "stop":
            # 停止开环运动
            return self.integrator.stop_robot()
        elif api_name == "reloc":
            # 重定位
            return self.integrator.relocate_robot(
                isAuto=params.get("isAuto", False),
                x=params.get("x"),
                y=params.get("y"),
                angle=params.get("angle"),
                length=params.get("length"),
                home=params.get("home", False)
            )
        elif api_name == "cancel_reloc":
            # 取消重定位
            return self.integrator.cancel_relocate()
        elif api_name == "loadmap":
            # 切换载入的地图
            map_name = params.get("map_name")
            if map_name is None:
                print("错误：切换地图需要map_name参数")
                return None
            return self.integrator.load_map(map_name=map_name)
        elif api_name == "upload_and_loadmap":
            # 上传并切换载入地图
            map_data = params.get("map_data")
            if map_data is None:
                print("错误：上传地图需要map_data参数")
                return None
            return self.integrator.upload_and_load_map(map_data=map_data)
        elif api_name == "softemc":
            # 软急停
            status = params.get("status")
            if status is None:
                print("错误：软急停API需要status参数")
                return None
            return self.integrator.soft_emc(status=status)
        elif api_name == "jack_load":
            # 顶升机构上升
            return self.integrator.jack_load()
        elif api_name == "jack_unload":
            # 顶升机构下降
            return self.integrator.jack_unload()
        elif api_name == "jack_stop":
            # 顶升机构停止
            return self.integrator.jack_stop()
        elif api_name == "jack_set_height":
            # 顶升调整至固定高度
            height = params.get("height")
            if height is None:
                print("错误：顶升调整高度API需要height参数")
                return None
            return self.integrator.jack_set_height(height=height)
        else:
            print(f"错误：不支持的控制API名称[{api_name}]")
            return None
    
    def navigate(self, api_name: str, params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """
        导航API请求方法，用于控制机器人导航相关功能
        
        :param api_name: 导航API名称（不含"navigate_"前缀）
        :param params: API请求参数
        :return: 响应数据，如果请求失败返回None
        """
        if params is None:
            params = {}
            
        # 根据API名称调用对应的集成器方法
        if api_name == "gotargetlist":
            # 指定路径导航
            move_task_list = params.get("move_task_list")
            if not move_task_list:
                print(f"错误：gotargetlist API需要提供move_task_list参数")
                return None
            return self.integrator.navigate_to_target_list(move_task_list=move_task_list)
        elif api_name == "translate":
            # 平动
            dist = params.get("dist")
            if dist is None:
                print(f"错误：translate API需要提供dist参数")
                return None
            vx = params.get("vx")
            vy = params.get("vy")
            mode = params.get("mode")
            return self.integrator.translate_robot(dist=dist, vx=vx, vy=vy, mode=mode)
        elif api_name == "turn":
            # 转动
            angle = params.get("angle")
            vw = params.get("vw")
            if angle is None or vw is None:
                print(f"错误：turn API需要提供angle和vw参数")
                return None
            mode = params.get("mode")
            return self.integrator.turn_robot(angle=angle, vw=vw, mode=mode)
        elif api_name == "circular":
            # 圆弧运动
            rot_radius = params.get("rot_radius")
            rot_degree = params.get("rot_degree")
            rot_speed = params.get("rot_speed")
            mode = params.get("mode")
            return self.integrator.circular_move_robot(
                rot_radius=rot_radius, 
                rot_degree=rot_degree, 
                rot_speed=rot_speed, 
                mode=mode
            )
        elif api_name == "path":
            # 线路管理
            # 检查参数类型
            disable_path = params.get("disablePath")
            enable_path = params.get("enablePath")
            query_disable_path = params.get("query_disable_path")
            
            # 验证参数逻辑：只能提供一种操作
            param_count = sum(1 for p in [disable_path, enable_path, query_disable_path] if p is not None)
            if param_count != 1:
                print("错误：path API需要且只能提供以下参数之一：disablePath, enablePath, query_disable_path")
                return None
                
            return self.integrator.path_management(
                disable_path=disable_path,
                enable_path=enable_path,
                query_disable_path=query_disable_path
            )
        elif api_name == "spin":
            # 托盘旋转
            # 检查参数
            increase_spin_angle = params.get("increase_spin_angle")
            robot_spin_angle = params.get("robot_spin_angle")
            global_spin_angle = params.get("global_spin_angle")
            spin_direction = params.get("spin_direction")
            
            # 验证参数逻辑：必须提供一个角度参数
            angle_params = [increase_spin_angle, robot_spin_angle, global_spin_angle]
            param_count = sum(1 for p in angle_params if p is not None)
            if param_count == 0:
                print("错误：spin API需要提供以下角度参数之一：increase_spin_angle, robot_spin_angle, global_spin_angle")
                return None
            elif param_count > 1:
                print("错误：spin API只能提供一个角度参数")
                return None
                
            return self.integrator.spin_tray(
                increase_spin_angle=increase_spin_angle,
                robot_spin_angle=robot_spin_angle,
                global_spin_angle=global_spin_angle,
                spin_direction=spin_direction
            )
        elif api_name == "pause":
            # 暂停当前导航
            return self.integrator.pause_navigation()
        elif api_name == "resume":
            # 继续当前导航
            return self.integrator.resume_navigation()
        elif api_name == "cancel":
            # 取消当前导航
            return self.integrator.cancel_navigation()
        elif api_name == "tasklist_status":
            # 查询机器人任务链
            task_list_name = params.get("task_list_name")
            with_robot_status = params.get("with_robot_status", False)
            return self.integrator.get_tasklist_status(
                task_list_name=task_list_name,
                with_robot_status=with_robot_status
            )
        elif api_name == "tasklist_list":
            # 查询机器人所有任务链
            return self.integrator.get_all_tasklists()
        elif api_name == "tasklist_execute":
            # 执行预存任务链
            name = params.get("name")
            if name is None:
                print("错误：tasklist_execute API需要提供name参数")
                return None
            return self.integrator.execute_tasklist(name=name)
        elif api_name == "target_path":
            # 获取路径导航的路径
            id = params.get("id")
            if id is None:
                print("错误：target_path API需要提供id参数")
                return None
            return_stations = params.get("return_stations")
            return self.integrator.get_target_path(id=id, return_stations=return_stations)
        elif api_name == "cleartargetlist":
            # 清除指定导航路径
            return self.integrator.clear_targetlist()
        elif api_name == "safeclearmovements":
            # 根据任务id清除指定导航路径
            task_id = params.get("task_id")
            if task_id is None:
                print("错误：safeclearmovements API需要提供task_id参数")
                return None
            return self.integrator.safe_clear_movements(task_id=task_id)
        else:
            print(f"错误：不支持的导航API名称[{api_name}]")
            return None
    
    def configure(self, api_name: str, params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """
        配置API请求方法，用于配置机器人参数
        
        :param api_name: 配置API名称（不含"configure_"前缀）
        :param params: API请求参数
        :return: 响应数据，如果请求失败返回None
        """
        if params is None:
            params = {}
        
        # 配置API实现
        if api_name == "uploadmap":
            # 上传地图到机器人
            if "map_data" not in params:
                print("错误：上传地图API缺少必要参数map_data")
                return None
            return self.integrator.upload_map(map_data=params["map_data"])
        elif api_name == "lock":
            # 抢占控制权
            if "nick_name" not in params:
                print("错误：抢占控制权API缺少必要参数nick_name")
                return None
            return self.integrator.lock_control(nick_name=params["nick_name"])
        elif api_name == "unlock":
            # 释放控制权
            return self.integrator.unlock_control()
        elif api_name == "removemap":
            # 删除机器人上的地图
            if "map_name" not in params:
                print("错误：删除地图API缺少必要参数map_name")
                return None
            return self.integrator.remove_map(map_name=params["map_name"])
        elif api_name == "downloadmap":
            # 从机器人下载地图
            if "map_name" not in params:
                print("错误：下载地图API缺少必要参数map_name")
                return None
            return self.integrator.download_map(map_name=params["map_name"])
        elif api_name == "clearallerrors":
            # 从机器人下载地图
            if "map_name" not in params:
                print("错误：下载地图API缺少必要参数map_name")
                return None
            return self.integrator.clear_all_errors(map_name=params["map_name"])
        else:
            print(f"错误：不支持的配置API名称[{api_name}]")
            return None
    
    def close(self) -> None:
        """
        关闭客户端连接
        """
        self.integrator.close()


# API请求包装器 - 提供标准化请求响应格式
class AGVAPIWrapper:
    """
    AGV API包装器，提供标准化的请求响应格式
    确保所有请求都遵循统一格式，便于集成到其他系统
    """
    def __init__(self, robot_ip: str):
        """
        初始化API包装器
        
        :param robot_ip: 机器人IP地址
        """
        self.client: SimpleAGVClient = SimpleAGVClient(robot_ip=robot_ip)
    
    def send_request(self, request: dict) -> dict:
        """
        发送标准化请求，返回标准化响应
        
        【请求格式】
        {
            "api": "API名称",
            "params": {
                "参数1": "值1",
                "参数2": "值2"
            }
        }
        
        【响应格式】
        {
            "success": true/false,
            "data": 响应数据字典（请求成功时）,
            "error": 错误信息（请求失败时）,
            "request_id": "请求ID",
            "timestamp": "时间戳"
        }
        
        :param request: 标准化请求字典
        :return: 标准化响应字典
        """
        # 使用已导入的time模块
        
        # 生成请求ID和时间戳
        request_id = f"req_{int(time.time() * 1000)}_rand{time.time() % 1:.6f}".replace(".", "")
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
        
        try:
            api_name = request["api"]
            params = request.get("params", {})
            
            # 发送请求
            response_data = self.client.request(api_name, params)
            
            if response_data:
                # 请求成功
                return {
                    "success": True,
                    "data": response_data,
                    "error": None,
                    "request_id": request_id,
                    "timestamp": timestamp
                }
            else:
                # 请求失败
                return {
                    "success": False,
                    "data": None,
                    "error": "API请求失败",
                    "request_id": request_id,
                    "timestamp": timestamp
                }
        
        except KeyError as e:
            # 请求格式错误
            return {
                "success": False,
                "data": None,
                "error": f"请求格式错误，缺少必要字段: {str(e)}",
                "request_id": request_id,
                "timestamp": timestamp
            }
        except Exception as e:
            # 其他错误
            return {
                "success": False,
                "data": None,
                "error": f"请求处理失败: {str(e)}",
                "request_id": request_id,
                "timestamp": timestamp
            }
    
    def close(self) -> None:
        """
        关闭包装器连接
        """
        self.client.close()

# 测试代码
if __name__ == "__main__":
    # 机器人IP地址（请替换为实际IP）
    ROBOT_IP = "192.168.100.1"
    
    print("========================================")
    print("AGV API集成测试")
    print("========================================")
    
    # 创建API包装器
    api_wrapper = AGVAPIWrapper(robot_ip=ROBOT_IP)
    
    # 构造并发送标准化请求 - 查询批量数据1（全量基础状态）
    print("\n=== 发送请求 - 查询批量数据1 ===")
    robot_status_request = {
        "api": "robot_status_all1_req",
        "params": {
            "keys": ["odo", "x", "y", "angle", "battery_level"],
            "return_laser": False
        }
    }
    response1 = api_wrapper.send_request(robot_status_request)
    print("响应数据：")
    print(json.dumps(response1, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人能看到的库位状态信息
    print("\n=== 发送请求 - 查询库位状态信息 ===")
    bins_status_request = {
        "api": "robot_status_bins_req",
        "params": {}
    }
    response2 = api_wrapper.send_request(bins_status_request)
    print("响应数据：")
    print(json.dumps(response2, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人信息
    print("\n=== 发送请求 - 查询机器人信息 ===")
    robot_info_request = {
        "api": "robot_status_info_req",
        "params": {}
    }
    response3 = api_wrapper.send_request(robot_info_request)
    print("响应数据：")
    print(json.dumps(response3, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人运行状态信息
    print("\n=== 发送请求 - 查询机器人运行状态信息 ===")
    robot_run_status_request = {
        "api": "robot_status_run_req",
        "params": {}
    }
    response4 = api_wrapper.send_request(robot_run_status_request)
    print("响应数据：")
    print(json.dumps(response4, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人位置
    print("\n=== 发送请求 - 查询机器人位置 ===")
    robot_loc_request = {
        "api": "robot_status_loc_req",
        "params": {}
    }
    response5 = api_wrapper.send_request(robot_loc_request)
    print("响应数据：")
    print(json.dumps(response5, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人速度
    print("\n=== 发送请求 - 查询机器人速度 ===")
    robot_speed_request = {
        "api": "robot_status_speed_req",
        "params": {}
    }
    response6 = api_wrapper.send_request(robot_speed_request)
    print("响应数据：")
    print(json.dumps(response6, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人的被阻挡状态
    print("\n=== 发送请求 - 查询机器人的被阻挡状态 ===")
    robot_block_request = {
        "api": "robot_status_block_req",
        "params": {}
    }
    response7 = api_wrapper.send_request(robot_block_request)
    print("响应数据：")
    print(json.dumps(response7, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人电池状态
    print("\n=== 发送请求 - 查询机器人电池状态 ===")
    robot_battery_request = {
        "api": "robot_status_battery_req",
        "params": {"simple": False}
    }
    response8 = api_wrapper.send_request(robot_battery_request)
    print("响应数据：")
    print(json.dumps(response8, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人当前的扫图状态
    print("\n=== 发送请求 - 查询机器人当前的扫图状态 ===")
    robot_slam_request = {
        "api": "robot_status_slam_req",
        "params": {"return_resultmap": False}
    }
    response9 = api_wrapper.send_request(robot_slam_request)
    print("响应数据：")
    print(json.dumps(response9, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人当前所在的区域信息
    print("\n=== 发送请求 - 查询机器人当前所在的区域信息 ===")
    robot_area_request = {
        "api": "robot_status_area_req",
        "params": {}
    }
    response10 = api_wrapper.send_request(robot_area_request)
    print("响应数据：")
    print(json.dumps(response10, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人急停按钮的状态
    print("\n=== 发送请求 - 查询机器人急停按钮的状态 ===")
    robot_emergency_request = {
        "api": "robot_status_emergency_req",
        "params": {}
    }
    response11 = api_wrapper.send_request(robot_emergency_request)
    print("响应数据：")
    print(json.dumps(response11, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人当前的导航状态
    print("\n=== 发送请求 - 查询机器人当前的导航状态 ===")
    robot_task_request = {
        "api": "robot_status_task_req",
        "params": {"simple": False}
    }
    response12 = api_wrapper.send_request(robot_task_request)
    print("响应数据：")
    print(json.dumps(response12, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人任务状态
    print("\n=== 发送请求 - 查询机器人任务状态 ===")
    robot_task_status_request = {
        "api": "robot_status_task_status_package_req",
        "params": {}
    }
    response13 = api_wrapper.send_request(robot_task_status_request)
    print("响应数据：")
    print(json.dumps(response13, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人当前的定位状态
    print("\n=== 发送请求 - 查询机器人当前的定位状态 ===")
    robot_reloc_request = {
        "api": "robot_status_reloc_req",
        "params": {}
    }
    response14 = api_wrapper.send_request(robot_reloc_request)
    print("响应数据：")
    print(json.dumps(response14, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人当前地图载入状态
    print("\n=== 发送请求 - 查询机器人当前地图载入状态 ===")
    robot_loadmap_request = {
        "api": "robot_status_loadmap_req",
        "params": {}
    }
    response15 = api_wrapper.send_request(robot_loadmap_request)
    print("响应数据：")
    print(json.dumps(response15, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询顶升机构状态
    print("\n=== 发送请求 - 查询顶升机构状态 ===")
    robot_jack_request = {
        "api": "robot_status_jack_req",
        "params": {}
    }
    response16 = api_wrapper.send_request(robot_jack_request)
    print("响应数据：")
    print(json.dumps(response16, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人当前的报警状态
    print("\n=== 发送请求 - 查询机器人当前的报警状态 ===")
    robot_alarm_request = {
        "api": "robot_status_alarm_req",
        "params": {}
    }
    response17 = api_wrapper.send_request(robot_alarm_request)
    print("响应数据：")
    print(json.dumps(response17, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询当前控制权所有者
    print("\n=== 发送请求 - 查询当前控制权所有者 ===")
    robot_lock_request = {
        "api": "robot_status_current_lock_req",
        "params": {}
    }
    response18 = api_wrapper.send_request(robot_lock_request)
    print("响应数据：")
    print(json.dumps(response18, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人载入的地图以及储存的地图
    print("\n=== 发送请求 - 查询机器人载入的地图以及储存的地图 ===")
    robot_map_request = {
        "api": "robot_status_map_req",
        "params": {}
    }
    response19 = api_wrapper.send_request(robot_map_request)
    print("响应数据：")
    print(json.dumps(response19, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人当前载入地图中的站点信息
    print("\n=== 发送请求 - 查询机器人当前载入地图中的站点信息 ===")
    robot_station_request = {
        "api": "robot_status_station_req",
        "params": {}
    }
    response20 = api_wrapper.send_request(robot_station_request)
    print("响应数据：")
    print(json.dumps(response20, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询任意两点之间的路径
    print("\n=== 发送请求 - 查询任意两点之间的路径 ===")
    robot_path_request = {
        "api": "robot_status_get_path_req",
        "params": {
            "source_id": "LM1",
            "target_id": "LM10"
        }
    }
    response21 = api_wrapper.send_request(robot_path_request)
    print("响应数据：")
    print(json.dumps(response21, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人参数信息
    print("\n=== 发送请求 - 查询机器人参数信息 ===")
    robot_params_request = {
        "api": "robot_status_params_req",
        "params": {
            "plugin": "MoveFactory",
            "param": "MaxAcc"
        }
    }
    response22 = api_wrapper.send_request(robot_params_request)
    print("响应数据：")
    print(json.dumps(response22, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询站点绑定的库位信息
    print("\n=== 发送请求 - 查询站点绑定的库位信息 ===")
    station_bin_locations_request = {
        "api": "robot_status_station_bin_locations_req",
        "params": {
            "stations": ["LM1"]
        }
    }
    response23 = api_wrapper.send_request(station_bin_locations_request)
    print("响应数据：")
    print(json.dumps(response23, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询TCP客户端信息
    print("\n=== 发送请求 - 查询TCP客户端信息 ===")
    robot_client_info_request = {
        "api": "robot_status_client_req",
        "params": {}
    }
    response24 = api_wrapper.send_request(robot_client_info_request)
    print("响应数据：")
    print(json.dumps(response24, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询障碍物信息
    print("\n=== 发送请求 - 查询障碍物信息 ===")
    robot_obstacle_info_request = {
        "api": "robot_status_obstacle_req",
        "params": {}
    }
    response25 = api_wrapper.send_request(robot_obstacle_info_request)
    print("响应数据：")
    print(json.dumps(response25, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询机器人任务列表
    print("\n=== 发送请求 - 查询机器人任务列表 ===")
    robot_task_list_request = {
        "api": "robot_status_tasklist_req",
        "params": {}
    }
    response26 = api_wrapper.send_request(robot_task_list_request)
    print("响应数据：")
    print(json.dumps(response26, ensure_ascii=False, indent=2))
    
    # 构造并发送标准化请求 - 查询历史控制权信息
    print("\n=== 发送请求 - 查询历史控制权信息 ===")
    robot_lock_history_request = {
        "api": "robot_status_lock_history_req",
        "params": {}
    }
    response27 = api_wrapper.send_request(robot_lock_history_request)
    print("响应数据：")
    print(json.dumps(response27, ensure_ascii=False, indent=2))
    
    # 关闭连接
    api_wrapper.close()
    
    print("\n========================================")
    print("测试完成")
    print("========================================")
