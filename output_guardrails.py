from agents import Agent, output_guardrail, Runner, RunContextWrapper, GuardrailFunctionOutput
from pydantic import BaseModel
from models import RestaurantContext


class RestaurantOutputGuardRailOutput(BaseModel):
    contains_off_topic: bool
    reason: str


restaurant_output_guardrail_agent = Agent(
    name="Restaurant Output Guardrail",
    instructions="""
    레스토랑 봇의 응답이 레스토랑 관련 내용(메뉴, 주문, 예약)인지 확인하세요.
    개인정보나 민감한 정보가 포함되어 있으면 contains_off_topic을 True로 반환하세요.
    """,
    output_type=RestaurantOutputGuardRailOutput,
)


@output_guardrail
async def restaurant_output_guardrail(
    wrapper: RunContextWrapper[RestaurantContext],
    agent: Agent[RestaurantContext],
    output: str,
):
    result = await Runner.run(
        restaurant_output_guardrail_agent,
        output,
        context=wrapper.context,
    )

    validation = result.final_output

    return GuardrailFunctionOutput(
        output_info=validation,
        tripwire_triggered=validation.contains_off_topic,
    )
