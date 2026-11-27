#!/usr/bin/env bash
set -euo pipefail

echo "=== 安装 Python 依赖 (requirements.txt) ==="
python3 -m pip install --user --no-cache-dir -r requirements.txt

echo "=== 工具链与中文字体版本检查 ==="
java -version
mvn -v | head -n 1
python3 --version
soffice --version
pandoc --version | head -n 1
fc-match SimSun
fc-match SimHei

echo ""
echo "基础开发环境就绪！请运行以下命令检查各中间件服务连通性："
echo "  bash .devcontainer/check-services.sh"
