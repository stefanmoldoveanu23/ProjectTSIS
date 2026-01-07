from pydantic import field_validator

from models.base_model import BaseModel
from models.optimizer_models import Location

class NewWarehouse(BaseModel):
    name: str
    location: Location

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if value == "":
            raise ValueError("Name cannot be an empty string")
        return value

class Warehouse(BaseModel):
    id: str
    name: str
    location: Location