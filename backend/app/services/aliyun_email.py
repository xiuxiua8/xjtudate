"""
阿里云 DirectMail 邮件推送服务
"""
import base64
import hashlib
import hmac
import time
import urllib.parse
import requests

class AliyunEmail:
    def __init__(self, access_key_id: str, access_key_secret: str, region: str = "cn-hangzhou"):
        self.access_key_id = access_key_id
        self.access_key_secret = access_key_secret
        self.region = region
        # 修正端点 - 不用区域后缀
        self.endpoint = "https://dm.aliyuncs.com"
    
    def _sign(self, secret: str, string: str) -> str:
        return base64.b64encode(
            hmac.new(secret.encode('utf-8'), string.encode('utf-8'), hashlib.sha1).digest()
        ).decode('utf-8')
    
    def _format_params(self, params: dict) -> str:
        return '&'.join([f'{k}={urllib.parse.quote(str(v))}' for k, v in sorted(params.items())])
    
    async def send_email(self, to_address: str, subject: str, html_body: str, from_name: str = "XJTU Date") -> bool:
        from_address = "noreply@xjtudate.com"
        
        params = {
            'AccessKeyId': self.access_key_id,
            'RegionId': self.region,
            'Action': 'SingleSendMail',
            'Version': '2015-11-23',
            'Format': 'JSON',
            'SignatureMethod': 'HMAC-SHA1',
            'SignatureVersion': '1.0',
            'SignatureNonce': str(int(time.time() * 1000)),
            'Timestamp': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
            'ToAddress': to_address,
            'FromAlias': from_name,
            'Subject': subject,
            'HtmlBody': html_body,
            'ReplyToAddress': 'true',
        }
        
        string_to_sign = f"GET&%2F&{urllib.parse.quote(self._format_params(params), safe='')}"
        signature = self._sign(f"{self.access_key_secret}&", string_to_sign)
        params['Signature'] = signature
        
        url = f"{self.endpoint}/?{self._format_params(params)}"
        
        try:
            response = requests.get(url, timeout=10)
            result = response.json()
            if 'RequestId' in result:
                print(f"✅ 邮件发送成功: to={to_address}")
                return True
            else:
                print(f"❌ 邮件发送失败: {result}")
                return False
        except Exception as e:
            print(f"❌ 邮件发送异常: {e}")
            return False
