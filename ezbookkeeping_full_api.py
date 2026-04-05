#!/usr/bin/env python3
"""
ezBookkeeping 完整 API 客户端
支持增删改查所有功能
"""

import requests
import time
import json
from datetime import datetime


class EzBookkeepingAPI:
    def __init__(self, base_url="http://localhost:18080", token=None):
        self.base_url = base_url.rstrip('/')
        self.token = token
        
        # 计算时区偏移（分钟）
        utc_offset_minutes = datetime.now().astimezone().utcoffset().total_seconds() / 60
        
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
    
    def _get_utc_offset(self):
        """获取当前时区偏移（分钟）"""
        return int(datetime.now().astimezone().utcoffset().total_seconds() / 60)
    
    def _request(self, method, endpoint, **kwargs):
        """通用请求方法"""
        url = f"{self.base_url}{endpoint}"
        try:
            response = requests.request(method, url, headers=self.headers, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"请求失败: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"响应内容: {e.response.text}")
            return None
    
    # ==================== 创建 (Create) ====================
    
    def add_transaction(self, trans_type, source_account_id, category_id, 
                       source_amount, timestamp=None, comment="", tag_ids=None):
        """
        添加交易记录
        
        Args:
            trans_type: 交易类型 (2=收入, 3=支出)
            source_account_id: 账户ID
            category_id: 分类ID（必须是子分类）
            source_amount: 金额（单位：分）
            timestamp: Unix时间戳（秒），默认为当前时间
            comment: 备注
            tag_ids: 标签ID列表
            
        Returns:
            API响应结果
        """
        if timestamp is None:
            timestamp = int(time.time())
        
        payload = {
            "type": trans_type,
            "sourceAccountId": source_account_id,
            "categoryId": category_id,
            "sourceAmount": source_amount,
            "time": timestamp,
            "utcOffset": self._get_utc_offset(),
            "comment": comment,
            "tagIds": tag_ids or []
        }
        
        return self._request("POST", "/api/v1/transactions/add.json", json=payload)
    
    def add_expense(self, category_name, amount_yuan, account_name="现金", 
                   timestamp=None, comment="", tag_ids=None):
        """
        便捷添加支出记录
        
        Args:
            category_name: 分类名称
            amount_yuan: 金额（单位：元）
            account_name: 账户名称
            timestamp: 时间戳，默认当前时间
            comment: 备注
            tag_ids: 标签ID列表
            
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
        
        amount_fen = int(amount_yuan * 100)
        
        print(f"记录支出: {category_name} - ¥{amount_yuan:.2f} ({account_name})")
        
        result = self.add_transaction(
            trans_type=3,
            source_account_id=account_id,
            category_id=category_id,
            source_amount=amount_fen,
            timestamp=timestamp,
            comment=comment,
            tag_ids=tag_ids
        )
        
        if result:
            print(f"✓ 成功记录")
            if comment:
                print(f"  备注: {comment}")
        else:
            print("✗ 记录失败")
        
        return result
    
    def add_income(self, category_name, amount_yuan, account_name="现金",
                  timestamp=None, comment="", tag_ids=None):
        """
        便捷添加收入记录
        
        Args:
            category_name: 分类名称
            amount_yuan: 金额（单位：元）
            account_name: 账户名称
            timestamp: 时间戳，默认当前时间
            comment: 备注
            tag_ids: 标签ID列表
            
        Returns:
            API响应结果
        """
        category_id = self.common_ids["categories"].get(category_name)
        account_id = self.common_ids["accounts"].get(account_name)
        
        if not category_id:
            print(f"错误: 未找到分类 '{category_name}'")
            return None
        
        if not account_id:
            print(f"错误: 未找到账户 '{account_name}'")
            return None
        
        amount_fen = int(amount_yuan * 100)
        
        print(f"记录收入: {category_name} - ¥{amount_yuan:.2f} ({account_name})")
        
        result = self.add_transaction(
            trans_type=2,
            source_account_id=account_id,
            category_id=category_id,
            source_amount=amount_fen,
            timestamp=timestamp,
            comment=comment,
            tag_ids=tag_ids
        )
        
        if result:
            print(f"✓ 成功记录")
            if comment:
                print(f"  备注: {comment}")
        else:
            print("✗ 记录失败")
        
        return result
    
    # ==================== 查询 (Read) ====================
    
    def get_transactions(self, page=1, page_size=20, start_time=None, end_time=None,
                        type=None, category_id=None, account_id=None):
        """
        查询交易列表
        
        Args:
            page: 页码，从1开始
            page_size: 每页数量
            start_time: 开始时间戳（秒）
            end_time: 结束时间戳（秒）
            type: 交易类型 (2=收入, 3=支出)
            category_id: 分类ID
            account_id: 账户ID
            
        Returns:
            交易列表
        """
        params = {
            "page": page,
            "pageSize": page_size
        }
        
        if start_time:
            params["startTime"] = start_time
        if end_time:
            params["endTime"] = end_time
        if type:
            params["type"] = type
        if category_id:
            params["categoryId"] = category_id
        if account_id:
            params["accountId"] = account_id
        
        return self._request("GET", "/api/v1/transactions/list.json", params=params)
    
    def get_transaction_by_id(self, transaction_id):
        """
        根据ID查询单笔交易
        
        Args:
            transaction_id: 交易ID
            
        Returns:
            交易详情
        """
        return self._request("GET", f"/api/v1/transactions/{transaction_id}.json")
    
    def get_recent_transactions(self, count=10):
        """
        获取最近的交易记录
        
        Args:
            count: 数量
            
        Returns:
            交易列表
        """
        result = self.get_transactions(page=1, page_size=count)
        if result and result.get('success'):
            transactions = result.get('result', {}).get('items', [])
            print(f"\n最近 {len(transactions)} 笔交易:")
            print("-" * 80)
            
            for trans in transactions:
                trans_type = "收入" if trans['type'] == 2 else "支出"
                amount = trans['sourceAmount'] / 100
                time_str = datetime.fromtimestamp(trans['time']).strftime('%Y-%m-%d %H:%M:%S')
                comment = trans.get('comment', '')
                
                print(f"{time_str} | {trans_type:4s} | ¥{amount:8.2f} | {comment}")
            
            print("-" * 80)
            return transactions
        return []
    
    def get_statistics(self, start_time=None, end_time=None):
        """
        获取统计数据
        
        Args:
            start_time: 开始时间戳
            end_time: 结束时间戳
            
        Returns:
            统计数据
        """
        params = {}
        if start_time:
            params["startTime"] = start_time
        if end_time:
            params["endTime"] = end_time
        
        return self._request("GET", "/api/v1/statistics/overview.json", params=params)
    
    # ==================== 更新 (Update) ====================
    
    def update_transaction(self, transaction_id, **kwargs):
        """
        更新交易记录
        
        Args:
            transaction_id: 交易ID
            **kwargs: 要更新的字段
                - type: 交易类型
                - categoryId: 分类ID
                - sourceAccountId: 账户ID
                - sourceAmount: 金额（分）
                - time: 时间戳
                - comment: 备注
                - tagIds: 标签ID列表
                
        Returns:
            API响应结果
        """
        # 先获取原交易信息
        original = self.get_transaction_by_id(transaction_id)
        if not original or not original.get('success'):
            print("无法获取原交易信息")
            return None
        
        trans = original['result']
        
        # 构建更新payload（合并原数据和更新数据）
        payload = {
            "id": transaction_id,
            "type": kwargs.get('type', trans['type']),
            "categoryId": kwargs.get('categoryId', trans['categoryId']),
            "sourceAccountId": kwargs.get('sourceAccountId', trans['sourceAccountId']),
            "sourceAmount": kwargs.get('sourceAmount', trans['sourceAmount']),
            "time": kwargs.get('time', trans['time']),
            "utcOffset": self._get_utc_offset(),
            "comment": kwargs.get('comment', trans.get('comment', '')),
            "tagIds": kwargs.get('tagIds', trans.get('tagIds', []))
        }
        
        return self._request("PUT", f"/api/v1/transactions/{transaction_id}.json", json=payload)
    
    def update_comment(self, transaction_id, comment):
        """
        更新交易备注
        
        Args:
            transaction_id: 交易ID
            comment: 新备注
            
        Returns:
            API响应结果
        """
        return self.update_transaction(transaction_id, comment=comment)
    
    def update_amount(self, transaction_id, amount_yuan):
        """
        更新交易金额
        
        Args:
            transaction_id: 交易ID
            amount_yuan: 新金额（元）
            
        Returns:
            API响应结果
        """
        return self.update_transaction(transaction_id, sourceAmount=int(amount_yuan * 100))
    
    # ==================== 删除 (Delete) ====================
    
    def delete_transaction(self, transaction_id):
        """
        删除交易记录
        
        Args:
            transaction_id: 交易ID
            
        Returns:
            API响应结果
        """
        print(f"正在删除交易 {transaction_id}...")
        result = self._request("DELETE", f"/api/v1/transactions/{transaction_id}.json")
        
        if result and result.get('success'):
            print("✓ 删除成功")
        else:
            print("✗ 删除失败")
        
        return result
    
    def delete_transactions_batch(self, transaction_ids):
        """
        批量删除交易记录
        
        Args:
            transaction_ids: 交易ID列表
            
        Returns:
            删除结果列表
        """
        results = []
        for tid in transaction_ids:
            result = self.delete_transaction(tid)
            results.append({"id": tid, "success": result.get('success') if result else False})
            time.sleep(0.1)  # 避免请求过快
        
        success_count = sum(1 for r in results if r['success'])
        print(f"\n批量删除完成: {success_count}/{len(results)} 成功")
        
        return results
    
    # ==================== 辅助方法 ====================
    
    def list_common_items(self):
        """列出常用的分类和账户"""
        print("\n=== 常用分类 ===")
        for name, cat_id in self.common_ids["categories"].items():
            print(f"  {name}: {cat_id}")
        
        print("\n=== 常用账户 ===")
        for name, acc_id in self.common_ids["accounts"].items():
            print(f"  {name}: {acc_id}")
        print()
    
    def format_transaction(self, trans):
        """格式化显示交易信息"""
        trans_type = "收入" if trans['type'] == 2 else "支出"
        amount = trans['sourceAmount'] / 100
        time_str = datetime.fromtimestamp(trans['time']).strftime('%Y-%m-%d %H:%M:%S')
        comment = trans.get('comment', '无')
        
        return {
            "时间": time_str,
            "类型": trans_type,
            "金额": f"¥{amount:.2f}",
            "备注": comment,
            "ID": trans['id']
        }
