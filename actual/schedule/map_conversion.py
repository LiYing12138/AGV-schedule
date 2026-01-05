import json
import os
import uuid
from typing import Dict, List, Any, Tuple


class MapConversion:
    def __init__(self):
        self.smap_data: Dict = {}
        self.map_name: str = ""
        self.map_version: str = ""

    def smap_to_txt_format(self, smap_file_path: str, txt_output_path: str = None) -> str:
        """
        将SMAP文件转换为TXT格式，专注于高级节点和高级曲线
        :param smap_file_path: SMAP文件路径
        :param txt_output_path: 输出TXT文件路径
        :return: 生成的TXT文件路径
        """
        try:
            # 加载SMAP文件
            with open(smap_file_path, 'r', encoding='utf-8') as f:
                self.smap_data = json.load(f)

            # 提取地图信息
            if 'header' in self.smap_data:
                header = self.smap_data['header']
                self.map_name = header.get('mapName', f"map_{uuid.uuid4().hex[:8]}")
                self.map_version = header.get('version', '1.0.0')

            # 转换高级节点
            nodes = self._convert_advanced_points()
            
            # 转换高级曲线
            curves = self._convert_advanced_curves()

            # 生成TXT内容
            txt_content = self._generate_txt_content(nodes, curves)

            # 生成输出文件路径
            if not txt_output_path:
                output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps")
                txt_output_path = os.path.join(output_dir, f"{self.map_name}_{self.map_version}.txt")

            # 保存TXT文件
            with open(txt_output_path, 'w', encoding='utf-8') as f:
                f.write(txt_content)

            return txt_output_path

        except Exception as e:
            raise Exception(f"转换SMAP文件为TXT失败: {str(e)}")

    def txt_to_smap_format(self, txt_file_path: str, output_file_path: str = None) -> str:
        """
        将TXT文件转换回SMAP文件格式
        :param txt_file_path: TXT文件路径
        :param output_file_path: 输出SMAP文件路径
        :return: 生成的SMAP文件路径
        """
        try:
            # 读取TXT文件
            with open(txt_file_path, 'r', encoding='utf-8') as f:
                txt_content = f.read()

            # 解析TXT内容
            map_info, nodes, curves = self._parse_txt_content(txt_content)

            # 如果没有原始SMAP数据，创建一个新的基本结构
            if not self.smap_data:
                self.smap_data = self._create_basic_smap_structure()

            # 更新地图信息
            self.map_name = map_info.get('name', self.map_name or f"map_{uuid.uuid4().hex[:8]}")
            self.map_version = map_info.get('version', self.map_version or '1.0.0')
            
            if 'header' not in self.smap_data:
                self.smap_data['header'] = {}
            
            self.smap_data['header']['mapName'] = self.map_name
            self.smap_data['header']['version'] = self.map_version

            # 转换高级节点
            self.smap_data['advancedPointList'] = self._convert_nodes_to_advanced_points(nodes)

            # 转换高级曲线
            self.smap_data['advancedCurveList'] = self._convert_curves_to_advanced_curves(curves)

            # 生成输出文件路径
            if not output_file_path:
                output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps")
                output_file_path = os.path.join(output_dir, f"{self.map_name}_{self.map_version}.smap")

            # 保存SMAP文件
            with open(output_file_path, 'w', encoding='utf-8') as f:
                json.dump(self.smap_data, f, ensure_ascii=False, indent=2)

            return output_file_path

        except Exception as e:
            raise Exception(f"转换TXT文件为SMAP失败: {str(e)}")

    def _generate_txt_content(self, nodes: List[Dict], curves: List[Dict]) -> str:
        """
        生成TXT格式内容
        :param nodes: 节点列表
        :param curves: 曲线列表
        :return: TXT格式内容
        """
        lines = []

        # 地图信息部分
        lines.append("# MAP INFO")
        lines.append(f"name: {self.map_name}")
        lines.append(f"version: {self.map_version}")
        lines.append("")

        # 节点部分
        lines.append("# ADVANCED NODES")
        lines.append("id,name,type,x,y,direction,properties")
        for node in nodes:
            props = ";".join([f"{p['key']}:{p['type']}:{p['value']}" for p in node['properties']])
            line = f"{node['id']},{node['name']},{node['type']},{node['position']['x']},{node['position']['y']},{node['direction']},{props}"
            lines.append(line)
        lines.append("")

        # 曲线部分
        lines.append("# ADVANCED CURVES")
        lines.append("id,name,type,start_x,start_y,end_x,end_y,properties")
        for curve in curves:
            props = ";".join([f"{p['key']}:{p['type']}:{p['value']}" for p in curve['properties']])
            line = f"{curve['id']},{curve['name']},{curve['type']},{curve['start_point']['x']},{curve['start_point']['y']},{curve['end_point']['x']},{curve['end_point']['y']},{props}"
            lines.append(line)

        return "\n".join(lines)

    def _parse_txt_content(self, txt_content: str) -> Tuple[Dict, List[Dict], List[Dict]]:
        """
        解析TXT格式内容
        :param txt_content: TXT格式内容
        :return: 地图信息、节点列表、曲线列表
        """
        map_info = {}
        nodes = []
        curves = []

        lines = txt_content.strip().split("\n")
        current_section = None

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # 识别章节
            if line.startswith("#"):
                section = line[1:].strip().lower()
                if "map info" in section:
                    current_section = "map_info"
                elif "advanced nodes" in section:
                    current_section = "nodes"
                    header_skipped = False
                elif "advanced curves" in section:
                    current_section = "curves"
                    header_skipped = False
                continue

            # 处理内容行
            if current_section == "map_info":
                if ":" in line:
                    key, value = line.split(":", 1)
                    map_info[key.strip()] = value.strip()
            elif current_section == "nodes":
                if not header_skipped:
                    header_skipped = True
                    continue
                fields = line.split(",")
                if len(fields) >= 7:
                    node_id = int(fields[0])
                    name = fields[1]
                    node_type = fields[2]
                    x = float(fields[3])
                    y = float(fields[4])
                    direction = float(fields[5])
                    props_str = fields[6]

                    # 解析属性
                    properties = []
                    if props_str:
                        for prop in props_str.split(";"):
                            prop_parts = prop.split(":", 2)
                            if len(prop_parts) == 3:
                                properties.append({
                                    "key": prop_parts[0],
                                    "type": prop_parts[1],
                                    "value": float(prop_parts[2])
                                })

                    nodes.append({
                        "id": node_id,
                        "name": name,
                        "type": node_type,
                        "position": {"x": x, "y": y},
                        "direction": direction,
                        "properties": properties
                    })
            elif current_section == "curves":
                if not header_skipped:
                    header_skipped = True
                    continue
                fields = line.split(",")
                if len(fields) >= 8:
                    curve_id = int(fields[0])
                    name = fields[1]
                    curve_type = fields[2]
                    start_x = float(fields[3])
                    start_y = float(fields[4])
                    end_x = float(fields[5])
                    end_y = float(fields[6])
                    props_str = fields[7]

                    # 解析属性
                    properties = []
                    if props_str:
                        for prop in props_str.split(";"):
                            prop_parts = prop.split(":", 2)
                            if len(prop_parts) == 3:
                                properties.append({
                                    "key": prop_parts[0],
                                    "type": prop_parts[1],
                                    "value": float(prop_parts[2])
                                })

                    curves.append({
                        "id": curve_id,
                        "name": name,
                        "type": curve_type,
                        "start_point": {"x": start_x, "y": start_y},
                        "end_point": {"x": end_x, "y": end_y},
                        "properties": properties
                    })

        return map_info, nodes, curves

    def _convert_advanced_points(self) -> List[Dict]:
        """
        转换高级节点为自定义格式
        """
        nodes = []
        advanced_points = self.smap_data.get('advancedPointList', [])

        for i, point in enumerate(advanced_points):
            node = {
                "id": i + 1,  # 自定义ID
                "original_id": str(i),  # 原始索引
                "name": point.get('instanceName', f"Node_{i + 1}"),
                "type": point.get('className', 'Unknown'),
                "position": {
                    "x": 0,
                    "y": 0
                },
                "direction": point.get('dir', 0),
                "properties": []
            }

            # 获取坐标
            if 'pos' in point and isinstance(point['pos'], dict):
                node['position']['x'] = point['pos'].get('x', 0)
                node['position']['y'] = point['pos'].get('y', 0)
            elif 'x' in point and 'y' in point:
                node['position']['x'] = point['x']
                node['position']['y'] = point['y']

            # 获取属性
            if 'property' in point and isinstance(point['property'], list):
                for prop in point['property']:
                    property_item = {
                        "key": prop.get('key', ''),
                        "type": prop.get('type', ''),
                        "value": prop.get('doubleValue', 0.0)
                    }
                    node['properties'].append(property_item)

            nodes.append(node)

        return nodes

    def _convert_advanced_curves(self) -> List[Dict]:
        """
        转换高级曲线为自定义格式
        """
        curves = []
        advanced_curves = self.smap_data.get('advancedCurveList', [])

        for i, curve in enumerate(advanced_curves):
            curve_item = {
                "id": i + 1,  # 自定义ID
                "original_id": str(i),  # 原始索引
                "name": curve.get('instanceName', f"Curve_{i + 1}"),
                "type": curve.get('className', 'Unknown'),
                "start_point": {
                    "x": 0,
                    "y": 0
                },
                "end_point": {
                    "x": 0,
                    "y": 0
                },
                "properties": []
            }

            # 获取起点坐标
            if 'startPos' in curve:
                if 'pos' in curve['startPos'] and isinstance(curve['startPos']['pos'], dict):
                    curve_item['start_point']['x'] = curve['startPos']['pos'].get('x', 0)
                    curve_item['start_point']['y'] = curve['startPos']['pos'].get('y', 0)
                else:
                    curve_item['start_point']['x'] = curve['startPos'].get('x', 0)
                    curve_item['start_point']['y'] = curve['startPos'].get('y', 0)

            # 获取终点坐标
            if 'endPos' in curve:
                if 'pos' in curve['endPos'] and isinstance(curve['endPos']['pos'], dict):
                    curve_item['end_point']['x'] = curve['endPos']['pos'].get('x', 0)
                    curve_item['end_point']['y'] = curve['endPos']['pos'].get('y', 0)
                else:
                    curve_item['end_point']['x'] = curve['endPos'].get('x', 0)
                    curve_item['end_point']['y'] = curve['endPos'].get('y', 0)

            # 获取属性
            if 'property' in curve and isinstance(curve['property'], list):
                for prop in curve['property']:
                    property_item = {
                        "key": prop.get('key', ''),
                        "type": prop.get('type', ''),
                        "value": prop.get('doubleValue', 0.0)
                    }
                    curve_item['properties'].append(property_item)

            curves.append(curve_item)

        return curves

    def _convert_nodes_to_advanced_points(self, custom_nodes: List[Dict]) -> List[Dict]:
        """
        将自定义节点转换为高级节点格式
        """
        advanced_points = []

        for node in custom_nodes:
            advanced_point = {
                "className": node.get('type', 'Unknown'),
                "instanceName": node.get('name', ''),
                "pos": {
                    "x": node['position'].get('x', 0),
                    "y": node['position'].get('y', 0)
                },
                "dir": node.get('direction', 0),
                "property": []
            }

            # 转换属性
            if 'properties' in node and isinstance(node['properties'], list):
                for prop in node['properties']:
                    advanced_point['property'].append({
                        "key": prop.get('key', ''),
                        "type": prop.get('type', ''),
                        "doubleValue": prop.get('value', 0.0)
                    })

            advanced_points.append(advanced_point)

        return advanced_points

    def _convert_curves_to_advanced_curves(self, custom_curves: List[Dict]) -> List[Dict]:
        """
        将自定义曲线转换为高级曲线格式
        """
        advanced_curves = []

        for curve in custom_curves:
            advanced_curve = {
                "className": curve.get('type', 'Unknown'),
                "instanceName": curve.get('name', ''),
                "startPos": {
                    "pos": {
                        "x": curve['start_point'].get('x', 0),
                        "y": curve['start_point'].get('y', 0)
                    }
                },
                "endPos": {
                    "pos": {
                        "x": curve['end_point'].get('x', 0),
                        "y": curve['end_point'].get('y', 0)
                    }
                },
                "property": []
            }

            # 转换属性
            if 'properties' in curve and isinstance(curve['properties'], list):
                for prop in curve['properties']:
                    advanced_curve['property'].append({
                        "key": prop.get('key', ''),
                        "type": prop.get('type', ''),
                        "doubleValue": prop.get('value', 0.0)
                    })

            advanced_curves.append(advanced_curve)

        return advanced_curves

    def _create_basic_smap_structure(self) -> Dict:
        """
        创建基本的SMAP文件结构
        """
        return {
            "header": {
                "mapType": "custom",
                "mapName": self.map_name or f"map_{uuid.uuid4().hex[:8]}",
                "minPos": {"x": 0, "y": 0},
                "maxPos": {"x": 1000, "y": 1000},
                "resolution": 0.05,
                "version": self.map_version or "1.0.0"
            },
            "normalPosList": [],
            "advancedPointList": [],
            "advancedLineList": [],
            "advancedCurveList": []
        }

    def get_map_info(self) -> Dict:
        """
        获取当前地图的信息
        """
        return {
            "name": self.map_name,
            "version": self.map_version
        }

    def update_map_version(self, new_version: str) -> str:
        """
        更新地图版本
        """
        self.map_version = new_version
        if self.smap_data and 'header' in self.smap_data:
            self.smap_data['header']['version'] = new_version
        return self.map_version

if __name__ == "__main__":
    # 测试SMAP与TXT格式的双向转换
    converter = MapConversion()
    
    # 使用示例SMAP文件
    smap_file_path = r"E:\\PycharmProjects\\AGV_node\\test\\downloaded_20251120190243732.smap"
    
    if os.path.exists(smap_file_path):
        try:
            # 测试SMAP到TXT格式的转换
            print("正在将SMAP文件转换为TXT格式...")
            txt_file = converter.smap_to_txt_format(smap_file_path)
            print(f"转换成功！TXT文件: {txt_file}")
            
            # 显示TXT文件前10行内容
            print("\nTXT文件前10行内容:")
            with open(txt_file, 'r', encoding='utf-8') as f:
                for i, line in enumerate(f):
                    if i >= 10:
                        break
                    print(line.rstrip())
            
            # 测试修改TXT文件（模拟前端修改）
            print("\n正在模拟前端修改TXT文件...")
            with open(txt_file, 'r', encoding='utf-8') as f:
                txt_content = f.read()
            
            # # 修改地图版本和第一个节点
            # from packaging.version import Version
            # old_version = Version(converter.map_version)
            # new_version = f"{old_version.major}.{old_version.minor}.{old_version.micro + 1}"
            
            # # 更新文件内容中的版本号
            # txt_content = txt_content.replace(f"version: {old_version}", f"version: {new_version}")
            # # 修改第一个节点
            # txt_content = txt_content.replace("1,LM1,LocationMark,-2,1,-3.141592653589793,", "1,修改后的起点,LocationMark,-10,1,-3.141592653589793,")
            
            # # 保存修改后的TXT文件（使用统一的新版本号命名）
            # output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps")
            # updated_txt_file = os.path.join(output_dir, f"{converter.map_name}_{new_version}.txt")
            # with open(updated_txt_file, 'w', encoding='utf-8') as f:
            #     f.write(txt_content)
            # print(f"修改后的TXT文件: {updated_txt_file}")
            # print(f"新版本号: {new_version}")
            
            # # 测试TXT到SMAP的转换
            # print("\n正在将修改后的TXT文件转换回SMAP文件...")
            # output_file = converter.txt_to_smap_format(updated_txt_file)
            # print(f"转换成功！输出SMAP文件: {output_file}")
            # print(f"新地图版本: {converter.get_map_info()['version']}")
            
        except Exception as e:
            print(f"转换过程中出错: {str(e)}")
    else:
        print(f"示例SMAP文件不存在: {smap_file_path}")
