import socket
import json
import struct
from typing import Dict, Optional, List, Any
from controller_api.api_error_codes import check_response_error, format_error_message


class AGVGeneralClient:
    """
    AGV通用通信客户端，处理底层TCP通信和协议编解码
    提供通用的请求发送和响应处理功能，不包含具体API逻辑
    """
    # 通信协议头格式
    PACK_FMT_STR = '!BBHLH6s'
    
    def __init__(self, robot_ip: str, timeout: float = 5.0):
        """
        初始化AGV通用客户端
        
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
            self.PACK_FMT_STR,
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
        header = struct.unpack(self.PACK_FMT_STR, data[:16])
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
    def send_request(self, msg_type: int, port: int, params: Dict = {}) -> Optional[Dict]:
        """
        发送通用请求并获取响应
        
        :param msg_type: 消息类型编码
        :param port: 端口
        :param params: 请求参数
        :return: 响应数据，如果请求失败返回None
        """
        current_req_id = self.req_id
        self.req_id += 1
        
        try:
            self._connect(port)
            print(f"\n发送请求 | 消息类型编码:{msg_type} | 端口:{port}")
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
            header = struct.unpack(self.PACK_FMT_STR, header_data)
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
            
            # print(f"响应：{json.dumps(resp_data, indent=2)}")    
            
            # 检查错误码
            if check_response_error(resp_data):
                error_code = resp_data.get("ret_code")
                error_msg = format_error_message(error_code)
                print(f"错误信息：{error_msg}")
            
            return resp_data
            
        except Exception as e:
            print(f"aaa错误：请求失败：{str(e)}")
            return None
        finally:
            if self.socket:
                self.socket.close()
            self.socket = None
    

    def close(self) -> None:
        """
        关闭客户端连接
        """
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
            self.socket = None
