from collections import defaultdict
import time

class NodeBasedObstacleAvoidance:
    """
    基于节点占用的避障系统
    核心功能：
    1. 节点级占用管理：以节点为中心的占用追踪
    2. 提前占用机制：AGV行驶时提前占用前方三个节点
    3. 动态占用更新：行驶到新节点后继续占用下一个节点
    4. 自动释放机制：驶离节点后自动释放
    5. 冲突避免：其他AGV需在占用节点前等待
    """
    
    def __init__(self, pre_occupy_count=3):
        """
        初始化基于节点的避障系统
        
        Args:
            pre_occupy_count: 提前占用的节点数量（默认3个）
        """
        self.pre_occupy_count = pre_occupy_count
        
        # 节点占用状态：{node_id: agv_id}
        self.node_occupancy = {}
        
        # AGV行驶路径管理：{agv_id: {'path': [node1, node2, ...], 'current_idx': 0}}
        self.agv_paths = {}
        
        # AGV当前占用的节点：{agv_id: set(node_id1, node_id2, ...)}
        self.agv_occupied_nodes = defaultdict(set)
        
        # 等待相关配置
        self.polling_interval = 0.1  # 轮询间隔（秒）
        
        print(f"基于节点的避障系统已初始化，提前占用节点数: {pre_occupy_count}")
    
    def register_agv_path(self, agv_id, path):
        """
        注册AGV的行驶路径
        
        Args:
            agv_id: AGV ID
            path: 行驶路径列表，格式[node_id1, node_id2, ..., node_idn]
            
        Returns:
            bool: 是否注册成功
        """
        if not path or len(path) < 2:
            print(f"AGV-{agv_id} 路径无效，路径至少需要包含2个节点")
            return False
            
        self.agv_paths[agv_id] = {
            'path': path,
            'current_idx': 0
        }
        self.agv_occupied_nodes[agv_id] = set()
        
        print(f"AGV-{agv_id} 路径已注册: {path}")
        return True
    
    def occupy_nodes(self, agv_id, nodes_to_occupy):
        """
        占用指定的节点
        
        Args:
            agv_id: AGV ID
            nodes_to_occupy: 需要占用的节点列表
            
        Returns:
            bool: 是否全部占用成功
        """
        all_occupied = True
        
        for node_id in nodes_to_occupy:
            # 检查节点是否已被其他AGV占用
            if node_id in self.node_occupancy and self.node_occupancy[node_id] != agv_id:
                print(f"AGV-{agv_id} 无法占用节点 {node_id}，该节点已被 AGV-{self.node_occupancy[node_id]} 占用")
                all_occupied = False
                break
            
            # 节点未被占用或已被当前AGV占用
            if node_id not in self.node_occupancy:
                self.node_occupancy[node_id] = agv_id
                self.agv_occupied_nodes[agv_id].add(node_id)
                print(f"AGV-{agv_id} 占用节点 {node_id}")
            # 节点已被当前AGV占用，无需重复操作
        
        return all_occupied
    
    def release_node(self, agv_id, node_id):
        """
        释放指定的节点
        
        Args:
            agv_id: AGV ID
            node_id: 需要释放的节点ID
            
        Returns:
            bool: 是否释放成功
        """
        if (node_id in self.node_occupancy and 
            self.node_occupancy[node_id] == agv_id):
            
            # 从占用表中删除
            del self.node_occupancy[node_id]
            self.agv_occupied_nodes[agv_id].discard(node_id)
            
            print(f"AGV-{agv_id} 释放节点 {node_id}")
            return True
        
        return False
    
    def get_next_three_nodes(self, agv_id):
        """
        获取AGV当前位置前方的三个节点
        
        Args:
            agv_id: AGV ID
            
        Returns:
            list: 前方三个节点列表
        """
        if agv_id not in self.agv_paths:
            return []
            
        path_info = self.agv_paths[agv_id]
        path = path_info['path']
        current_idx = path_info['current_idx']
        
        # 计算需要提前占用的节点范围
        start_idx = current_idx + 1  # 当前节点的下一个节点开始
        end_idx = min(current_idx + 1 + self.pre_occupy_count, len(path))
        
        return path[start_idx:end_idx]
    
    def move_to_next_node(self, agv_id):
        """
        AGV移动到下一个节点，实现动态占用更新
        1. 检查前方节点是否可占用
        2. 移动前占用前方节点
        3. 移动后更新位置
        4. 释放已驶离的节点
        
        Returns:
            bool: 移动是否成功
        """
        if agv_id not in self.agv_paths:
            print(f"AGV-{agv_id} 未注册路径")
            return False
        
        path_info = self.agv_paths[agv_id]
        path = path_info['path']
        current_idx = path_info['current_idx']
        
        if current_idx >= len(path) - 1:
            print(f"AGV-{agv_id} 已到达终点")
            return False
        
        # 获取当前节点和下一个节点
        current_node = path[current_idx]
        next_node = path[current_idx + 1]
        
        print(f"AGV-{agv_id} 准备从节点 {current_node} 移动到节点 {next_node}")
        
        # 获取需要提前占用的节点（包括下一个节点）
        nodes_to_occupy = self.get_next_three_nodes(agv_id)
        
        if not nodes_to_occupy:
            print(f"AGV-{agv_id} 前方无节点可占用，已接近终点")
            
        # 尝试占用前方节点
        if nodes_to_occupy and not self.occupy_nodes(agv_id, nodes_to_occupy):
            # 占用失败，进入等待
            print(f"AGV-{agv_id} 前方节点被占用，开始等待...")
            return False
        
        # 移动到下一个节点（模拟移动过程）
        print(f"AGV-{agv_id} 开始移动: {current_node} -> {next_node}")
        time.sleep(0.5)  # 模拟移动时间
        print(f"AGV-{agv_id} 已到达节点 {next_node}")
        
        # 更新当前位置
        self.agv_paths[agv_id]['current_idx'] = current_idx + 1
        
        # 释放已驶离的节点
        if current_idx > 0:
            previous_node = path[current_idx - 1]
            if previous_node not in self.get_next_three_nodes(agv_id):
                self.release_node(agv_id, previous_node)
        
        # 如果不是终点，继续占用下一个节点
        if current_idx + 1 < len(path) - 1:
            next_next_nodes = self.get_next_three_nodes(agv_id)
            if next_next_nodes:
                self.occupy_nodes(agv_id, next_next_nodes)
        
        # 到达终点时释放所有占用节点
        if current_idx + 1 == len(path) - 1:
            print(f"AGV-{agv_id} 即将到达终点，清理占用节点...")
            self.clear_agv_occupancy(agv_id)
            print(f"AGV-{agv_id} 已到达终点！")
        
        return True
    
    def wait_for_node(self, agv_id, node_id):
        """
        等待节点变为空闲
        
        Args:
            agv_id: AGV ID
            node_id: 等待的节点ID
            
        Returns:
            bool: 节点是否变为可用
        """
        print(f"AGV-{agv_id} 开始等待节点 {node_id} 空闲...")
        
        while True:
            # 检查节点是否未被占用或被当前AGV占用
            if node_id not in self.node_occupancy or self.node_occupancy[node_id] == agv_id:
                print(f"AGV-{agv_id} 等待结束，节点 {node_id} 可用")
                return True
            
            # 短暂休眠后继续检查
            time.sleep(self.polling_interval)
    
    def wait_for_path_segment(self, agv_id):
        """
        等待路径前方的节点变为可用
        
        Args:
            agv_id: AGV ID
            
        Returns:
            bool: 前方节点是否全部可用
        """
        if agv_id not in self.agv_paths:
            return False
            
        path_info = self.agv_paths[agv_id]
        path = path_info['path']
        current_idx = path_info['current_idx']
        
        if current_idx >= len(path) - 1:
            return True
        
        # 获取需要等待的节点
        nodes_to_wait = self.get_next_three_nodes(agv_id)
        
        for node_id in nodes_to_wait:
            if not self.wait_for_node(agv_id, node_id):
                return False
        
        return True
    
    def is_node_occupied(self, node_id):
        """
        检查节点是否被占用
        
        Args:
            node_id: 节点ID
            
        Returns:
            bool: 是否被占用
        """
        return node_id in self.node_occupancy
    
    def get_node_occupant(self, node_id):
        """
        获取占用节点的AGV ID
        
        Args:
            node_id: 节点ID
            
        Returns:
            int or None: 占用节点的AGV ID，未被占用返回None
        """
        return self.node_occupancy.get(node_id)
    
    def clear_agv_occupancy(self, agv_id):
        """
        清除AGV的所有节点占用
        
        Args:
            agv_id: AGV ID
        """
        if agv_id not in self.agv_occupied_nodes:
            return
        
        for node_id in self.agv_occupied_nodes[agv_id].copy():
            if self.node_occupancy.get(node_id) == agv_id:
                del self.node_occupancy[node_id]
                print(f"AGV-{agv_id} 释放节点 {node_id}")
        
        self.agv_occupied_nodes[agv_id].clear()
    
    def get_agv_status(self, agv_id):
        """
        获取AGV的当前状态
        
        Args:
            agv_id: AGV ID
            
        Returns:
            dict: AGV状态信息
        """
        if agv_id not in self.agv_paths:
            return {}
        
        path_info = self.agv_paths[agv_id]
        path = path_info['path']
        current_idx = path_info['current_idx']
        
        return {
            'current_node': path[current_idx] if path else None,
            'next_node': path[current_idx + 1] if current_idx + 1 < len(path) else None,
            'path': path,
            'current_progress': (current_idx + 1) / len(path) * 100 if path else 0,
            'occupied_nodes': list(self.agv_occupied_nodes[agv_id]),
            'next_occupied_nodes': self.get_next_three_nodes(agv_id)
        }
    
    def get_all_occupied_nodes(self):
        """
        获取所有被占用的节点
        
        Returns:
            dict: 格式 {node_id: agv_id}
        """
        return self.node_occupancy.copy()
    
    def get_all_agv_status(self):
        """
        获取所有AGV的状态
        
        Returns:
            dict: 格式 {agv_id: status_info}
        """
        status = {}
        for agv_id in self.agv_paths:
            status[agv_id] = self.get_agv_status(agv_id)
        return status
    
    def reset(self):
        """
        重置避障系统
        """
        self.node_occupancy = {}
        self.agv_paths = {}
        self.agv_occupied_nodes = defaultdict(set)
        print("基于节点的避障系统已重置")
    
    def run_obstacle_avoidance(self, agv_id):
        """
        运行避障逻辑的主循环
        
        Args:
            agv_id: AGV ID
            
        Returns:
            bool: 是否完成整个路径行驶
        """
        if agv_id not in self.agv_paths:
            print(f"AGV-{agv_id} 未注册路径")
            return False
        
        path_info = self.agv_paths[agv_id]
        total_nodes = len(path_info['path'])
        
        print(f"AGV-{agv_id} 开始执行避障行驶，路径长度: {total_nodes} 个节点")
        
        while self.agv_paths[agv_id]['current_idx'] < total_nodes - 1:
            # 检查前方节点是否可用
            if not self.move_to_next_node(agv_id):
                # 前方节点被占用，等待
                if not self.wait_for_path_segment(agv_id):
                    print(f"AGV-{agv_id} 等待超时，避障失败")
                    return False
                # 等待后再次尝试移动
                if not self.move_to_next_node(agv_id):
                    print(f"AGV-{agv_id} 移动失败")
                    return False
            
        print(f"AGV-{agv_id} 已完成整个路径行驶！")
        return True


# 测试代码
if __name__ == "__main__":
    # 创建基于节点的避障系统实例
    obstacle_system = NodeBasedObstacleAvoidance(pre_occupy_count=3)
    
    # 测试AGV1路径：[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    obstacle_system.register_agv_path(1, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
    
    # 测试AGV2路径：[15, 14, 13, 12, 11, 10, 9, 8, 7]
    obstacle_system.register_agv_path(2, [15, 14, 13, 12, 11, 10, 9, 8, 7])
    
    print("\n=== 测试节点占用状态 ===")
    print(f"初始节点占用状态: {obstacle_system.get_all_occupied_nodes()}")
    
    print("\n=== 测试AGV1移动 ===")
    obstacle_system.run_obstacle_avoidance(1)
    
    print("\n=== 测试节点占用状态 ===")
    print(f"最终节点占用状态: {obstacle_system.get_all_occupied_nodes()}")
    
    # 重置系统
    obstacle_system.reset()
    
    print("\n=== 重置后重新测试 ===")
    obstacle_system.register_agv_path(1, [1, 2, 3, 4, 5])
    obstacle_system.register_agv_path(2, [6, 7, 3, 8, 9])  # 两条路径在节点3交汇
    
    print("\n=== 测试路径冲突处理 ===")
    
    # 启动AGV1
    import threading
    thread1 = threading.Thread(target=obstacle_system.run_obstacle_avoidance, args=(1,))
    thread2 = threading.Thread(target=obstacle_system.run_obstacle_avoidance, args=(2,))
    
    thread1.start()
    time.sleep(1)  # 让AGV1先行驶一段时间
    thread2.start()
    
    thread1.join()
    thread2.join()
    
    print("\n=== 测试完成 ===")