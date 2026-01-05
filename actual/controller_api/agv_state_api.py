import socket
import json
import struct
from typing import Dict, Optional, List, Any

# ===================== 协议与API配置 =====================
PACK_FMT_STR = '!BBHLH6s'  # 机器人通信协议头格式
CORE_API_MAP = {
    # 状态查询类
    "robot_status_all1_req": (1100, 19204),    # 查询批量数据1（全量基础状态）
}

class AGVAPIClient:
    """
    AGV API客户端，实现批量查询数据1100的功能
    """
    def __init__(self, robot_ip: str, timeout: float = 5.0):
        """
        初始化AGV API客户端
        
        :param robot_ip: 机器人IP地址
        :param timeout: 通信超时时间，默认5秒
        """
        self.robot_ip = robot_ip
        self.timeout = timeout
        self.req_id = 1
        self.socket: Optional[socket.socket] = None
    
    def _pack_message(self, req_id: int, msg_type: int, msg: Dict = {}) -> bytes:
        """
        打包请求报文（协议头+JSON体）
        
        :param req_id: 请求ID
        :param msg_type: 消息类型
        :param msg: JSON消息体
        :return: 打包后的字节数据
        """
        json_str = json.dumps(msg, ensure_ascii=False) if msg else ""
        msg_len = len(json_str)
        header = struct.pack(
            PACK_FMT_STR,
            0x5A, 0x01, req_id, msg_len, msg_type, b'\x00'*6
        )
        if msg_len > 0:
            header += json_str.encode('ascii')
        return header
    
    def _unpack_response(self, data: bytes) -> (Dict, int):
        """
        解包响应报文
        
        :param data: 接收到的字节数据
        :return: JSON数据和消息类型
        """
        if len(data) < 16:
            raise ValueError("响应包头不完整")
        header = struct.unpack(PACK_FMT_STR, data[:16])
        fixed1, fixed2, resp_req_id, json_len, msg_type, reserve = header
        if fixed1 != 0x5A or fixed2 != 0x01:
            raise ValueError("响应包头校验失败")
        json_data = {}
        if json_len > 0:
            json_bytes = data[16:16+json_len]
            json_data = json.loads(json_bytes.decode('ascii'))
        return json_data, msg_type
    
    def _connect(self, port: int) -> None:
        """
        建立TCP连接
        
        :param port: 通信端口
        """
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.settimeout(self.timeout)
        self.socket.connect((self.robot_ip, port))
    
    def send_request(self, api_name: str, params: Dict = {}) -> Optional[Dict]:
        """
        通用API请求方法
        
        :param api_name: API名称
        :param params: 请求参数
        :return: 响应数据，如果请求失败返回None
        """
        if api_name not in CORE_API_MAP:
            print(f"错误：API[{api_name}]不存在")
            return None
        
        msg_type, port = CORE_API_MAP[api_name]
        current_req_id = self.req_id
        self.req_id += 1
        
        try:
            self._connect(port)
            print(f"\n发送请求 | API:{api_name} | 编码:{msg_type} | 端口:{port}")
            print(f"请求参数: {json.dumps(params, indent=2)}")
            
            # 打包请求
            req_data = self._pack_message(current_req_id, msg_type, params)
            
            # 发送请求
            self.socket.send(req_data)
            
            # 接收响应
            recv_all = b''
            header_data = self.socket.recv(16)
            if not header_data:
                print("错误：无响应包头")
                return None
            recv_all += header_data
            
            # 解析响应头
            header = struct.unpack(PACK_FMT_STR, header_data)
            json_len = header[3]
            
            # 接收JSON体
            if json_len > 0:
                recv_size = 0
                body_data = b''
                while recv_size < json_len:
                    chunk = self.socket.recv(min(1024, json_len - recv_size))
                    if not chunk:
                        raise socket.timeout("接收JSON体超时")
                    body_data += chunk
                    recv_size += len(chunk)
                recv_all += body_data
            
            # 解包响应
            resp_data, resp_msg_type = self._unpack_response(recv_all)
            
            print(f"响应：{json.dumps(resp_data, indent=2)}")
            return resp_data
            
        except Exception as e:
            print(f"错误：请求失败：{str(e)}")
            return None
        finally:
            if self.socket:
                self.socket.close()
            self.socket = None
    
    def get_batch_status(self, keys: List[str] = None, return_laser: bool = False,
                        return_beams3D: bool = False, return_mid360: bool = False,
                        timeout: int = None, language: str = None) -> Optional[Dict]:
        """
        批量查询AGV状态数据（1100 API）
        
        :param keys: 只返回数组中指定的key-value，缺省则返回所有数据
        :param return_laser: 是否返回激光数据，默认False
        :param return_beams3D: 是否返回多线激光数据，默认False
        :param return_mid360: 是否返回mid360数据，默认False
        :param timeout: 距离下次请求的超时时间
        :param language: 请求语言
        :return: AGV状态数据，如果请求失败返回None
        """
        # 构造请求参数
        params = {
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
        
        # 发送请求
        return self.send_request("robot_status_all1_req", params)

# 测试代码
if __name__ == "__main__":
    # 创建AGV API客户端实例
    agv_client = AGVAPIClient(robot_ip="192.168.100.1")  # 替换为实际AGV IP
    
    # 示例1：查询所有状态数据
    print("\n=== 示例1：查询所有状态数据 ===")
    # agv_client.get_batch_status()  # 取消注释
    
    # 示例2：查询指定键的状态数据
    print("\n=== 示例2：查询指定键的状态数据 ===")
    # agv_client.get_batch_status(
    #     keys=[
    #         "odo", "today_odo", "time", "total_time", "controller_temp", 
    #         "controller_humi", "controller_voltage", "x", "y", "angle", 
    #         "confidence", "current_station", "last_station", "vx", "vy", 
    #         "w", "steer", "spin", "r_vx", "r_vy", "r_w", "r_steer", 
    #         "r_spin", "battery_level", "battery_temp", "charging", "voltage", 
    #         "current", "max_charge_voltage", "max_charge_current", "manual_charge", 
    #         "auto_charge", "battery_cycle", "lasers", "path", "area_ids", 
    #         "emergency", "driver_emc", "DI", "DO", "jack_mode", "jack_state", 
    #         "jack_enable", "jack_error_code", "jack_isFull", "jack_speed", 
    #         "jack_emc", "jack_height", "jack_load_times", "current_map", "current_map_md5"
    #     ],
    agv_client.get_batch_status(
        keys=[
            "odo", "today_odo", "time", "total_time", "controller_temp", 
            "controller_humi", "controller_voltage", "x", "y", "angle", 
            "confidence", "current_station", "last_station", "vx", "vy", 
            "w", "steer", "spin", "r_vx", "r_vy", "r_w", "r_steer", 
            "r_spin", "battery_level", "battery_temp", "charging", "voltage", 
            # "current", "max_charge_voltage", "max_charge_current", "manual_charge", 
            # "auto_charge", "battery_cycle", "lasers", "path", "area_ids", 
            # "emergency", "driver_emc", "DI", "DO", "jack_mode", "jack_state", 
            "jack_enable", "jack_error_code", "jack_isFull", "jack_speed", 
            # "jack_emc", "jack_height", "jack_load_times", "current_map", 
        ],
        return_laser=False
    )
    # # 示例3：查询带激光数据的状态
    # print("\n=== 示例3：查询带激光数据的状态 ===")
    # agv_client.get_batch_status(
    #     return_laser=True,
    #     return_beams3D=False
    # )  # 取消注释