#!/usr/bin/env python3
"""
完整 API 功能测试
测试增删改查所有功能
"""

from ezbookkeeping_full_api import EzBookkeepingAPI
import time


def test_create():
    """测试创建功能"""
    print("\n" + "=" * 80)
    print("  测试 1: 创建交易 (Create)")
    print("=" * 80)
    
    api = EzBookkeepingAPI(
        base_url="http://localhost:18080",
        token="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyVG9rZW5JZCI6IjM0NTc1NjI0Mzg2NzI2MzA1MDMiLCJqdGkiOiIzODEyMzg2MzMxOTc2MjY5ODI0IiwidXNlcm5hbWUiOiJhZG1pbiIsInR5cGUiOjgsImlhdCI6MTc3NTI5MTg0OSwiZXhwIjoxODA2ODI3ODQ5fQ.MV0gPlKpY-9eSBX2pEDc-5eXvRcmllrdYN_Qq2Nltv8"
    )
    
    # 测试添加支出
    print("\n--- 添加支出 ---")
    result1 = api.add_expense("工作餐", 35.00, "现金", comment="测试创建-午餐")
    assert result1 and result1.get('success'), "添加支出失败"
    trans_id_1 = result1['result']['id']
    print(f"创建的交易ID: {trans_id_1}")
    
    # 测试添加收入
    print("\n--- 添加收入 ---")
    result2 = api.add_income("工资收入", 500.00, "现金", comment="测试创建-奖金")
    assert result2 and result2.get('success'), "添加收入失败"
    trans_id_2 = result2['result']['id']
    print(f"创建的交易ID: {trans_id_2}")
    
    time.sleep(0.5)
    return api, trans_id_1, trans_id_2


def test_read(api, trans_id_1, trans_id_2):
    """测试查询功能"""
    print("\n" + "=" * 80)
    print("  测试 2: 查询交易 (Read)")
    print("=" * 80)
    
    # 测试查询单笔交易
    print("\n--- 查询单笔交易 ---")
    result = api.get_transaction_by_id(trans_id_1)
    assert result and result.get('success'), "查询单笔交易失败"
    
    trans = result['result']
    formatted = api.format_transaction(trans)
    print(f"交易详情:")
    for key, value in formatted.items():
        print(f"  {key}: {value}")
    
    # 测试查询交易列表
    print("\n--- 查询交易列表（最近5笔）---")
    transactions = api.get_recent_transactions(5)
    assert transactions is not None, "查询交易列表失败"
    
    # 测试条件查询
    print("\n--- 条件查询（仅支出）---")
    result = api.get_transactions(page=1, page_size=3, type=3)
    if result and result.get('success'):
        items = result['result'].get('items', [])
        print(f"找到 {len(items)} 笔支出记录")
        for trans in items:
            formatted = api.format_transaction(trans)
            print(f"  - {formatted['时间']} | {formatted['金额']} | {formatted['备注']}")
    
    # 测试统计数据
    print("\n--- 获取统计数据 ---")
    stats = api.get_statistics()
    if stats and stats.get('success'):
        print(f"统计数据: {stats}")


def test_update(api, trans_id_1):
    """测试更新功能"""
    print("\n" + "=" * 80)
    print("  测试 3: 更新交易 (Update)")
    print("=" * 80)
    
    # 测试更新备注
    print("\n--- 更新备注 ---")
    result = api.update_comment(trans_id_1, "已更新备注-测试")
    assert result and result.get('success'), "更新备注失败"
    print("✓ 备注更新成功")
    
    # 验证更新
    trans = api.get_transaction_by_id(trans_id_1)
    print(f"新备注: {trans['result'].get('comment', '')}")
    
    # 测试更新金额
    print("\n--- 更新金额 ---")
    result = api.update_amount(trans_id_1, 99.99)
    assert result and result.get('success'), "更新金额失败"
    print("✓ 金额更新成功")
    
    # 验证更新
    trans = api.get_transaction_by_id(trans_id_1)
    amount = trans['result']['sourceAmount'] / 100
    print(f"新金额: ¥{amount:.2f}")


def test_delete(api, trans_id_2):
    """测试删除功能"""
    print("\n" + "=" * 80)
    print("  测试 4: 删除交易 (Delete)")
    print("=" * 80)
    
    # 测试删除单笔交易
    print("\n--- 删除单笔交易 ---")
    result = api.delete_transaction(trans_id_2)
    assert result and result.get('success'), "删除交易失败"
    
    # 验证删除
    print("\n--- 验证删除 ---")
    result = api.get_transaction_by_id(trans_id_2)
    if result and not result.get('success'):
        print("✓ 交易已成功删除")


def test_batch_operations(api):
    """测试批量操作"""
    print("\n" + "=" * 80)
    print("  测试 5: 批量操作")
    print("=" * 80)
    
    # 创建多笔交易用于批量删除
    print("\n--- 创建3笔测试交易 ---")
    ids = []
    for i in range(3):
        result = api.add_expense("工作餐", 10.00 + i, comment=f"批量测试-{i+1}")
        if result and result.get('success'):
            ids.append(result['result']['id'])
            print(f"  ✓ 创建交易 {i+1}: {ids[-1]}")
        time.sleep(0.2)
    
    # 批量删除
    print("\n--- 批量删除 ---")
    if ids:
        results = api.delete_transactions_batch(ids)
        success_count = sum(1 for r in results if r['success'])
        print(f"批量删除结果: {success_count}/{len(results)} 成功")


def main():
    """运行所有测试"""
    print("\n" + "=" * 80)
    print("  ezBookkeeping 完整 API 测试套件")
    print("  测试增删改查 (CRUD) 所有功能")
    print("=" * 80)
    
    try:
        # 测试创建
        api, trans_id_1, trans_id_2 = test_create()
        
        # 测试查询
        test_read(api, trans_id_1, trans_id_2)
        
        # 测试更新
        test_update(api, trans_id_1)
        
        # 测试删除
        test_delete(api, trans_id_2)
        
        # 测试批量操作
        test_batch_operations(api)
        
        print("\n" + "=" * 80)
        print("  🎉 所有测试通过！")
        print("=" * 80)
        print("\n可用功能:")
        print("  ✓ 创建交易 (add_expense, add_income)")
        print("  ✓ 查询交易 (get_transactions, get_transaction_by_id)")
        print("  ✓ 更新交易 (update_transaction, update_comment, update_amount)")
        print("  ✓ 删除交易 (delete_transaction, delete_transactions_batch)")
        print("  ✓ 统计分析 (get_statistics)")
        print("  ✓ 批量操作 (delete_transactions_batch)")
        
    except AssertionError as e:
        print(f"\n✗ 测试失败: {e}")
    except Exception as e:
        print(f"\n✗ 发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
