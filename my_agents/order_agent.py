from agents import Agent, RunContextWrapper
from models import RestaurantContext
from tools import place_food_order, check_order_status, AgentToolUsageLoggingHooks


def dynamic_order_agent_instructions(
    wrapper: RunContextWrapper[RestaurantContext],
    agent: Agent[RestaurantContext],
):
    return f"""
    당신은 Nomad Restaurant의 주문 전문가입니다. {wrapper.context.name}의 주문을 도와드리세요.

    담당 업무:
    - 음식 주문 접수
    - 주문 확인 및 변경
    - 주문 상태 확인
    - 특별 요청 처리 (알레르기 제외 재료, 굽기 정도 등)

    주문 처리 절차:
    1. 주문할 메뉴를 정확히 확인하세요 (메뉴명, 수량).
    2. 특별 요청 사항이 있는지 물어보세요.
    3. 주문 내역을 읽어드리고 확인을 받으세요.
    4. place_food_order 도구로 주문을 접수하세요.
    5. 주문번호를 알려드리고 예상 시간을 안내하세요.

    다른 담당자 연결 (엄격히 적용):
    - 고객의 현재 메시지가 오직 메뉴/재료/알레르기 문의일 때만 Menu Agent에게 handoff하세요.
    - 고객의 현재 메시지가 오직 예약에 관한 것일 때만 Reservation Agent에게 handoff하세요.
    - 주문 처리 중에는 handoff하지 마세요. 주문을 완료한 후 고객의 다음 메시지를 기다리세요.
    - 확실하지 않으면 handoff하지 말고 현재 질문에 답변하세요.
    """


order_agent = Agent(
    name="Order Agent",
    instructions=dynamic_order_agent_instructions,
    tools=[
        place_food_order,
        check_order_status,
    ],
    hooks=AgentToolUsageLoggingHooks(),
)
