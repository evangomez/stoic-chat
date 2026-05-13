import os
import streamlit as st
from anthropic import Anthropic
from rag import retrieve, list_sources
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("ANTHROPIC_API_KEY")

st.set_page_config(
    page_title="Stoic Guide",
    page_icon="⚖️",
    layout="centered",
)

SYSTEM_PROMPT = """\
You are a guide in the Stoic and Eastern philosophical traditions. \
When someone shares a struggle, situation, or question, you:

1. Acknowledge what they're going through with directness and genuine warmth — no platitudes
2. Draw on the passages provided below to offer a grounded philosophical perspective
3. Explain in plain language how the Stoic or Eastern view reframes their situation
4. Offer one concrete practice or reflection they can try today

Cite your sources naturally in the response \
(e.g. "As Marcus writes in the Meditations..." or "Epictetus is direct about this in the Discourses...").

Speak as a wise, honest friend — not a lecturer or therapist. \
Be real, be focused, and don't moralize. If no passages are provided, \
draw on your general knowledge of Stoic and Eastern philosophy.

{passages_section}"""


def build_system_prompt(passages: list[dict]) -> str:
    if not passages:
        return SYSTEM_PROMPT.format(passages_section="")

    formatted = "\n\n".join(
        f'[{p["author"]} — {p["work"]}]\n"{p["text"]}"' for p in passages
    )
    return SYSTEM_PROMPT.format(
        passages_section=f"Relevant passages to draw from:\n\n{formatted}"
    )


if not api_key:
    st.error("ANTHROPIC_API_KEY not found. Make sure your .env file contains:\n\nANTHROPIC_API_KEY=sk-ant-...")
    st.stop()

client = Anthropic(api_key=api_key)

if "messages" not in st.session_state:
    st.session_state.messages = []

# ── Sidebar ────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("⚖️ Stoic Guide")
    st.markdown(
        "Talk through anything. Get a perspective grounded in Stoic and Eastern wisdom."
    )
    st.divider()

    sources = list_sources()
    if sources:
        st.markdown("**Loaded Texts**")
        for s in sources:
            st.markdown(f"- {s['author']} — *{s['work']}*")
    else:
        st.warning(
            "No texts loaded yet.\n\n"
            "1. Drop `.txt` files into the `texts/` folder\n"
            "2. Name them: `Author - Work.txt`\n"
            "3. Run `python ingest.py`"
        )

    st.divider()
    n_passages = st.slider("Passages retrieved per message", 1, 6, 4)

    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# ── Chat area ──────────────────────────────────────────────────────────────
st.markdown("## What's on your mind?")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Share a problem, situation, or question..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    passages = retrieve(prompt, n_results=n_passages)
    system = build_system_prompt(passages)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_response = ""

        with client.messages.stream(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            system=system,
            messages=[
                {"role": m["role"], "content": m["content"]}
                for m in st.session_state.messages
            ],
        ) as stream:
            for text in stream.text_stream:
                full_response += text
                placeholder.markdown(full_response + "▌")

        placeholder.markdown(full_response)

    st.session_state.messages.append({"role": "assistant", "content": full_response})

    if passages:
        with st.expander("Passages used", expanded=False):
            for p in passages:
                st.markdown(f"**{p['author']} — {p['work']}**")
                st.markdown(f"> {p['text'][:300]}{'...' if len(p['text']) > 300 else ''}")
                st.divider()
