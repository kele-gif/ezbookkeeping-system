#!/usr/bin/env python3
"""
调试时区偏移问题
"""

from ezbookkeeping_helper import EzBookkeepingAPI
import time

api = EzBookkeepingAPI(
    base_url="http://localhost:18080",
    token="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyVG9rZW5JZCI6IjM0NTc1NjI0Mzg2NzI2MzA1MDMiLCJqdGkiOiIzODEyMzg2MzMxOTc2MjY5ODI0IiwidXNlcm5hbWUiOiJhZG1pbiIsInR5cGUiOjgsImlhdCI6MTc3NTI5MTg0OSwiZXhwIjoxODA2ODI3ODQ5fQ.MV0gPlKpY-9eSBX2pEDc-5eXvRcmllrdYN_Qq2Nltv8"
)

print("请求头信息:")
for key, value in api.headers.items():
    print(f"  {key}: {value}")

print("\n尝试记录一笔测试...")
result = api.add_expense("工作餐", 1.00, "现金", note="时区测试")

if result:
    print(f"\n响应数据:")
    print(f"  ID: {result['result']['id']}")
    print(f"  时间戳: {result['result']['time']}")
    print(f"  UTC偏移: {result['result']['utcOffset']}")
    
    # 转换时间戳为可读时间
    from datetime import datetime
    timestamp = result['result']['time']
    dt_utc = datetime.utcfromtimestamp(timestamp)
    dt_local = datetime.fromtimestamp(timestamp)
    print(f"\n  UTC时间: {dt_utc.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  本地时间: {dt_local.strftime('%Y-%m-%d %H:%M:%S')}")
