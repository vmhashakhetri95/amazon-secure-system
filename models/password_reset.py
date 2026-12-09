from pydantic import BaseModel, EmailStr, Field, ConfigDict

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    model_config= ConfigDict(extra="forbid")

    token: str=Field(min_length=20, max_length=200)
    new_password: str= Field(min_length=8, max_length=128)