#!/usr/bin/env python3
"""
测试 ezBookkeeping API 连接和功能
"""

from ezbookkeeping_helper import EzBookkeepingAPI
import time


def test_api_connection():
    """测试 API 连接"""
    print("=" * 60)
    print("  测试 1: API 连接测试")
    print("=" * 60)
    
    api = EzBookkeepingAPI(
        base_url="http://localhost:18080",
        token="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyVG9rZW5JZCI6IjM0NTc1NjI0Mzg2NzI2MzA1MDMiLCJqdGkiOiIzODEyMzg2MzMxOTc2MjY5ODI0IiwidXNlcm5hbWUiOiJhZG1pbiIsInR5cGUiOjgsImlhdCI6MTc3NTI5MTg0OSwiZXhwIjoxODA2ODI3ODQ5fQ.MV0gPlKpY-9eSBX2pEDc-5eXvRcmllrdYN_Qq2Nltv8"
    )
    
    print(f"\n服务器地址: {api.base_url}")
    print(f"Token 已配置: {'是' if api.token else '否'}")
    print("\n尝试记录一笔测试支出（工作餐 0.01 元）...")
    
    # 记录一笔测试支出
    result = api.add_expense("工作餐", 0.01, "现金", note="API连接测试")
    
    if result:
        print("\n✓ API 连接成功！")
        print(f"响应数据: {result}")
        return True
    else:
        print("\n✗ API 连接失败")
        return False


def test_expense_recording():
    """测试支出记录"""
    print("\n" + "=" * 60)
    print("  测试 2: 支出记录功能")
    print("=" * 60)
    
    api = EzBookkeepingAPI(
        base_url="http://localhost:18080",
        token="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyVG9rZW5JZCI6IjM0NTc1NjI0Mzg2NzI2MzA1MDMiLCJqdGkiOiIzODEyMzg2MzMxOTc2MjY5ODI0IiwidXNlcm5hbWUiOiJhZG1pbiIsInR5cGUiOjgsImlhdCI6MTc3NTI5MTg0OSwiZXhwIjoxODA2ODI3ODQ5fQ.MV0gPlKpY-9eSBX2pEDc-5eXvRcmllrdYN_Qq2Nltv8"
    )
    
    # 测试不同的金额
    test_cases = [
        ("工作餐", 5.50, "早餐测试"),
        ("工作餐", 25.00, "午餐测试"),
        ("工作餐", 30.00, "晚餐测试"),
    ]
    
    success_count = 0
    for category, amount, note in test_cases:
        print(f"\n--- 测试: {category} ¥{amount:.2f} ---")
        result = api.add_expense(category, amount, "现金", note=note)
        if result:
            print(f"✓ 成功")
            success_count += 1
        else:
            print(f"✗ 失败")
        
        # 避免请求过快
        time.sleep(0.5)
    
    print(f"\n支出记录测试: {success_count}/{len(test_cases)} 成功")
    return success_count == len(test_cases)


def test_income_recording():
    """测试收入记录"""
    print("\n" + "=" * 60)
    print("  测试 3: 收入记录功能")
    print("=" * 60)
    
    api = EzBookkeepingAPI(
        base_url="http://localhost:18080",
        token="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyVG9rZW5JZCI6IjM0NTc1NjI0Mzg2NzI2MzA1MDMiLCJqdGkiOiIzODEyMzg2MzMxOTc2MjY5ODI0IiwidXNlcm5hbWUiOiJhZG1pbiIsInR5cGUiOjgsImlhdCI6MTc3NTI5MTg0OSwiZXhwIjoxODA2ODI3ODQ5fQ.MV0gPlKpY-9eSBX2pEDc-5eXvRcmllrdYN_Qq2Nltv8"
    )
    
    print("\n--- 测试: 工资收入 ¥100.00 ---")
    result = api.add_income("工资收入", 100.00, "现金", note="收入测试")
    
    if result:
        print("✓ 成功")
        print(f"响应数据: {result}")
        return True
    else:
        print("✗ 失败")
        return False


def test_error_handling():
    """测试错误处理"""
    print("\n" + "=" * 60)
    print("  测试 4: 错误处理")
    print("=" * 60)
    
    api = EzBookkeepingAPI(
        base_url="http://localhost:18080",
        token="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyVG9rZW5JZCI6IjM0NTc1NjI0Mzg2NzI2MzA1MDMiLCJqdGkiOiIzODEyMzg2MzMxOTc2MjY5ODI0IiwidXNlcm5hbWUiOiJhZG1pbiIsInR5cGUiOjgsImlhdCI6MTc3NTI5MTg0OSwiZXhwIjoxODA2ODI3ODQ5fQ.MV0gPlKpY-9eSBX2pEDc-5eXvRcmllrdYN_Qq2Nltv8"
    )
    
    print("\n--- 测试: 无效的分类名称 ---")
    result = api.add_expense("不存在的分类", 10.00, "现金")
    
    if result is None:
        print("✓ 正确处理了无效分类")
        return True
    else:
        print("✗ 未正确处理错误")
        return False


def main():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("  ezBookkeeping API 测试套件")
    print("=" * 60)
    
    results = []
    
    # 运行测试
    results.append(("API 连接", test_api_connection()))
    results.append(("支出记录", test_expense_recording()))
    results.append(("收入记录", test_income_recording()))
    results.append(("错误处理", test_error_handling()))
    
    # 汇总结果
    print("\n" + "=" * 60)
    print("  测试结果汇总")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✓ 通过" if passed else "✗ 失败"
        print(f"{test_name:15s} : {status}")
    
    total = len(results)
    passed = sum(1 for _, p in results if p)
    print(f"\n总计: {passed}/{total} 测试通过")
    
    if passed == total:
        print("\n🎉 所有测试通过！")
    else:
        print(f"\n⚠️  {total - passed} 个测试失败，请检查配置")


if __name__ == "__main__":
    main()
