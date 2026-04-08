from flask import Flask, request, jsonify
# 1. 导入CORS支持
from flask_cors import CORS

app = Flask(__name__)

# 2. 开启跨域支持（解决500错误的核心）
CORS(app)

# 加载你的图谱数据（确保路径正确）
# 注意：Vercel部署时，data文件夹需要在根目录
@app.route('/query', methods=['POST'])
def query_disease():
    try:
        # 获取请求数据
        data = request.get_json()
        disease_name = data.get('diseaseName')
        
        # 这里放你的图谱查询逻辑
        # 示例：直接返回测试数据
        response_data = {
            "status": "success",
            "disease": disease_name,
            "message": f"已查询到 {disease_name} 的知识图谱数据"
        }
        return jsonify(response_data), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Vercel 部署建议：不要开启debug
    app.run(host='0.0.0.0', port=5000)
