#!/usr/bin/env python3
"""
ezBookkeeping API 使用示例
演示增删改查所有功能
"""

from ezbookkeeping_full_api import EzBookkeepingAPI


# 初始化 API 客户端
api = EzBookkeepingAPI(
    base_url="http://localhost:18080",
    token="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyVG9rZW5JZCI6IjM0NTc1NjI0Mzg2NzI2MzA1MDMiLCJqdGkiOiIzODEyMzg2MzMxOTc2MjY5ODI0IiwidXNlcm5hbWUiOiJhZG1pbiIsInR5cGUiOjgsImlhdCI6MTc3NTI5MTg0OSwiZXhwIjoxODA2ODI3ODQ5fQ.MV0gPlKpY-9eSBX2pEDc-5eXvRcmllrdYN_Qq2Nltv8"
)


def example_create():
    """示例：创建交易"""
    print("\n=== 创建交易示例 ===\n")
    
    # 添加支出
    print("1. 添加工作餐支出 ¥35.00")
    result = api.add_expense("工作餐", 35.00, "现金", comment="午餐")
    if result and result.get('success'):
        trans_id = result['result']['id']
        print(f"   ✓ 成功，交易ID: {trans_id}\n")
    
    # 添加入
    print("2. 添加工资收入 ¥8000.00")
    result = api.add_income("工资收入", 8000.00, "现金", comment="月薪")
    if result and result.get('success'):
        trans_id = result['result']['id']
        print(f"   ✓ 成功，交易ID: {trans_id}\n")


def example_read():
    """示例：查询交易"""
    print("\n=== 查询交易示例 ===\n")
    
    # 查询最近的交易
    print("1. 查询最近 5 笔交易")
    transactions = api.get_recent_transactions(5)
    
    # 条件查询 - 只查支出
    print("\n2. 查询支出记录（前3笔）")
    result = api.get_transactions(page=1, page_size=3, type=3)
    if result and result.get('success'):
        items = result['result'].get('items', [])
        print(f"   找到 {len(items)} 笔支出")
        for trans in items[:2]:
            formatted = api.format_transaction(trans)
            print(f"   - {formatted['时间']} | {formatted['金额']}")
    
    # 获取统计数据
    print("\n3. 获取统计数据")
    stats = api.get_statistics()
    if stats:
        print(f"   ✓ 统计数据获取成功")


def example_update():
    """示例：更新交易"""
    print("\n=== 更新交易示例 ===\n")
    
    # 先创建一笔交易用于更新
    print("1. 创建测试交易")
    result = api.add_expense("工作餐", 25.00, comment="待更新")
    if not result or not result.get('success'):
        print("   ✗ 创建失败")
        return
    
    trans_id = result['result']['id']
    print(f"   ✓ 创建成功，ID: {trans_id}")
    
    # 更新备注
    print("\n2. 更新备注")
    result = api.update_comment(trans_id, "已更新备注")
    if result and result.get('success'):
        print("   ✓ 备注更新成功")
    
    # 更新金额
    print("\n3. 更新金额为 ¥99.99")
    result = api.update_amount(trans_id, 99.99)
    if result and result.get('success'):
        print("   ✓ 金额更新成功")
    
    # 清理：删除测试交易
    print("\n4. 删除测试交易")
    api.delete_transaction(trans_id)


def example_delete():
    """示例：删除交易"""
    print("\n=== 删除交易示例 ===\n")
    
    # 创建几笔交易用于删除
    print("1. 创建3笔测试交易")
    ids = []
    for i in range(3):
        result = api.add_expense("工作餐", 10.00 + i, comment=f"测试-{i+1}")
        if result and result.get('success'):
            ids.append(result['result']['id'])
            print(f"   ✓ 创建交易 {i+1}")
    
    # 批量删除
    if ids:
        print(f"\n2. 批量删除 {len(ids)} 笔交易")
        results = api.delete_transactions_batch(ids)
        success_count = sum(1 for r in results if r['success'])
        print(f"   ✓ 删除成功: {success_count}/{len(results)}")


def main():
    """运行所有示例"""
    print("=" * 80)
    print("  ezBookkeeping API 完整功能示例")
    print("=" * 80)
    
    try:
        # 创建
        example_create()
        
        # 查询
        example_read()
        
        # 更新
        example_update()
        
        # 删除
        example_delete()
        
        print("\n" + "=" * 80)
        print("  ✅ 所有示例执行完成！")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
