import string
from typing import Optional
import bcrypt
import secrets

from models.base_model import BaseModel
from pydantic import EmailStr, field_validator
from enum import IntEnum


class UserType(IntEnum):
    ADMIN = 0
    COURIER = 1
    MANAGER = 2


class UserEntry(BaseModel):
    id: Optional[str] = None
    name: str
    email: str
    password: str
    user_type: UserType
    email_code: Optional[str] = None

class NewUser(BaseModel):
    name: str
    email: EmailStr
    password: str

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if value == "":
            raise ValueError("Name cannot be an empty string")
        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters")
        if not any(char.isdigit() for char in value):
            raise ValueError("Password must contain at least one digit")
        if not any(char.isupper() for char in value):
            raise ValueError("Password must contain at least one uppercase letter")
        if all(char.isalnum() or char.isspace() for char in value):
            raise ValueError("Password must contain at least one symbol")
        return value

    def into_entry(self) -> UserEntry:
        return UserEntry(
            name=self.name,
            email=str(self.email),
            password=bcrypt.hashpw(self.password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8'),
            user_type=UserType.ADMIN,
            email_code="".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(32))
        )

class UserUpdate(BaseModel):
    name: Optional[str] = None

class LogInUser(BaseModel):
    email: EmailStr
    password: str

class User(BaseModel):
    id: str
    name: str
    email: str
    user_type: UserType

    @staticmethod
    def class_user_type() -> UserType:
        return UserType.ADMIN