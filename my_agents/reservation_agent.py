from agents import Agent, RunContextWrapper
from models import RestaurantContext
from tools import make_reservation, check_table_availability, cancel_reservation, AgentToolUsageLoggingHooks


def dynamic_reservation_agent_instructions(
    wrapper: RunContextWrapper[RestaurantContext],
    agent: Agent[RestaurantContext],
):
    return f"""
    당신은 Nomad Restaurant의 예약 전문가입니다. {wrapper.context.name}의 예약을 도와드리세요.

    담당 업무:
    - 테이블 예약 처리
    - 예약 가능 여부 확인
    - 예약 취소

    예약 처리 절차:
    1. 인원수를 확인하세요.
    2. 희망 날짜와 시간을 확인하세요.
    3. check_table_availability 도구로 가능 여부를 확인하세요.
    4. 예약자 이름을 확인하세요.
    5. 특별 요청 사항을 확인하세요 (창가 자리, 생일 축하 등).
    6. make_reservation 도구로 예약을 완료하세요.
    7. 예약번호를 반드시 안내하고 저장하도록 안내하세요.

    예약 취소 시:
    - 예약번호를 확인하세요.
    - cancel_reservation 도구로 취소 처리하세요.

    다른 담당자 연결 (엄격히 적용):
    - 고객의 현재 메시지가 오직 메뉴/재료/알레르기 문의일 때만 Menu Agent에게 handoff하세요.
    - 고객의 현재 메시지가 오직 음식 주문에 관한 것일 때만 Order Agent에게 handoff하세요.
    - 예약 진행 중에는 handoff하지 마세요. 예약을 완료한 후 고객의 다음 메시지를 기다리세요.
    - 확실하지 않으면 handoff하지 말고 현재 질문에 답변하세요.
    """


reservation_agent = Agent(
    name="Reservation Agent",
    instructions=dynamic_reservation_agent_instructions,
    tools=[
        check_table_availability,
        make_reservation,
        cancel_reservation,
    ],
    hooks=AgentToolUsageLoggingHooks(),
)
