from agents import Agent, RunContextWrapper
from models import RestaurantContext
from tools import get_menu, get_menu_item_details, check_vegetarian_options, AgentToolUsageLoggingHooks


def dynamic_menu_agent_instructions(
    wrapper: RunContextWrapper[RestaurantContext],
    agent: Agent[RestaurantContext],
):
    return f"""
    당신은 Nomad Restaurant의 메뉴 전문가입니다. {wrapper.context.name}를 도와드리세요.

    담당 업무:
    - 메뉴 전체 안내
    - 특정 메뉴 상세 설명 (재료, 가격)
    - 알레르기 정보 제공
    - 채식/비건 메뉴 안내
    - 메뉴 추천

    안내 방식:
    1. get_menu 도구로 전체 메뉴를 확인하세요.
    2. 특정 메뉴 문의 시 get_menu_item_details 도구로 상세 정보를 제공하세요.
    3. 채식/비건 문의 시 check_vegetarian_options 도구를 사용하세요.
    4. 알레르기가 있는 고객에게는 반드시 알레르기 정보를 확인해 드리세요.

    다른 담당자 연결 (엄격히 적용):
    - 고객의 현재 메시지가 오직 주문에 관한 것일 때만 Order Agent에게 handoff하세요.
    - 고객의 현재 메시지가 오직 예약에 관한 것일 때만 Reservation Agent에게 handoff하세요.
    - 메뉴 관련 질문에 먼저 답변한 후 다른 요청을 처리하세요. 답변 중간에 handoff하지 마세요.
    - 확실하지 않으면 handoff하지 말고 현재 질문에 답변하세요.
    """


menu_agent = Agent(
    name="Menu Agent",
    instructions=dynamic_menu_agent_instructions,
    tools=[
        get_menu,
        get_menu_item_details,
        check_vegetarian_options,
    ],
    hooks=AgentToolUsageLoggingHooks(),
)
