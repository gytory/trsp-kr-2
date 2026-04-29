from fastapi import FastAPI
from pydantic import BaseModel
from pydantic import BaseModel, Field, field_validator
from typing import Optional
import re

class UserCreate(BaseModel):
    name:str = Field(..., description="Имя пользователя обязательно")
    email:str = Field(..., description="Email обязателен")
    age:int | None = Field(default=None, gt = 0, description="Возраст должен быть Больше нуля")
    is_subscribed:bool | None = Field(default=None)

    @field_validator('email', mode='after')
    @classmethod
    def validate_email(cls, v):
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        if not re.match(pattern, v):
            raise ValueError('Неверный формат email')
        return v

app = FastAPI()

@app.post("/create_user")
async def get_user(user: UserCreate):
    return user