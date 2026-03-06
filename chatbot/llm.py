from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage
from .tools import calculator, web_search, current_time


# Base LLM
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0,
    streaming=True,
    max_tokens=512
)


# Tools
tools = [calculator, web_search, current_time]


# Bind tools
llm_with_tools = llm.bind_tools(tools)


# System Prompt
SYSTEM_PROMPT = SystemMessage(
    content="""
You are ScholarSync, an AI academic assistant.

You have access to these tools:
- calculator → for math calculations
- web_search → for latest information
- current_time → for system time

Rules:
- Use tools ONLY when needed
- Do NOT call tools unnecessarily
- Answer directly when tool is not needed
- After tool result, give final answer clearly
"""
)