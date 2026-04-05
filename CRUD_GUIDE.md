# ezBookkeeping CRUD 操作指南

## 📋 功能状态

### ✅ 已实现并测试通过

| 功能 | 方法 | 状态 | 说明 |
|------|------|------|------|
| **创建支出** | `create_expense()` | ✅ | 完全正常 |
| **创建收入** | `create_income()` | ✅ | 完全正常 |
| **查询列表** | `list_transactions()` | ✅ | count最大50 |
| **删除交易** | `delete_transaction()` | ✅ | POST /delete.json |
| **批量删除** | `delete_transactions_batch()` | ✅ | 循环删除 |
| **收支汇总** | `get_summary()` | ⚠️ | 需分批查询 |

### ❌ 待完善

| 功能 | 状态 | 原因 |
|------|------|------|
| **更新交易** | ❌ | API端点未找到 |
| **单笔详情** | ❌ | API端点未找到 |
| **搜索功能** | ⚠️ | 本地过滤实现 |

## 🚀 快速开始

### 1. 基本用法

```python
from crud_operations import EzBookkeepingCRUD

# 初始化
api = EzBookkeepingCRUD(
    base_url="http://localhost:18080",
    token="YOUR_TOKEN"
)

# 常用ID
ACCOUNT_ID = "3812394206933024768"  # 现金账户
EXPENSE_CAT = "3812401749164032000"  # 工作餐
INCOME_CAT = "3812386332378923025"   # 工资收入
```

### 2. 创建交易

```python
# 添加支出
trans_id = api.create_expense(
    account_id=ACCOUNT_ID,
    category_id=EXPENSE_CAT,
    amount_yuan=35.00,
    comment="午餐"
)

# 添加收入
trans_id = api.create_income(
    account_id=ACCOUNT_ID,
    category_id=INCOME_CAT,
    amount_yuan=8000.00,
    comment="月薪"
)

# 通用创建方法
trans_id = api.create_transaction(
    trans_type=3,  # 2=收入, 3=支出
    account_id=ACCOUNT_ID,
    category_id=EXPENSE_CAT,
    amount_yuan=25.00,
    comment="晚餐",
    timestamp=int(time.time())  # 可选，默认当前时间
)
```

### 3. 查询交易

```python
# 查询最近10笔交易
transactions = api.list_transactions(page=1, count=10)

# 只查支出
expenses = api.list_transactions(page=1, count=20, type_filter=3)

# 只查收入
incomes = api.list_transactions(page=1, count=20, type_filter=2)

# 按时间范围查询
import time
end_time = int(time.time())
start_time = end_time - (7 * 86400)  # 最近7天
recent = api.list_transactions(
    page=1, 
    count=50,
    start_time=start_time,
    end_time=end_time
)
```

### 4. 删除交易

```python
# 删除单笔交易
success = api.delete_transaction(transaction_id)

# 批量删除
ids_to_delete = ["id1", "id2", "id3"]
success_count = api.delete_transactions_batch(ids_to_delete)
print(f"删除成功: {success_count}/{len(ids_to_delete)}")
```

### 5. 收支汇总

```python
# 最近30天汇总
summary = api.get_summary(days=30)
if summary:
    print(f"总收入: ¥{summary['income']:.2f}")
    print(f"总支出: ¥{summary['expense']:.2f}")
    print(f"结余:   ¥{summary['balance']:.2f}")
```

## 📝 运行演示

```bash
# 激活虚拟环境
.\venv\Scripts\Activate.ps1

# 运行演示脚本
python crud_operations.py
```

## 🔧 配置说明

### 修改 Token

编辑 `crud_operations.py` 文件底部的 `demo()` 函数：

```python
TOKEN = "your_actual_token_here"
```

### 修改账户和分类ID

```python
ACCOUNT_ID = "your_account_id"
EXPENSE_CATEGORY = "your_expense_category_id"
INCOME_CATEGORY = "your_income_category_id"
```

## ⚠️ 注意事项

1. **count 限制**: 查询时 `count` 参数最大为 50
2. **时区处理**: 自动使用系统时区（UTC+8）
3. **金额单位**: 使用"元"，内部自动转换为"分"
4. **删除确认**: 删除操作不可恢复，请谨慎使用
5. **速率限制**: 批量操作建议添加延迟

## 🔍 如何找到更新API

目前更新功能尚未实现，如需添加：

1. 打开浏览器开发者工具（F12）
2. 在 ezBookkeeping Web 界面编辑一笔交易
3. 查看 Network 标签中的 API 请求
4. 记录请求的 URL、方法和参数
5. 添加到 `update_transaction()` 方法中

## 📊 示例输出

```
✅ 创建支出成功 | ID: 3812430971987296256 | ¥35.00
✅ 创建收入成功 | ID: 3812430971987296257 | ¥500.00

📋 查询到 5 笔交易 (共 0 笔)
  💰 收入 | ¥  500.00 | 2026-04-04 19:18:32 | 奖金测试
  💸 支出 | ¥   35.00 | 2026-04-04 19:18:32 | 午餐测试

✅ 删除交易成功 | ID: 3812430971987296257

📊 最近 7 天汇总:
  总收入: ¥500.00
  总支出: ¥35.00
  结余:   ¥465.00
  交易数: 2 笔
```

## 🎯 下一步优化建议

1. ✅ 实现更新交易功能（需要找到正确的API端点）
2. ✅ 添加数据导出功能（CSV/Excel）
3. ✅ 添加分类统计功能
4. ✅ 添加月度/年度报表
5. ✅ 支持多账户管理
6. ✅ 添加预算提醒功能
