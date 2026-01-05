import json
import time
from typing import Optional, Dict, Any, List


class MockAGVAPIIntegrator:
    """
    模拟AGV控制器API的集成器类，用于测试WebSocket与前端的交互
    """
    
    def __init__(self, robot_ip: str, timeout: float = 5.0):
        """
        初始化模拟AGV API集成器
        
        :param robot_ip: 机器人IP地址（仅用于标识）
        :param timeout: 通信超时时间（模拟用）
        """
        self.robot_ip = robot_ip
        self.timeout = timeout
        # 模拟地图数据
        self.mock_maps = {
            "test_map": {
                "map_name": "test_map",
                "version": "1.0",
                "nodes": {
                    "node1": {"x": 1.0, "y": 2.0}, 
                    "node2": {"x": 3.0, "y": 4.0}, 
                    "node3": {"x": 5.0, "y": 6.0}
                },
                "routes": [
                    {"start": "node1", "end": "node2", "length": 2.828},
                    {"start": "node2", "end": "node3", "length": 2.828}
                ]
            }
        }
        # 模拟机器人状态
        self.robot_status = {
            "current_station": "node1",
            "last_station": "node2",
            "x": 1.0,
            "y": 2.0,
            "battery_level": 90,
            "localizationConfidence": 95,
            "status": "idle"
        }
    
    def get_robot_status(self, 
                        keys: Optional[list] = None, 
                        return_laser: bool = False,
                        return_beams3D: bool = False,
                        return_mid360: bool = False,
                        timeout: Optional[int] = None,
                        language: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        模拟获取机器人状态数据
        """
        print(f"[模拟API] get_robot_status called with keys: {keys}")
        time.sleep(0.1)  # 模拟网络延迟
        
        if keys:
            # 如果指定了keys，只返回指定的字段
            return {key: self.robot_status.get(key) for key in keys}
        else:
            # 否则返回完整状态
            return self.robot_status
    
    def get_robot_battery_status(self, simple: bool = False) -> Optional[Dict[str, Any]]:
        """
        模拟获取机器人电池状态
        """
        print(f"[模拟API] get_robot_battery_status called with simple: {simple}")
        time.sleep(0.1)
        
        return {
            "data": {
                "battery_level": self.robot_status.get("battery_level", 90),
                "is_charging": False,
                "estimated_runtime": 240
            },
            "ret_code": 0,
            "err_msg": "success"
        }
    
    def relocate_robot(self, isAuto: bool = False, x: Optional[float] = None, 
                       y: Optional[float] = None, angle: Optional[float] = None, 
                       length: Optional[float] = None, home: bool = False) -> Optional[Dict[str, Any]]:
        """
        模拟重定位操作
        """
        print(f"[模拟API] relocate_robot called with isAuto: {isAuto}, x: {x}, y: {y}")
        time.sleep(0.5)  # 模拟重定位耗时
        
        # 更新模拟的机器人状态
        if x is not None and y is not None:
            self.robot_status["x"] = x
            self.robot_status["y"] = y
        
        return {
            "ret_code": 0,
            "err_msg": "success",
            "data": {
                "status": "completed",
                "x": x if x is not None else self.robot_status["x"],
                "y": y if y is not None else self.robot_status["y"]
            }
        }
    
    def cancel_relocate(self) -> Optional[Dict[str, Any]]:
        """
        模拟取消重定位操作
        """
        print(f"[模拟API] cancel_relocate called")
        time.sleep(0.2)
        
        return {
            "ret_code": 0,
            "err_msg": "success",
            "data": {
                "status": "cancelled"
            }
        }
    
    def download_map(self, map_name: str) -> Optional[Dict[str, Any]]:
        """
        模拟下载地图操作
        """
        print(f"[模拟API] download_map called with map_name: {map_name}")
        time.sleep(1.0)  # 模拟下载地图耗时
        
        if map_name in self.mock_maps:
            return self.mock_maps[map_name]
        else:
            # 如果请求的地图不存在，返回默认地图
            return self.mock_maps["test_map"]
    
    def _get_success_response(self, data: Optional[Dict] = None) -> Dict[str, Any]:
        """
        生成统一的成功响应格式
        """
        return {
            "ret_code": 0,
            "err_msg": "success",
            "data": data or {}
        }
    
    def get_robot_task_status(self, simple: bool = False) -> Optional[Dict[str, Any]]:
        """
        模拟获取机器人任务状态
        """
        print(f"[模拟API] get_robot_task_status called with simple: {simple}")
        time.sleep(0.1)
        
        return self._get_success_response({
            "task_id": None,
            "status": "idle",
            "progress": 0
        })
    
    # 基础状态查询接口（剩余27个）
    def get_bins_status(self, robot_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_bins_status called with robot_id: {robot_id}")
        time.sleep(0.1)
        return self._get_success_response({"bins": []})
    
    def get_robot_info(self, timeout: Optional[int] = None) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_info called")
        time.sleep(0.1)
        return self._get_success_response({"robot_id": "agv_001", "model": "Model X", "firmware_version": "1.0.0"})
    
    def get_robot_run_status(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_run_status called")
        time.sleep(0.1)
        return self._get_success_response({"status": "idle"})
    
    def get_robot_location(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_location called")
        time.sleep(0.1)
        return self._get_success_response({
            "x": self.robot_status.get("x"),
            "y": self.robot_status.get("y"),
            "current_station": self.robot_status.get("current_station")
        })
    
    def get_robot_speed(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_speed called")
        time.sleep(0.1)
        return self._get_success_response({"linear": 0.0, "angular": 0.0})
    
    def get_robot_block_status(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_block_status called")
        time.sleep(0.1)
        return self._get_success_response({"blocked": False})
    
    def get_robot_slam_status(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_slam_status called")
        time.sleep(0.1)
        return self._get_success_response({"status": "idle"})
    
    def get_robot_area_info(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_area_info called")
        time.sleep(0.1)
        return self._get_success_response({"area_id": "area_001", "name": "Main Area"})
    
    def get_robot_emergency_status(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_emergency_status called")
        time.sleep(0.1)
        return self._get_success_response({"emergency": False})
    
    def get_robot_task_status_package(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_task_status_package called")
        time.sleep(0.1)
        return self._get_success_response({"tasks": []})
    
    def get_robot_relocation_status(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_relocation_status called")
        time.sleep(0.1)
        return self._get_success_response({"status": "idle"})
    
    def get_robot_map_load_status(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_map_load_status called")
        time.sleep(0.1)
        return self._get_success_response({"loaded": True, "map_name": "test_map"})
    
    def get_robot_jack_status(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_jack_status called")
        time.sleep(0.1)
        return self._get_success_response({"status": "idle", "height": 0.0})
    
    def get_robot_alarm_status(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_alarm_status called")
        time.sleep(0.1)
        return self._get_success_response({"alarms": []})
    
    def get_robot_current_lock(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_current_lock called")
        time.sleep(0.1)
        return self._get_success_response({"locked": False})
    
    def get_robot_map_info(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_map_info called")
        time.sleep(0.1)
        return self._get_success_response({"map_name": "test_map", "version": "1.0"})
    
    def get_robot_station_info(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_station_info called")
        time.sleep(0.1)
        return self._get_success_response({"stations": ["node1", "node2", "node3"]})
    
    def get_path_between_points(self, source_id: str, target_id: str) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_path_between_points called with source_id: {source_id}, target_id: {target_id}")
        time.sleep(0.1)
        return self._get_success_response({"path": []})
    
    def get_robot_params(self, params: Optional[List[str]] = None) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_params called with params: {params}")
        time.sleep(0.1)
        return self._get_success_response({"params": {}})
    
    def get_station_bin_locations(self, stations: List[str]) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_station_bin_locations called with stations: {stations}")
        time.sleep(0.1)
        return self._get_success_response({"locations": []})
    
    def get_robot_client_info(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_client_info called")
        time.sleep(0.1)
        return self._get_success_response({"clients": []})
    
    def get_robot_obstacle_info(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_obstacle_info called")
        time.sleep(0.1)
        return self._get_success_response({"obstacles": []})
    
    def get_robot_task_list(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_task_list called")
        time.sleep(0.1)
        return self._get_success_response({"tasks": []})
    
    def get_robot_lock_history(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_robot_lock_history called")
        time.sleep(0.1)
        return self._get_success_response({"history": []})
    
    # 导航相关控制接口（20个）
    def navigate_to_target_list(self, move_task_list: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] navigate_to_target_list called with move_task_list: {move_task_list}")
        time.sleep(0.5)
        return self._get_success_response({"task_id": "task_001"})
    
    def translate_robot(self, dist: float, vx: float = 0.5, vy: float = 0.0) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] translate_robot called with dist: {dist}, vx: {vx}, vy: {vy}")
        time.sleep(0.5)
        return self._get_success_response({"status": "success"})
    
    def turn_robot(self, angle: float, vw: float = 30.0) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] turn_robot called with angle: {angle}, vw: {vw}")
        time.sleep(0.5)
        return self._get_success_response({"status": "success"})
    
    def circular_move_robot(self, radius: float, angle: float, speed: float = 0.5) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] circular_move_robot called with radius: {radius}, angle: {angle}, speed: {speed}")
        time.sleep(0.5)
        return self._get_success_response({"status": "success"})
    
    def path_management(self, command: str, data: Optional[Dict] = None) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] path_management called with command: {command}, data: {data}")
        time.sleep(0.5)
        return self._get_success_response({"status": "success"})
    
    def spin_tray(self, angle: float, speed: float = 0.5) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] spin_tray called with angle: {angle}, speed: {speed}")
        time.sleep(0.5)
        return self._get_success_response({"status": "success"})
    
    def pause_navigation(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] pause_navigation called")
        time.sleep(0.2)
        return self._get_success_response({"status": "paused"})
    
    def resume_navigation(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] resume_navigation called")
        time.sleep(0.2)
        return self._get_success_response({"status": "resumed"})
    
    def cancel_navigation(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] cancel_navigation called")
        time.sleep(0.2)
        return self._get_success_response({"status": "cancelled"})
    
    def get_target_path(self, id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_target_path called with id: {id}")
        time.sleep(0.1)
        return self._get_success_response({"path": []})
    
    def clear_targetlist(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] clear_targetlist called")
        time.sleep(0.2)
        return self._get_success_response({"status": "success"})
    
    def safe_clear_movements(self, task_id: str) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] safe_clear_movements called with task_id: {task_id}")
        time.sleep(0.2)
        return self._get_success_response({"status": "success"})
    
    def get_tasklist_status(self, tasklist_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_tasklist_status called with tasklist_id: {tasklist_id}")
        time.sleep(0.1)
        return self._get_success_response({"status": "idle"})
    
    def get_all_tasklists(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] get_all_tasklists called")
        time.sleep(0.1)
        return self._get_success_response({"tasklists": []})
    
    def execute_tasklist(self, name: str) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] execute_tasklist called with name: {name}")
        time.sleep(0.5)
        return self._get_success_response({"status": "executing"})
    
    # 机器人动作控制接口（剩余4个）
    def stop_robot(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] stop_robot called")
        time.sleep(0.2)
        return self._get_success_response({"status": "stopped"})
    
    def soft_emc(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] soft_emc called")
        time.sleep(0.2)
        return self._get_success_response({"status": "emergency_stopped"})
    
    def jack_load(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] jack_load called")
        time.sleep(0.5)
        return self._get_success_response({"status": "loaded"})
    
    def jack_unload(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] jack_unload called")
        time.sleep(0.5)
        return self._get_success_response({"status": "unloaded"})
    
    def jack_stop(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] jack_stop called")
        time.sleep(0.2)
        return self._get_success_response({"status": "stopped"})
    
    def jack_set_height(self, height: float) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] jack_set_height called with height: {height}")
        time.sleep(0.5)
        return self._get_success_response({"status": "success", "height": height})
    
    # 地图 / 配置管理接口（剩余7个）
    def load_map(self, map_name: str) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] load_map called with map_name: {map_name}")
        time.sleep(0.5)
        return self._get_success_response({"status": "loaded"})
    
    def upload_and_load_map(self, map_data: Dict[str, Any], map_name: str) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] upload_and_load_map called with map_name: {map_name}")
        time.sleep(1.0)
        return self._get_success_response({"status": "uploaded_and_loaded"})
    
    def upload_map(self, map_data: Dict[str, Any], map_name: str) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] upload_map called with map_name: {map_name}")
        time.sleep(0.5)
        return self._get_success_response({"status": "uploaded"})
    
    def lock_control(self, nick_name: str, lock: bool = True) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] lock_control called with nick_name: {nick_name}, lock: {lock}")
        time.sleep(0.2)
        return self._get_success_response({"status": "locked" if lock else "unlocked"})
    
    def unlock_control(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] unlock_control called")
        time.sleep(0.2)
        return self._get_success_response({"status": "unlocked"})
    
    def remove_map(self, map_name: str) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] remove_map called with map_name: {map_name}")
        time.sleep(0.5)
        return self._get_success_response({"status": "removed"})
    
    def clear_all_errors(self) -> Optional[Dict[str, Any]]:
        print(f"[模拟API] clear_all_errors called")
        time.sleep(0.2)
        return self._get_success_response({"status": "success"})


def main():
    """
    测试模拟控制器的主函数
    """
    print("=== 模拟AGV控制器API测试 ===")
    
    # 创建模拟API集成器实例
    mock_api = MockAGVAPIIntegrator("192.168.1.100")
    
    # 测试获取机器人状态
    print("\n1. 测试获取机器人状态:")
    status = mock_api.get_robot_status()
    print(f"   结果: {status}")
    
    # 测试获取电池状态
    print("\n2. 测试获取电池状态:")
    battery_status = mock_api.get_robot_battery_status()
    print(f"   结果: {battery_status}")
    
    # 测试下载地图
    print("\n3. 测试下载地图:")
    map_data = mock_api.download_map("test_map")
    print(f"   地图名称: {map_data['map_name']}")
    print(f"   节点数量: {len(map_data['nodes'])}")
    print(f"   路径数量: {len(map_data['routes'])}")
    
    # 测试重定位
    print("\n4. 测试重定位:")
    relocate_result = mock_api.relocate_robot(isAuto=False, x=3.0, y=4.0)
    print(f"   结果: {relocate_result}")
    
    # 测试取消重定位
    print("\n5. 测试取消重定位:")
    cancel_result = mock_api.cancel_relocate()
    print(f"   结果: {cancel_result}")
    
    print("\n=== 模拟AGV控制器API测试完成 ===")


if __name__ == "__main__":
    main()
