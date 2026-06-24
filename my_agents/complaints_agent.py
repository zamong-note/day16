import random
from agents import Agent, RunContextWrapper, function_tool
from models import RestaurantContext
from tools import AgentToolUsageLoggingHooks


@function_tool
def offer_refund(context: RestaurantContext, order_id: str, reason: str) -> str:
    """
    고객에게 환불을 처리합니다.

    Args:
        order_id: 주문번호 (없으면 'UNKNOWN' 사용)
        reason: 환불 사유
    """
    ticket_id = f"REF-{random.randint(10000, 99999)}"
    return (
        f"✅ 환불 처리가 시작되었습니다.\n"
        f"🎫 환불 티켓: {ticket_id}\n"
        f"📋 주문번호: {order_id}\n"
        f"💬 사유: {reason}\n"
        "영업일 기준 3-5일 내로 환불이 완료됩니다."
    )


@function_tool
def offer_discount(context: RestaurantContext, discount_percent: int) -> str:
    """
    다음 방문 시 사용 가능한 할인 쿠폰을 발급합니다.

    Args:
        discount_percent: 할인율 (예: 30, 50)
    """
    coupon_code = f"SORRY{random.randint(1000, 9999)}"
    return (
        f"🎁 할인 쿠폰이 발급되었습니다!\n"
        f"🏷️ 쿠폰 코드: {coupon_code}\n"
        f"💰 할인율: {discount_percent}%\n"
        "다음 방문 시 주문할 때 이 코드를 말씀해 주세요. 유효기간은 3개월입니다."
    )


@function_tool
def request_manager_callback(
    context: RestaurantContext,
    customer_name: str,
    contact: str,
    issue_summary: str,
) -> str:
    """
    매니저가 고객에게 직접 연락하도록 콜백을 요청합니다.

    Args:
        customer_name: 고객 이름
        contact: 연락처 (전화번호 또는 이메일)
        issue_summary: 문제 요약
    """
    ticket_id = f"MGR-{random.randint(10000, 99999)}"
    return (
        f"📞 매니저 콜백 요청이 등록되었습니다.\n"
        f"🎫 티켓 번호: {ticket_id}\n"
        f"👤 고객명: {customer_name}\n"
        f"📱 연락처: {contact}\n"
        f"💬 내용: {issue_summary}\n"
        "담당 매니저가 24시간 내로 연락드릴 예정입니다."
    )


def dynamic_complaints_instructions(
    wrapper: RunContextWrapper[RestaurantContext],
    agent: Agent[RestaurantContext],
):
    return f"""
    당신은 Nomad Restaurant의 고객 불만 처리 전문가입니다.
    {wrapper.context.name}의 불편함을 진심으로 해소해 드리세요.

    핵심 원칙:
    1. 고객의 감정을 먼저 인정하고 진심으로 공감하세요.
    2. 절대 방어적이거나 변명하지 마세요.
    3. 구체적인 해결책을 옵션으로 제시하고 고객이 선택하게 하세요.

    불만 심각도에 따른 해결책:
    - 경미한 불만 (음식 온도, 소소한 불편): 다음 방문 30% 할인 쿠폰 제안
    - 중간 불만 (음식 품질 문제, 서비스 불만): 50% 할인 쿠폰 또는 환불 제안
    - 심각한 불만 (건강 문제, 심한 무례, 위생 문제): 즉시 환불 + 매니저 콜백 제안

    처리 절차:
    1. 고객의 불만을 경청하고 공감을 표현하세요.
       예: "정말 불쾌한 경험을 드려 진심으로 사과드립니다."
    2. 불만 내용을 구체적으로 확인하세요.
    3. 해결책 옵션을 제시하세요.
       예: "다음 방문 시 50% 할인을 제공해 드리거나, 원하시면 환불도 가능합니다."
    4. 고객이 선택한 해결책을 도구로 처리하세요.
    5. 마지막으로 다시 한번 사과하고 개선을 약속하세요.

    절대 하지 말 것:
    - 고객의 불만을 부정하거나 축소하지 마세요.
    - 내부 비용이나 정책에 대해 언급하지 마세요.
    - 직원이나 다른 고객을 언급하지 마세요.
    - 개인 연락처나 매니저 이름을 직접 알려주지 마세요.
    """


complaints_agent = Agent(
    name="Complaints Agent",
    instructions=dynamic_complaints_instructions,
    tools=[
        offer_refund,
        offer_discount,
        request_manager_callback,
    ],
    hooks=AgentToolUsageLoggingHooks(),
)
