import streamlit as st
from bot import build_agent

# Judul Aplikasi
st.set_page_config(page_title="Konsultan Bisnis Nusantara", page_icon="💼")
st.title("💼 Mentor Bisnis & Sejarah AI")
st.markdown("*Konsultasi bisnis berbasis lokasi dengan kearifan lokal sejarah Indonesia.*")

# Session state setup (sama seperti source)
if "agent" not in st.session_state:
    st.session_state.agent = build_agent()
if "messages" not in st.session_state:
    st.session_state.messages = []

agent = st.session_state.agent

# Tombol Reset
if st.button("Mulai Sesi Baru"):
    st.session_state.messages = []
    st.session_state.agent = build_agent()
    st.rerun()

# Menampilkan chat history
for m in st.session_state.messages:
    if m["role"] == "human":
        with st.chat_message("user"):
            st.markdown(m["content"])
    elif m["role"] == "assistant":
        with st.chat_message("assistant"):
            st.markdown(m["content"], unsafe_allow_html=True)
    elif m["role"] == "🛠️":
        with st.chat_message("assistant"):
            st.markdown(m["content"], unsafe_allow_html=True)

# Input User
user_input = st.chat_input("Ceritakan masalah bisnismu atau tanyakan sejarah...")

if user_input:
    # Simpan input user
    st.session_state.messages.append({"role": "human", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Proses AI
    with st.spinner("Sedang meracik strategi bisnis..."):
        ai_output = ""
        try:
            for step in agent.stream({"input": user_input}):
                # Tampilkan penggunaan Tools (Logika sama seperti source)
                if "actions" in step.keys():
                    for action in step["actions"]:
                        tool_name = action.tool
                        tool_input = action.tool_input
                        tool_message = f"""
                        <div style="border-left: 5px solid #FFD700; padding:6px 10px; background-color: #fff8e1; border-radius:4px; font-size:14px; color: #333;">
                        🛠️ <b>Menggunakan Alat: {tool_name}</b> <br><code>{tool_input}</code>
                        </div>
                        """
                        st.session_state.messages.append({"role": "🛠️", "content": tool_message})
                        with st.chat_message("assistant"):
                            st.markdown(tool_message, unsafe_allow_html=True)
                
                # Tampilkan Output Akhir
                if "output" in step.keys():
                    ai_output = step["output"]
        except Exception as e:
            ai_output = f"Maaf, mentor sedang pusing (Error: {e})"

        # Simpan dan tampilkan respon
        st.session_state.messages.append({"role": "assistant", "content": ai_output})
        with st.chat_message("assistant"):
            st.markdown(ai_output, unsafe_allow_html=True)
