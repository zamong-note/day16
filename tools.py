import streamlit as st
from agents import function_tool, AgentHooks, Agent, Tool, RunContextWrapper
from models import RestaurantContext
import random

RESTAURANT_MENU = {
    "파스타": [
        {"name": "토마토 파스타", "price": 13000, "allergens": ["글루텐", "계란"], "vegetarian": True},
        {"name": "크림 파스타", "price": 14000, "allergens": ["글루텐", "유제품", "계란"], "vegetarian": True},
        {"name": "명란 파스타", "price": 15000, "allergens": ["글루텐", "계란", "어류"], "vegetarian": False},
    ],
    "샐러드": [
        {"name": "그린 샐러드", "price": 10000, "allergens": [], "vegetarian": True, "vegan": True},
        {"name": "시저 샐러드", "price": 12000, "allergens": ["유제품", "어류(안초비)"], "vegetarian": False},
        {"name": "아보카도 샐러드", "price": 13000, "allergens": [], "vegetarian": True, "vegan": True},
    ],
    "메인": [
        {"name": "안심 스테이크", "price": 35000, "allergens": [], "vegetarian": False},
        {"name": "등심 스테이크", "price": 30000, "allergens": [], "vegetarian": False},
        {"name": "연어 스테이크", "price": 28000, "allergens": ["어류"], "vegetarian": False},
    ],
    "리조또": [
        {"name": "버섯 리조또", "price": 14000, "allergens": ["글루텐", "유제품"], "vegetarian": True},
        {"name": "새우 리조또", "price": 16000, "allergens": ["갑각류", "글루텐", "유제품"], "vegetarian": False},
    ],
    "음료": [
        {"name": "아메리카노", "price": 5000, "allergens": [], "vegetarian": True, "vegan": True},
        {"name": "카페 라테", "price": 6000, "allergens": ["유제품"], "vegetarian": True},
        {"name": "오렌지 주스", "price": 5000, "allergens": [], "vegetarian": True, "vegan": True},
    ],
}


@function_tool
def get_menu(context: RestaurantContext) -> str:
    """레스토랑의 전체 메뉴를 반환합니다."""
    menu_text = "🍽️ Nomad Restaurant 메뉴\n\n"
    for category, items in RESTAURANT_MENU.items():
        menu_text += f"[{category}]\n"
        for item in items:
            veg_icon = " 🌿" if item.get("vegetarian") else ""
            menu_text += f"  • {item['name']}{veg_icon} - ₩{item['price']:,}\n"
        menu_text += "\n"
    menu_text += "🌿 = 채식 가능"
    return menu_text


@function_tool
def get_menu_item_details(context: RestaurantContext, item_name: str) -> str:
    """
    특정 메뉴 아이템의 상세 정보와 알레르기 정보를 반환합니다.

    Args:
        item_name: 메뉴 아이템 이름
    """
    for category, items in RESTAURANT_MENU.items():
        for item in items:
            if item_name.lower() in item["name"].lower():
                allergens = ", ".join(item["allergens"]) if item["allergens"] else "없음"
                veg_status = "채식 가능" if item.get("vegetarian") else "비채식"
                vegan_note = " / 비건 가능" if item.get("vegan") else ""
                return (
                    f"📋 {item['name']}\n"
                    f"카테고리: {category}\n"
                    f"가격: ₩{item['price']:,}\n"
                    f"알레르기 정보: {allergens}\n"
                    f"{veg_status}{vegan_note}"
                )
    return f"'{item_name}' 메뉴를 찾을 수 없습니다. 메뉴판을 다시 확인해 주세요."


@function_tool
def check_vegetarian_options(context: RestaurantContext) -> str:
    """채식 및 비건 메뉴 옵션을 반환합니다."""
    veg_items = []
    vegan_items = []
    for category, items in RESTAURANT_MENU.items():
        for item in items:
            if item.get("vegan"):
                vegan_items.append(f"  • {item['name']} (₩{item['price']:,}) [{category}]")
            elif item.get("vegetarian"):
                veg_items.append(f"  • {item['name']} (₩{item['price']:,}) [{category}]")

    result = "🌿 채식/비건 메뉴\n\n"
    result += "비건 (Vegan):\n" + "\n".join(vegan_items) + "\n\n"
    result += "채식 (Vegetarian):\n" + "\n".join(veg_items)
    return result


@function_tool
def place_food_order(context: RestaurantContext, items: str, special_requests: str = "") -> str:
    """
    음식 주문을 접수합니다.

    Args:
        items: 주문할 메뉴 목록 (예: "토마토 파스타 1개, 그린 샐러드 1개")
        special_requests: 특별 요청 사항 (선택 사항)
    """
    order_id = f"ORD-{random.randint(10000, 99999)}"
    estimated_time = random.randint(15, 30)
    table = context.table_number if context.table_number > 0 else "미지정"

    return (
        f"✅ 주문이 접수되었습니다!\n"
        f"📋 주문번호: {order_id}\n"
        f"🍽️ 주문 내역: {items}\n"
        f"🪑 테이블: {table}\n"
        f"⏱️ 예상 소요 시간: {estimated_time}분\n"
        f"💬 특별 요청: {special_requests if special_requests else '없음'}"
    )


@function_tool
def check_order_status(context: RestaurantContext, order_id: str) -> str:
    """
    주문 상태를 확인합니다.

    Args:
        order_id: 주문번호
    """
    statuses = ["접수 완료", "조리 중", "서빙 준비 중", "서빙 완료"]
    current_status = random.choice(statuses)
    remaining_time = random.randint(0, 20)

    return (
        f"📦 주문 상태: {order_id}\n"
        f"🔄 현재 상태: {current_status}\n"
        f"⏱️ 예상 대기 시간: {remaining_time}분"
    )


@function_tool
def check_table_availability(context: RestaurantContext, date: str, time: str, party_size: int) -> str:
    """
    테이블 예약 가능 여부를 확인합니다.

    Args:
        date: 예약 날짜 (예: "2024-12-25")
        time: 예약 시간 (예: "19:00")
        party_size: 인원수
    """
    available = random.choice([True, True, True, False])
    if available:
        return (
            f"✅ 예약 가능합니다!\n"
            f"📅 날짜: {date}\n"
            f"⏰ 시간: {time}\n"
            f"👥 인원: {party_size}명\n"
            "예약을 확정하려면 예약자 이름을 알려주세요."
        )
    else:
        return (
            f"❌ {date} {time}에는 {party_size}명 자리가 없습니다.\n"
            "다른 시간대를 원하시면 알려주세요."
        )


@function_tool
def make_reservation(
    context: RestaurantContext,
    guest_name: str,
    date: str,
    time: str,
    party_size: int,
    special_requests: str = "",
) -> str:
    """
    테이블을 예약합니다.

    Args:
        guest_name: 예약자 이름
        date: 예약 날짜 (예: "2024-12-25")
        time: 예약 시간 (예: "19:00")
        party_size: 인원수
        special_requests: 특별 요청 (예: "창가 자리", 선택 사항)
    """
    reservation_id = f"RES-{random.randint(10000, 99999)}"
    table_number = random.randint(1, 20)

    return (
        f"🎉 예약이 완료되었습니다!\n"
        f"📋 예약번호: {reservation_id}\n"
        f"👤 예약자: {guest_name}\n"
        f"📅 날짜: {date}\n"
        f"⏰ 시간: {time}\n"
        f"👥 인원: {party_size}명\n"
        f"🪑 배정 테이블: {table_number}번\n"
        f"💬 특별 요청: {special_requests if special_requests else '없음'}\n\n"
        "예약 변경/취소는 최소 2시간 전에 연락해 주세요."
    )


@function_tool
def cancel_reservation(context: RestaurantContext, reservation_id: str) -> str:
    """
    예약을 취소합니다.

    Args:
        reservation_id: 예약번호
    """
    return (
        f"✅ 예약이 취소되었습니다.\n"
        f"📋 취소된 예약번호: {reservation_id}\n"
        "다음에 또 방문해 주세요!"
    )


class AgentToolUsageLoggingHooks(AgentHooks):

    async def on_tool_start(
        self,
        context: RunContextWrapper[RestaurantContext],
        agent: Agent[RestaurantContext],
        tool: Tool,
    ):
        with st.sidebar:
            st.write(f"**{agent.name}** 도구 실행 중: `{tool.name}`")

    async def on_tool_end(
        self,
        context: RunContextWrapper[RestaurantContext],
        agent: Agent[RestaurantContext],
        tool: Tool,
        result: str,
    ):
        with st.sidebar:
            st.write(f"**{agent.name}** 도구 완료: `{tool.name}`")
            st.code(result)

    async def on_handoff(
        self,
        context: RunContextWrapper[RestaurantContext],
        agent: Agent[RestaurantContext],
        source: Agent[RestaurantContext],
    ):
        with st.sidebar:
            st.write(f"🔄 Handoff: **{source.name}** → **{agent.name}**")

    async def on_start(
        self,
        context: RunContextWrapper[RestaurantContext],
        agent: Agent[RestaurantContext],
    ):
        with st.sidebar:
            st.write(f"🚀 **{agent.name}** 활성화")

    async def on_end(
        self,
        context: RunContextWrapper[RestaurantContext],
        agent: Agent[RestaurantContext],
        output,
    ):
        with st.sidebar:
            st.write(f"🏁 **{agent.name}** 완료")
