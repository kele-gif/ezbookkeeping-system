#!/usr/bin/env python3
"""
删除所有交易数据测试脚本
⚠️ 警告：此操作不可恢复！
"""

from crud_operations import EzBookkeepingCRUD
import time


def delete_all_transactions():
    """删除所有交易记录"""
    
    # 配置
    API_URL = "http://localhost:18080"
    TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyVG9rZW5JZCI6IjM0NTc1NjI0Mzg2NzI2MzA1MDMiLCJqdGkiOiIzODEyMzg2MzMxOTc2MjY5ODI0IiwidXNlcm5hbWUiOiJhZG1pbiIsInR5cGUiOjgsImlhdCI6MTc3NTI5MTg0OSwiZXhwIjoxODA2ODI3ODQ5fQ.MV0gPlKpY-9eSBX2pEDc-5eXvRcmllrdYN_Qq2Nltv8"
    
    api = EzBookkeepingCRUD(base_url=API_URL, token=TOKEN)
    
    print("=" * 80)
    print("  ⚠️  警告：即将删除所有交易数据")
    print("=" * 80)
    print()
    
    # 1. 查询所有交易
    print("【步骤 1】查询所有交易...")
    print("-" * 80)
    
    all_transactions = []
    page = 1
    max_pages = 100  # 防止无限循环
    
    while page <= max_pages:
        transactions = api.list_transactions(page=page, count=50)
        
        if not transactions:
            break
        
        all_transactions.extend(transactions)
        print(f"  第 {page} 页: 获取 {len(transactions)} 笔交易")
        
        if len(transactions) < 50:
            break  # 最后一页
        
        page += 1
        time.sleep(0.2)  # 避免请求过快
    
    total_count = len(all_transactions)
    print(f"\n📊 共找到 {total_count} 笔交易")
    
    if total_count == 0:
        print("\n✅ 没有交易记录，无需删除")
        return
    
    # 2. 确认删除
    print("\n" + "=" * 80)
    print(f"  即将删除 {total_count} 笔交易记录")
    print("  ⚠️  此操作不可恢复！")
    print("=" * 80)
    
    confirm = input("\n请输入 'YES' 确认删除所有数据: ").strip()
    
    if confirm != 'YES':
        print("\n❌ 已取消删除操作")
        return
    
    # 3. 执行删除
    print("\n【步骤 2】开始删除所有交易...")
    print("-" * 80)
    
    transaction_ids = [t['id'] for t in all_transactions]
    
    success_count = 0
    failed_ids = []
    
    for i, tid in enumerate(transaction_ids, 1):
        result = api.delete_transaction(tid)
        if result:
            success_count += 1
            print(f"  [{i}/{total_count}] ✅ 删除成功: {tid}")
        else:
            failed_ids.append(tid)
            print(f"  [{i}/{total_count}] ❌ 删除失败: {tid}")
        
        time.sleep(0.1)  # 避免请求过快
        
        # 每删除10笔显示进度
        if i % 10 == 0:
            print(f"  ... 进度: {i}/{total_count} ({i*100//total_count}%)")
    
    # 4. 验证结果
    print("\n" + "=" * 80)
    print("  删除结果汇总")
    print("=" * 80)
    print(f"  总交易数: {total_count}")
    print(f"  成功删除: {success_count}")
    print(f"  删除失败: {len(failed_ids)}")
    
    if failed_ids:
        print(f"\n  失败的ID列表:")
        for fid in failed_ids:
            print(f"    - {fid}")
    
    # 5. 验证是否还有残留
    print("\n【步骤 3】验证删除结果...")
    print("-" * 80)
    
    remaining = api.list_transactions(page=1, count=50)
    
    if not remaining:
        print("\n✅ 验证通过：所有交易已成功删除！")
    else:
        print(f"\n⚠️  警告：仍有 {len(remaining)} 笔交易未被删除")
        for trans in remaining:
            print(f"  - ID: {trans['id']} | {trans.get('comment', '')}")
    
    print("\n" + "=" * 80)
    print("  操作完成")
    print("=" * 80)


if __name__ == "__main__":
    delete_all_transactions()

