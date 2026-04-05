#!/usr/bin/env python3
"""
ezBookkeeping CRUD 操作脚本
支持增删改查所有功能
"""

import requests
import json
import time
from datetime import datetime


class EzBookkeepingCRUD:
    def __init__(self, base_url="http://localhost:18080", token=None):
        self.base_url = base_url.rstrip('/')
        self.token = token
        self.session = requests.Session()
        
        # 设置请求头
        utc_offset = int(datetime.now().astimezone().utcoffset().total_seconds() / 60)
        self.headers = {
            "Content-Type": "application/json",
            "X-Timezone-Offset": str(utc_offset)
        }
        if token:
            self.headers["Authorization"] = f"Bearer {token}"
            self.session.headers.update(self.headers)
    
    def _request(self, method, endpoint, **kwargs):
        """通用请求方法"""
        url = f"{self.base_url}{endpoint}"
        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"❌ 请求失败: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"   响应: {e.response.text[:200]}")
            return None
    
    # ==================== Create (创建) ====================
    
    def create_transaction(self, trans_type, account_id, category_id, 
                          amount_yuan, comment="", timestamp=None):
        """
        创建交易记录
        
        Args:
            trans_type: 2=收入, 3=支出
            account_id: 账户ID
            category_id: 分类ID
            amount_yuan: 金额（元）
            comment: 备注
            timestamp: Unix时间戳，默认当前时间
            
        Returns:
            交易ID或None
        """
        if timestamp is None:
            timestamp = int(time.time())
        
        payload = {
            "type": trans_type,
            "sourceAccountId": account_id,
            "categoryId": category_id,
            "sourceAmount": int(amount_yuan * 100),  # 转换为分
            "time": timestamp,
            "utcOffset": int(datetime.now().astimezone().utcoffset().total_seconds() / 60),
            "comment": comment,
            "tagIds": []
        }
        
        result = self._request("POST", "/api/v1/transactions/add.json", json=payload)
        
        if result and result.get('success'):
            trans_id = result['result']['id']
            type_name = "收入" if trans_type == 2 else "支出"
            print(f"✅ 创建{type_name}成功 | ID: {trans_id} | ¥{amount_yuan:.2f}")
            return trans_id
        else:
            print(f"❌ 创建交易失败")
            return None
    
    def create_expense(self, account_id, category_id, amount_yuan, comment=""):
        """创建支出记录"""
        return self.create_transaction(3, account_id, category_id, amount_yuan, comment)
    
    def create_income(self, account_id, category_id, amount_yuan, comment=""):
        """创建收入记录"""
        return self.create_transaction(2, account_id, category_id, amount_yuan, comment)
    
    # ==================== Read (查询) ====================
    
    def list_transactions(self, page=1, count=20, type_filter=None, 
                         start_time=None, end_time=None):
        """
        查询交易列表
        
        Args:
            page: 页码
            count: 每页数量
            type_filter: 类型过滤 (2=收入, 3=支出, None=全部)
            start_time: 开始时间戳
            end_time: 结束时间戳
            
        Returns:
            交易列表
        """
        params = {
            "page": page,
            "count": count
        }
        
        if type_filter:
            params["type"] = type_filter
        if start_time:
            params["startTime"] = start_time
        if end_time:
            params["endTime"] = end_time
        
        result = self._request("GET", "/api/v1/transactions/list.json", params=params)
        
        if result and result.get('success'):
            transactions = result.get('result', {}).get('items', [])
            total = result.get('result', {}).get('total', 0)
            print(f"📋 查询到 {len(transactions)} 笔交易 (共 {total} 笔)")
            
            for trans in transactions:
                self._print_transaction(trans)
            
            return transactions
        else:
            print("❌ 查询失败")
            return []
    
    def get_transaction_detail(self, transaction_id):
        """
        获取单笔交易详情
        
        Args:
            transaction_id: 交易ID
            
        Returns:
            交易详情
        """
        # 尝试多种可能的端点
        endpoints = [
            f"/api/v1/transactions/{transaction_id}.json",
            f"/api/v1/transaction/{transaction_id}.json",
        ]
        
        for endpoint in endpoints:
            result = self._request("GET", endpoint)
            if result and result.get('success'):
                print(f"📄 交易详情:")
                self._print_transaction(result['result'], detail=True)
                return result['result']
        
        print("❌ 未找到交易详情API")
        return None
    
    def search_transactions(self, keyword, page=1, count=20):
        """
        搜索交易（通过备注）
        
        Args:
            keyword: 搜索关键词
            page: 页码
            count: 每页数量
            
        Returns:
            交易列表
        """
        # 先获取所有交易，然后本地过滤
        all_trans = self.list_transactions(page=page, count=count * 5)
        
        if all_trans:
            filtered = [t for t in all_trans if keyword.lower() in t.get('comment', '').lower()]
            print(f"\n🔍 搜索结果: 找到 {len(filtered)} 笔包含 '{keyword}' 的交易")
            for trans in filtered:
                self._print_transaction(trans)
            return filtered
        
        return []
    
    # ==================== Update (更新) ====================
    
    def update_transaction(self, transaction_id, **kwargs):
        """
        更新交易记录
        
        Args:
            transaction_id: 交易ID
            **kwargs: 要更新的字段
                - amount: 金额（元）
                - comment: 备注
                - category_id: 分类ID
                - account_id: 账户ID
                - time: 时间戳
                
        Returns:
            是否成功
        """
        # 尝试多种更新方式
        
        # 方式1: PUT 请求
        payload = {}
        if 'amount' in kwargs:
            payload['sourceAmount'] = int(kwargs['amount'] * 100)
        if 'comment' in kwargs:
            payload['comment'] = kwargs['comment']
        if 'category_id' in kwargs:
            payload['categoryId'] = kwargs['category_id']
        if 'account_id' in kwargs:
            payload['sourceAccountId'] = kwargs['account_id']
        if 'time' in kwargs:
            payload['time'] = kwargs['time']
        
        if payload:
            # 尝试不同的端点
            endpoints = [
                f"/api/v1/transactions/{transaction_id}/update.json",
                f"/api/v1/transactions/update.json",
            ]
            
            for endpoint in endpoints:
                payload_with_id = {**payload, "id": transaction_id}
                result = self._request("PUT", endpoint, json=payload_with_id)
                if result and result.get('success'):
                    print(f"✅ 更新交易成功 | ID: {transaction_id}")
                    return True
        
        print("❌ 更新失败 - API端点可能需要调整")
        return False
    
    def update_comment(self, transaction_id, new_comment):
        """更新交易备注"""
        return self.update_transaction(transaction_id, comment=new_comment)
    
    def update_amount(self, transaction_id, new_amount):
        """更新交易金额"""
        return self.update_transaction(transaction_id, amount=new_amount)
    
    # ==================== Delete (删除) ====================
    
    def delete_transaction(self, transaction_id):
        """
        删除交易记录
        
        Args:
            transaction_id: 交易ID
            
        Returns:
            是否成功
        """
        # 尝试多种删除方式
        
        # 方式1: DELETE 请求
        endpoints = [
            f"/api/v1/transactions/{transaction_id}/delete.json",
            f"/api/v1/transactions/delete.json",
        ]
        
        for endpoint in endpoints:
            # 有些API需要通过POST + body来删除
            if endpoint.endswith('/delete.json'):
                result = self._request("POST", endpoint, json={"id": transaction_id})
            else:
                result = self._request("DELETE", endpoint)
            
            if result and result.get('success'):
                print(f"✅ 删除交易成功 | ID: {transaction_id}")
                return True
        
        print("❌ 删除失败 - API端点可能需要调整")
        return False
    
    def delete_transactions_batch(self, transaction_ids):
        """
        批量删除交易
        
        Args:
            transaction_ids: 交易ID列表
            
        Returns:
            成功数量
        """
        success_count = 0
        for tid in transaction_ids:
            if self.delete_transaction(tid):
                success_count += 1
            time.sleep(0.1)  # 避免请求过快
        
        print(f"🗑️  批量删除完成: {success_count}/{len(transaction_ids)} 成功")
        return success_count
    
    # ==================== 辅助方法 ====================
    
    def _print_transaction(self, trans, detail=False):
        """格式化打印交易信息"""
        trans_type = "💰 收入" if trans['type'] == 2 else "💸 支出"
        amount = trans['sourceAmount'] / 100
        time_str = datetime.fromtimestamp(trans['time']).strftime('%Y-%m-%d %H:%M:%S')
        comment = trans.get('comment', '')
        
        print(f"  {trans_type} | ¥{amount:>8.2f} | {time_str} | {comment}")
        
        if detail:
            print(f"    ID: {trans['id']}")
            print(f"    账户ID: {trans.get('sourceAccountId', 'N/A')}")
            print(f"    分类ID: {trans.get('categoryId', 'N/A')}")
            print(f"    标签: {trans.get('tagIds', [])}")
    
    def get_summary(self, days=30):
        """
        获取收支汇总
        
        Args:
            days: 统计天数
            
        Returns:
            汇总信息
        """
        end_time = int(time.time())
        start_time = end_time - (days * 86400)
        
        transactions = self.list_transactions(
            page=1, 
            count=1000,
            start_time=start_time,
            end_time=end_time
        )
        
        if transactions:
            income = sum(t['sourceAmount'] for t in transactions if t['type'] == 2) / 100
            expense = sum(t['sourceAmount'] for t in transactions if t['type'] == 3) / 100
            
            print(f"\n📊 最近 {days} 天汇总:")
            print(f"  总收入: ¥{income:.2f}")
            print(f"  总支出: ¥{expense:.2f}")
            print(f"  结余:   ¥{income - expense:.2f}")
            print(f"  交易数: {len(transactions)} 笔")
            
            return {
                "income": income,
                "expense": expense,
                "balance": income - expense,
                "count": len(transactions)
            }
        
        return None


def demo():
    """演示所有CRUD操作"""
    
    # 配置
    API_URL = "http://localhost:18080"
    TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyVG9rZW5JZCI6IjM0NTc1NjI0Mzg2NzI2MzA1MDMiLCJqdGkiOiIzODEyMzg2MzMxOTc2MjY5ODI0IiwidXNlcm5hbWUiOiJhZG1pbiIsInR5cGUiOjgsImlhdCI6MTc3NTI5MTg0OSwiZXhwIjoxODA2ODI3ODQ5fQ.MV0gPlKpY-9eSBX2pEDc-5eXvRcmllrdYN_Qq2Nltv8"
    
    # 常用ID（需要根据实际情况修改）
    ACCOUNT_ID = "3812394206933024768"  # 现金账户
    EXPENSE_CATEGORY = "3812401749164032000"  # 工作餐
    INCOME_CATEGORY = "3812386332378923025"  # 工资收入
    
    api = EzBookkeepingCRUD(base_url=API_URL, token=TOKEN)
    
    print("=" * 80)
    print("  ezBookkeeping CRUD 操作演示")
    print("=" * 80)
    
    # 1. Create - 创建交易
    print("\n【1】创建交易")
    print("-" * 80)
    
    trans_id_1 = api.create_expense(ACCOUNT_ID, EXPENSE_CATEGORY, 35.00, "午餐测试")
    trans_id_2 = api.create_income(ACCOUNT_ID, INCOME_CATEGORY, 500.00, "奖金测试")
    
    time.sleep(1)
    
    # 2. Read - 查询交易
    print("\n【2】查询交易")
    print("-" * 80)
    
    print("\n最近 5 笔交易:")
    api.list_transactions(page=1, count=5)
    
    print("\n只查支出:")
    api.list_transactions(page=1, count=3, type_filter=3)
    
    # 3. Update - 更新交易
    print("\n【3】更新交易")
    print("-" * 80)
    
    if trans_id_1:
        print(f"\n更新交易 {trans_id_1} 的备注...")
        api.update_comment(trans_id_1, "已更新备注")
    
    # 4. Delete - 删除交易
    print("\n【4】删除交易")
    print("-" * 80)
    
    if trans_id_2:
        print(f"\n删除交易 {trans_id_2}...")
        api.delete_transaction(trans_id_2)
    
    # 5. Summary - 汇总
    print("\n【5】收支汇总")
    print("-" * 80)
    api.get_summary(days=7)
    
    print("\n" + "=" * 80)
    print("  ✅ 演示完成！")
    print("=" * 80)


if __name__ == "__main__":
    demo()
