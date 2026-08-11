from pydantic import BaseModel


class NaverExchangeRequest(BaseModel):
    code: str
