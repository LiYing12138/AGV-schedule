import socket
import json
import struct
import datetime
import os
from typing import Dict, Optional, List

# ===================== 协议与API配置 =====================
# 机器人通信协议头格式: !BBHLH6s
# ! - 网络字节序(大端)
# B - 固定标识1 (0x5A)
# B - 固定标识2 (0x01)
# H - 请求ID
# L - JSON数据长度
# H - 消息类型
# 6s - 保留字段(6字节)
PACK_FMT_STR = '!BBHLH6s'

# 地图操作API映射表
MAP_API_MAP = {
    # API名称: (消息类型, 端口号)
    "robot_config_uploadmap_req": (4010, 19207),    # 上传地图到机器人
    "robot_config_downloadmap_req": (4011, 19207),  # 从机器人下载地图
    "robot_config_removemap_req": (4012, 19207),    # 删除机器人上的地图
}

class MapAPIClient:
    """
    地图API客户端，实现地图上传、下载和删除的接口逻辑
    遵循机器人通信协议，与AGV控制器进行TCP通信
    """
    
    def __init__(self, robot_ip: str, timeout: float = 10.0):
        """
        初始化地图API客户端
        
        :param robot_ip: 机器人IP地址
        :param timeout: 通信超时时间(秒)
        """
        self.robot_ip = robot_ip
        self.timeout = timeout
        self.req_id = 1  # 请求ID计数器
        self.socket: Optional[socket.socket] = None
    
    def _pack_message(self, req_id: int, msg_type: int, msg: Dict = {}) -> bytes:
        """
        打包请求消息(协议头+JSON数据)
        
        :param req_id: 请求ID
        :param msg_type: 消息类型
        :param msg: JSON消息体
        :return: 打包后的字节数据
        """
        # 序列化JSON数据
        json_str = json.dumps(msg, ensure_ascii=False) if msg else ""
        json_bytes = json_str.encode('utf-8')
        json_len = len(json_bytes)
        
        # 打包协议头
        header = struct.pack(
            PACK_FMT_STR,
            0x5A,               # 固定标识1
            0x01,               # 固定标识2
            req_id,             # 请求ID
            json_len,           # JSON数据长度
            msg_type,           # 消息类型
            b'\x00' * 6         # 保留字段
        )
        
        # 拼接协议头和JSON数据
        return header + json_bytes
    
    def _unpack_response(self, data: bytes) -> (Dict, int):
        """
        解包响应消息
        
        :param data: 接收到的字节数据
        :return: (JSON数据字典, 消息类型)
        :raises ValueError: 响应格式错误时抛出
        """
        # 检查响应包头长度
        if len(data) < 16:
            raise ValueError("响应包头不完整")
        
        # 解析协议头
        header = struct.unpack(PACK_FMT_STR, data[:16])
        fixed1, fixed2, resp_req_id, json_len, msg_type, reserve = header
        
        # 验证固定标识
        if fixed1 != 0x5A or fixed2 != 0x01:
            raise ValueError("响应包头校验失败")
        
        # 解析JSON数据
        json_data = {}
        if json_len > 0:
            if len(data) < 16 + json_len:
                raise ValueError("响应数据不完整")
            json_bytes = data[16:16 + json_len]
            json_data = json.loads(json_bytes.decode('utf-8'))
        
        return json_data, msg_type
    
    def _connect(self, port: int) -> None:
        """
        建立TCP连接
        
        :param port: 目标端口号
        :raises socket.error: 连接失败时抛出
        """
        # 关闭现有连接
        if self.socket:
            try:
                self.socket.close()
            except Exception as e:
                print(f"关闭现有连接时警告: {str(e)}")
        
        # 创建新连接
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.settimeout(self.timeout)
        self.socket.connect((self.robot_ip, port))
    
    def send_request(self, api_name: str, params: Dict = {}) -> Optional[Dict]:
        """
        发送API请求并获取响应
        
        :param api_name: API名称
        :param params: 请求参数
        :return: 响应数据字典，如果请求失败返回None
        """
        # 检查API是否存在
        if api_name not in MAP_API_MAP:
            print(f"错误: API名称'{api_name}'不存在")
            return None
        
        msg_type, port = MAP_API_MAP[api_name]
        current_req_id = self.req_id
        self.req_id += 1
        
        try:
            # 建立连接
            self._connect(port)
            print(f"\n[请求信息]")
            print(f"API名称: {api_name}")
            print(f"消息类型: {msg_type}")
            print(f"端口号: {port}")
            print(f"请求ID: {current_req_id}")
            print(f"请求参数: {json.dumps(params, indent=2, ensure_ascii=False)}")
            
            # 打包并发送请求
            req_data = self._pack_message(current_req_id, msg_type, params)
            self.socket.send(req_data)
            print(f"请求大小: {len(req_data)} 字节")
            
            # 接收响应
            recv_data = b''
            
            # 接收响应头
            header_data = self.socket.recv(16)
            if not header_data:
                print("错误: 未接收到响应头")
                return None
            recv_data += header_data
            
            # 解析响应头
            header = struct.unpack(PACK_FMT_STR, header_data)
            json_len = header[3]  # JSON数据长度
            
            # 接收响应体
            if json_len > 0:
                body_data = b''
                remaining = json_len
                
                while remaining > 0:
                    chunk = self.socket.recv(min(4096, remaining))
                    if not chunk:
                        raise socket.timeout("接收响应体超时")
                    body_data += chunk
                    remaining -= len(chunk)
                
                recv_data += body_data
            
            # 解包响应
            resp_data, resp_msg_type = self._unpack_response(recv_data)
            
            print(f"\n[响应信息]")
            print(f"响应类型: {resp_msg_type}")
            # print(f"响应数据: {json.dumps(resp_data, indent=2, ensure_ascii=False)}")
            
            return resp_data
            
        except Exception as e:
            print(f"\n错误: 请求失败 - {str(e)}")
            return None
        finally:
            # 确保连接关闭
            if self.socket:
                try:
                    self.socket.close()
                except Exception as e:
                    print(f"关闭连接时警告: {str(e)}")
                self.socket = None
    
    def upload_map(self, map_data: Dict) -> Optional[Dict]:
        """
        上传地图到机器人
        
        :param map_data: JSON格式的地图数据
        :return: 上传结果，如果失败返回None
        """
        return self.send_request("robot_config_uploadmap_req", map_data)
    
    def download_map(self, map_name: str) -> Optional[Dict]:
        """
        从机器人下载地图
        
        :param map_name: 地图名称
        :return: 地图数据，如果失败返回None
        """
        return self.send_request("robot_config_downloadmap_req", {"map_name": map_name})
    
    def remove_map(self, map_name: str) -> Optional[Dict]:
        """
        删除机器人上的地图
        
        :param map_name: 地图名称
        :return: 删除结果，如果失败返回None
        """
        return self.send_request("robot_config_removemap_req", {"map_name": map_name})
    
    def load_map_from_file(self, file_path: str) -> Optional[Dict]:
        """
        从文件加载地图数据
        
        :param file_path: 地图文件路径
        :return: 地图数据字典，如果失败返回None
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                map_data = json.load(f)
            print(f"\n成功从文件加载地图:")
            print(f"- 文件路径: {file_path}")
            print(f"- 文件大小: {os.path.getsize(file_path)} 字节")
            
            # 打印地图基本信息
            if "header" in map_data:
                print(f"- 地图名称: {map_data['header'].get('mapName', '未知')}")
                print(f"- 地图版本: {map_data['header'].get('version', '未知')}")
                print(f"- 地图类型: {map_data['header'].get('mapType', '未知')}")
            
            return map_data
            
        except FileNotFoundError:
            print(f"\n错误: 文件不存在 - {file_path}")
            return None
        except json.JSONDecodeError:
            print(f"\n错误: 文件格式错误，不是有效的JSON - {file_path}")
            return None
        except Exception as e:
            print(f"\n错误: 加载地图失败 - {str(e)}")
            return None
    
    def save_map_to_file(self, map_data: Dict, file_path: str) -> bool:
        """
        将地图数据保存到文件
        
        :param map_data: 地图数据字典
        :param file_path: 保存路径
        :return: 保存成功返回True，失败返回False
        """
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(map_data, f, ensure_ascii=False, indent=2)
            
            print(f"\n成功保存地图到文件:")
            print(f"- 文件路径: {file_path}")
            print(f"- 文件大小: {os.path.getsize(file_path)} 字节")
            
            return True
            
        except Exception as e:
            print(f"\n错误: 保存地图失败 - {str(e)}")
            return False

# ===================== 测试代码 =====================
if __name__ == "__main__":
    # 创建地图API客户端实例
    robot_ip = "192.168.100.1"  # 请替换为实际AGV的IP地址
    map_client = MapAPIClient(robot_ip=robot_ip, timeout=30.0)  # 增加超时时间以适应大文件上传
    
    # 地图名称（请确保机器人上存在此地图）
    map_name = "20251120190243732"
    
    # 示例1: 下载地图并保存
    print("\n" + "=" * 50)
    print("示例1: 下载地图并保存")
    print("=" * 50)
    
    # 下载地图
    downloaded_map = map_client.download_map(map_name)
    
    if downloaded_map:
        # 保存下载的地图
        save_path = f"downloaded_{map_name}.smap"
        if map_client.save_map_to_file(downloaded_map, save_path):
            print(f"\n✅ 地图下载并保存成功")
            print(f"   保存路径: {save_path}")
        else:
            print("\n❌ 地图保存失败")
    else:
        print(f"\n❌ 从机器人下载地图 {map_name} 失败")
    
    # # 示例2: 上传新地图
    # print("\n" + "=" * 50)
    # print("示例2: 上传新地图")
    # print("=" * 50)
    
    # # 用户提供的smap文件路径
    # smap_file_path = "e:\\PycharmProjects\\AGV_node\\test\\actual\\schedule\\maps\\20251120190243731_1.0.7.smap"
    
    # # 从文件加载地图
    # map_data = map_client.load_map_from_file(smap_file_path)
    
    # if map_data:
    #     # 更新地图名称
    #     if "header" in map_data:
    #         map_data["header"]["mapName"] = map_name
        
    #     # 上传地图
    #     upload_result = map_client.upload_map(map_data)
        
    #     if upload_result:
    #         print("\n✅ 地图上传成功")
    #     else:
    #         print("\n❌ 地图上传失败")
    
    # 示例3: 删除地图测试
    # print("\n" + "=" * 50)
    # print("示例3: 删除地图")
    # print("=" * 50)
    
    # # 删除地图
    # delete_result = map_client.remove_map(map_name)
    
    # if delete_result:
    #     print(f"\n✅ 地图 {map_name} 删除成功")
    # else:
    #     print(f"\n❌ 地图 {map_name} 删除失败")
    
    # print("\n" + "=" * 50)
    # print("测试完成")
    # print("=" * 50)
