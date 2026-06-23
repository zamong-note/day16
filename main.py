import dotenv
dotenv.load_dotenv()

import asyncio
import streamlit as st
from agents import Runner, SQLiteSession
from models import RestaurantContext
from my_agents.triage_agent import triage_agent

st.set_page_config(page_title="Nomad Restaurant Bot", page_icon="🍽️")
st.title("🍽️ Nomad Restaurant")
st.caption("무엇을 도와드릴까요? 메뉴 안내, 주문, 예약을 도와드립니다.")

if "messages" not in st.session_state:
    st.session_state["messages"] = []
if "session" not in st.session_state:
    st.session_state["session"] = SQLiteSession(
        "chat-history",
        "restaurant-memory.db",
    )
if "agent" not in st.session_state:
    st.session_state["agent"] = triage_agent
if "pending_handoffs" not in st.session_state:
    st.session_state["pending_handoffs"] = []

restaurant_ctx = RestaurantContext(
    customer_id=1,
    name="손님",
    table_number=0,
)

# Render existing messages
for msg in st.session_state["messages"]:
    if msg.get("type") == "handoff":
        st.info(f"🔄 {msg['content']}")
    else:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

# Chat input
if prompt := st.chat_input("메시지를 입력하세요..."):
    st.session_state["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.spinner("처리 중..."):
        result = asyncio.run(
            Runner.run(
                st.session_state["agent"],
                prompt,
                session=st.session_state["session"],
                context=restaurant_ctx,
                max_turns=30,
            )
        )

    # Show handoff notifications collected during the run
    for handoff_msg in st.session_state["pending_handoffs"]:
        st.info(f"🔄 {handoff_msg}")
        st.session_state["messages"].append({"type": "handoff", "content": handoff_msg})
    st.session_state["pending_handoffs"] = []

    # Show agent response
    response = result.final_output
    with st.chat_message("assistant"):
        st.write(response)
    st.session_state["messages"].append({"role": "assistant", "content": response})
    st.session_state["agent"] = result.last_agent

    st.rerun()

# Sidebar
with st.sidebar:
    st.header("정보")
    current_agent = st.session_state["agent"].name
    st.write(f"현재 담당자: **{current_agent}**")
    st.divider()
    if st.button("대화 초기화"):
        asyncio.run(st.session_state["session"].clear_session())
        st.session_state["messages"] = []
        st.session_state["agent"] = triage_agent
        st.session_state["pending_handoffs"] = []
        st.rerun()
