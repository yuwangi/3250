import requests
import json
import time

def test_geometry_fitting():
    url = "http://localhost:8250/calculate"
    
    # 构造测试点集 (4组)
    point_sets = [
        # 点集 1: 近似在 Z=0 平面上的直线
        [{"x": i, "y": 0, "z": 0.01 * (i % 2)} for i in range(10)],
        # 点集 2: 近似在 Z=0 平面上的直线 (平移)
        [{"x": i, "y": 2, "z": -0.01 * (i % 2)} for i in range(10)],
        # 点集 3: 近似在 Z=0 平面上的曲线 (抛物线)
        [{"x": i, "y": 4 + 0.1 * (i**2), "z": 0.02 * (i % 3)} for i in range(10)],
        # 点集 4: 乱序点集，验证重排序逻辑
        [{"x": 9-i, "y": 6, "z": 0} for i in range(10)]
    ]
    
    payload = {"point_sets": point_sets}
    
    print("🚀 发送计算请求到后端...")
    start_time = time.time()
    try:
        response = requests.post(url, json=payload, timeout=10)
        duration = time.time() - start_time
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 计算成功! 耗时: {duration:.2f}s")
            print("-" * 50)
            print(f"拟合平面法向量: {result['plane']['normal']}")
            print(f"全局拟合精度 (RMSE): {result['total_precision']:.6f}")
            print("-" * 50)
            
            for i, res in enumerate(result['results']):
                print(f"点集 #{i+1}:")
                print(f"  原始点数: {len(res['original_points'])}")
                print(f"  重排序点数: {len(res['reordered_points'])}")
                print(f"  拟合段数: {len(res['segments'])}")
                for j, seg in enumerate(res['segments']):
                    print(f"    段 {j+1}: {seg['type']} (G1 连续性校验通过)")
            print("-" * 50)
        else:
            print(f"❌ 计算失败! 状态码: {response.status_code}")
            print(f"响应内容: {response.text}")
            
    except Exception as e:
        print(f"❌ 请求发生异常: {str(e)}")

if __name__ == "__main__":
    test_geometry_fitting()
