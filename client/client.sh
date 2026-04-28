#!/bin/bash

# ==============================================================================
# DyDNS 客户端脚本 (Linux/macOS/OpenWrt)
# 
# 使用方法:
# 1. 将 YOUR_SERVER_IP 替换为你的云服务器公网 IP 或域名。
# 2. 将 INTERVAL 替换为你想要的更新间隔（秒），默认 300 秒（5分钟）。
# 3. 将 YOUR_SECRET_TOKEN 替换为你在服务器 .env 中设置的 DDNS_TOKEN。
# 4. 赋予脚本执行权限: chmod +x client.sh
# 5. 在后台保持运行该脚本: nohup ./client.sh > /var/log/dydns.log 2>&1 &
# ==============================================================================

SERVER_URL="http://ddns.aifuns.fun/update?token=my_secure_token_123"
INTERVAL=300

while true; do
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] 正在请求更新 DDNS..."
    curl -s -X GET "$SERVER_URL"
    echo ""
    sleep $INTERVAL
done
