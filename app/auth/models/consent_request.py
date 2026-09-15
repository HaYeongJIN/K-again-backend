from pydantic import BaseModel


class ConsentRequest(BaseModel):
    agreed_to_terms_of_service: bool
    agreed_to_privacy_policy: bool
