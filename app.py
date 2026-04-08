from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os

app = Flask(__name__)
CORS(app)

_graph_data = None

def load_graph_data():
    global _graph_data
    if _graph_data is not None:
        return _graph_data
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, 'data')
    
    with open(os.path.join(data_dir, 'nodes.json'), 'r', encoding='utf-8') as f:
        nodes = json.load(f)
    
    with open(os.path.join(data_dir, 'links.json'), 'r', encoding='utf-8') as f:
        links = json.load(f)
    
    node_map = {node['id']: node for node in nodes}
    
    _graph_data = {
        'nodes': nodes,
        'links': links,
        'node_map': node_map
    }
    
    print(f"数据加载完成：{len(nodes)} 个节点，{len(links)} 条关系")
    return _graph_data

with app.app_context():
    load_graph_data()

def find_node_by_name(name, graph_data):
    nodes = graph_data['nodes']
    for node in nodes:
        if node['name'] == name:
            return node
    for node in nodes:
        if name in node['name'] or node['name'] in name:
            return node
    for node in nodes:
        if name in node.get('desc', ''):
            return node
    return None

@app.route('/', methods=['GET'])
def health_check():
    graph_data = load_graph_data()
    return jsonify({
        "status": "OK",
        "nodes_count": len(graph_data['nodes']),
        "links_count": len(graph_data['links'])
    })

@app.route('/api/query-disease', methods=['POST'])
def query_disease():
    data = request.json or {}
    disease_name = data.get('diseaseName', '').strip()
    
    if not disease_name:
        return jsonify({"error": "请提供病害名称"}), 400
    
    graph_data = load_graph_data()
    disease_node = find_node_by_name(disease_name, graph_data)
    
    if not disease_node:
        return jsonify({
            "error": f"未找到病害 '{disease_name}'",
            "available": ["开裂", "空鼓", "剥落"]
        }), 404
    
    disease_id = disease_node['id']
    result = {
        "disease": disease_node,
        "risk_levels": []
    }
    
    for link in graph_data['links']:
        if link['from'] == disease_id and '包含' in link.get('relation', ''):
            risk_node = graph_data['node_map'].get(link['to'])
            if risk_node:
                risk_info = {
                    "level": risk_node['name'],
                    "desc": risk_node.get('desc', ''),
                    "insurance": [],
                    "scripts": []
                }
                
                for rl in graph_data['links']:
                    if rl['from'] == risk_node['id'] and '关联' in rl.get('relation', ''):
                        target_node = graph_data['node_map'].get(rl['to'])
                        if not target_node:
                            continue
                        
                        if '保险定价' in target_node['name']:
                            for sl in graph_data['links']:
                                if sl['from'] == target_node['id']:
                                    rule_node = graph_data['node_map'].get(sl['to'])
                                    if rule_node:
                                        risk_info['insurance'].append({
                                            "name": rule_node['name'],
                                            "desc": rule_node.get('desc', '')
                                        })
                        
                        elif '营销话术' in target_node['name']:
                            for sl in graph_data['links']:
                                if sl['from'] == target_node['id']:
                                    script_node = graph_data['node_map'].get(sl['to'])
                                    if script_node:
                                        risk_info['scripts'].append({
                                            "content": script_node['name']
                                        })
                
                result['risk_levels'].append(risk_info)
    
    return jsonify(result)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)