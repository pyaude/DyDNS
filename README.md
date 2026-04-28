# 🚀 DyDNS (Dynamic DNS)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/docker-ready-green.svg)](https://www.docker.com/)

**DyDNS** 是一款轻量级、高安全性的动态域名解析 (DDNS) 解决方案。专为拥有阿里云域名，但**家庭宽带无固定公网 IP** 的场景设计。

它通过在具有固定公网 IP 的云服务器上部署一个轻量级 API 网关，接收内网客户端的定时心跳请求，并自动调用阿里云 OpenAPI 实时更新域名解析记录。

---

## ✨ 核心特性

- **☁️ 云原生与容器化**：原生支持 Docker 与 Docker Compose，一键无感启动。
- **🔐 增强级安全认证**：内置自定义 Token 鉴权机制，防止接口被恶意扫描与未授权修改。
- **🤖 全自动 CI/CD**：内置标准 GitHub Actions 工作流，支持零手动配置的持续集成与部署。
- **🌐 极简跨平台客户端**：仅需 `curl`，无重度依赖。提供 Linux/macOS/OpenWrt 及 Windows 专属脚本。
- **🛡️ 进程守护**：内置 Windows 隐藏运行脚本 (`.vbs`) 与 Linux Systemd (`.service`) 服务模板。
- **📈 可视化状态面板**：自带简约现代的 Web 面板，实时掌握宽带最新 IP 与设备通讯状态。

---

## 🏗️ 工作原理

```text
[家庭宽带/NAS] --- (每 5 分钟发送携带 Token 的 HTTP 请求) ---> [云服务器服务端]
                                                                  |
                                                                  v (校验 Token)
                                                        [阿里云 DNS OpenAPI] ---> 更新域名解析
```

---

## 🚀 快速开始

### 1. 服务端配置 (Server)

我们提供两种线上部署方式，强烈建议使用 **Docker** 或 **GitHub Actions**。

#### 前置准备（获取阿里云密钥）
> **🚨 强烈安全建议**：请勿使用阿里云主账号！请在阿里云控制台创建一个 **RAM 子用户**，并仅授予 `AliyunDNSFullAccess` 权限。

#### 方式 A：Docker 容器化部署（线上推荐）

确保服务器已安装 `Docker` 和 `Docker Compose`。

1. 克隆项目并进入 `server` 目录，复制环境配置模板：
   ```bash
   cp server/.env.example server/.env
   ```
2. 编辑 `server/.env`，填写你的阿里云配置和安全 Token：
   ```env
   ALIBABA_CLOUD_ACCESS_KEY_ID=your_ram_access_key
   ALIBABA_CLOUD_ACCESS_KEY_SECRET=your_ram_secret
   DOMAIN_NAME=example.com       # 主域名
   RR=ddns                       # 二级域名前缀 (最终解析为 ddns.example.com)
   PORT=5678                     # 运行端口
   DDNS_TOKEN=my_secure_token    # 自定义安全密钥（防止恶意修改）
   ```
3. 返回项目根目录，一键拉起服务：
   ```bash
   docker-compose up -d
   ```
   *服务将在后台运行，默认映射宿主机 `5678` 端口，请确保云服务器安全组已放行该端口。*

#### 方式 B：GitHub Actions 持续部署（全自动化）

如果你通过 GitHub 托管代码，本项目已配置了基于 SSH 的免密自动部署。
前往仓库的 `Settings` -> `Secrets and variables` -> `Actions`，添加以下 **Repository Secrets**：

- `SSH_HOST`: 云服务器公网 IP
- `SSH_PORT`: SSH 端口 (通常为 22)
- `SSH_USER`: SSH 用户名 (如 root)
- `SSH_PRIVATE_KEY`: 对应的 SSH 私钥
- `ALIBABA_CLOUD_ACCESS_KEY_ID`: 阿里云 RAM AccessKey ID
- `ALIBABA_CLOUD_ACCESS_KEY_SECRET`: 阿里云 RAM AccessKey Secret
- `DOMAIN_NAME`: 主域名 (如 `example.com`)
- `RR`: 解析前缀 (如 `ddns`)
- `DDNS_TOKEN`: 自定义的接口安全校验 Token

配置完成后，此后的每一次代码提交都将自动推送到服务器并重启 Docker 容器，**实现 100% 零手动配置**。

#### 方式 C：传统 Python 部署

```bash
cd server
pip install -r requirements.txt
python server.py
```

---

### 2. 客户端配置 (Client)

客户端脚本无需安装环境，只需保持定时运行即可。

1. **修改脚本**：打开 `client` 目录下的对应系统脚本：
   - **Linux / macOS / 路由器 (OpenWrt)**：`client.sh`
   - **Windows 电脑 / NAS**：`client.bat`
2. **填写服务端地址**：将脚本中的 `SERVER_URL` 替换为你服务端的实际地址，并带上你配置的 Token：
   ```bash
   SERVER_URL="http://你的云服务器IP:5678/update?token=你设置的DDNS_TOKEN"
   ```

#### 💡 推荐：设置守护进程 (后台运行)

- **Windows 用户**：
  打开 `client/run_hidden.vbs`，将其中的路径改为你本地 `client.bat` 的绝对路径。双击该 `.vbs` 文件，脚本将完全在后台静默运行。
  *(提示：将该 vbs 快捷方式放入 `shell:startup` 文件夹可实现开机自启)*

- **Linux 用户 (Systemd)**：
  打开 `client/dydns.service`，将 `ExecStart` 路径修改为 `client.sh` 的绝对路径。
  ```bash
  sudo cp client/dydns.service /etc/systemd/system/
  sudo systemctl daemon-reload
  sudo systemctl enable dydns
  sudo systemctl start dydns
  ```

---

## 📊 状态监控面板

部署成功后，你可以在浏览器中直接访问服务端的根路径 (如 `http://你的云服务器IP:5678/`)。
DyDNS 内置了一个优雅的 Web 状态面板，可让你实时查看当前绑定的客户端公网 IP 及最后一次心跳通讯时间，页面会自动刷新。

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 协议开源。欢迎提交 Issue 和 Pull Request！