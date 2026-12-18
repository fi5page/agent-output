from pydantic import BaseModel, Field
from agent_output import parse
class Product(BaseModel):
    name: str
    price: float = Field(gt=0)
    tags: list[str]
response = '{"name": "Keyboard", "price": 79.9, "tags": ["usb", "mechanical"]}'
product = parse(response, model=Product)
print(product.model_dump())
