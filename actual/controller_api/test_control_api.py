#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
控制API测试脚本
用于验证新实现的控制API功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from api_integration import SimpleAGVClient

def test_control_api():
    """
    测试控制API功能
    """
    print("=== 控制API测试 ===")
    
    # 假设机器人IP为127.0.0.1（实际使用时需要替换为真实IP）
    robot_ip = "127.0.0.1"
    
    try:
        # 创建客户端实例
        client = SimpleAGVClient(robot_ip=robot_ip)
        print(f"已连接到机器人: {robot_ip}")
        
        # 控制类API测试
        # 测试1: 停止开环运动
        print("\n1. 测试停止开环运动 (control_stop)")
        response = client.request("control_stop")
        print(f"响应: {response}")
        
        # 测试2: 使用新格式调用重定位（自动模式）
        print("\n2. 测试重定位 - 自动模式 (control_reloc)")
        response = client.request("control_reloc", {"isAuto": True})
        print(f"响应: {response}")
        
        # 测试3: 使用新格式调用重定位（指定位置）
        print("\n3. 测试重定位 - 指定位置 (control_reloc)")
        response = client.request("control_reloc", {"x": 10.0, "y": 3.0, "angle": 0})
        print(f"响应: {response}")
        
        # 测试4: 取消重定位
        print("\n4. 测试取消重定位 (control_cancel_reloc)")
        response = client.request("control_cancel_reloc")
        print(f"响应: {response}")
        
        # 测试5: 切换载入的地图
        print("\n5. 测试切换载入的地图 (control_loadmap)")
        response = client.request("control_loadmap", {"map_name": "middle"})
        print(f"响应: {response}")
        
        # 测试6: 上传并切换载入地图 (control_upload_and_loadmap)
        print("\n6. 测试上传并切换载入地图 (control_upload_and_loadmap)")
        # 注意：实际测试时需要提供真实的地图数据
        sample_map_data = {"map": "sample", "version": "1.0"}
        response = client.request("control_upload_and_loadmap", {"map_data": sample_map_data})
        print(f"响应: {response}")
        
        # 测试7: 软急停API
        print("\n7. 测试软急停API (control_softemc)")
        control_softemc = {"status": True}
        response = client.request("control_softemc", control_softemc)
        print(f"响应: {response}")
        
        # 导航类API测试
        # 测试8: 指定路径导航 (navigate_gotargetlist)
        print("\n8. 测试指定路径导航 (navigate_gotargetlist)")
        move_task_list = [
            {
                "id": "LM2",
                "source_id": "LM1",
                "task_id": "12344321"
            },
            {
                "id": "AP1",
                "source_id": "LM2",
                "task_id": "12344322",
                "operation": "JackHeight",
                "jack_height": 0.2
            }
        ]
        response = client.request("navigate_gotargetlist", {"move_task_list": move_task_list})
        print(f"响应: {response}")
        
        # 测试9: 使用新格式调用平动API
        print("\n9. 测试平动API (navigate_translate)")
        params = {"dist": 5.0, "vx": 0.5, "mode": 0}
        response = client.request("navigate_translate", params)
        print(f"响应: {response}")
        
        # 测试10: 使用新格式调用转动API
        print("\n10. 测试转动API (navigate_turn)")
        params = {"angle": 3.14, "vw": 1.6, "mode": 0}
        response = client.request("navigate_turn", params)
        print(f"响应: {response}")
        
        # 测试11: 使用新格式调用圆弧运动API
        print("\n11. 测试圆弧运动API (navigate_circular)")
        params = {"rot_radius": 1, "rot_degree": 360, "rot_speed": 0.5, "mode": 0}
        response = client.request("navigate_circular", params)
        print(f"响应: {response}")
        
        # 测试12: 使用新格式调用线路管理API - 禁用线路
        print("\n12. 测试线路管理API - 禁用线路 (navigate_path)")
        params = {"disablePath": {"id": "LM1-LM2"}}
        response = client.request("navigate_path", params)
        print(f"响应: {response}")
        
        # 测试13: 使用新格式调用线路管理API - 启用线路
        print("\n13. 测试线路管理API - 启用线路 (navigate_path)")
        params = {"enablePath": {"id": "LM1-LM2"}}
        response = client.request("navigate_path", params)
        print(f"响应: {response}")
        
        # 测试14: 使用新格式调用线路管理API - 查询线路
        print("\n14. 测试线路管理API - 查询线路 (navigate_path)")
        params = {"query_disable_path": True}
        response = client.request("navigate_path", params)
        print(f"响应: {response}")
        
        # 测试15: 使用新格式调用托盘旋转API - 增量旋转
        print("\n15. 测试托盘旋转API - 增量旋转 (navigate_spin)")
        params = {"increase_spin_angle": 1.57}  # 逆时针旋转90度
        response = client.request("navigate_spin", params)
        print(f"响应: {response}")
        
        # 测试16: 使用新格式调用托盘旋转API - 机器人坐标系旋转
        print("\n16. 测试托盘旋转API - 机器人坐标系旋转 (navigate_spin)")
        params = {"robot_spin_angle": -1.57, "spin_direction": 0.0}  # 就近转到-90度
        response = client.request("navigate_spin", params)
        print(f"响应: {response}")
        
        # 测试17: 使用新格式调用托盘旋转API - 世界坐标系旋转
        print("\n17. 测试托盘旋转API - 世界坐标系旋转 (navigate_spin)")
        params = {"global_spin_angle": -1.57, "spin_direction": 0.0}  # 就近转到-90度
        response = client.request("navigate_spin", params)
        print(f"响应: {response}")
        
        # 测试18: 使用新格式调用暂停导航API
        print("\n18. 测试暂停导航API (navigate_pause)")
        params = {}
        response = client.request("navigate_pause", params)
        print(f"响应: {response}")
        
        # 测试19: 使用新格式调用继续导航API
        print("\n19. 测试继续导航API (navigate_resume)")
        params = {}
        response = client.request("navigate_resume", params)
        print(f"响应: {response}")
        
        # 测试20: 使用新格式调用取消导航API
        print("\n20. 测试取消导航API (navigate_cancel)")
        params = {}
        response = client.request("navigate_cancel", params)
        print(f"响应: {response}")
        
        # 测试21: 测试查询机器人任务链API (navigate_tasklist_status)
        print("\n21. 测试查询机器人任务链API (navigate_tasklist_status)")
        navigate_tasklist_status = {"task_list_name": "task_20210428203859635", "with_robot_status": False}
        response = client.request("navigate_tasklist_status", navigate_tasklist_status)
        print(f"响应: {response}")
        
        # 测试22: 测试查询所有任务链API (navigate_tasklist_list)
        print("\n22. 测试查询所有任务链API (navigate_tasklist_list)")
        navigate_tasklist_list = {}
        response = client.request("navigate_tasklist_list", navigate_tasklist_list)
        print(f"响应: {response}")
        
        # 测试23: 测试执行预存任务链API (navigate_tasklist_execute)
        print("\n23. 测试执行预存任务链API (navigate_tasklist_execute)")
        navigate_tasklist_execute = {"name": "task_666"}
        response = client.request("navigate_tasklist_execute", navigate_tasklist_execute)
        print(f"响应: {response}")
        
        # 测试24: 测试获取路径导航的路径API (navigate_target_path)
        print("\n24. 测试获取路径导航的路径API (navigate_target_path)")
        navigate_target_path = {"id": "AP25"}
        response = client.request("navigate_target_path", navigate_target_path)
        print(f"响应: {response}")
        
        # 测试25: 测试获取路径导航的路径API(返回库位信息) (navigate_target_path)
        print("\n25. 测试获取路径导航的路径API(返回库位信息) (navigate_target_path)")
        navigate_target_path_with_stations = {"id": "LM2", "return_stations": True}
        response = client.request("navigate_target_path", navigate_target_path_with_stations)
        print(f"响应: {response}")
        
        # 测试26: 测试清除指定导航路径API (navigate_cleartargetlist)
        print("\n26. 测试清除指定导航路径API (navigate_cleartargetlist)")
        response = client.request("navigate_cleartargetlist")
        print(f"响应: {response}")
        
        # 测试27: 测试根据任务id清除指定导航路径API (navigate_safeclearmovements)
        print("\n27. 测试根据任务id清除指定导航路径API (navigate_safeclearmovements)")
        navigate_safeclearmovements = {"task_id": "12344321"}
        response = client.request("navigate_safeclearmovements", navigate_safeclearmovements)
        print(f"响应: {response}")
        
        # 配置类API测试
        # 测试28: 测试上传地图到机器人API (configure_uploadmap)
        print("\n28. 测试上传地图到机器人API (configure_uploadmap)")
        # 创建一个简单的测试地图数据
        test_map_data = {
            "version": "1.0",
            "name": "Test Map",
            "width": 100,
            "height": 100,
            "resolution": 0.05,
            "obstacles": []
        }
        configure_uploadmap = {"map_data": test_map_data}
        response = client.request("configure_uploadmap", configure_uploadmap)
        print(f"响应: {response}")
        
        # 测试29: 测试抢占控制权API (configure_lock)
        print("\n29. 测试抢占控制权API (configure_lock)")
        configure_lock = {"nick_name": "test_user"}
        response = client.request("configure_lock", configure_lock)
        print(f"响应: {response}")
        
        # 测试30: 测试释放控制权API (configure_unlock)
        print("\n30. 测试释放控制权API (configure_unlock)")
        response = client.request("configure_unlock", {})
        print(f"响应: {response}")
        
        # 测试31: 测试删除机器人上的地图API (configure_removemap)
        print("\n31. 测试删除机器人上的地图API (configure_removemap)")
        configure_removemap = {"map_name": "test_map"}
        response = client.request("configure_removemap", configure_removemap)
        print(f"响应: {response}")
        
        # 测试32: 测试从机器人下载地图API (configure_downloadmap)
        print("\n32. 测试从机器人下载地图API (configure_downloadmap)")
        configure_downloadmap = {"map_name": "default"}
        response = client.request("configure_downloadmap", configure_downloadmap)
        print(f"响应: {response}")
        
        # 机械控制类API测试
        # 测试33: 测试顶升机构上升API (control_jack_load)
        print("\n33. 测试顶升机构上升API (control_jack_load)")
        response = client.request("control_jack_load")
        print(f"响应: {response}")
        
        # 测试34: 测试顶升机构下降API (control_jack_unload)
        print("\n34. 测试顶升机构下降API (control_jack_unload)")
        response = client.request("control_jack_unload")
        print(f"响应: {response}")
        
        # 测试35: 测试顶升机构停止API (control_jack_stop)
        print("\n35. 测试顶升机构停止API (control_jack_stop)")
        response = client.request("control_jack_stop")
        print(f"响应: {response}")
        
        # 测试36: 测试顶升调整高度API (control_jack_set_height)
        print("\n36. 测试顶升调整高度API (control_jack_set_height)")
        control_jack_set_height = {"height": 0.6}
        response = client.request("control_jack_set_height", control_jack_set_height)
        print(f"响应: {response}")
        
    except Exception as e:
        print(f"测试过程中发生错误: {e}")
    finally:
        # 关闭客户端连接
        try:
            client.close()
            print("\n已关闭客户端连接")
        except:
            pass
    
    print("\n=== 控制API测试完成 ===")

if __name__ == "__main__":
    test_control_api()