from fastapi import APIRouter, HTTPException
from langchain_core.messages import HumanMessage
from chatbot.app.models.request_models import ChatRequest
from chatbot.app.models.response_models import ChatResponse
from chatbot.app.graph.builder import compiled_graph

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Chat endpoint to process user messages through the LangGraph chatbot flow.
    """
    try:
        # Configuration for LangGraph checkpointer thread tracking
        config = {"configurable": {"thread_id": request.session_id}}
        
        # Prepare graph inputs
        inputs = {
            "session_id": request.session_id,
            "messages": [HumanMessage(content=request.message)]
        }
        
        # If user explicitly provides phone for verification/linking
        if request.phone:
            inputs["user_phone"] = request.phone
            
        # Run graph execution (runs synchronously because database operations and LLM are invoked synchronously)
        final_state = compiled_graph.invoke(inputs, config=config)
        
        # Extract response from graph final state
        response_text = final_state.get("response") or "I'm sorry, I couldn't formulate a response."
        intent = final_state.get("current_intent")
        user_id = final_state.get("user_id")
        user_info = final_state.get("user_info")
        
        return ChatResponse(
            session_id=request.session_id,
            response=response_text,
            intent=intent,
            user_linked=user_id is not None,
            user_details=user_info
        )
        
    except Exception as e:
        # Standard exception logging/handling
        print(f"Exception in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
