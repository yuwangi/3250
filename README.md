# 高精度几何拟合平台 (High-Precision Geometry Fitting)

本项目是一个专门用于 3D 点集平面拟合、重排序及切向连续线弧重建的几何计算平台。采用 FastAPI 作为核心引擎，提供高性能的 RESTful API 接口。

## 🛠 技术栈
- **Backend API**: FastAPI (Python 3.11) + NumPy + SciPy
- **Container**: Docker + Docker Compose

## 🚀 启动指南 (How to Run)
1. 确保 Docker Desktop 已启动。
2. 在项目根目录执行：
   ```bash
   docker compose up --build
   ```
3. 等待容器启动完成。

- **Backend API**: [http://localhost:8250](http://localhost:8250) (端口 8250)
- **API 文档 (Swagger)**: [http://localhost:8250/docs](http://localhost:8250/docs)

## 🧪 核心功能验证 (Verification)

本项目提供两种测试方式：

### 方式一：使用 Python 测试脚本 (推荐)
已在根目录准备了 `test_api.py`，可以直接运行：
```bash
python3 test_api.py
```
*(注：需安装 `requests` 库，或直接查看下方 curl 示例)*

### 方式二：使用 Curl 命令行
执行以下命令，验证平面拟合、重排序及线弧段生成逻辑：
```bash
curl -X POST http://localhost:8250/calculate \
  -H "Content-Type: application/json" \
  -d '{
    "point_sets": [
      [{"x": 0, "y": 0, "z": 0}, {"x": 1, "y": 0, "z": 0.1}, {"x": 2, "y": 0, "z": -0.05}],
      [{"x": 0, "y": 1, "z": 0.05}, {"x": 1, "y": 1, "z": -0.02}, {"x": 2, "y": 1, "z": 0.1}],
      [{"x": 0, "y": 2, "z": -0.01}, {"x": 1, "y": 2, "z": 0.05}, {"x": 2, "y": 2, "z": 0.12}],
      [{"x": 0, "y": 3, "z": 0.02}, {"x": 1, "y": 3, "z": 0.08}, {"x": 2, "y": 3, "z": -0.03}]
    ]
  }'
```

## 📐 算法逻辑说明
- **平面拟合**: 使用奇异值分解 (SVD) 在全量点集中提取最佳拟合平面的法向量。
- **重排序**: 采用贪婪最近邻搜索，确保乱序点集能够按照最短路径原则从一端延伸至另一端。
- **切向连续**: 拟合过程引入切向约束，确保分段线弧在连接处的导数一致。
