import logging
import time
import json
import streamlit as st
import pandas as pd

from agent import Agent
from llm_client import LLMClient
from conversation_context import ConversationContext
from tools.tools import tools
from embedding_generator import generate_and_save_embeddings
import session_manager as sm

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

st.set_page_config(
    page_title="AI Math Tutor",
    page_icon="🤖",
    layout="wide"
)

st.markdown("""
    <style>
        .block-container { padding-top: 1.5rem !important; }
        [data-testid="stSidebar"] > div:first-child { padding-top: 1.5rem !important; }
        header[data-testid="stHeader"] { background: transparent !important; }
    </style>
""", unsafe_allow_html=True)

def init_active_session(session_id=None):
    if not session_id:
        session_id = sm.create_new_session_id()
        st.session_state.current_session_id = session_id
        st.session_state.session_title = "Discuție Nouă"
        st.session_state.chat_history = []
        st.session_state.metrics = {"input_tokens": 0, "output_tokens": 0, "turn_history": []}
    else:
        data = sm.load_session(session_id)
        if data:
            st.session_state.current_session_id = data["id"]
            st.session_state.session_title = data["title"]
            st.session_state.chat_history = data.get("messages", [])
            st.session_state.metrics = data.get("metrics", {"input_tokens": 0, "output_tokens": 0, "turn_history": []})

    ctx = ConversationContext()
    ctx.input_tokens = st.session_state.metrics["input_tokens"]
    ctx.output_tokens = st.session_state.metrics["output_tokens"]

    for msg in st.session_state.chat_history:
        role_label = "user" if msg["role"] == "🧑‍🎓" else "assistant"
        ctx.messages.append({"role": role_label, "content": msg["content"]})
        
    st.session_state.context = ctx
    st.session_state.agent = Agent(st.session_state.llm_client, ctx, tools=tools)

if "agent" not in st.session_state:
    with st.spinner("Se încarcă baza de cunoștințe (Embeddings)..."):
        generate_and_save_embeddings()
    
    st.session_state.llm_client = LLMClient()
    
    saved_sessions = sm.get_all_sessions()
    if saved_sessions:
        init_active_session(saved_sessions[0]["id"])
    else:
        init_active_session()

st.title("Ricky Roads - Math Tutor")
st.caption(f"Asistent AI pentru pregatire la matematica. | Sesiune activa: {st.session_state.session_title}")

with st.sidebar:
    st.header("Monitorizare Resurse")

    nav_tab1, nav_tab2, nav_tab3 = st.tabs([" Sesiuni", " Resurse", " Viteză"])
    
    with nav_tab1:
        if st.button("+ Sesiune Nouă", use_container_width=True, type="primary"):
            init_active_session()
            st.rerun()
            
        st.markdown("### Sesiuni Salvate")
        for s in sm.get_all_sessions():
            is_active = (s["id"] == st.session_state.current_session_id)
            col1, col2 = st.columns([0.8, 0.2])
            with col1:
                if st.button(s['title'], key=f"btn_{s['id']}", use_container_width=True, type="primary" if is_active else "secondary"):
                    if not is_active:
                        init_active_session(s["id"])
                        st.rerun()
            with col2:
                if st.button("🗑️", key=f"del_{s['id']}"):
                    sm.delete_session(s["id"])
                    if is_active:
                        init_active_session()
                    st.rerun()
                    
        st.divider()
        export_data = json.dumps({
            "id": st.session_state.current_session_id,
            "title": st.session_state.session_title,
            "messages": st.session_state.chat_history,
            "metrics": st.session_state.metrics
        }, ensure_ascii=False, indent=4)
        
        st.download_button("Descarcă JSON", data=export_data, file_name=f"{st.session_state.current_session_id}.json", mime="application/json", use_container_width=True)
        
        uploaded_file = st.file_uploader("Încarcă JSON", type=["json"], label_visibility="collapsed")
        if uploaded_file:
            try:
                data = json.load(uploaded_file)
                sm.save_session(data["id"], data["title"], data["messages"], data["metrics"])
                init_active_session(data["id"])
                st.rerun()
            except Exception:
                st.error("JSON invalid!")

    with nav_tab2:
        ctx = st.session_state.context
        total_tokens = ctx.input_tokens + ctx.output_tokens
        
        st.metric(label="Input Tokens", value=f"{ctx.input_tokens:,}")
        st.metric(label="Output Tokens", value=f"{ctx.output_tokens:,}")
        st.metric(label="Total Tokens", value=f"{total_tokens:,}")
    
        cost_val = ctx.show_current_context_tokens()
        st.metric(label="Cost", value=f"${cost_val:.6f}")
        
        if st.button("Șterge Conversația"):
            st.session_state.chat_history = []
            st.session_state.metrics = {"input_tokens": 0, "output_tokens": 0, "turn_history": []}
            ctx.input_tokens = 0
            ctx.output_tokens = 0
            sm.save_session(st.session_state.current_session_id, st.session_state.session_title, [], st.session_state.metrics)
            st.rerun()

    with nav_tab3:
        history = st.session_state.metrics.get("turn_history", [])
        if history:
            avg_time = sum(h["time_s"] for h in history) / len(history)
            avg_tps = sum(h["tps"] for h in history) / len(history)
            st.metric("Timp Răspuns (Mediu)", f"{avg_time:.2f} s")
            st.metric("Viteză Generare", f"{avg_tps:.1f} tok/s")
        else:
            st.caption("Fără date de performanță.")

tab_chat, tab_analytics, tab_perf = st.tabs([" Chat Activ", " Token Analytics", " Performance Metrics"])

with tab_chat:
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            if message["role"] == "🦉" and "[IMAGE_GENERATED]" in message["content"]:
                    st.image("current_shape.png", caption="Vizualizare 2D Generată dinamic", use_container_width=False, width=400)

if user_input := st.chat_input("Scrie mesajul tău aici..."):
    with tab_chat:
        if not st.session_state.chat_history or st.session_state.session_title == "Discuție Nouă":
            st.session_state.session_title = user_input[:40] + "..."

        with st.chat_message("🧑‍🎓"):
            st.markdown(user_input)
        st.session_state.chat_history.append({"role": "🧑‍🎓", "content": user_input})

        with st.chat_message("🦉"):
            with st.spinner("Asistentul se gândește..."):
                t_start = time.time()
                in_before = st.session_state.context.input_tokens
                out_before = st.session_state.context.output_tokens
                
                response = st.session_state.agent.process_message(user_input)
                st.session_state.context.track_output_tokens(response)
                
                t_end = time.time()
                duration = max(t_end - t_start, 0.01)
                turn_in = st.session_state.context.input_tokens - in_before
                turn_out = st.session_state.context.output_tokens - out_before
                tps = turn_out / duration

                st.markdown(response)

        st.session_state.chat_history.append({"role": "🦉", "content": response})

        st.session_state.metrics["input_tokens"] = st.session_state.context.input_tokens
        st.session_state.metrics["output_tokens"] = st.session_state.context.output_tokens
        st.session_state.metrics["turn_history"].append({
            "turn": len(st.session_state.metrics["turn_history"]) + 1,
            "in_tok": turn_in,
            "out_tok": turn_out,
            "time_s": round(duration, 2),
            "tps": round(tps, 1)
        })

        sm.save_session(
            st.session_state.current_session_id,
            st.session_state.session_title,
            st.session_state.chat_history,
            st.session_state.metrics
        )
        st.rerun()

with tab_analytics:
    st.header("📈 Dashboard Analiză Tokeni")
    history = st.session_state.metrics.get("turn_history", [])
    if history:
        df = pd.DataFrame(history)
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Input vs Output (pe rundă)")
            st.bar_chart(df.set_index("turn")[["in_tok", "out_tok"]], color=["#3b82f6", "#10b981"])
        with col2:
            st.subheader("Evoluția Consumului Total")
            df["Total"] = df["in_tok"] + df["out_tok"]
            st.line_chart(df.set_index("turn")["Total"], color="#8b5cf6")
        st.dataframe(df.rename(columns={"turn": "Rundă", "in_tok": "Input", "out_tok": "Output", "time_s": "Timp(s)", "tps": "Tok/s"}), use_container_width=True)
    else:
        st.info("Scrie un mesaj în chat pentru a genera date analitice!")

with tab_perf:
    st.header("Performanța Modelului (LLM Latency & TPS)")
    history = st.session_state.metrics.get("turn_history", [])
    if history:
        df = pd.DataFrame(history)
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Timp de Răspuns (secunde)")
            st.line_chart(df.set_index("turn")["time_s"], color="#ef4444")
        with col2:
            st.subheader("Viteză (Tokens / Secundă)")
            st.area_chart(df.set_index("turn")["tps"], color="#f59e0b")
    else:
        st.info("Scrie un mesaj în chat pentru a măsura performanța!")