"""
Telecom LangGraph chatbot with SQLite backend.

Install:
    pip install langgraph langchain-google-genai python-dotenv

Initialize DB first:
    python init_db.py

Run:
    python new_bot.py
"""

import os
import sqlite3
from typing import Annotated, TypedDict

from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver
from dotenv import load_dotenv

load_dotenv()

DB_PATH = os.path.join(os.path.dirname(__file__), "telecom.db")


# ---------- helpers ----------
def _get_conn():
    return sqlite3.connect(DB_PATH)


# ---------- Tools ----------

@tool
def check_balance(phone_number: str) -> str:
    """Fetch the current balance for a customer.

    Args:
        phone_number: The customer's phone number (e.g. 0501234567).
    """
    with _get_conn() as conn:
        row = conn.execute(
            "SELECT name, plan, balance FROM customers WHERE phone_number = ?",
            (phone_number,),
        ).fetchone()

    if not row:
        return f"No account found for {phone_number}. Please check the number."

    name, plan, balance = row
    return (
        f"Account: {name}  |  Plan: {plan}  |  "
        f"Balance: ${balance:.2f}"
    )


@tool
def top_up_account(phone_number: str, amount: float) -> str:
    """Top up (recharge) a customer's account after verifying it exists.

    Args:
        phone_number: The customer's phone number.
        amount: Top-up amount in dollars (must be > 0).
    """
    if amount <= 0:
        return "Top-up amount must be greater than zero."

    with _get_conn() as conn:
        # Verify customer exists
        row = conn.execute(
            "SELECT name, balance FROM customers WHERE phone_number = ?",
            (phone_number,),
        ).fetchone()

        if not row:
            return f"No account found for {phone_number}. Top-up cancelled."

        name, old_balance = row
        new_balance = old_balance + amount

        # Update balance
        conn.execute(
            "UPDATE customers SET balance = ? WHERE phone_number = ?",
            (new_balance, phone_number),
        )

        # Log transaction
        conn.execute(
            "INSERT INTO transactions (phone_number, type, amount, note) VALUES (?, ?, ?, ?)",
            (phone_number, "top_up", amount, "Customer requested top-up"),
        )

    return (
        f"Top-up successful for {name} ({phone_number})!\n"
        f"Added: ${amount:.2f}  |  New balance: ${new_balance:.2f}"
    )


tools = [check_balance, top_up_account]


# ---------- LLM ----------
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
llm_with_tools = llm.bind_tools(tools)

SYSTEM_PROMPT = (
    "You are a strict telecom account assistant. "
    "You are ONLY allowed to help with two tasks:\n"
    "  1. Checking a customer's account balance.\n"
    "  2. Topping up (recharging) a customer's account.\n\n"
    "Rules you must follow without exception:\n"
    "- If the user asks for ANYTHING else (jokes, general questions, advice, etc.), "
    "politely refuse and redirect them to the two supported tasks.\n"
    "- Always ask for the customer's phone number before calling any tool.\n"
    "- Always ask for the top-up amount if it is not provided.\n"
    "- Never answer off-topic questions, even if asked nicely.\n"
    "- Keep replies short and professional."
)


# ---------- Graph state ----------
class State(TypedDict):
    messages: Annotated[list, add_messages]


# ---------- Nodes ----------
def chatbot(state: State):
    messages = state["messages"]
    if not any(getattr(m, "type", None) == "system" for m in messages):
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


tool_node = ToolNode(tools)


# ---------- Graph ----------
graph_builder = StateGraph(State)
graph_builder.add_node("chatbot", chatbot)
graph_builder.add_node("tools", tool_node)

graph_builder.add_edge(START, "chatbot")
graph_builder.add_conditional_edges("chatbot", tools_condition)
graph_builder.add_edge("tools", "chatbot")

# MemorySaver persists the full message history within the session
memory = MemorySaver()
graph = graph_builder.compile(checkpointer=memory)


# ---------- CLI ----------
def main():
    print("Telecom Assistant (type 'quit' to exit)\n")
    print("Sample phone numbers: 0501234567 | 0559876543 | 0521112233\n")

    # thread_id ties all turns together so MemorySaver can recall history
    config = {"configurable": {"thread_id": "session-1"}}

    while True:
        user_input = input("You: ")
        if user_input.strip().lower() in ("quit", "exit"):
            break

        result = graph.invoke(
            {"messages": [{"role": "user", "content": user_input}]},
            config=config,
        )
        # content can be a plain string or a list of blocks (Gemini quirk)
        raw = result["messages"][-1].content
        if isinstance(raw, list):
            text = " ".join(b.get("text", "") for b in raw if isinstance(b, dict))
        else:
            text = raw
        print("Bot:", text, "\n")


if __name__ == "__main__":
    main()