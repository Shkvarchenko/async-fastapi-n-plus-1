from pydantic import BaseModel, ConfigDict,Field
from uuid import UUID

class CreateItem(BaseModel):
    name: str
    price: int = Field(..., gt=0) 
    stock: int = Field(..., ge=0)
    
class UpdateItem(BaseModel):
    name: str | None = None
    price: int | None = Field(None, gt=0)
    stock: int | None = Field(None, ge=0)

class ItemSchema(CreateItem):
    id: UUID
    model_config = ConfigDict(from_attributes=True)
    
class UserCreate(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str
    refresh_token: str
    
class RefreshTokenRequest(BaseModel):
    refresh_token: str