from pydantic import BaseModel, Field, ConfigDict

class ProductCreate(BaseModel):
    model_config=ConfigDict(extra="forbid")

    name: str=Field(min_length=2, max_length=150)
    description: str | None =None
    price: float=Field(ge=0)
    stock: int =Field(ge=0)


class ProductUpdate(BaseModel):
    model_config=ConfigDict(extra="forbid")
    name: str | None= Field(default=None, min_length=2,max_length=150)
    description:str |None=None
    price :float | None=Field(default=None, ge=0)
    stock: int | None=Field(default=None, ge=0)