@echo off
chcp 65001 >nul
setlocal

REM ==============================================================================
REM DyDNS 客户端脚本 (Windows)
REM 
REM 使用方法:
REM 1. 将 YOUR_SERVER_IP 替换为你的云服务器公网 IP 或域名。
REM 2. 将 INTERVAL 替换为你想要的更新间隔（秒），默认 300 秒（5分钟）。
REM 3. 将 YOUR_SECRET_TOKEN 替换为你在服务器 .env 中设置的 DDNS_TOKEN。
REM 4. 双击运行本脚本，并保持黑色命令行窗口不要关闭即可。
REM ==============================================================================

set "SERVER_URL=http://ddns.aifuns.fun/update?token=my_secure_token_123"
set "INTERVAL=300"

:LOOP
echo [%date% %time%] 正在请求更新 DDNS...
curl -s -X GET "%SERVER_URL%"
echo.
timeout /t %INTERVAL% >nul
goto LOOP

endlocal
