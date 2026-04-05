#!/usr/bin/env python3
"""
ezBookkeeping 记账助手
用于快速记录收支到 ezBookkeeping 系统
"""

import requests
import time
import json
from datetime import datetime


class EzBookkeepingAPI:
    def __init__(self, base_url="http://192.168.101.137:18080", token=None):
        self.base_url = base_url.rstrip('/')
        self.token = token
        
        # 计算时区偏移（分钟）
        import datetime
        utc_offset_minutes = -datetime.datetime.now().astimezone().utcoffset().total_seconds() / 60
        
        self.headers = {
            "Content-Type": "application/json",
            "X-Timezone-Offset": str(int(utc_offset_minutes))
        }
        if token:
            self.headers["Authorization"] = f"Bearer {token}"
        
        # 常用 ID 配置
        self.common_ids = {
            "categories": {
                "工作餐": "3812401749164032000",
                "工资收入": "3812386332378923025"
            },
            "accounts": {
                "现金": "3812394206933024768"
            }
        }
    
    def add_transaction(self, trans_type, source_account_id, category_id, 
                       source_amount, timestamp=None):
        """
        添加交易记录
        
        Args:
            trans_type: 交易类型 (2=收入, 3=支出)
            source_account_id: 账户ID
            category_id: 分类ID（必须是子分类）
            source_amount: 金额（单位：分）
            timestamp: Unix时间戳（秒），默认为当前时间
            
        Returns:
            API响应结果
        """
        if timestamp is None:
            timestamp = int(time.time())
        
        # 获取时区偏移（分钟）
        import datetime
        utc_offset_minutes = datetime.datetime.now().astimezone().utcoffset().total_seconds() / 60
        
        payload = {
            "type": trans_type,
            "sourceAccountId": source_account_id,
            "categoryId": category_id,
            "sourceAmount": source_amount,
            "time": timestamp,
            "utcOffset": int(utc_offset_minutes)
        }
        
        url = f"{self.base_url}/api/v1/transactions/add.json"
        
        try:
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"请求失败: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"响应内容: {e.response.text}")
            return None
    
    def add_expense(self, category_name, amount_yuan, account_name="现金", 
                   timestamp=None, note=""):
        """
        便捷添加支出记录
        
        Args:
            category_name: 分类名称（如"工作餐"）
            amount_yuan: 金额（单位：元）
            account_name: 账户名称（如"现金"）
            timestamp: 时间戳，默认当前时间
            note: 备注
            
        Returns:
            API响应结果
        """
        category_id = self.common_ids["categories"].get(category_name)
        account_id = self.common_ids["accounts"].get(account_name)
        
        if not category_id:
            print(f"错误: 未找到分类 '{category_name}'")
            print(f"可用分类: {', '.join(self.common_ids['categories'].keys())}")
            return None
        
        if not account_id:
            print(f"错误: 未找到账户 '{account_name}'")
            print(f"可用账户: {', '.join(self.common_ids['accounts'].keys())}")
            return None
        
        amount_fen = int(amount_yuan * 100)  # 转换为分
        
        print(f"记录支出: {category_name} - ¥{amount_yuan:.2f} ({account_name})")
        
        result = self.add_transaction(
            trans_type=3,  # 支出
            source_account_id=account_id,
            category_id=category_id,
            source_amount=amount_fen,
            timestamp=timestamp
        )
        
        if result:
            print(f"✓ 成功记录")
            if note:
                print(f"  备注: {note}")
        else:
            print("✗ 记录失败")
        
        return result
    
    def add_income(self, category_name, amount_yuan, account_name="现金",
                  timestamp=None, note=""):
        """
        便捷添加收入记录
        
        Args:
            category_name: 分类名称（如"工资收入"）
            amount_yuan: 金额（单位：元）
            account_name: 账户名称
            timestamp: 时间戳，默认当前时间
            note: 备注
            
        Returns:
            API响应结果
        """
        category_id = self.common_ids["categories"].get(category_name)
        account_id = self.common_ids["accounts"].get(account_name)
        
        if not category_id:
            print(f"错误: 未找到分类 '{category_name}'")
            print(f"可用分类: {', '.join(self.common_ids['categories'].keys())}")
            return None
        
        if not account_id:
            print(f"错误: 未找到账户 '{account_name}'")
            print(f"可用账户: {', '.join(self.common_ids['accounts'].keys())}")
            return None
        
        amount_fen = int(amount_yuan * 100)  # 转换为分
        
        print(f"记录收入: {category_name} - ¥{amount_yuan:.2f} ({account_name})")
        
        result = self.add_transaction(
            trans_type=2,  # 收入
            source_account_id=account_id,
            category_id=category_id,
            source_amount=amount_fen,
            timestamp=timestamp
        )
        
        if result:
            print(f"✓ 成功记录")
            if note:
                print(f"  备注: {note}")
        else:
            print("✗ 记录失败")
        
        return result
    
    def list_common_items(self):
        """列出常用的分类和账户"""
        print("\n=== 常用分类 ===")
        for name, cat_id in self.common_ids["categories"].items():
            print(f"  {name}: {cat_id}")
        
        print("\n=== 常用账户 ===")
        for name, acc_id in self.common_ids["accounts"].items():
            print(f"  {name}: {acc_id}")
        print()


def main():
    """交互式记账"""
    # 初始化API客户端
    api = EzBookkeepingAPI(
        base_url="http://localhost:18080",
        token="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyVG9rZW5JZCI6IjM0NTc1NjI0Mzg2NzI2MzA1MDMiLCJqdGkiOiIzODEyMzg2MzMxOTc2MjY5ODI0IiwidXNlcm5hbWUiOiJhZG1pbiIsInR5cGUiOjgsImlhdCI6MTc3NTI5MTg0OSwiZXhwIjoxODA2ODI3ODQ5fQ.MV0gPlKpY-9eSBX2pEDc-5eXvRcmllrdYN_Qq2Nltv8"
    )
    
    print("=" * 50)
    print("  ezBookkeeping 记账助手")
    print("=" * 50)
    
    while True:
        print("\n请选择操作:")
        print("  1. 记录支出")
        print("  2. 记录收入")
        print("  3. 查看常用分类/账户")
        print("  4. 退出")
        
        choice = input("\n请输入选项 (1-4): ").strip()
        
        if choice == "1":
            # 记录支出
            api.list_common_items()
            category = input("分类名称: ").strip()
            
            try:
                amount = float(input("金额 (元): ").strip())
            except ValueError:
                print("错误: 请输入有效金额")
                continue
            
            account = input("账户 (默认: 现金): ").strip() or "现金"
            note = input("备注 (可选): ").strip()
            
            api.add_expense(category, amount, account, note=note)
        
        elif choice == "2":
            # 记录收入
            api.list_common_items()
            category = input("分类名称: ").strip()
            
            try:
                amount = float(input("金额 (元): ").strip())
            except ValueError:
                print("错误: 请输入有效金额")
                continue
            
            account = input("账户 (默认: 现金): ").strip() or "现金"
            note = input("备注 (可选): ").strip()
            
            api.add_income(category, amount, account, note=note)
        
        elif choice == "3":
            api.list_common_items()
        
        elif choice == "4":
            print("再见!")
            break
        
        else:
            print("无效选项，请重新选择")


if __name__ == "__main__":
    main()
