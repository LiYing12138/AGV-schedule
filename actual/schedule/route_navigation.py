import heapq
import numpy as np
import math
import random
from typing import List, Tuple, Dict, Optional, Set
import os
import tempfile

class MapLoader:
    def __init__(self, txt_file_path: str):
        """
        初始化地图加载器，从TXT文件读取节点和路线信息
        :param txt_file_path: TXT文件路径
        """
        self.txt_file_path = txt_file_path
        self.map_info = {}
        self.nodes: List[Dict] = []  # 存储所有节点
        self.curves: List[Dict] = []  # 存储所有路线
        self.node_dict: Dict[int, Dict] = {}  # ID到节点的映射
        self.adjacency_list: Dict[int, List[Tuple[int, float]]] = {}  # 邻接表，存储节点间的连接和距离
        self.label_to_node: Dict[str, Dict] = {}  # 标签到节点的映射
        self.node_positions: Dict[int, Tuple[float, float]] = {}  # 节点ID到坐标的映射
        
        self.load_map()
    
    def load_map(self):
        """
        从TXT文件加载地图数据
        """
        with open(self.txt_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        self._parse_txt_content(content)
        self._build_adjacency_list()
    
    def _parse_txt_content(self, content: str):
        """
        解析TXT文件内容
        :param content: TXT文件内容
        """
        sections = content.split('# ')
        
        for section in sections:
            if not section.strip():
                continue
            
            lines = section.split('\n')
            section_name = lines[0].strip()
            
            if section_name == 'MAP INFO':
                self._parse_map_info(lines[1:])
            elif section_name == 'ADVANCED NODES':
                self._parse_nodes(lines[1:])
            elif section_name == 'ADVANCED CURVES':
                self._parse_curves(lines[1:])
    
    def _parse_map_info(self, lines: List[str]):
        """
        解析地图信息
        :param lines: 地图信息行
        """
        for line in lines:
            if ':' in line:
                key, value = line.split(':', 1)
                self.map_info[key.strip()] = value.strip()
    
    def _parse_nodes(self, lines: List[str]):
        """
        解析节点信息
        :param lines: 节点信息行
        """
        if not lines or not lines[0].strip():
            return
        
        header = lines[0].strip().split(',')
        for line in lines[1:]:
            if not line.strip():
                continue
            
            values = line.strip().split(',')
            node = {
                'id': int(values[0]),
                'name': values[1],
                'type': values[2],
                'x': float(values[3]),
                'y': float(values[4]),
                'direction': float(values[5]),
                'properties': values[6] if len(values) > 6 else ''
            }
            self.nodes.append(node)
            self.node_dict[node['id']] = node
            self.label_to_node[node['name']] = node
            self.node_positions[node['id']] = (node['x'], node['y'])
    
    def _parse_curves(self, lines: List[str]):
        """
        解析路线信息
        :param lines: 路线信息行
        """
        if not lines or not lines[0].strip():
            return
        
        header = lines[0].strip().split(',')
        for line in lines[1:]:
            if not line.strip():
                continue
            
            values = line.strip().split(',')
            curve = {
                'id': int(values[0]),
                'name': values[1],
                'type': values[2],
                'start_x': float(values[3]),
                'start_y': float(values[4]),
                'end_x': float(values[5]),
                'end_y': float(values[6]),
                'properties': values[7] if len(values) > 7 else ''
            }
            self.curves.append(curve)
    
    def _build_adjacency_list(self):
        """
        构建邻接表
        """
        # 首先为每个节点创建空的邻接列表
        for node in self.nodes:
            self.adjacency_list[node['id']] = []
        
        # 然后添加路线连接
        for curve in self.curves:
            # 查找起点和终点节点
            start_node = self._find_closest_node(curve['start_x'], curve['start_y'])
            end_node = self._find_closest_node(curve['end_x'], curve['end_y'])
            
            if start_node and end_node:
                # 计算距离
                distance = self._calculate_distance(
                    start_node['x'], start_node['y'],
                    end_node['x'], end_node['y']
                )
                
                # 添加双向连接
                self.adjacency_list[start_node['id']].append((end_node['id'], distance))
                self.adjacency_list[end_node['id']].append((start_node['id'], distance))
    
    def _find_closest_node(self, x: float, y: float) -> Optional[Dict]:
        """
        找到离给定坐标最近的节点
        :param x: x坐标
        :param y: y坐标
        :return: 最近的节点
        """
        min_distance = float('inf')
        closest_node = None
        
        for node in self.nodes:
            distance = self._calculate_distance(x, y, node['x'], node['y'])
            if distance < min_distance:
                min_distance = distance
                closest_node = node
        
        return closest_node
    
    def _calculate_distance(self, x1: float, y1: float, x2: float, y2: float) -> float:
        """
        计算两点之间的距离
        :param x1: 第一个点的x坐标
        :param y1: 第一个点的y坐标
        :param x2: 第二个点的x坐标
        :param y2: 第二个点的y坐标
        :return: 距离
        """
        return math.hypot(x2 - x1, y2 - y1)
    
    def get_node_by_name(self, name: str) -> Optional[Dict]:
        """
        根据节点名称获取节点
        :param name: 节点名称
        :return: 节点信息
        """
        return self.label_to_node.get(name)
    
    def get_node_by_id(self, node_id: int) -> Optional[Dict]:
        """
        根据节点ID获取节点
        :param node_id: 节点ID
        :return: 节点信息
        """
        return self.node_dict.get(node_id)
    
    def get_adjacent_nodes(self, node_id: int) -> List[Tuple[int, float]]:
        """
        获取相邻节点
        :param node_id: 节点ID
        :return: 相邻节点列表
        """
        return self.adjacency_list.get(node_id, [])

    def is_valid_node(self, node_id):
        """检查节点是否有效"""
        return node_id in self.node_dict

class DijkstraPlanner:
    def __init__(self, map_loader):
        """
        初始化Dijkstra路径规划器
        :param map_loader: MapLoader实例，提供地图数据
        """
        self.map_loader = map_loader
        self.node_connections = map_loader.adjacency_list
        self.node_infos = map_loader.node_dict
        self.label_to_node = map_loader.label_to_node

    def label_to_node_id(self, label: str) -> int:
        """
        根据标签获取节点ID
        :param label: 节点标签
        :return: 节点ID
        """
        return self.label_to_node.get(label, -1)

    def plan(self, start_name: str, end_name: str) -> tuple:
        """
        使用Dijkstra算法规划路径
        :param start_name: 起点节点名称
        :param end_name: 终点节点名称
        :return: (是否成功, 路径节点ID列表, 路径长度)
        """
        # 根据节点名称获取节点信息
        start_node = self.map_loader.get_node_by_name(start_name)
        end_node = self.map_loader.get_node_by_name(end_name)

        # 检查节点是否存在
        if not start_node or not end_node:
            return False, [], 0.0

        start_id = start_node['id']
        end_id = end_node['id']

        # 检查起点和终点是否有效
        if start_id not in self.node_infos or end_id not in self.node_infos:
            return False, [], 0.0

        # 初始化距离字典和父节点字典
        distances = {node_id: float('inf') for node_id in self.node_infos}
        distances[start_id] = 0.0
        parents = {}

        # 使用优先队列
        import heapq
        priority_queue = [(0.0, start_id)]
        visited = set()

        while priority_queue:
            current_distance, current_node = heapq.heappop(priority_queue)

            # 如果已经访问过该节点，跳过
            if current_node in visited:
                continue
            visited.add(current_node)

            # 如果到达终点，构建并返回路径
            if current_node == end_id:
                path = []
                total_length = distances[end_id]
                while current_node in parents:
                    path.append(current_node)
                    current_node = parents[current_node]
                path.append(start_id)
                path.reverse()
                return True, path, total_length

            # 遍历邻居节点
            for neighbor_node, edge_weight in self.node_connections.get(current_node, []):
                if neighbor_node in visited:
                    continue

                new_distance = current_distance + edge_weight
                if new_distance < distances[neighbor_node]:
                    distances[neighbor_node] = new_distance
                    parents[neighbor_node] = current_node
                    heapq.heappush(priority_queue, (new_distance, neighbor_node))

        # 没有找到路径
        return False, [], 0.0

    def plan_by_label(self, start_label: str, end_label: str) -> tuple:
        """
        根据标签规划路径
        :param start_label: 起点标签
        :param end_label: 终点标签
        :return: (是否成功, 路径节点ID列表, 路径长度)
        """
        start_id = self.label_to_node_id(start_label)
        end_id = self.label_to_node_id(end_label)
        return self.plan(start_id, end_id)

class RRTPlanner:
    def __init__(self, map_loader, max_iterations=1000, goal_probability=0.1):
        """
        初始化RRT路径规划器
        :param map_loader: MapLoader实例，提供地图数据
        :param max_iterations: 最大迭代次数
        :param goal_probability: 随机选择目标点的概率
        """
        self.map_loader = map_loader
        self.node_connections = map_loader.adjacency_list
        self.node_infos = map_loader.node_dict
        self.node_positions = map_loader.node_positions
        self.label_to_node = map_loader.label_to_node
        self.max_iterations = max_iterations
        self.goal_probability = goal_probability

    def label_to_node_id(self, label: str) -> int:
        """
        根据标签获取节点ID
        :param label: 节点标签
        :return: 节点ID
        """
        return self.label_to_node.get(label, -1)

    def distance(self, node1_id, node2_id):
        """
        计算两个节点之间的欧几里得距离
        :param node1_id: 第一个节点ID
        :param node2_id: 第二个节点ID
        :return: 距离
        """
        x1, y1 = self.node_positions[node1_id]
        x2, y2 = self.node_positions[node2_id]
        return ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5

    def find_nearest_node(self, tree, random_node_id):
        """
        在树中找到离随机节点最近的节点
        :param tree: 当前树（节点ID集合）
        :param random_node_id: 随机节点ID
        :return: 最近的节点ID
        """
        nearest_node = None
        min_distance = float('inf')
        for node_id in tree:
            dist = self.distance(node_id, random_node_id)
            if dist < min_distance:
                min_distance = dist
                nearest_node = node_id
        return nearest_node

    def get_random_node(self, end_id):
        """
        获取随机节点，有一定概率直接选择终点
        :param end_id: 终点节点ID
        :return: 随机节点ID
        """
        import random
        if random.random() < self.goal_probability:
            return end_id
        return random.choice(list(self.node_infos.keys()))

    def plan(self, start_name: str, end_name: str) -> tuple:
        """
        使用RRT算法规划路径
        :param start_name: 起点节点名称
        :param end_name: 终点节点名称
        :return: (是否成功, 路径节点ID列表, 路径长度)
        """
        # 根据节点名称获取节点信息
        start_node = self.map_loader.get_node_by_name(start_name)
        end_node = self.map_loader.get_node_by_name(end_name)

        # 检查节点是否存在
        if not start_node or not end_node:
            return False, [], 0.0

        start_id = start_node['id']
        end_id = end_node['id']

        # 检查起点和终点是否有效
        if start_id not in self.node_infos or end_id not in self.node_infos:
            return False, [], 0.0

        # 初始化树和父节点字典
        tree = {start_id}
        parents = {}

        # 使用Dijkstra算法作为局部路径规划器
        from heapq import heappush, heappop

        def dijkstra_local(start, end):
            """局部Dijkstra算法，用于查找两个节点之间的路径"""
            distances = {node_id: float('inf') for node_id in self.node_infos}
            distances[start] = 0.0
            parents_local = {}
            priority_queue = [(0.0, start)]
            visited = set()

            while priority_queue:
                current_distance, current_node = heappop(priority_queue)
                if current_node in visited:
                    continue
                visited.add(current_node)

                if current_node == end:
                    path = []
                    total_length = distances[end]
                    while current_node in parents_local:
                        path.append(current_node)
                        current_node = parents_local[current_node]
                    path.append(start)
                    path.reverse()
                    return True, path, total_length

                for neighbor_node, edge_weight in self.node_connections.get(current_node, []):
                    if neighbor_node in visited:
                        continue
                    new_distance = current_distance + edge_weight
                    if new_distance < distances[neighbor_node]:
                        distances[neighbor_node] = new_distance
                        parents_local[neighbor_node] = current_node
                        heappush(priority_queue, (new_distance, neighbor_node))

            return False, [], 0.0

        # 主RRT循环
        for i in range(self.max_iterations):
            # 获取随机节点
            random_node_id = self.get_random_node(end_id)

            # 找到树中最近的节点
            nearest_node_id = self.find_nearest_node(tree, random_node_id)

            # 使用Dijkstra算法查找最近节点到随机节点的路径
            success, path_segment, length_segment = dijkstra_local(nearest_node_id, random_node_id)

            if success:
                # 将路径段添加到树中
                for j in range(1, len(path_segment)):
                    node_id = path_segment[j]
                    if node_id not in tree:
                        tree.add(node_id)
                        parents[node_id] = path_segment[j-1]

                # 检查是否到达终点
                if end_id in tree:
                    # 构建完整路径
                    path = []
                    current_node = end_id
                    while current_node in parents:
                        path.append(current_node)
                        current_node = parents[current_node]
                    path.append(start_id)
                    path.reverse()

                    # 计算路径长度
                    total_length = 0.0
                    for j in range(len(path)-1):
                        success, _, segment_length = dijkstra_local(path[j], path[j+1])
                        if success:
                            total_length += segment_length

                    return True, path, total_length

        # 达到最大迭代次数，没有找到路径
        return False, [], 0.0

    def plan_by_label(self, start_label: str, end_label: str) -> tuple:
        """
        根据标签规划路径
        :param start_label: 起点标签
        :param end_label: 终点标签
        :return: (是否成功, 路径节点ID列表, 路径长度)
        """
        start_id = self.label_to_node_id(start_label)
        end_id = self.label_to_node_id(end_label)
        return self.plan(start_id, end_id)

class AStarPlanner:
    def __init__(self, map_loader):
        """
        初始化A*路径规划器
        :param map_loader: MapLoader实例，提供地图数据（节点、邻接表、标签等）
        """
        self.map_loader = map_loader
        self.node_connections = map_loader.adjacency_list
        self.node_infos = map_loader.node_dict
        self.label_to_node = map_loader.label_to_node
        self.node_positions = map_loader.node_positions

    def label_to_node_id(self, label: str) -> int:
        """将标签转换为节点ID"""
        if label not in self.label_to_node:
            raise ValueError(f"标签 '{label}' 不存在")
        return self.label_to_node[label]['id']

    def heuristic(self, node1_id: int, node2_id: int) -> float:
        """启发函数：欧几里得距离"""
        x1, y1 = self.node_positions[node1_id]
        x2, y2 = self.node_positions[node2_id]
        return ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5

    def plan(self, start_name: str, end_name: str) -> Dict:
        """A*路径规划主方法"""
        import heapq

        # 根据节点名称获取节点信息
        start_node = self.map_loader.get_node_by_name(start_name)
        end_node = self.map_loader.get_node_by_name(end_name)

        # 检查节点是否存在
        if not start_node or not end_node:
            return False, [], 0.0

        start_id = start_node['id']
        end_id = end_node['id']

        if start_id == end_id:
            # 当起点和终点相同时，返回一致的格式
            return True, [start_id], 0.0

        open_list = []
        closed_list = set()
        parent_map = {}
        g_score = {node_id: float('inf') for node_id in self.node_infos.keys()}

        g_score[start_id] = 0.0
        h_score = self.heuristic(start_id, end_id)
        f_score = g_score[start_id] + h_score
        heapq.heappush(open_list, (f_score, g_score[start_id], start_id, None))
        parent_map[start_id] = None

        found = False
        while open_list:
            current_f, current_g, current_node, parent_node = heapq.heappop(open_list)

            if current_node == end_id:
                found = True
                break

            if current_node in closed_list:
                continue

            closed_list.add(current_node)

            # 从节点连接中获取邻接表
            for neighbor_node, neighbor_dist in self.node_connections.get(current_node, []):
                if neighbor_node in closed_list:
                    continue

                new_g = current_g + neighbor_dist
                if new_g < g_score[neighbor_node]:
                    g_score[neighbor_node] = new_g
                    h_score = self.heuristic(neighbor_node, end_id)
                    f_score = new_g + h_score
                    parent_map[neighbor_node] = current_node
                    heapq.heappush(open_list, (f_score, new_g, neighbor_node, current_node))

        if not found:
            raise ValueError(f"从节点{start_id}到节点{end_id}的路径不存在！")

        # 生成原始路径
        path_node_ids_rev = []
        current = end_id
        while current is not None:
            path_node_ids_rev.append(current)
            current = parent_map[current]
        path_node_ids = path_node_ids_rev[::-1]
        path_coords = [self.node_positions[node_id] for node_id in path_node_ids]

        # 计算路径总长度
        path_length = 0.0
        for i in range(len(path_node_ids) - 1):
            current_node = path_node_ids[i]
            next_node = path_node_ids[i + 1]
            for neighbor, dist in self.node_connections.get(current_node, []):
                if neighbor == next_node:
                    path_length += dist
                    break

        # 提取路径中包含的任务点标签
        path_labels = []
        for node_id in path_node_ids:
            # 查找当前节点是否有对应的标签
            for label, node_info in self.label_to_node.items():
                if node_info['id'] == node_id:
                    path_labels.append(label)
                    break
        path_labels = list(dict.fromkeys(path_labels))

        # 为了与其他算法保持一致的接口，返回 (success, path, length)
        return True, path_labels, path_length


    def calculate_distance(self, start_node, end_node) -> float:
        """仅计算两点之间的路径距离，不计算运动学参数"""
        import heapq
        if start_node == end_node:
            return 0.0

        # A*算法寻找最短路径
        open_list = []
        closed_list = set()
        parent_map = {}
        g_score = {node_id: float('inf') for node_id in self.node_infos.keys()}

        g_score[start_node] = 0.0
        h_score = self.heuristic(start_node, end_node)
        f_score = g_score[start_node] + h_score
        heapq.heappush(open_list, (f_score, g_score[start_node], start_node, None))
        parent_map[start_node] = None

        found = False
        while open_list:
            current_f, current_g, current_node, parent_node = heapq.heappop(open_list)

            if current_node == end_node:
                found = True
                break

            if current_node in closed_list:
                continue

            closed_list.add(current_node)

            for neighbor_node, neighbor_dist in self.node_connections.get(current_node, []):
                if neighbor_node in closed_list:
                    continue

                new_g = current_g + neighbor_dist
                if new_g < g_score[neighbor_node]:
                    g_score[neighbor_node] = new_g
                    h_score = self.heuristic(neighbor_node, end_node)
                    f_score = new_g + h_score
                    parent_map[neighbor_node] = current_node
                    heapq.heappush(open_list, (f_score, new_g, neighbor_node, current_node))

        if not found:
            return float('inf')

        # 生成原始路径并计算总长度（米）
        path_node_ids_rev = []
        current = end_node
        while current is not None:
            path_node_ids_rev.append(current)
            current = parent_map[current]
        path_node_ids = path_node_ids_rev[::-1]

        path_length = 0.0
        for i in range(len(path_node_ids) - 1):
            current_node = path_node_ids[i]
            next_node = path_node_ids[i + 1]
            for neighbor, dist in self.node_connections.get(current_node, []):
                if neighbor == next_node:
                    path_length += dist
                    break

        return path_length

class PathPlanner:
    """
    统一的路径规划接口，支持多种路径规划算法
    """
    def __init__(self, map_loader, algorithm="A*"):
        """
        初始化路径规划器
        :param map_loader: MapLoader实例，提供地图数据
        :param algorithm: 选择的算法，可选值："A*", "Dijkstra", "RRT"
        """
        self.map_loader = map_loader
        self.algorithm = algorithm
        
        # 根据选择的算法创建相应的规划器实例
        if algorithm == "A*":
            self.planner = AStarPlanner(map_loader)
        elif algorithm == "Dijkstra":
            self.planner = DijkstraPlanner(map_loader)
        elif algorithm == "RRT":
            self.planner = RRTPlanner(map_loader)
        else:
            raise ValueError(f"不支持的算法: {algorithm}")

    def set_algorithm(self, algorithm):
        """
        切换路径规划算法
        :param algorithm: 选择的算法，可选值："A*", "Dijkstra", "RRT"
        """
        self.algorithm = algorithm
        if algorithm == "A*":
            self.planner = AStarPlanner(self.map_loader)
        elif algorithm == "Dijkstra":
            self.planner = DijkstraPlanner(self.map_loader)
        elif algorithm == "RRT":
            self.planner = RRTPlanner(self.map_loader)
        else:
            raise ValueError(f"不支持的算法: {algorithm}")

    def plan(self, start_name: str, end_name: str) -> tuple:
        """
        规划路径
        :param start_name: 起点节点名称
        :param end_name: 终点节点名称
        :return: (是否成功, 路径节点ID列表, 路径长度)
        """
        return self.planner.plan(start_name, end_name)

    def plan_by_label(self, start_label: str, end_label: str) -> tuple:
        """
        根据标签规划路径
        :param start_label: 起点标签
        :param end_label: 终点标签
        :return: (是否成功, 路径节点ID列表, 路径长度)
        """
        return self.planner.plan_by_label(start_label, end_label)

# ====================== 测试代码 ======================
if __name__ == "__main__":
    # 设置地图文件路径 - 使用用户指定的地图文件（使用原始字符串避免反斜杠问题）
    map_file_path = r"e:\PycharmProjects\AGV_node\test\actual\schedule\maps\20251120190243731_1.0.6.txt"
    
    print("===== 路径规划算法测试 =====")
    
    # 确保地图文件存在 - 只使用用户指定的地图文件
    if not os.path.exists(map_file_path):
        print(f"错误：地图文件不存在 - {map_file_path}")
        print("请检查地图文件路径是否正确")
        exit(1)
    
    try:
        print(f"使用地图文件: {os.path.basename(map_file_path)}")
        
        # 创建MapLoader实例
        map_loader = MapLoader(map_file_path)
        
        print(f"\n地图加载信息:")
        print(f"- 节点数量: {len(map_loader.nodes)}")
        print(f"- 路线数量: {len(map_loader.curves)}")
        
        # 显示部分节点信息
        print(f"\n部分节点信息:")
        for i, node in enumerate(map_loader.nodes[:10]):  # 显示前10个节点
            print(f"  节点ID: {node['id']}, 坐标: ({node['x']}, {node['y']}), 名称: {node['name']}")
        
        # 选择测试的起点和终点（使用同一区域内的节点）
        if len(map_loader.nodes) < 2:
            print("错误：地图中的节点数量不足，无法进行路径规划测试")
            exit(1)
        
        # 地图分为两个区域，选择上部区域的节点进行测试
        # 上部区域节点：1 (LM1), 2 (AP3), 3 (LM5), 4 (LM6), 5 (LM7), 6 (LM8), 7 (LM9), 8 (LM10)
        start_name = "AP16"  # 起点节点名称
        end_name = "AP13"    # 终点节点名称
        
        print(f"\n使用节点名称进行测试:")
        print(f"- 起点节点名称: {start_name}")
        print(f"- 终点节点名称: {end_name}")
        
        # 测试所有算法
        algorithms = ["A*", "Dijkstra", "RRT"]
        results = {}
        
        for algorithm in algorithms:
            print(f"\n--- 测试{algorithm}算法 ---")
            try:
                planner = PathPlanner(map_loader, algorithm)
                success, path, length = planner.plan(start_name, end_name)
                
                if success:
                    print(f"✓ 规划成功")
                    print(f"  路径长度: {length:.2f}")
                    print(f"  路径节点: {path}")
                    
                    # 如果节点有名称，显示名称路径
                    if True:
                        name_path = [map_loader.node_dict[node_id]['name'] for node_id in path if map_loader.node_dict[node_id]['name']]
                        if name_path:
                            print(f"  名称路径: {name_path}")
                    
                    results[algorithm] = {"success": True, "path": path, "length": length}
                else:
                    print(f"✗ 规划失败，未找到路径")
                    results[algorithm] = {"success": False, "path": [], "length": 0}
            except Exception as e:
                print(f"✗ 测试失败: {str(e)}")
                results[algorithm] = {"success": False, "error": str(e)}
        
        # 总结测试结果
        print(f"\n===== 测试结果总结 =====")
        for algorithm, result in results.items():
            if result["success"]:
                print(f"{algorithm}: 成功，路径长度 {result['length']:.2f}")
            else:
                print(f"{algorithm}: 失败")
        
        # 比较不同算法的结果
        print(f"\n===== 算法比较 =====")
        valid_results = {alg: res for alg, res in results.items() if res["success"]}
        if valid_results:
            shortest_alg = min(valid_results, key=lambda x: valid_results[x]["length"])
            longest_alg = max(valid_results, key=lambda x: valid_results[x]["length"])
            
            print(f"最短路径: {shortest_alg} ({valid_results[shortest_alg]['length']:.2f})")
            print(f"最长路径: {longest_alg} ({valid_results[longest_alg]['length']:.2f})")
            print(f"路径长度差异: {valid_results[longest_alg]['length'] - valid_results[shortest_alg]['length']:.2f}")
            
            # 检查路径是否相同
            paths = [tuple(res["path"]) for res in valid_results.values()]
            if len(set(paths)) == 1:
                print("所有算法找到的路径相同")
            else:
                print("不同算法找到的路径不同")
        else:
            print("没有算法成功规划路径")
        
        print(f"\n测试完成！")
        
    except Exception as e:
        print(f"错误：{str(e)}")
        print("\n提示：")
        print("1. 请确保地图文件存在于正确的路径")
        print("2. 您可以使用map_conversion.py生成测试地图文件")
        print("3. 或者修改测试代码中的map_file_path变量指向您的地图文件")
