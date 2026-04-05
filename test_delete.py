#!/usr/bin/env python3
"""测试删除功能"""

from crud_operations import EzBookkeepingCRUD

api = EzBookkeepingCRUD(
    base_url="http://localhost:18080",
    token="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyVG9rZW5JZCI6IjM0NTc1NjI0Mzg2NzI2MzA1MDMiLCJqdGkiOiIzODEyMzg2MzMxOTc2MjY5ODI0IiwidXNlcm5hbWUiOiJhZG1pbiIsInR5cGUiOjgsImlhdCI6MTc3NTI5MTg0OSwiZXhwIjoxODA2ODI3ODQ5fQ.MV0gPlKpY-9eSBX2pEDc-5eXvRcmllrdYN_Qq2Nltv8"
)

print("查询当前交易...")
transactions = api.list_transactions(page=1, count=10)

if transactions:
    print(f"\n找到 {len(transactions)} 笔交易，开始删除...\n")
    
    for i, trans in enumerate(transactions, 1):
        tid = trans['id']
        comment = trans.get('comment', '')
        print(f"[{i}] 删除: {tid} - {comment}")
        result = api.delete_transaction(tid)
        if result:
            print(f"    [OK] 删除成功\n")
        else:
            print(f"    [FAIL] 删除失败\n")
else:
    print("\n[OK] 没有交易记录")

print("\n验证删除结果...")
remaining = api.list_transactions(page=1, count=10)
if not remaining:
    print("[SUCCESS] 所有交易已删除！")
else:
    print(f"[WARNING] 仍有 {len(remaining)} 笔交易")

