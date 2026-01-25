# app.py — user-friendly chat UI
import streamlit as st
from langchain_chroma import Chroma                     # pip install -U langchain-chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

# ---------- Page setup ----------
st.set_page_config(page_title="CourseLens — IA Study Copilot", page_icon="🎓", layout="wide")

# Minimal theming
st.markdown("""
<style>
/* tighten chat messages a bit */
.block-container { padding-top: 2rem; }
.chat-msg { line-height: 1.5; }
.source-chip { font-size: 0.85rem; opacity: 0.8; }
footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ---------- Vector store / retriever ----------
emb = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
db = Chroma(collection_name="course", embedding_function=emb, persist_directory=".chroma")
retriever = db.as_retriever(
    search_type="similarity_score_threshold",
    search_kwargs={"k": 5, "score_threshold": 0.2}
)

# ---------- Prompt ----------
PROMPT = ChatPromptTemplate.from_template(
"""You are CourseLens, a helpful teaching assistant for an IA course.
Answer ONLY using the provided sources. If unsure, say "I don't know."
End with a short 'Sources' list (file + page/line if available).

Question:
{question}

Sources (verbatim chunks):
{context}
"""
)
from langchain_google_genai import ChatGoogleGenerativeAI

# use a model almost always available on v1beta
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)

chain = PROMPT | llm

def format_docs(docs):
    blocks = []
    for i, d in enumerate(docs):
        src = d.metadata.get("source", "?")
        page = d.metadata.get("page", d.metadata.get("lineno", ""))
        head = f"[{i+1}] {src}" + (f" — p/ln {page}" if page != "" else "")
        text = d.page_content.strip()
        blocks.append({"header": head, "text": text})
    return blocks

# ---------- Header (friendly hero) ----------
st.title("CourseLens — Your IA Study Copilot")
st.caption("Ask anything from your course pack. Get answers with citations.")
st.divider()

# Suggestion chips
suggestions = [
   "Donne trois définitions de l’intelligence artificielle selon des auteurs.",
    "Explique l’espace d’états (S, G, O)",
    "Qu’est-ce que l’intelligence artificielle",
    "A*: quelle est la fonction f(n) ?",
]
cols = st.columns(len(suggestions))
for i, s in enumerate(suggestions):
    if cols[i].button(s):
        st.session_state._prefill = s

# ---------- Chat history ----------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "_prefill" in st.session_state and st.session_state.get("_prefill"):
    prefill = st.session_state._prefill
    st.session_state._prefill = ""
else:
    prefill = ""

for m in st.session_state.messages:
    with st.chat_message(m["role"], avatar="🎓" if m["role"]=="assistant" else "🧑"):
        st.markdown(m["content"], help="CourseLens" if m["role"]=="assistant" else None)

# ---------- Input box (chat style) ----------
user_input = st.chat_input("Ask anything about your IA course…", max_chars=2000)
if prefill and not user_input:
    # clicking a suggestion fills the chat box
    user_input = prefill

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Retrieval + answer
    with st.chat_message("assistant", avatar="🎓"):
        with st.spinner("Thinking…"):
            docs = retriever.invoke(user_input)
            if not docs:
                answer = "I don't know (no sufficiently similar sources). Try rephrasing or asking about another section."
                st.session_state.messages.append({"role": "assistant", "content": answer})
                st.markdown(answer, help="CourseLens")
            else:
                blocks = format_docs(docs)
                context = "\n\n".join(b["header"] + "\n" + b["text"][:900] for b in blocks)
                resp = chain.invoke({"question": user_input, "context": context}).content
                st.markdown(resp, help="CourseLens", unsafe_allow_html=False)

                # Nicely show sources under the message
                st.markdown("**Sources**")
                for b in blocks:
                    with st.expander(b["header"]):
                        st.write(b["text"])

                st.session_state.messages.append({"role": "assistant", "content": resp})

# Small footer hint
st.markdown("<p class='source-chip'>Tip: you can ask in English or French. Try specific topics or algorithms.</p>", unsafe_allow_html=True)
