# API错误码定义和处理模块

# 错误码映射字典
ERROR_CODE_MAP = {
    40000: {"name": "req_unavailable", "description": "请求不可用"},
    40001: {"name": "param_missing", "description": "必要的请求参数缺失"},
    40002: {"name": "param_type_error", "description": "请求参数类型错误"},
    40003: {"name": "param_illegal", "description": "请求参数不合法"},
    40004: {"name": "mode_error", "description": "运行模式错误"},
    40005: {"name": "illegal_map_name", "description": "非法的地图名"},
    40006: {"name": "programming_dsp", "description": "正在烧写固件"},
    40007: {"name": "program_dsp_error", "description": "烧写固件错误"},
    40008: {"name": "illegal_filename", "description": "文件名非法"},
    40010: {"name": "shutdown_error", "description": "关机指令出现错误"},
    40011: {"name": "reboot_error", "description": "重启指令出现错误"},
    40012: {"name": "dispatching", "description": "调度系统控制中"},
    40013: {"name": "robod_error", "description": "robod 错误"},
    40014: {"name": "robod_warning", "description": "robod 警告"},
    40015: {"name": "manual_charging", "description": "正在手动充电，不能运动"},
    40016: {"name": "emc_status", "description": "急停状态中"},
    40020: {"name": "locked", "description": "控制权被抢占"},
    40050: {"name": "map_parse_error", "description": "地图解析出错"},
    40051: {"name": "map_not_exists", "description": "地图不存在"},
    40052: {"name": "load_map_error", "description": "加载地图错误"},
    40053: {"name": "load_mapobj_error", "description": "重载地图错误"},
    40054: {"name": "empty_map", "description": "空地图"},
    40055: {"name": "file_not_exists", "description": "文件不存在"},
    40056: {"name": "map_convert_error", "description": "地图转换失败"},
    40057: {"name": "rawmap_not_exists", "description": "当前无可用 rawmap 文件"},
    40058: {"name": "calib_file_not_exists", "description": "当前无可用 calib 文件"},
    40060: {"name": "audio_not_exists", "description": "音频文件不存在"},
    40061: {"name": "audio_play_error", "description": "播放音频出错"},
    40062: {"name": "upload_audio_error", "description": "上传音频文件失败"},
    40063: {"name": "audio_is_playing", "description": "音频正在播放中"},
    40069: {"name": "model_save_error", "description": "保存模型文件出错"},
    40070: {"name": "model_parse_error", "description": "模型文件解析错误"},
    40071: {"name": "calibration_parse_error", "description": "标定数据解析错误"},
    40072: {"name": "calibration_save_error", "description": "保存标定文件出错"},
    40073: {"name": "calibration_clear_error", "description": "清除标定数据出错"},
    40100: {"name": "req_timeout", "description": "请求执行超时"},
    40101: {"name": "req_forbidden", "description": "请求被禁止"},
    40102: {"name": "robot_busy", "description": "机器人繁忙"},
    40199: {"name": "robot_internal_error", "description": "内部错误"},
    40200: {"name": "tasklist_parse_error", "description": "解析任务链错误"},
    40201: {"name": "illegal_tasklist_name", "description": "任务链名字非法"},
    40202: {"name": "tasklist_not_exists", "description": "任务链不存在"},
    40203: {"name": "tasklist_executing", "description": "任务链正在执行中"},
    40300: {"name": "set_param_type_error", "description": "设置参数类型错误"},
    40301: {"name": "set_param_not_exists", "description": "设置的参数不存在"},
    40302: {"name": "set_param_error", "description": "设置参数出错"},
    40310: {"name": "save_param_type_error", "description": "设置并保存参数类型错误"},
    40311: {"name": "save_param_not_exists", "description": "设置并保存参数不存在"},
    40312: {"name": "save_param_error", "description": "设置并保存参数出错"},
    40320: {"name": "reload_param_type_error", "description": "重载的参数类型错误"},
    40321: {"name": "reload_param_not_exists", "description": "重载的参数不存在"},
    40322: {"name": "reload_param_error", "description": "重载参数出错"},
    40400: {"name": "src_require_error", "description": "获取控制权错误"},
    40401: {"name": "src_release_error", "description": "释放控制权错误"},
    41000: {"name": "init_status_error", "description": "初始化状态错误"},
    41001: {"name": "loadmap_status_error", "description": "地图载入状态错误。通常是未获取到里程数据或激光数据，或者里程数据或激光数据未更新。"},
    41002: {"name": "reloc_status_error", "description": "重定位状态错误"},
    41003: {"name": "reloc_no_robot_home", "description": "找不到重定位的 robotHome"},
    41004: {"name": "confidence_too_low", "description": "置信度过低"},
    41100: {"name": "no_start_pos", "description": "找不到起点"},
    41101: {"name": "no_ready_pos", "description": "找不到准备点"},
    41102: {"name": "no_end_pod", "description": "找不到终点"},
    41103: {"name": "no_charge_pos", "description": "充电点不存在"},
    41200: {"name": "speed_illegal", "description": "速度值非法"},
    42000: {"name": "roller_connect_error", "description": "辊筒或皮带连接错误"},
    42001: {"name": "roller_type_unknown", "description": "辊筒或皮带类型未知"},
    42002: {"name": "roller_cmd_unsupported", "description": "辊筒或皮带不支持该指令"},
    42003: {"name": "jack_connect_error", "description": "顶升机构连接错误"},
    42004: {"name": "jack_type_unknown", "description": "顶升机构类型未知"},
    42005: {"name": "jack_cmd_unsupported", "description": "顶升机构不支持该指令"},
    43000: {"name": "lift_failed", "description": "升降操作出错"},
    44000: {"name": "redis_conn_error", "description": "redis 连接错误"},
    44001: {"name": "subchannel_error", "description": "redis 订阅错误"},
    60000: {"name": "robot_error_wtype_res", "description": "错误的报文类型，若用户将某类型的报文发错了端口将得到这个响应"},
    60001: {"name": "robot_error_utype_res", "description": "未知的报文类型, 报文类型号未在上文中定义"},
    60002: {"name": "robot_error_data_res", "description": "错误的数据区，当数据区无法反序列化为 JSON 对象时将得到这个响应"},
    60003: {"name": "robot_error_version_res", "description": "协议版本错误时得到的响应"},
    60004: {"name": "robot_error_hugedata_res", "description": "数据区过大，服务器会主动断连接，限制 200 MB"}
}

def get_error_info(error_code: int) -> dict:
    """
    根据错误码获取错误信息
    
    :param error_code: 错误码
    :return: 包含错误码、名称和描述的字典，如果错误码不存在则返回None
    """
    return ERROR_CODE_MAP.get(error_code, {
        "name": "unknown_error", 
        "description": f"未知错误码: {error_code}"
    })

def check_response_error(response: dict) -> bool:
    """
    检查响应是否包含错误
    
    :param response: API响应数据
    :return: 若包含错误返回True，否则返回False
    """
    if not response:
        return False
    
    ret_code = response.get("ret_code", 0)
    return ret_code != 0

def format_error_message(error_code: int) -> str:
    """
    格式化错误信息
    
    :param error_code: 错误码
    :return: 格式化的错误信息字符串
    """
    error_info = get_error_info(error_code)
    return f"错误[{error_code}] ({error_info['name']}): {error_info['description']}"
