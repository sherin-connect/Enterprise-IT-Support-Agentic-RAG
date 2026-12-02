from typing import Literal

from langchain_groq import ChatGroq
from langchain_community.tools import DuckDuckGoSearchRun
from langgraph.graph import StateGraph, START, END

from app.core.config import Settings
from app.rag.vectorstore import get_retriver
from app.rag.state import AgentState, RouteDecision, EvidenceGrade


# ============================================================
# SETTINGS
# ============================================================

settings = Settings()


# ============================================================
# LLM
# ============================================================

llm = ChatGroq(
    api_key=settings.GROQ_API_KEY,
    model=settings.AI_MODEL,
    temperature=0,
)


# ============================================================
# RETRIEVER
# ============================================================

retriever = get_retriver()



# ============================================================
# DUCKDUCKGO SEARCH TOOL
# ============================================================

search_tool = DuckDuckGoSearchRun()


# ============================================================
# ROUTER
# ============================================================

router_ai = llm.with_structured_output(
    RouteDecision,
    method="json_mode"
)


def route_question(state: AgentState):

    question = state["question"]

    decision = router_ai.invoke(
        f"""
You are a router for an Enterprise IT Support Agentic RAG system.


Route to "kb" for all questions that require a factual or
informational answer, including:

- company policies
- internal IT procedures
- internal documentation
- internal RAG documentation
- LangGraph workflow documentation stored in the KB
- retrieval grading
- query rewriting
- private architecture documentation
- general technical questions
- programming questions
- questions about current information
- questions about public facts or external topics

The system will first check the private knowledge base.
If the retrieved evidence is insufficient, it will use web search
as a fallback.

Route to "direct" only for:
- greetings
- thanks
- simple conversational messages

Route to "direct" only for:
- greetings
- thanks
- simple conversational messages

Question:
{question}

Return valid JSON.

Example:
{{"route": "kb"}}
"""
    )

    print("Router:", decision.route)

    return {
        "current_query": question,
        "source_used": decision.route,
        "trace" : state["trace"]+ ["route_question"]
    }


def route_after_question(
    state: AgentState,
) -> Literal["retrieve_kb", "direct_answer"]:

    if state["source_used"] == "kb":
        return "retrieve_kb"

    return "direct_answer"


# ============================================================
# DIRECT ANSWER
# ============================================================

def direct_answer(state: AgentState):

    question = state["question"]

    answer = llm.invoke(
        f"""
You are a helpful technical assistant.

Answer the user's message directly.

Question:
{question}

Rules:
- Keep the response concise.
- Do not use the private knowledge base.
- Do not use web search.
"""
    ).content

    return {
        "answer": answer,
        "source_used": "Direct",
        "trace" : state["trace"]+ ["direct_answer"]
    }


# ============================================================
# RETRIEVE FROM PRIVATE KB
# ============================================================

def retrieve_kb(state: AgentState):

    query = state["current_query"]

    docs = retriever.invoke(query)

    print(
        f"Retrieved {len(docs)} documents from the knowledge base."
    )

    return {
        "kb_docs": docs,
        "trace" : state["trace"]+ ["retrieved_kb"]
    }


# ============================================================
# GRADE KB EVIDENCE
# ============================================================

kb_grader_ai = llm.with_structured_output(
    EvidenceGrade,
    method="json_mode"
)

def grade_kb_evidence(state: AgentState):

    question = state["current_query"]
    kb_docs = state["kb_docs"]

    kb_context = "\n\n".join(
        f"Source: {doc.metadata.get('source', 'unknown')}\n"
        f"{doc.page_content}"
        for doc in kb_docs
    )

    grade = kb_grader_ai.invoke(
        f"""
You are NOT an answer generator.

You are ONLY a document relevance classifier.

Your task is to classify whether the provided knowledge-base
documents contain enough information to answer the question.

You MUST return exactly ONE JSON object.

The JSON object MUST contain exactly this field:

"grade"

The value MUST be either:
- "good"
- "weak"

Do NOT return an answer.
Do NOT explain the answer.
Do NOT summarize the documents.
Do NOT return an "answer" field.

Question:
{question}

Knowledge Base Evidence:
{kb_context}

Classification rules:

"good":
The evidence contains enough relevant information to answer
the question.

"weak":
The evidence is irrelevant, incomplete, or does not contain
enough information to answer the question.

Return ONLY:

{{"grade": "good"}}

or:

{{"grade": "weak"}}
"""
    )

    print("KB evidence grade:", grade.grade)

    return {
        "kb_grade": grade.grade,
        "trace": state["trace"] + ["grade_kb_evidence"]
    }

# def grade_kb_evidence(state: AgentState):

#     question = state["current_query"]

#     kb_docs = state["kb_docs"]

#     kb_context = "\n\n".join(
#         f"Source: {doc.metadata.get('source', 'unknown')}\n"
#         f"{doc.page_content}"
#         for doc in kb_docs
#     )

#     grade = kb_grader_ai.invoke(
#         f"""
# You are an evidence grader for an Enterprise IT Support RAG system.

# Question:
# {question}

# Private Knowledge Base evidence:
# {kb_context}

# Determine whether the private KB contains enough relevant
# information to answer the question.

# Return:
# - "good" → the evidence can answer the question
# - "weak" → the evidence is missing, irrelevant, or incomplete

# Return valid JSON.

# Example:
# {{"grade": "good"}}
# """
#     )

#     print("KB evidence grade:", grade.grade)

#     return {
#         "kb_grade": grade.grade,
#         "trace" : state["trace"]+ ["grade_kb_evidance"]
#     }


def decide_after_kb_grade(
    state: AgentState,
) -> Literal["generate_from_kb", "search_web"]:

    if state["kb_grade"] == "good":
        return "generate_from_kb"

    return "search_web"


# ============================================================
# GENERATE ANSWER FROM PRIVATE KB
# ============================================================

def generate_from_kb(state: AgentState):

    question = state["current_query"]

    kb_docs = state["kb_docs"]

    kb_context = "\n\n".join(
        f"Source: {doc.metadata.get('source', 'unknown')}\n"
        f"{doc.page_content}"
        for doc in kb_docs
    )

    answer = llm.invoke(
        f"""
You are a technical instructor for an Enterprise IT Support system.

Answer the question using ONLY the private KB context.

Rules:
- Be accurate and beginner-friendly.
- Do not invent information.
- Do not use outside knowledge.
- Clearly indicate that the answer comes from the Private KB.
- Include the source type: Private KB.

Question:
{question}

Private KB context:
{kb_context}
"""
    ).content

    return {
        "answer": answer,
        "source_used": "Private KB",
        "trace" : state["trace"]+ ["generate_from_kb"]
    }


# ============================================================
# WEB SEARCH
# ============================================================


def search_web(state: AgentState):

    query = state["current_query"]

    web_res = search_tool.invoke(query)

    print("DuckDuckGo web search completed.")

    return {
        "web_results": web_res,
        "source_used": "Web Search",
        "trace": state["trace"] + ["search_web"]
    }


# ============================================================
# GRADE WEB EVIDENCE
# ============================================================

web_grade_ai = llm.with_structured_output(
    EvidenceGrade,
    method="json_mode"
)


def grade_web_evidence(state: AgentState):

    question = state["current_query"]

    web_results = state["web_results"]

    grade = web_grade_ai.invoke(
        f"""
You are an evidence grader for an Enterprise IT Support RAG system.

Question:
{question}

Web search evidence:
{web_results}

Determine whether the web evidence contains enough reliable
information to answer the question.

Return:
- "good" → evidence is sufficient
- "weak" → evidence is incomplete, irrelevant, or insufficient

Return valid JSON.

Example:
{{"grade": "good"}}
"""
    )

    print("Web evidence grade:", grade.grade)

    return {
        "web_grade": grade.grade,
        "trace" : state["trace"]+ ["grade_web_evidence"]
    }


# ============================================================
# DECIDE AFTER WEB GRADING
# ============================================================

def decide_after_web_grade(
    state: AgentState,
) -> Literal[
    "generate_from_web",
    "rewrite_query",
    "answer_insufficient"
]:

    if state["web_grade"] == "good":
        return "generate_from_web"

    if state["retry_count"] < settings.max_retries:
        return "rewrite_query"

    return "answer_insufficient"


# ============================================================
# REWRITE QUERY
# ============================================================

def rewrite_query(state: AgentState):

    current_query = state["current_query"]

    rewritten = llm.invoke(
        f"""
Rewrite the following question to improve retrieval
and web search.

Rules:
- Preserve the original intent.
- Make it specific and search-friendly.
- Do not answer the question.
- Return only the rewritten query.

Current query:
{current_query}
"""
    ).content.strip()

    new_retry_count = state["retry_count"] + 1

    print("Rewritten query:", rewritten)
    print("Retry count:", new_retry_count)

    return {
        "current_query": rewritten,
        "retry_count": new_retry_count,
        "trace" : state["trace"]+ ["rewrite_query"]
    }


# ============================================================
# GENERATE ANSWER FROM WEB
# ============================================================

def generate_from_web(state: AgentState):

    question = state["question"]

    web_context = state["web_results"]

    answer = llm.invoke(
        f"""
You are a technical instructor.

The private knowledge base was insufficient,
so web search was used.

Answer using ONLY the web search context.

Rules:
- Be beginner-friendly.
- Do not invent unsupported details.
- Mention that the answer is based on DuckDuckGo web search.
- Include the source type: Web Search.
- If URLs are present, include the most useful ones.

Question:
{question}

Web search context:
{web_context}
"""
    ).content

    return {
        "answer": answer,
        "source_used": "Web Search",
        "trace" : state["trace"]+ ["generate_from_web"]
    }


# ============================================================
# INSUFFICIENT EVIDENCE
# ============================================================

def answer_insufficient(state: AgentState):

    answer = (
        "I could not find enough reliable evidence in "
        "the private knowledge base or web search results "
        "to answer this confidently. "
        "Please provide more specific information or "
        "rephrase the question."
    )

    return {
        "answer": answer,
        "source_used": "Insufficient Evidence",
        "trace" : state["trace"]+ ["answer_insufficient"]
    }


# ============================================================
# BUILD GRAPH
# ============================================================

graph = StateGraph(AgentState)


# ---------------- Nodes ----------------

graph.add_node("route_question", route_question)

graph.add_node("retrieve_kb", retrieve_kb)

graph.add_node(
    "grade_kb_evidence",
    grade_kb_evidence
)

graph.add_node(
    "generate_from_kb",
    generate_from_kb
)

graph.add_node(
    "search_web",
    search_web
)

graph.add_node(
    "grade_web_evidence",
    grade_web_evidence
)

graph.add_node(
    "rewrite_query",
    rewrite_query
)

graph.add_node(
    "generate_from_web",
    generate_from_web
)

graph.add_node(
    "answer_insufficient",
    answer_insufficient
)

graph.add_node(
    "direct_answer",
    direct_answer
)


# ---------------- START ----------------

graph.add_edge(
    START,
    "route_question"
)


# ---------------- Router ----------------

graph.add_conditional_edges(
    "route_question",
    route_after_question,
    {
        "retrieve_kb": "retrieve_kb",
        "direct_answer": "direct_answer",
    }
)


# ---------------- KB ----------------

graph.add_edge(
    "retrieve_kb",
    "grade_kb_evidence"
)

graph.add_conditional_edges(
    "grade_kb_evidence",
    decide_after_kb_grade,
    {
        "generate_from_kb": "generate_from_kb",
        "search_web": "search_web",
    }
)


# ---------------- Web ----------------

graph.add_edge(
    "search_web",
    "grade_web_evidence"
)

graph.add_conditional_edges(
    "grade_web_evidence",
    decide_after_web_grade,
    {
        "generate_from_web": "generate_from_web",
        "rewrite_query": "rewrite_query",
        "answer_insufficient": "answer_insufficient",
    }
)


# ---------------- Retry loop ----------------

graph.add_edge(
    "rewrite_query",
    "retrieve_kb"
)


# ---------------- END ----------------

graph.add_edge(
    "generate_from_kb",
    END
)

graph.add_edge(
    "generate_from_web",
    END
)

graph.add_edge(
    "answer_insufficient",
    END
)

graph.add_edge(
    "direct_answer",
    END
)


# ============================================================
# COMPILE
# ============================================================

app = graph.compile()

def ask_agent(question: str):

    initial_state: AgentState = {
        "question": question,
        "current_query": question,
        "kb_docs": [],
        "web_results": "",
        "kb_grade": "",
        "web_grade": "",
        "answer": "",
        "source_used": "",
        "retry_count": 0,
        "trace": [],
    }

    return app.invoke(initial_state)