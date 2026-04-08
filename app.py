from flask import Flask, request, jsonify
import json
import os
from flask_cors import CORS  # 只加这一行

app = Flask(__name__)
CORS(app)  # 只加这一行

# 加载知识图谱数据
def load_graph_data():
    try:
        # 获取当前文件目录
        base_path = os.path.dirname(os.path.abspath(__file__))
        nodes_path = os.path.join(base_path, 'data', 'nodes.json')
        links_path = os.path.join(base_path, 'data', 'links.json')

        # 读取节点和关系
        with open(nodes_path, 'r', encoding='utf-8') as f:
            nodes = json.load(f)
        with open(links_path, 'r', encoding='utf-8') as f:
            links = json.load(f)

        return nodes, links
    except Exception as e:
        return [], []

# 查询病害图谱接口
@app.route('/query', methods=['POST'])
def query_disease():
    try:
        data = request.get_json()
        disease_name = data.get('diseaseName', '')

        nodes, links = load_graph_data()
        result_nodes = []
        result_links = []

        # 找到病害节点
        disease_node = None
        for node in nodes:
            if node.get('name') == disease_name:
                disease_node = node
                break

        if not disease_node:
            return jsonify({"error": "未找到该病害"}), 404

        # 收集相关节点和关系
        related_ids = {disease_node['id']}
        for link in links:
            if link['from'] == disease_node['id']:
                related_ids.add(link['to'])
                result_links.append(link)
            elif link['to'] == disease_node['id']:
                related_ids.add(link['from'])
                result_links.append(link)

        for node in nodes:
            if node['id'] in related_ids:
                result_nodes.append(node)

        return jsonify({
            "nodes": result_nodes,
            "links": result_links
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# 测试接口
@app.route('/')
def index():
    return "NRD 图谱 API 服务已启动！"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
