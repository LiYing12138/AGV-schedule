import json
import time
import sys
import os
from typing import Optional, Dict, Any, List

# 添加'actual'目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入实际的AGVAPIIntegrator
from controller_api.api_integration import AGVAPIIntegrator


def test_all_api_interfaces(robot_ip="192.168.100.1", timeout=5.0):
    """
    测试AGVAPIIntegrator中的所有接口
    
    :param robot_ip: 机器人IP地址
    :param timeout: 通信超时时间
    """
    print("=== 开始测试AGV API集成器的所有接口 ===")
    print(f"测试时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"机器人IP地址: {robot_ip}")
    print("=" * 60)
    
    # 创建实际API集成器实例
    api = AGVAPIIntegrator(robot_ip, timeout)
    
    # 测试结果统计
    test_results = {
        "total": 0,
        "passed": 0,
        "failed": 0
    }
    
    # 测试函数
    def run_test(api_name: str, test_func):
        test_results["total"] += 1
        print(f"\n测试接口: {api_name}")
        print(f"{'-' * 40}")
        
        try:
            result = test_func()
            if result is not None:
                test_results["passed"] += 1
                print(f"✅ 测试通过")
                print(f"   结果类型: {type(result).__name__}")
                if isinstance(result, dict) and len(result) <= 500:
                    print(f"   结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
                else:
                    print(f"   结果: (数据长度: {len(str(result))})")
            else:
                test_results["failed"] += 1
                print(f"❌ 测试失败: 返回None")
        except Exception as e:
            test_results["failed"] += 1
            print(f"❌ 测试失败: {str(e)}")
    
    # # 1. 获取状态相关接口
    # run_test("get_robot_status", lambda: api.get_robot_status())
    # run_test("get_robot_status(keys)", lambda: api.get_robot_status(keys=["x", "y", "battery_level"]))
    # run_test("get_bins_status", lambda: api.get_bins_status())
    # run_test("get_robot_info", lambda: api.get_robot_info())
    # run_test("get_robot_run_status", lambda: api.get_robot_run_status())
    # run_test("get_robot_location", lambda: api.get_robot_location())
    # run_test("get_robot_speed", lambda: api.get_robot_speed())
    # run_test("get_robot_block_status", lambda: api.get_robot_block_status())
    # run_test("get_robot_battery_status", lambda: api.get_robot_battery_status())
    # run_test("get_robot_battery_status(simple)", lambda: api.get_robot_battery_status(simple=True))
    # run_test("get_robot_slam_status", lambda: api.get_robot_slam_status())
    # run_test("get_robot_area_info", lambda: api.get_robot_area_info())
    # run_test("get_robot_emergency_status", lambda: api.get_robot_emergency_status())
    # run_test("get_robot_task_status", lambda: api.get_robot_task_status())
    # run_test("get_robot_task_status(simple)", lambda: api.get_robot_task_status(simple=True))
    # run_test("get_robot_relocation_status", lambda: api.get_robot_relocation_status())
    # run_test("get_robot_map_load_status", lambda: api.get_robot_map_load_status())
    # run_test("get_robot_jack_status", lambda: api.get_robot_jack_status())
    # run_test("get_robot_alarm_status", lambda: api.get_robot_alarm_status())
    # run_test("get_robot_current_lock", lambda: api.get_robot_current_lock())
    # run_test("get_robot_map_info", lambda: api.get_robot_map_info())
    # run_test("get_robot_station_info", lambda: api.get_robot_station_info())
    # run_test("get_robot_client_info", lambda: api.get_robot_client_info())
    # run_test("get_robot_obstacle_info", lambda: api.get_robot_obstacle_info())
    # run_test("get_robot_task_list", lambda: api.get_robot_task_list())
    # run_test("get_robot_lock_history", lambda: api.get_robot_lock_history())
    
    # 2. 导航控制相关接口
    # run_test("navigate_to_target_list", lambda: api.navigate_to_target_list(
    #     move_task_list=[{"target": "node2", "x": 3.0, "y": 4.0, "theta": 0.0}]
    # ))
    # run_test("translate_robot", lambda: api.translate_robot(dist=1.0, vx=0.5, vy=0.0))
    # run_test("turn_robot", lambda: api.turn_robot(angle=90.0, vw=30.0))
    # run_test("circular_move_robot", lambda: api.circular_move_robot(radius=1.0, angle=90.0, speed=0.5))
    # run_test("path_management", lambda: api.path_management(command="get", data={"type": "all"}))
    # run_test("spin_tray", lambda: api.spin_tray(angle=90.0, speed=0.5))
    # run_test("pause_navigation", lambda: api.pause_navigation())
    # run_test("resume_navigation", lambda: api.resume_navigation())
    # run_test("cancel_navigation", lambda: api.cancel_navigation())
    run_test("get_target_path", lambda: api.get_target_path(id="test_path"))
    ################33 get_tasklist_status() got an unexpected keyword argument 'tasklist_id'
    # run_test("clear_targetlist", lambda: api.clear_targetlist())
    # run_test("safe_clear_movements", lambda: api.safe_clear_movements(task_id="test_task"))
    run_test("get_tasklist_status", lambda: api.get_tasklist_status(tasklist_id="test_tasklist"))
    run_test("get_all_tasklists", lambda: api.get_all_tasklists())
    # run_test("execute_tasklist", lambda: api.execute_tasklist(name="test_tasklist"))
    
    # # 3. 地图相关接口
    # run_test("download_map", lambda: api.download_map(map_name="test_map"))
    # run_test("download_map(non_existent)", lambda: api.download_map(map_name="non_existent_map"))
    
    # # 4. 重定位相关接口
    # run_test("relocate_robot", lambda: api.relocate_robot(isAuto=True, x=1.0, y=2.0))
    # run_test("cancel_relocate", lambda: api.cancel_relocate())
    
    # # 5. 机器人动作控制接口
    # run_test("stop_robot", lambda: api.stop_robot())
    # run_test("soft_emc", lambda: api.soft_emc(status=True))
    # ##################################3测试失败: soft_emc() missing 1 required positional argument: 'status'
    # run_test("jack_load", lambda: api.jack_load())
    # run_test("jack_unload", lambda: api.jack_unload())
    # run_test("jack_stop", lambda: api.jack_stop())
    # run_test("jack_set_height", lambda: api.jack_set_height(height=0.5))
    
    # # 6. 地图 / 配置管理接口
    # run_test("load_map", lambda: api.load_map(map_name="test_map"))
    # run_test("upload_and_load_map", lambda: api.upload_and_load_map(
    #     map_data={"map_name": "new_map", "nodes": {}}))
    #     ############################33upload_and_load_map() got an unexpected keyword argument 'map_name'
    # run_test("upload_map", lambda: api.upload_map(
    #     map_data={"map_name": "uploaded_map", "nodes": {}}))
    #     #############################33upload_map() got an unexpected keyword argument 'map_name'
    # run_test("lock_control", lambda: api.lock_control(nick_name="test_user"))
    # ######################lock_control() got an unexpected keyword argument 'lock'
    # run_test("unlock_control", lambda: api.unlock_control())
    # run_test("remove_map", lambda: api.remove_map(map_name="test_map"))
    # run_test("clear_all_errors", lambda: api.clear_all_errors())
    # #######################clear_all_errors() missing 1 required positional argument: 'map_name'
    # # 7. 路径相关接口
    # run_test("get_path_between_points", lambda: api.get_path_between_points(source_id="node1", target_id="node2"))
    
    # # 8. 任务相关接口
    # run_test("get_robot_task_status_package", lambda: api.get_robot_task_status_package())
    
    # # 9. 参数相关接口
    # run_test("get_robot_params", lambda: api.get_robot_params(params=["speed_limit", "acceleration"]))
    #  ###################################8888888888888888888888888888888888上面报错###########
    # # 10. 其他接口
    # run_test("get_station_bin_locations", lambda: api.get_station_bin_locations(stations=["node1", "node2"]))
    
    # 总结测试结果
    print("\n" + "=" * 60)
    print("=== 测试结果总结 ===")
    print(f"总测试接口数: {test_results['total']}")
    print(f"通过: {test_results['passed']} ({(test_results['passed']/test_results['total']*100):.1f}%)")
    print(f"失败: {test_results['failed']} ({(test_results['failed']/test_results['total']*100):.1f}%)")
    print("=" * 60)
    
    return test_results


if __name__ == "__main__":
    # 允许用户通过命令行参数指定机器人IP
    import argparse
    
    parser = argparse.ArgumentParser(description="测试AGV控制器API接口")
    parser.add_argument("-i", "--ip", default="192.168.100.1", help="机器人IP地址，默认：192.168.1.100")
    parser.add_argument("-t", "--timeout", type=float, default=5.0, help="通信超时时间（秒），默认：5.0")
    
    args = parser.parse_args()
    
    # 运行所有测试
    test_all_api_interfaces(robot_ip=args.ip, timeout=args.timeout)