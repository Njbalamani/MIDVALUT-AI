from pydantic import BaseModel
from typing import Optional

class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str
