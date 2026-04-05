# ezBookkeeping 记账助手

## 简介
这是一个用于快速记录收支到 ezBookkeeping v1.4.0 系统的 Python 工具。

## 安装依赖

```bash
pip install requests
```

## 使用方法

### 方式一：交互式界面

```bash
python ezbookkeeping_helper.py
```

按照提示选择操作：
- 记录支出
- 记录收入
- 查看常用分类/账户

### 方式二：代码调用

```python
from ezbookkeeping_helper import EzBookkeepingAPI

# 初始化客户端
api = EzBookkeepingAPI(
    base_url="http://192.168.101.137:18080",
    token="your_token_here"
)

# 记录支出（工作餐 25 元）
api.add_expense("工作餐", 25.00, "现金")

# 记录收入（工资 8000 元）
api.add_income("工资收入", 8000.00, "现金")
```

## 配置说明

### 修改 Token
编辑 `ezbookkeeping_helper.py` 文件，找到以下行并替换为您的实际 Token：

```python
token="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

### 添加新的分类/账户
在 `EzBookkeepingAPI.__init__()` 方法中修改 `common_ids` 字典：

```python
self.common_ids = {
    "categories": {
        "工作餐": "3812401749164032000",
        "工资收入": "3812386332378923025",
        "新分类": "YOUR_CATEGORY_ID"  # 添加新分类
    },
    "accounts": {
        "现金": "3812394206933024768",
        "新账户": "YOUR_ACCOUNT_ID"  # 添加新账户
    }
}
```

## API 参数说明

### add_transaction() - 基础方法
```python
api.add_transaction(
    trans_type=3,              # 2=收入, 3=支出
    source_account_id="账户ID",
    category_id="分类ID",      # 必须是子分类
    source_amount=2500,        # 金额（单位：分）
    timestamp=int(time.time()) # Unix时间戳（秒）
)
```

### add_expense() - 便捷支出记录
```python
api.add_expense(
    category_name="工作餐",    # 分类名称
    amount_yuan=25.00,         # 金额（元）
    account_name="现金",       # 账户名称
    note="午餐"                # 备注（可选）
)
```

### add_income() - 便捷收入记录
```python
api.add_income(
    category_name="工资收入",  # 分类名称
    amount_yuan=8000.00,       # 金额（元）
    account_name="现金",       # 账户名称
    note="月薪"                # 备注（可选）
)
```

## 注意事项

1. **金额单位**：API 使用"分"作为单位，工具会自动将"元"转换为"分"
2. **分类 ID**：必须使用子分类 ID，不能使用父分类
3. **时间戳**：如果不指定，默认使用当前时间
4. **Token 安全**：请勿将包含真实 Token 的代码提交到公开仓库

## 示例场景

### 场景 1：记录今天的午餐
```python
api.add_expense("工作餐", 28.50, "现金", note="公司附近餐厅")
```

### 场景 2：记录昨天的支出
```python
import time
yesterday = int(time.time()) - 86400  # 昨天的时间戳
api.add_expense("工作餐", 35.00, "现金", timestamp=yesterday)
```

### 场景 3：批量记录
```python
# 记录一周的工作餐
meals = [
    ("工作餐", 25.00),
    ("工作餐", 30.00),
    ("工作餐", 28.00),
]

for category, amount in meals:
    api.add_expense(category, amount, "现金")
```

## 常见问题

**Q: 如何获取分类和账户的 ID？**  
A: 可以通过 ezBookkeeping 网页端或 API 查询，或者查看浏览器开发者工具中的网络请求。

**Q: 支持哪些交易类型？**  
A: 目前支持 2（收入）和 3（支出）。

**Q: 可以修改已记录的账单吗？**  
A: 此工具仅支持添加新记录，修改需要调用其他 API 端点。
