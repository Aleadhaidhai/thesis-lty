#!/usr/bin/env bash
# 检查 Docker Compose 中间件服务健康状态（不使用 set -e，确保逐项汇总结果）

FAILED=0

check_item() {
  local name="$1"
  shift
  if "$@" >/dev/null 2>&1; then
    echo "✅ ${name} 就绪"
  else
    echo "❌ ${name} 未就绪（可能仍在初始化中，请稍候或执行 docker compose logs 查看日志）"
    FAILED=1
  fi
}

echo "=== 中间件服务连通性自检 ==="
check_item "MySQL 8.4 (mysql:3306)" mysqladmin ping -h mysql -uroot -p"${MYSQL_ROOT_PASSWORD:-campus_dev_123}"
check_item "Redis 7.4 (redis:6379)" redis-cli -h redis ping
check_item "Kafka 3.8 (kafka:9092)" nc -z kafka 9092
check_item "TDengine 3.3 (tdengine:6041)" curl -sf -u root:taosdata -d "show databases;" http://tdengine:6041/rest/sql
check_item "Elasticsearch 8 (elasticsearch:9200)" curl -sf http://elasticsearch:9200
check_item "Neo4j 5 (neo4j:7474)" curl -sf http://neo4j:7474

echo ""
if [ "${FAILED}" -eq 0 ]; then
  echo "🎉 全部 6 个核心中间件已健康运行。"
else
  echo "⚠️ 部分服务尚未就绪，可等待 20–30 秒后重试本脚本，或执行 docker ps / docker compose logs <服务名> 排查。"
fi

exit "${FAILED}"
