import os
from flask import Flask, request, jsonify
from dotenv import load_dotenv

from alibabacloud_alidns20150109.client import Client as Alidns20150109Client
from alibabacloud_tea_openapi import models as open_api_models
from alibabacloud_alidns20150109 import models as alidns_20150109_models
from alibabacloud_tea_util import models as util_models

# 加载 .env 环境变量
load_dotenv()

app = Flask(__name__)

def create_client(access_key_id: str, access_key_secret: str) -> Alidns20150109Client:
    """
    使用 AK&SK 初始化账号 Client
    """
    config = open_api_models.Config(
        access_key_id=access_key_id,
        access_key_secret=access_key_secret
    )
    # Endpoint 请参考 https://api.aliyun.com/product/Alidns
    config.endpoint = f'alidns.cn-hangzhou.aliyuncs.com'
    return Alidns20150109Client(config)

last_client_ip = "尚未获取"
last_update_time = "尚未更新"

@app.route('/', methods=['GET'])
def index():
    from flask import render_template_string
    html_content = """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <meta http-equiv="refresh" content="60">
        <title>DyDNS 状态面板</title>
        <style>
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f7f6; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
            .container { background: white; padding: 40px; border-radius: 12px; box-shadow: 0 10px 15px rgba(0,0,0,0.05); text-align: center; }
            h1 { color: #2c3e50; margin-top: 0; }
            .ip { font-size: 40px; color: #3498db; font-weight: bold; margin: 20px 0; letter-spacing: 2px; }
            .time { color: #7f8c8d; font-size: 14px; }
            .footer { margin-top: 30px; font-size: 12px; color: #bdc3c7; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>DyDNS 状态面板</h1>
            <p style="color: #34495e;">当前家庭宽带 (Client) 公网 IP：</p>
            <div class="ip">{{ ip }}</div>
            <div class="time">最后通讯时间：{{ time }}</div>
            <div class="footer">Powered by DyDNS</div>
        </div>
    </body>
    </html>
    """
    return render_template_string(html_content, ip=last_client_ip, time=last_update_time)

@app.route('/update', methods=['GET', 'POST'])
def update_ddns():
    global last_client_ip, last_update_time
    import datetime
    try:
        # 安全校验：验证 Token
        ddns_token = os.environ.get('DDNS_TOKEN')
        if ddns_token:
            client_token = request.args.get('token')
            if not client_token or client_token != ddns_token:
                return jsonify({"status": "error", "message": "未授权的访问 (Invalid Token)"}), 403

        # 获取客户端公网 IP
        # 优先读取 X-Forwarded-For，防止在反向代理后方获取不到真实 IP
        client_ip = request.headers.get('X-Forwarded-For', request.remote_addr)
        if client_ip and ',' in client_ip:
            client_ip = client_ip.split(',')[0].strip()
            
        if not client_ip:
            return jsonify({"status": "error", "message": "无法获取客户端 IP"}), 400
            
        last_client_ip = client_ip
        last_update_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # 获取环境变量
        access_key_id = os.environ.get('ALIBABA_CLOUD_ACCESS_KEY_ID')
        access_key_secret = os.environ.get('ALIBABA_CLOUD_ACCESS_KEY_SECRET')
        domain_name = os.environ.get('DOMAIN_NAME')
        rr = os.environ.get('RR')

        if not all([access_key_id, access_key_secret, domain_name, rr]):
            return jsonify({"status": "error", "message": "服务器未正确配置环境变量"}), 500

        # 初始化阿里云客户端
        client = create_client(access_key_id, access_key_secret)

        # 1. 查询现有的解析记录，获取 RecordId
        describe_req = alidns_20150109_models.DescribeDomainRecordsRequest(
            domain_name=domain_name,
            rrkey_word=rr,
            type_key_word="A"
        )
        runtime = util_models.RuntimeOptions()
        describe_resp = client.describe_domain_records_with_options(describe_req, runtime)
        
        records = describe_resp.body.domain_records.record
        
        target_record = None
        for record in records:
            if record.rr == rr:
                target_record = record
                break
                
        if target_record:
            record_id = target_record.record_id
            current_value = target_record.value
            
            if current_value == client_ip:
                return jsonify({
                    "status": "success", 
                    "message": f"IP {client_ip} 无变化，无需更新",
                    "ip": client_ip
                })
            
            # 2. 如果存在记录且IP不同，则更新记录
            update_req = alidns_20150109_models.UpdateDomainRecordRequest(
                record_id=record_id,
                rr=rr,
                type="A",
                value=client_ip
            )
            client.update_domain_record_with_options(update_req, runtime)
            action = "updated"
        else:
            # 3. 如果不存在记录，则添加新记录
            add_req = alidns_20150109_models.AddDomainRecordRequest(
                domain_name=domain_name,
                rr=rr,
                type="A",
                value=client_ip
            )
            client.add_domain_record_with_options(add_req, runtime)
            action = "added"

        return jsonify({
            "status": "success", 
            "message": f"成功将 {rr}.{domain_name} 解析到 {client_ip}",
            "action": action,
            "ip": client_ip
        })

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5678))
    app.run(host='0.0.0.0', port=port)
