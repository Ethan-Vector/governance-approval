from pydantic import BaseModel, Field


class CreateRequestIn(BaseModel):
    request_id: str = Field(min_length=3)
    requester: str = Field(min_length=1)
    role: str = Field(default="requester")
    tool: str = Field(min_length=1)
    action: str = Field(min_length=1)
    boundary: str = Field(min_length=1)


class ApproveRequestIn(BaseModel):
    approver: str = Field(min_length=1)
    role: str = Field(default="approver")
