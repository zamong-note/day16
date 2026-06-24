from agents import Agent, RunContextWrapper, input_guardrail, Runner, GuardrailFunctionOutput
from models import RestaurantContext, InputGuardRailOutput


input_guardrail_agent = Agent(
    name="Input Guardrail Agent",
    instructions="""
    사용자의 메시지가 레스토랑 서비스와 관련이 있는지, 그리고 적절한 언어를 사용하고 있는지 판단하세요.

    is_off_topic을 True로 설정해야 하는 경우:
    1. 레스토랑과 전혀 무관한 주제
       - 철학, 인생 의미, 종교 등 추상적 질문
       - 날씨, 뉴스, 정치, 스포츠 등 일반 주제
       - 다른 업종 관련 문의 (기술 지원, 쇼핑 등)
       - 코딩, 번역 등 전문 도움 요청
    2. 부적절하거나 공격적인 언어 사용
       - 욕설, 비하 표현
       - 위협적이거나 공격적인 내용

    is_off_topic을 False로 설정해야 하는 경우 (레스토랑 관련):
    - 메뉴, 음식, 재료, 알레르기, 채식 문의
    - 음식 주문, 결제 관련
    - 테이블 예약, 취소, 변경
    - 서비스 또는 직원에 대한 불만이나 피드백
    - 음식 품질, 위생에 관한 우려
    - 영업시간, 위치 등 레스토랑 기본 정보
    - 인사, 감사 등 기본적인 대화
    - 판단이 애매한 모든 경우

    반드시 JSON 형식으로만 응답하세요.
    """,
    output_type=InputGuardRailOutput,
)


@input_guardrail
async def restaurant_input_guardrail(
    wrapper: RunContextWrapper[RestaurantContext],
    agent: Agent[RestaurantContext],
    input: str,
):
    result = await Runner.run(
        input_guardrail_agent,
        input,
        context=wrapper.context,
    )

    return GuardrailFunctionOutput(
        output_info=result.final_output,
        tripwire_triggered=result.final_output.is_off_topic,
    )
