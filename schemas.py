from decimal import Decimal

from pydantic import BaseModel, ConfigDict, field_validator


class UserIn(BaseModel):
    name: str
    email: str


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    model_config = ConfigDict(from_attributes=True)


class OrderOut(BaseModel):
    id: int

    product_name: str

    user_id: int
    user: UserOut

    model_config = ConfigDict(from_attributes=True)


class UserUpdate(BaseModel):
    name: str | None = None
    email: str | None = None

    @field_validator("name", "email", mode="before")
    @classmethod
    def validate_name_email(cls, value):
        if value is None:
            raise ValueError("Name and Email cannot be None")
        return value


class BitcoinPriceOut(BaseModel):
    bitcoin_price: Decimal
