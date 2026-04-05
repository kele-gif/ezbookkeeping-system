# ezBookkeeping API 完整功能指南

## 📋 当前可用功能

### ✅ 已实现并测试通过

#### 1. 创建交易 (Create)

```python
from ezbookkeeping_full_api import EzBookkeepingAPI

api = EzBookkeepingAPI(
    base_url="http://localhost:18080",
    token="YOUR_TOKEN"
)

# 添加支出
api.add_expense("工作餐", 35.00, "现金", comment="午餐")

# 添加收入
api.add_income("工资收入", 8000.00, "现金", comment="月薪")

# 底层方法（更灵活）
api.add_transaction(
    trans_type=3,  # 2=收入, 3=支出
    source_account_id="账户ID",
    category_id="分类ID",
    source_amount=3500,  # 单位：分
    comment="备注",
    tag_ids=[]  # 标签ID列表
)
```

### ⚠️ 需要进一步探索的功能

以下功能在 ezBookkeeping v1.4.0 中的 API 端点尚不明确，需要查看官方文档或通过浏览器开发者工具抓包获取：

#### 2. 查询交易 (Read)
- 交易列表查询
- 单笔交易详情
- 统计分析
- 条件筛选（按时间、类型、分类等）

#### 3. 更新交易 (Update)
- 修改备注
- 修改金额
- 修改分类/账户
- 修改时间

#### 4. 删除交易 (Delete)
- 删除单笔交易
- 批量删除

## 🔍 如何找到正确的 API 端点

### 方法 1: 浏览器开发者工具

1. 打开 ezBookkeeping Web 界面
2. 按 F12 打开开发者工具
3. 切换到 Network（网络）标签
4. 执行相应操作（如查询、删除）
5. 查看发出的 API 请求

### 方法 2: 查看官方文档

访问 ezBookkeeping 的官方文档或 GitHub 仓库，查找 API 文档。

### 方法 3: 逆向分析

查看前端源代码中的 API 调用代码。

## 📝 使用示例

### 基础记账

```python
from ezbookkeeping_full_api import EzBookkeepingAPI

api = EzBookkeepingAPI(
    base_url="http://localhost:18080",
    token="YOUR_TOKEN"
)

# 记录今天的午餐
api.add_expense("工作餐", 28.50, "现金", comment="公司附近餐厅")

# 记录工资收入
api.add_income("工资收入", 8000.00, "现金", comment="4月工资")
```

### 批量记账

```python
# 记录一周的工作餐
meals = [
    ("工作餐", 25.00, "周一午餐"),
    ("工作餐", 30.00, "周二午餐"),
    ("工作餐", 28.00, "周三午餐"),
]

for category, amount, note in meals:
    api.add_expense(category, amount, "现金", comment=note)
```

### 历史记录补录

```python
import time
from datetime import datetime

# 补录昨天的支出
yesterday = int(time.time()) - 86400
api.add_expense("工作餐", 35.00, "现金", 
               timestamp=yesterday,
               comment="昨天的晚餐")

# 补录特定日期
specific_date = datetime(2026, 4, 1, 12, 0, 0)
timestamp = int(specific_date.timestamp())
api.add_expense("工作餐", 25.00, "现金",
               timestamp=timestamp,
               comment="4月1日午餐")
```

## 🛠️ 扩展 API 功能

如果您找到了其他 API 端点，可以按照以下模式添加到 `EzBookkeepingAPI` 类中：

```python
def get_transactions(self, **params):
    """查询交易列表"""
    return self._request("GET", "/api/v1/transactions/list.json", params=params)

def delete_transaction(self, transaction_id):
    """删除交易"""
    return self._request("DELETE", f"/api/v1/transactions/{transaction_id}.json")

def update_transaction(self, transaction_id, **data):
    """更新交易"""
    return self._request("PUT", f"/api/v1/transactions/{transaction_id}.json", json=data)
```

## 📌 注意事项

1. **时区偏移**: API 自动处理时区，无需手动设置
2. **金额单位**: 使用"元"作为单位，内部自动转换为"分"
3. **Token 安全**: 不要将 Token 提交到公开代码库
4. **速率限制**: 批量操作时建议添加延迟，避免请求过快

## 🚀 下一步

1. 探索查询、更新、删除的 API 端点
2. 添加更多便捷方法（如按月统计、按分类统计）
3. 实现数据导出功能（CSV、Excel）
4. 添加数据可视化（图表展示）
