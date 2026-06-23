from pydantic import BaseModel


class RestaurantContext(BaseModel):
    customer_id: int
    name: str
    table_number: int = 0


class InputGuardRailOutput(BaseModel):
    is_off_topic: bool
    reason: str


class HandoffData(BaseModel):
    to_agent_name: str
    request_type: str
    request_description: str
    reason: str
