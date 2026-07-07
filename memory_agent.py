from typing import TypedDict, List, Union
from langchain_core.messages import HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from dotenv import load_dotenv


load_dotenv()

class AgentState(TypedDict):
    messages : List[Union[HumanMessage,AIMessage]]
    

llm = ChatGoogleGenerativeAI(model = "gemini-2.5-flash")

def process(state:AgentState) -> AgentState:
    """this node will solve request you input"""

    response = llm.invoke(state["messages"])

    state["messages"].append(AIMessage(content=response.content))
    print(f"\n AI: {response.content}")
    return state


graph = StateGraph(AgentState)
graph.add_node("process", process)
graph.add_edge(START, "process")
graph.add_edge("process", END)


agent = graph.compile()

conversation_history = []

user_input = input("enter :")

while user_input != "exit":
    conversation_history.append(HumanMessage(content=user_input))

    result = agent.invoke({'messages':conversation_history})

    conversation_history = result["messages"]

    user_input = input("Enter: ")
