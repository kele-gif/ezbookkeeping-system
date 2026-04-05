#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速删除所有交易（自动确认）
仅用于测试环境
"""

import sys
sys.stdout.reconfigure(encoding='utf-8')

from crud_operations import EzBookkeepingCRUD
import time


def quick_delete_all():
    """快速删除所有交易"""
    
    API_URL = "http://localhost:18080"
    TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyVG9rZW5JZCI6IjM0NTc1NjI0Mzg2NzI2MzA1MDMiLCJqdGkiOiIzODEyMzg2MzMxOTc2MjY5ODI0IiwidXNlcm5hbWUiOiJhZG1pbiIsInR5cGUiOjgsImlhdCI6MTc3NTI5MTg0OSwiZXhwIjoxODA2ODI3ODQ5fQ.MV0gPlKpY-9eSBX2pEDc-5eXvRcmllrdYN_Qq2Nltv8"
    
    api = EzBookkeepingCRUD(base_url=API_URL, token=TOKEN)
    
    print("=" * 80)
    print("  Quick Delete All Transactions")
    print("=" * 80)
    
    # 查询所有交易
    print("\nQuerying transactions...")
    all_transactions = []
    page = 1
    
    while True:
        transactions = api.list_transactions(page=page, count=50)
        if not transactions:
            break
        all_transactions.extend(transactions)
        if len(transactions) < 50:
            break
        page += 1
        time.sleep(0.1)
    
    total = len(all_transactions)
    print(f"Found {total} transactions\n")
    
    if total == 0:
        print("[OK] No transactions to delete")
        return
    
    # 删除所有
    print(f"Deleting {total} transactions...\n")
    
    success = 0
    failed = 0
    
    for i, trans in enumerate(all_transactions, 1):
        tid = trans['id']
        result = api.delete_transaction(tid)
        if result:
            success += 1
            status = "[OK]"
        else:
            failed += 1
            status = "[FAIL]"
        
        print(f"  [{i}/{total}] {status} {tid}")
        time.sleep(0.05)
    
    # 验证
    print("\n" + "=" * 80)
    print(f"Result: {success} deleted, {failed} failed")
    
    remaining = api.list_transactions(page=1, count=10)
    if not remaining:
        print("[SUCCESS] All transactions deleted!")
    else:
        print(f"[WARNING] {len(remaining)} transactions remain")
    
    print("=" * 80)


if __name__ == "__main__":
    quick_delete_all()
