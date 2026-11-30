import streamlit as st
from dotenv import load_dotenv

from components.browser_speech import render_speech_output, render_voice_input
from services.llm_service import (
    LLMServiceError,
    answer,
    configuration_message,
    configured as llm_configured,
)

load_dotenv()

SUGGESTED_QUESTIONS = [
    "What is the latest available gold price?",
    "Explain the recent gold-price movement.",
    "What is a persistence forecast?",
    "Explain 22K versus 24K gold.",
    "Explain this in Telugu.",
]

_CHAT_COMPOSER_CSS = """
<style>
[data-testid="stBottom"], [data-testid="stBottomBlockContainer"] {
  background: #0B1220 !important;
}
[data-testid="stBottomBlockContainer"] {
  border-top: 1px solid #334155 !important;
  padding: .7rem 1rem max(.7rem, env(safe-area-inset-bottom)) !important;
}
[data-testid="stMainBlockContainer"] { padding-bottom: 7rem !important; }
[data-testid="stChatInput"] {
  box-sizing: border-box !important;
  background: #FFFFFF !important;
  border: 1px solid #64748B !important;
  border-radius: 14px !important;
  box-shadow: 0 6px 20px rgba(0, 0, 0, .24) !important;
  overflow: visible !important;
}
[data-testid="stChatInput"] > div {
  background: #FFFFFF !important;
  border: 0 !important;
  border-radius: inherit !important;
}
[data-testid="stChatInput"] textarea {
  box-sizing: border-box !important;
  min-height: 48px !important;
  max-height: 180px !important;
  padding: .8rem .85rem !important;
  background: #FFFFFF !important;
  color: #111827 !important;
  -webkit-text-fill-color: #111827 !important;
  caret-color: #111827 !important;
  font-size: 1rem !important;
  line-height: 1.45 !important;
  border: 0 !important;
  box-shadow: none !important;
}
[data-testid="stChatInput"] textarea::placeholder {
  color: #64748B !important;
  -webkit-text-fill-color: #64748B !important;
  opacity: 1 !important;
}
[data-testid="stChatInput"]:focus-within {
  border-color: #E8BE65 !important;
  box-shadow: 0 0 0 3px rgba(232, 190, 101, .22), 0 6px 20px rgba(0, 0, 0, .24) !important;
}
[data-testid="stChatInput"] button {
  min-width: 42px !important;
  min-height: 42px !important;
  margin: .25rem !important;
  border: 1px solid #E8BE65 !important;
  border-radius: 10px !important;
  background: #E8BE65 !important;
  color: #111827 !important;
}
[data-testid="stChatInput"] button svg {
  color: #111827 !important;
  fill: #111827 !important;
  stroke: #111827 !important;
}
[data-testid="stChatInput"] button:hover { background: #F0CE85 !important; }
[data-testid="stChatInput"] button:focus-visible {
  outline: 2px solid #F8FAFC !important;
  outline-offset: 2px !important;
}
[data-testid="stChatInput"] button:disabled {
  background: #CBD5E1 !important;
  border-color: #94A3B8 !important;
  color: #475569 !important;
  opacity: 1 !important;
  cursor: not-allowed !important;
}
@media (max-width: 640px) {
  [data-testid="stBottomBlockContainer"] { padding-left: .65rem !important; padding-right: .65rem !important; }
  [data-testid="stChatInput"] textarea { min-height: 46px !important; font-size: 16px !important; }
  [data-testid="stChatInput"] button { min-width: 40px !important; min-height: 40px !important; }
}
</style>
"""


def _render_message(message: dict, index: int) -> None:
    role = message.get("role", "assistant")
    with st.chat_message("assistant" if role == "assistant" else "user"):
        st.markdown(message.get("content", ""))
        if role == "assistant":
            render_speech_output(
                message.get("content", ""),
                message.get("language", "English"),
                key=f"aurevia_speech_reply_{index}",
            )


def render() -> None:
    st.title("Aurevia AI assistant")
    st.caption("Ask about the historical market data and reference forecasts available in this application.")
    st.session_state.setdefault("assistant_history", [])

    header_left, header_right = st.columns([3, 1])
    with header_left:
        language = st.radio("Response language", ["English", "Telugu"], horizontal=True, key="assistant_language")
    with header_right:
        st.markdown("<div style='height: 1.65rem'></div>", unsafe_allow_html=True)
        if st.button("Clear conversation", key="clear_assistant_chat", use_container_width=True):
            st.session_state["assistant_history"] = []
            st.session_state.pop("assistant_composer", None)
            st.session_state.pop("assistant_last_voice_event", None)
            st.rerun()

    if llm_configured():
        st.success("Assistant ready - connected to Gemini")
    else:
        st.info(f"{configuration_message()} No placeholder answers are generated; other pages work without LLM credentials.")
    st.caption("Voice input and spoken replies use browser speech features; availability depends on your browser, microphone permission, and installed voices.")

    st.markdown("#### Suggested questions")
    suggestion_cols = st.columns(3)
    for index, question in enumerate(SUGGESTED_QUESTIONS):
        with suggestion_cols[index % len(suggestion_cols)]:
            if st.button(question, key=f"suggested_question_{index}", use_container_width=True):
                st.session_state["assistant_composer"] = question

    st.markdown("#### Voice question")
    st.caption(
        f"Recognition language: {'Telugu (te-IN)' if language == 'Telugu' else 'English (India, en-IN)'}. "
        "Recognized text can be edited before sending."
    )
    st.markdown(_CHAT_COMPOSER_CSS, unsafe_allow_html=True)
    voice_result = render_voice_input(language)
    voice_event = getattr(voice_result, "transcript_event", None)
    if voice_event and voice_event.get("id") != st.session_state.get("assistant_last_voice_event"):
        st.session_state["assistant_last_voice_event"] = voice_event.get("id")
        st.session_state["assistant_composer"] = voice_event.get("text", "")
        st.info("Voice text added to the message composer. Review or edit it, then send.")

    prompt = st.chat_input("Write your message...", key="assistant_composer")
    if prompt:
        if not prompt.strip():
            st.warning("Enter a question before sending.")
        elif not llm_configured():
            st.warning(f"{configuration_message()} Your question was not sent.")
        else:
            st.session_state["assistant_history"].append({"role": "user", "content": prompt.strip()})
            try:
                with st.status("Aurevia AI is checking the available market context…", expanded=False) as status:
                    response = answer(
                        prompt.strip(),
                        language,
                        conversation_history=st.session_state["assistant_history"][:-1],
                    )
                    st.session_state["assistant_history"].append(
                        {"role": "assistant", "content": response, "language": language}
                    )
                    status.update(label="Response ready", state="complete")
            except LLMServiceError as exc:
                st.error(str(exc))
            except Exception:
                st.error("The assistant could not complete this request. Check the Gemini credentials and connection, then try again.")

    if st.session_state["assistant_history"]:
        st.markdown("#### Conversation")
        for index, message in enumerate(st.session_state["assistant_history"]):
            _render_message(message, index)
    else:
        st.markdown(
            "<div class='av-empty-chat'><span class='av-empty-mark'>◈</span><br>"
            "<b>Your market conversation starts here</b><br>"
            "<span>Ask a question or choose a suggestion above.</span></div>",
            unsafe_allow_html=True,
        )

    st.caption("Historical market values and persistence forecasts are clearly distinguished. The assistant does not provide guaranteed investment recommendations or Indian retail prices.")
