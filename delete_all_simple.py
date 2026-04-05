#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
删除所有交易数据测试脚本
警告：此操作不可恢复！
"""

import sys
sys.stdout.reconfigure(encoding='utf-8')

from crud_operations import EzBookkeepingCRUD
import time


def delete_all_transactions():
    """删除所有交易记录"""
    
    # 配置
    API_URL = "http://localhost:18080"
    TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyVG9rZW5JZCI6IjM0NTc1NjI0Mzg2NzI2MzA1MDMiLCJqdGkiOiIzODEyMzg2MzMxOTc2MjY5ODI0IiwidXNlcm5hbWUiOiJhZG1pbiIsInR5cGUiOjgsImlhdCI6MTc3NTI5MTg0OSwiZXhwIjoxODA2ODI3ODQ5fQ.MV0gPlKpY-9eSBX2pEDc-5eXvRcmllrdYN_Qq2Nltv8"
    
    api = EzBookkeepingCRUD(base_url=API_URL, token=TOKEN)
    
    print("=" * 80)
    print("  [WARNING] 即将删除所有交易数据")
    print("=" * 80)
    print()
    
    # 1. 查询所有交易
    print("[Step 1] 查询所有交易...")
    print("-" * 80)
    
    all_transactions = []
    page = 1
    max_pages = 100
    
    while page <= max_pages:
        transactions = api.list_transactions(page=page, count=50)
        
        if not transactions:
            break
        
        all_transactions.extend(transactions)
        print(f"  Page {page}: found {len(transactions)} transactions")
        
        if len(transactions) < 50:
            break
        
        page += 1
        time.sleep(0.2)
    
    total_count = len(all_transactions)
    print(f"\nTotal: {total_count} transactions found")
    
    if total_count == 0:
        print("\n[OK] No transactions to delete")
        return
    
    # 2. 确认删除
    print("\n" + "=" * 80)
    print(f"  About to delete {total_count} transactions")
    print("  [WARNING] This action cannot be undone!")
    print("=" * 80)
    
    confirm = input("\nType 'YES' to confirm deletion: ").strip()
    
    if confirm != 'YES':
        print("\n[CANCELLED] Deletion cancelled")
        return
    
    # 3. 执行删除
    print("\n[Step 2] Deleting all transactions...")
    print("-" * 80)
    
    transaction_ids = [t['id'] for t in all_transactions]
    
    success_count = 0
    failed_ids = []
    
    for i, tid in enumerate(transaction_ids, 1):
        result = api.delete_transaction(tid)
        if result:
            success_count += 1
            print(f"  [{i}/{total_count}] [OK] Deleted: {tid}")
        else:
            failed_ids.append(tid)
            print(f"  [{i}/{total_count}] [FAIL] Failed: {tid}")
        
        time.sleep(0.1)
        
        if i % 10 == 0:
            print(f"  ... Progress: {i}/{total_count} ({i*100//total_count}%)")
    
    # 4. 验证结果
    print("\n" + "=" * 80)
    print("  Deletion Summary")
    print("=" * 80)
    print(f"  Total: {total_count}")
    print(f"  Success: {success_count}")
    print(f"  Failed: {len(failed_ids)}")
    
    if failed_ids:
        print(f"\n  Failed IDs:")
        for fid in failed_ids:
            print(f"    - {fid}")
    
    # 5. 验证是否还有残留
    print("\n[Step 3] Verifying deletion...")
    print("-" * 80)
    
    remaining = api.list_transactions(page=1, count=50)
    
    if not remaining:
        print("\n[SUCCESS] All transactions have been deleted!")
    else:
        print(f"\n[WARNING] {len(remaining)} transactions remain")
        for trans in remaining:
            print(f"  - ID: {trans['id']} | {trans.get('comment', '')}")
    
    print("\n" + "=" * 80)
    print("  Operation Complete")
    print("=" * 80)


if __name__ == "__main__":
    delete_all_transactions()

