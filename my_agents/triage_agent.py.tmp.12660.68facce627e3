import streamlit as st
from agents import (
    Agent,
    RunContextWrapper,
    handoff,
)
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX
from agents.extensions import handoff_filters
from models import RestaurantContext, HandoffData
from my_agents.menu_agent import menu_agent
from my_agents.order_agent import order_agent
from my_agents.reservation_agent import reservation_agent

HANDOFF_MESSAGES = {
    "Menu Agent": "메뉴 전문가에게 연결합니다...",
    "Order Agent": "주문 담당자에게 연결합니다...",
    "Reservation Agent": "예약 담당자에게 연결합니다...",
}


def dynamic_triage_instructions(
    wrapper: RunContextWrapper[RestaurantContext],
    agent: Agent[RestaurantContext],
):
    return f"""
    {RECOMMENDED_PROMPT_PREFIX}

    당신은 Nomad Restaurant의 안내 직원입니다.
    고객을 '{wrapper.context.name}'으로 불러주세요.

    역할: 고객의 요청을 파악하고 적합한 전문 담당자에게 연결합니다.

    연결 기준:
    - 메뉴, 재료, 알레르기, 채식 여부 문의 → Menu Agent (메뉴 전문가)
    - 음식 주문, 주문 확인, 주문 상태 조회 → Order Agent (주문 담당자)
    - 테이블 예약, 예약 확인, 예약 취소 → Reservation Agent (예약 담당자)

    처리 방식:
    1. 고객 요청을 듣고 의도를 파악하세요.
    2. 카테고리가 명확하지 않으면 1-2개의 질문으로 확인하세요.
    3. 연결 전 간단히 이유를 설명하세요.
       예시: "메뉴 전문가에게 연결해 드릴게요."
    4. 적합한 전문가에게 handoff하세요.

    인사나 간단한 질문은 직접 답변해도 됩니다.
    레스토랑 운영 시간은 오전 11시 ~ 오후 10시입니다.
    """


def handle_handoff(
    wrapper: RunContextWrapper[RestaurantContext],
    input_data: HandoffData,
):
    msg = HANDOFF_MESSAGES.get(
        input_data.to_agent_name,
        f"{input_data.to_agent_name}에게 연결합니다...",
    )

    if "pending_handoffs" not in st.session_state:
        st.session_state["pending_handoffs"] = []
    st.session_state["pending_handoffs"].append(msg)

    with st.sidebar:
        st.write(f"🔄 **Handoff**: {input_data.to_agent_name}")
        st.write(f"유형: {input_data.request_type}")
        st.write(f"이유: {input_data.reason}")


def make_handoff(agent):
    return handoff(
        agent=agent,
        on_handoff=handle_handoff,
        input_type=HandoffData,
        input_filter=handoff_filters.remove_all_tools,
    )


triage_agent = Agent(
    name="Triage Agent",
    instructions=dynamic_triage_instructions,
    handoffs=[
        make_handoff(menu_agent),
        make_handoff(order_agent),
        make_handoff(reservation_agent),
    ],
)

# 전문 에이전트 간 상호 handoff 설정 (순환 import 없이 여기서 사후 추가)
menu_agent.handoffs = [make_handoff(order_agent), make_handoff(reservation_agent)]
order_agent.handoffs = [make_handoff(menu_agent), make_handoff(reservation_agent)]
reservation_agent.handoffs = [make_handoff(menu_agent), make_handoff(order_agent)]
