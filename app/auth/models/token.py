from pydantic import BaseModel

class LoginRequest(BaseModel):
    code: str
    state: str