# AgentOutput

**面向大语言模型（LLM）应用的轻量级结构化输出解析、校验与修复工具库。**

AgentOutput 是一个小巧且不依赖特定模型服务商的 Python 库，用于从大语言模型的响应中提取 JSON，并使用 Pydantic 或 JSON Schema 对其进行校验。

## 功能特性

- 从普通文本和 Markdown 代码块中提取 JSON
- 使用 Pydantic v2 校验输出
- 使用 JSON Schema（Draft 2020-12）校验输出
- 提供结构化的校验错误信息
- 在安全的前提下进行保守的本地 JSON 语法修复
- 不依赖任何模型服务商
- 无需服务器、数据库或外部服务

## 安装

```bash
pip install agent-output
```

本地开发环境安装：

```bash
git clone https://github.com/fi5page/agent-output.git
cd agent-output
python -m pip install -e ".[dev]"
pytest
```

## 快速开始

```python
from agent_output import parse_json

response = '''\n这是处理结果：\n```json\n{"name": "Ada", "skills": ["Python", "AI"]}\n```\n'''
data = parse_json(response)
print(data["name"])  # Ada
```

## 使用 Pydantic 进行校验

```python
from pydantic import BaseModel, Field
from agent_output import parse

class Product(BaseModel):
    name: str
    price: float = Field(gt=0)
    tags: list[str]

result = parse(
    '{"name": "Keyboard", "price": 79.9, "tags": ["usb", "mechanical"]}',
    model=Product,
)
print(result.name)
```

## 使用 JSON Schema 进行校验

```python
from agent_output import parse

schema = {
    "type": "object",
    "properties": {"name": {"type": "string"}, "age": {"type": "integer"}},
    "required": ["name", "age"],
    "additionalProperties": False,
}
data = parse('{"name": "Ada", "age": 36}', schema=schema)
```

## 保守的 JSON 修复

```python
from agent_output import repair_json

data = repair_json('{"name": "Ada", "skills": ["Python",],}')
```

修复功能只会移除多余的尾随逗号，并在安全的情况下补全缺失的右括号。它**不会**编造数据，也不会修正语义或类型错误。对于不安全或存在歧义的输入，会抛出 `RepairError` 异常。

## API 接口

| 函数 | 说明 |
|---|---|
| `parse_json(text)` | 从文本中提取并解析 JSON 值 |
| `parse(text, model=...)` | 使用 Pydantic 模型解析并校验数据 |
| `parse(text, schema=...)` | 使用 JSON Schema 解析并校验数据 |
| `validate(data, schema)` | 校验已有的 Python 数据 |
| `repair_json(text)` | 对 JSON 应用保守的语法修复 |

## 错误处理

```python
from agent_output import parse, ParseError, ValidationError

try:
    result = parse(response, model=Product)
except ParseError as exc:
    print("无法解析 JSON：", exc)
except ValidationError as exc:
    print("数据未通过结构校验：", exc.errors)
```

## 安全性与限制

- AgentOutput 不会调用大语言模型，也不会通过网络发送数据。
- 请避免记录或暴露模型响应中包含的密码、密钥等敏感信息。
- 解析时会选择找到的第一个有效 JSON 值。如果响应中包含多个对象，请在上游流程中先进行区分。
- JSON 解析不能替代业务规则校验或权限验证。

## 开发

```bash
python -m pip install -e ".[dev]"
pytest
```

## 许可证

本项目采用 MIT 许可证。详情请参阅 [LICENSE](LICENSE)。
