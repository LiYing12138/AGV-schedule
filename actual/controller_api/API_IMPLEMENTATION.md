# API集成接口文档

## 概述

`api_integration.py`是AGV控制器API的集成接口文件，提供了简洁易用的API调用方式。该文件定义了两个主要类：

- **AGVAPIIntegrator**：底层API调用的实现类，提供了详细的API方法
- **SimpleAGVClient**：简化的客户端类，提供了更友好的API调用接口，对AGVAPIIntegrator进行了封装

## 类说明

### SimpleAGVClient

提供了简洁的API调用接口，支持以下API类型：
- `status_*`: 状态查询API
- `control_*`: 控制API
- `navigate_*`: 导航API
- `configure_*`: 配置API

**初始化方法**:
```python
def __init__(self, robot_ip: str):
    """
    初始化简单AGV客户端
    
    :param robot_ip: 机器人IP地址
    """
```

**主要方法**:
```python
def request(self, api_name: str, params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
    """
    最简请求方法，直接输入API名称和参数，返回响应
    
    :param api_name: API名称，格式：[类型前缀]_[功能名称]
    :param params: API请求参数，根据不同API名称有所不同
    :return: 响应数据，如果请求失败返回None
    """
```

## API详细说明

### 1. 状态API (status_*)

用于查询机器人的各种状态信息。

#### 1.1 查询批量数据1（全量基础状态）
- **新名称**: `status_all1`
- **描述**: 查询机器人的全量基础状态信息
- **参数**:
  - `keys`: 指定要查询的状态键列表（可选）
  - `return_laser`: 是否返回激光数据（默认False）
  - `return_beams3D`: 是否返回多线激光数据（默认False）
  - `return_mid360`: 是否返回mid360数据（默认False）
  - `timeout`: 距离下次请求的超时时间（可选）
  - `language`: 请求语言，如"zh"或"en"（可选）
- **响应**: 包含机器人状态数据的字典

#### 1.2 查询库位状态
- **新名称**: `status_bins`
- **描述**: 查询机器人能看到的库位状态信息
- **参数**: 无
- **响应**: 包含库位状态信息的字典

#### 1.3 查询机器人信息
- **新名称**: `status_info`
- **描述**: 查询机器人基本信息
- **参数**: 无
- **响应**: 包含机器人信息的字典

#### 1.4 查询运行状态
- **新名称**: `status_run`
- **描述**: 查询机器人运行状态信息
- **参数**: 无
- **响应**: 包含机器人运行状态信息的字典

#### 1.5 查询位置
- **新名称**: `status_loc`
- **描述**: 查询机器人当前位置
- **参数**: 无
- **响应**: 包含机器人位置信息的字典

#### 1.6 查询速度
- **新名称**: `status_speed`
- **描述**: 查询机器人当前速度
- **参数**: 无
- **响应**: 包含机器人速度信息的字典

#### 1.7 查询阻挡状态
- **新名称**: `status_block`
- **描述**: 查询机器人的被阻挡状态
- **参数**: 无
- **响应**: 包含机器人被阻挡状态信息的字典

#### 1.8 查询电池状态
- **新名称**: `status_battery`
- **描述**: 查询机器人电池状态
- **参数**:
  - `simple`: 是否只返回简单数据（默认False）
- **响应**: 包含机器人电池状态信息的字典

#### 1.9 查询扫图状态
- **新名称**: `status_slam`
- **描述**: 查询机器人当前的扫图状态
- **参数**:
  - `return_resultmap`: 是否返回构建完的地图
- **响应**: 包含机器人扫图状态信息的字典

#### 1.10 查询区域信息
- **新名称**: `status_area`
- **描述**: 查询机器人当前所在的区域信息
- **参数**: 无
- **响应**: 包含机器人所在区域信息的字典

#### 1.11 查询急停状态
- **新名称**: `status_emergency`
- **描述**: 查询机器人急停按钮的状态
- **参数**: 无
- **响应**: 包含机器人急停按钮状态信息的字典

#### 1.12 查询导航状态
- **新名称**: `status_task`
- **描述**: 查询机器人当前的导航状态、导航站点、导航相关路径等
- **参数**:
  - `simple`: 是否只返回简单数据（默认False）
- **响应**: 包含机器人导航状态信息的字典

#### 1.13 查询任务状态
- **新名称**: `status_task_status_package`
- **描述**: 查询机器人任务状态
- **参数**:
  - `task_ids`: 数组中指定所需查询的任务task_id（可选）
- **响应**: 包含机器人任务状态信息的字典

#### 1.14 查询定位状态
- **新名称**: `status_reloc`
- **描述**: 查询机器人当前的定位状态
- **参数**: 无
- **响应**: 包含机器人定位状态信息的字典

#### 1.15 查询地图载入状态
- **新名称**: `status_loadmap`
- **描述**: 查询机器人当前地图载入状态
- **参数**: 无
- **响应**: 包含机器人地图载入状态信息的字典

#### 1.16 查询顶升机构状态
- **新名称**: `status_jack`
- **描述**: 查询顶升机构状态
- **参数**: 无
- **响应**: 包含顶升机构状态信息的字典

#### 1.17 查询报警状态
- **新名称**: `status_alarm`
- **描述**: 查询机器人当前的报警状态
- **参数**: 无
- **响应**: 包含机器人报警状态信息的字典

#### 1.18 查询控制权
- **新名称**: `status_current_lock`
- **描述**: 查询当前控制权所有者
- **参数**: 无
- **响应**: 包含当前控制权所有者信息的字典

#### 1.19 查询地图信息
- **新名称**: `status_map`
- **描述**: 查询机器人载入的地图以及储存的地图
- **参数**: 无
- **响应**: 包含机器人地图信息的字典

#### 1.20 查询站点信息
- **新名称**: `status_station`
- **描述**: 查询机器人当前载入地图中的站点信息
- **参数**: 无
- **响应**: 包含机器人站点信息的字典

#### 1.21 查询两点间路径
- **新名称**: `status_get_path`
- **描述**: 查询任意两点之间的路径
- **参数**:
  - `source_id`: 线路的起点（必填）
  - `target_id`: 线路的终点（必填）
- **响应**: 包含两点之间路径信息的字典

#### 1.22 查询参数信息
- **新名称**: `status_params`
- **描述**: 查询机器人参数信息
- **参数**:
  - `plugin`: 参数所属的插件名（可选）
  - `param`: 参数名（可选）
- **响应**: 包含机器人参数信息的字典

#### 1.23 查询站点绑定库位
- **新名称**: `status_station_bin_locations`
- **描述**: 查询站点绑定的库位信息
- **参数**:
  - `stations`: 站点列表（必填）
- **响应**: 包含站点绑定库位信息的字典

#### 1.24 查询TCP客户端信息
- **新名称**: `status_client`
- **描述**: 查询TCP客户端信息
- **参数**: 无
- **响应**: 包含TCP客户端信息的字典

#### 1.25 查询障碍物信息
- **新名称**: `status_obstacle`
- **描述**: 查询障碍物信息
- **参数**: 无
- **响应**: 包含障碍物信息的字典

#### 1.26 查询任务列表
- **新名称**: `status_tasklist`
- **描述**: 查询机器人任务列表
- **参数**: 无
- **响应**: 包含机器人任务列表的字典

#### 1.27 查询历史控制权
- **新名称**: `status_lock_history`
- **描述**: 查询历史控制权信息
- **参数**: 无
- **响应**: 包含历史控制权信息的字典

### 2. 控制API (control_*)

用于控制机器人的各种动作。

#### 2.1 停止开环运动
- **新名称**: `control_stop`
- **描述**: 停止机器人的开环运动
- **参数**: 无
- **响应**: 包含`ret_code`、`create_on`和`err_msg`字段

#### 2.2 重定位
- **新名称**: `control_reloc`
- **描述**: 对机器人进行重定位
- **参数**:
  - `isAuto`: 是否自动重定位（默认False）
  - `x`: 重定位的X坐标（可选）
  - `y`: 重定位的Y坐标（可选）
  - `angle`: 重定位的角度（可选）
  - `length`: 重定位的长度（可选）
  - `home`: 是否回到原点（默认False）
- **响应**: 包含`ret_code`、`create_on`和`err_msg`字段

#### 2.3 取消重定位
- **新名称**: `control_cancel_reloc`
- **描述**: 取消正在进行的重定位
- **参数**: 无
- **响应**: 包含`ret_code`、`create_on`和`err_msg`字段

#### 2.4 切换载入的地图
- **新名称**: `control_loadmap`
- **旧名称**: `robot_control_loadmap_req` (向后兼容)
- **描述**: 切换AGV载入的地图
- **参数**:
  - `map_name`: 要切换的地图名(不能包含中文等非法字符, 只能使用 0-9, a-z, A-Z, -, _)
- **响应**: 包含`ret_code`、`create_on`和`err_msg`字段

#### 2.5 上传并切换载入地图
- **新名称**: `control_upload_and_loadmap`
- **旧名称**: `robot_control_upload_and_loadmap_req` (向后兼容)
- **描述**: 上传地图数据并切换载入
- **参数**:
  - `map_data`: 地图数据(JSON格式或zip压缩包)
- **响应**: 包含`ret_code`、`create_on`和`err_msg`字段

#### 2.6 软急停
- **新名称**: `control_softemc`
- **描述**: 控制机器人的软急停
- **参数**:
  - `status`: 急停状态（必填）
- **响应**: 包含`ret_code`、`create_on`和`err_msg`字段

#### 2.7 顶升机构上升
- **新名称**: `control_jack_load`
- **描述**: 控制顶升机构上升
- **参数**: 无
- **响应**: 包含`ret_code`、`create_on`和`err_msg`字段

#### 2.8 顶升机构下降
- **新名称**: `control_jack_unload`
- **描述**: 控制顶升机构下降
- **参数**: 无
- **响应**: 包含`ret_code`、`create_on`和`err_msg`字段

#### 2.9 顶升机构停止
- **新名称**: `control_jack_stop`
- **描述**: 控制顶升机构停止
- **参数**: 无
- **响应**: 包含`ret_code`、`create_on`和`err_msg`字段

#### 2.10 顶升机构高度调整
- **新名称**: `control_jack_set_height`
- **描述**: 调整顶升机构至固定高度
- **参数**:
  - `height`: 目标高度（必填）
- **响应**: 包含`ret_code`、`create_on`和`err_msg`字段

### 3. 导航API (navigate_*)

用于控制机器人的导航功能。

#### 3.1 指定路径导航
- **新名称**: `navigate_gotargetlist`
- **描述**: 向机器人发送一组站点序列，机器人会按照此序列进行导航
- **参数**:
  - `move_task_list`: 任务列表，每个任务包含以下字段：
    - `id`: 线路的终点
    - `source_id`: 线路的起点
    - `task_id`: 任务的唯一编号（必填）
    - `operation`: 可选，执行脚本
    - [其他operation相关参数]: 如jack_height等
- **响应**: 包含`ret_code`、`create_on`和`err_msg`字段

#### 3.2 平动
- **新名称**: `navigate_translate`
- **描述**: 以固定速度直线运动固定距离
- **参数**:
  - `dist`: 直线运动距离, 绝对值, 单位: m（必填）
  - `vx`: 机器人坐标系下X方向运动的速度, 单位: m/s（可选）
  - `vy`: 机器人坐标系下Y方向运动的速度, 单位: m/s（可选）
  - `mode`: 0=里程模式, 1=定位模式（可选，默认0）
- **响应**: 包含`ret_code`、`create_on`和`err_msg`字段

#### 3.3 转动
- **新名称**: `navigate_turn`
- **描述**: 以固定角速度旋转固定角度
- **参数**:
  - `angle`: 转动的角度(机器人坐标系), 绝对值, 单位 rad（必填）
  - `vw`: 转动的角速度(机器人坐标系), 单位 rad/s（必填）
  - `mode`: 0=里程模式, 1=定位模式（可选，默认0）
- **响应**: 包含`ret_code`、`create_on`和`err_msg`字段

#### 3.4 圆弧运动
- **新名称**: `navigate_circular`
- **描述**: 控制机器人进行圆弧运动
- **参数**:
  - `rot_radius`: 旋转半径, 单位m（可选）
  - `rot_degree`: 旋转角度, 单位度（可选）
  - `rot_speed`: 旋转速度, 单位 rad/s（可选）
  - `mode`: 0=里程模式, 1=定位模式（可选，默认0）
- **响应**: 包含`ret_code`、`create_on`和`err_msg`字段

#### 3.5 线路管理
- **新名称**: `navigate_path`
- **描述**: 启用和禁用线路
- **参数**:
  - `disable_path`: 禁用的线路，格式为{"id": "线路名称"}（可选）
  - `enable_path`: 启用的线路，格式为{"id": "线路名称"}（可选）
  - `query_disable_path`: 查询禁用线路，格式为["getDisablePath"]（可选）
- **响应**: 响应字典

#### 3.6 托盘旋转
- **新名称**: `navigate_spin`
- **描述**: 对托盘进行旋转操作
- **参数**:
  - `increase_spin_angle`: 在当前托盘角度基础上增加一个角度, 角度为正数则逆时针旋转, 为负数顺时针旋转（可选）
  - `robot_spin_angle`: 将托盘的角度转到机器人坐标系下的一个角度（可选）
  - `global_spin_angle`: 将托盘的角度转到世界坐标系下的一个角度（可选）
  - `spin_direction`: 旋转方向：0=就近转, 1=逆时针转, -1=顺时针转（可选）
- **响应**: 包含`ret_code`、`create_on`和`err_msg`字段

## API调用示例

### 状态查询示例
```python
# 初始化客户端
client = SimpleAGVClient("192.168.1.100")

# 查询机器人信息
response = client.request("status_info")
print(response)

# 查询机器人位置
response = client.request("status_loc")
print(f"机器人位置: X={response['x']}, Y={response['y']}, 角度={response['angle']}")

# 查询特定状态
response = client.request("status_all1", {"keys": ["x", "y", "battery_level"]})
print(response)
```

### 控制示例
```python
# 初始化客户端
client = SimpleAGVClient("192.168.1.100")

# 切换地图
response = client.request("control_loadmap", {"map_name": "warehouse_map"})

# 重定位
response = client.request("control_reloc", {"isAuto": True})

# 顶升机构上升
response = client.request("control_jack_load")
```

### 导航示例
```python
# 初始化客户端
client = SimpleAGVClient("192.168.1.100")

# 指定路径导航
response = client.request("navigate_gotargetlist", {
    "move_task_list": [
        {"id": "LM2", "source_id": "LM1", "task_id": "12345678"},
        {"id": "LM3", "source_id": "LM2", "task_id": "12345679"}
    ]
})

# 平动
response = client.request("navigate_translate", {"dist": 5.0, "vx": 0.5})

# 转动
response = client.request("navigate_turn", {"angle": 3.14, "vw": 1.0})
```

## 错误处理

API调用失败时，会自动打印错误信息，包含错误码和错误描述。例如：
```
API请求失败[control_loadmap]：错误码40001 - 地图不存在
```

## 向后兼容

支持旧格式的API名称，会自动转换为新格式：
- `robot_status_xxx_req` → `status_xxx`
- `robot_control_xxx_req` → `control_xxx`
- `robot_task_xxx_req` → `navigate_xxx`
- `robot_config_xxx_req` → `configure_xxx`
- `robot_other_xxx_req` → `control_xxx`

## 注意事项

1. 所有API调用都需要确保机器人服务器正在运行并可访问
2. 参数类型和格式需要严格按照API说明提供
3. 导航相关API（3055平动、3056转动、3057托盘旋转、3058圆弧运动）不能同时进行
4. 地图名称不能包含中文等非法字符，只能使用0-9, a-z, A-Z, -, _
5. 托盘旋转的所有角度都是弧度制
6. 调用控制API时需要确保拥有机器人的控制权
