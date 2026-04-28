# 阿里云服务器固定ip实现域名动态解析到家庭宽带

## 目标

动态公网 IP 自动更新（DDNS，家庭宽带 / 无固定公网 IP 场景）动态公网 IP 自动更新（DDNS，家庭宽带 / 无固定公网 IP 场景）


## 思路

1. 家庭宽带定时和云服务器通信
2. 云服务器获取到家庭宽带的ip后，更新域名解析


## 已知条件

阿里云官方提供了完整的域名解析 OpenAPI 能力，对应产品为云解析 DNS（Alibaba Cloud DNS），完全支持通过 API 调用实现域名解析记录的自动修改、IP 自动切换

## 验证与部署步骤

### 1. 云服务器端（Server）配置

为了方便线上环境部署，我们提供了**传统 Python 环境**和**Docker 容器化**两种运行方式（推荐使用 Docker）。

**配置阿里云密钥与域名（必做）：**
1. 进入 `server` 目录，复制并修改环境配置文件。
   ```bash
   cd server
   cp .env.example .env
   ```
   > 打开 `.env` 文件，正确填写您的 `ALIBABA_CLOUD_ACCESS_KEY_ID`、`ALIBABA_CLOUD_ACCESS_KEY_SECRET`，以及需要解析的 `DOMAIN_NAME`（如 example.com）和主机记录 `RR`（如 ddns）。**请确保 RAM 用户拥有 `AliyunDNSFullAccess` 权限。**

#### 方式 A：Docker 容器化部署（线上推荐）
确保您的服务器已安装 Docker 和 Docker Compose。退回项目根目录，直接一键启动：
```bash
cd ..
docker-compose up -d
```
*服务将在后台自动构建镜像并运行，默认映射宿主机的 `5000` 端口。如需查看运行日志可使用 `docker-compose logs -f`。*

#### 方式 B：传统 Python 环境部署
1. **安装依赖**：在 `server` 目录中安装所需依赖包。
   ```bash
   pip install -r requirements.txt
   ```
   *(推荐使用虚拟环境 `.venv` 运行本服务)*
2. **启动服务端**：
   ```bash
   python server.py
   ```
   *服务默认会在 `5000` 端口监听请求。注意需要在云服务器的安全组（防火墙）中放行对应端口。*

### 2. 家庭宽带端（Client）配置
客户端脚本极其轻量，仅需 `curl` 即可，无需保存密钥。
1. **修改脚本**：打开 `client` 目录下的对应系统脚本：
   - Linux / macOS / 路由器（OpenWrt等）：`client.sh`
   - Windows 电脑 / NAS：`client.bat`
2. **填写服务器地址**：将其中的 `YOUR_SERVER_IP` 替换为上面云服务器的公网 IP 或绑定的域名。
3. **设置更新频率**：脚本内已默认包含无限循环，通过变量 `INTERVAL` 控制间隔（默认 300 秒，即 5 分钟更新一次）。您可以根据需要直接修改脚本内的该变量。
4. **运行与守护进程设置（推荐）**：
   单纯运行脚本会产生容易被误关的命令行窗口，且电脑重启后不会自动运行。为保证最高稳定性，请按以下系统配置守护运行：

   - **Windows**：
     打开 `client` 目录下的 `run_hidden.vbs` 文件，将其中的代码修改为您的 `client.bat` 实际绝对路径。然后**直接双击运行该 `.vbs` 文件**，程序将在后台完全隐藏运行。
     *(提示：若要实现开机自启，只需为 `run_hidden.vbs` 创建一个快捷方式，并按 `Win+R` 输入 `shell:startup` 打开启动文件夹，将快捷方式扔进去即可。)*

   - **Linux (Systemd)**：
     借助我们提供的 `dydns.service` 模板，可实现开机自启与崩溃后自动重启：
     1. 打开 `client/dydns.service`，将其中的 `ExecStart` 路径替换为 `client.sh` 的绝对路径。
     2. 将其放入系统服务目录：`sudo cp client/dydns.service /etc/systemd/system/`
     3. 启动并设置开机自启：
        ```bash
        sudo systemctl daemon-reload
        sudo systemctl enable dydns
        sudo systemctl start dydns
        ```

5. **验证结果**：观察服务端 `server.py` 的控制台日志，会看到客户端的定时心跳请求；登录 [阿里云云解析 DNS 控制台](https://dns.console.aliyun.com/) 即可确认指定的域名记录已实时更新为您当前的公网 IP。

---

## License

This project is licensed under the [MIT License](LICENSE).