from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from models.agent_state import AgentState
from services.agent import get_agent


router = APIRouter()


class ContentRequest(BaseModel):
    topic: str
    research_data: str = ""
    blog_draft: str = ""
    social_drafts: list = []
    video_script: str = ""


@router.post("/generate-content")
async def generate_content(request: ContentRequest):
    """
    Generate content by invoking the workflow.
    
    Args:
        request: ContentRequest with topic and optional initial state
        
    Returns:
        The final state after workflow completion
    """
    try:
        agent = get_agent()
        
        initial_state: AgentState = {
            "topic": request.topic,
            "research_data": request.research_data,
            "blog_draft": request.blog_draft,
            "social_drafts": request.social_drafts,
            "video_script": request.video_script
        }
        
        result = agent.run(initial_state)
        return {"status": "success", "data": result}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
