from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from chatbot.app.graph.state import ChatState
from chatbot.app.graph.nodes.load_user_context import load_user_context_node
from chatbot.app.graph.nodes.detect_intent import detect_intent_node
from chatbot.app.graph.nodes.handle_balance import handle_balance_node
from chatbot.app.graph.nodes.prepare_payment import prepare_payment_node
from chatbot.app.graph.nodes.collect_missing_payment_info import collect_missing_payment_info_node
from chatbot.app.graph.nodes.execute_payment import execute_payment_node
from chatbot.app.graph.nodes.format_response import format_response_node

def route_after_intent(state: ChatState) -> str:
    intent = state.get("current_intent") or "unknown"
    if intent == "check_balance":
        return "handle_balance"
    elif intent == "pay_bill":
        return "prepare_payment"
    else:
        return "format_response"

def route_after_payment_prep(state: ChatState) -> str:
    missing = state.get("missing_payment_fields") or []
    if missing:
        return "collect_missing_payment_info"
    return "execute_payment"

# Initialize StateGraph
builder = StateGraph(ChatState)

# Add Nodes
builder.add_node("load_user_context", load_user_context_node)
builder.add_node("detect_intent", detect_intent_node)
builder.add_node("handle_balance", handle_balance_node)
builder.add_node("prepare_payment", prepare_payment_node)
builder.add_node("collect_missing_payment_info", collect_missing_payment_info_node)
builder.add_node("execute_payment", execute_payment_node)
builder.add_node("format_response", format_response_node)

# Set up Edges
builder.add_edge(START, "load_user_context")
builder.add_edge("load_user_context", "detect_intent")

# Conditional Router after Detect Intent
builder.add_conditional_edges(
    "detect_intent",
    route_after_intent,
    {
        "handle_balance": "handle_balance",
        "prepare_payment": "prepare_payment",
        "format_response": "format_response"
    }
)

# Connect handle_balance to format_response
builder.add_edge("handle_balance", "format_response")

# Conditional Router after Prepare Payment
builder.add_conditional_edges(
    "prepare_payment",
    route_after_payment_prep,
    {
        "collect_missing_payment_info": "collect_missing_payment_info",
        "execute_payment": "execute_payment"
    }
)

# Connect payment nodes to format_response
builder.add_edge("collect_missing_payment_info", "format_response")
builder.add_edge("execute_payment", "format_response")

# Connect format_response to END
builder.add_edge("format_response", END)

# Compile the graph with memory checkpointer
memory = MemorySaver()
compiled_graph = builder.compile(checkpointer=memory)
