from langchain.chat_models import init_chat_model
from langchain_community.tools import TavilySearchResults
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage
from config.settings import settings
from models.agent_state import AgentState


class ContentCreatorAgent:
    """Agent responsible for creating blog content through multiple stages."""
    
    def __init__(self):
        """Initialize the ContentCreatorAgent with required configurations."""
        # Initialize the model (GPT-4o-mini via OpenRouter for all agents)
        self.model = init_chat_model(
            model=settings.MODEL_NAME,
            model_provider=settings.MODEL_PROVIDER,
            base_url=settings.BASE_URL,
            api_key=settings.API_KEY,
        )
        
        # Initialize Tavily search tool for research
        self.search_tool = TavilySearchResults(
            api_key=settings.TAVILY_API_KEY,
            max_results=3
        )
        
        self.workflow = self._build_workflow()
        
        print("Model initialized successfully.")
    
    def _build_workflow(self) -> StateGraph:
        """Build and compile the workflow graph with nodes and edges."""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("scavenger", self.scavenger_node)
        workflow.add_node("director", self.director_node)
        workflow.add_node("ghostwriter", self.ghostwriter_node)
        workflow.add_node("hypeman", self.hypeman_node)
        
        # Set entry point
        workflow.set_entry_point(settings.WORKFLOW_ENTRY_NODE)
        
        # Add edges
        workflow.add_edge("scavenger", "director")
        workflow.add_edge("director", "ghostwriter")
        workflow.add_edge("ghostwriter", "hypeman")
        workflow.add_edge("hypeman", END)
        
        return workflow.compile()
    
    def scavenger_node(self, state: AgentState) -> AgentState:
        """
        Agent 1: The Scavenger (Researcher Node)
        
        Tool: TavilySearchResults (LangChain tool).
        Prompt: "You are the ultimate tech insider with a knack for pop culture. 
        Search the web for today's juiciest, most relatable IoT or consumer tech trends 
        (e.g., 'Is your smart fridge spying on your diet?'). Return a JSON object with 
        3 trending topics, keeping the facts accurate but the vibe highly engaging and 
        slightly gossipy."
        """
        print("🔍 Executing Scavenger node - researching trending tech topics...")
        
        topic = state.get("topic", "IoT consumer tech trends")
        
        try:
            # Use Tavily to search for trending topics
            search_results = self.search_tool.invoke(f"{topic}")
            
            # Format research results
            research_summary = f"Trending topics found:\n"
            for i, result in enumerate(search_results, 1):
                research_summary += f"{i}. {result.get('content', '')}\n"
            
            state["research_data"] = research_summary
            print(f"✅ Research complete: {len(search_results)} topics found")
            
        except Exception as e:
            print(f"⚠️ Search failed, using fallback: {e}")
            state["research_data"] = f"Research on {topic}: Smart home devices, wearables, and AI assistants are trending."
        
        return state

    def director_node(self, state: AgentState) -> AgentState:
        """
        Agent 4: The Director (Video Script Node)
        
        Prompt: "Take the blog post and extract the most shocking or fun fact. 
        Write a 45-second TikTok/Reels script. Format it with [VISUAL] and [AUDIO] 
        columns. The first 3 seconds must be an undeniable hook. Keep the energy 
        high and the explanations dead-simple."
        
        Note: This runs after ghostwriter to create the video script from the blog.
        """
        print("🎬 Executing Director node - creating video script...")
        
        blog_content = state.get("blog_draft", "")
        
        prompt = f"""Take this blog post and extract the most shocking or fun fact. 
Write a 45-second TikTok/Reels script. 

Format:
[VISUAL] | [AUDIO]

The first 3 seconds must be an undeniable hook. Keep the energy high and the explanations dead-simple.

Blog Post:
{blog_content}"""

        try:
            response = self.model.invoke([HumanMessage(content=prompt)])
            state["video_script"] = response.content
            print("✅ Video script created")
        except Exception as e:
            print(f"⚠️ Video script generation failed: {e}")
            state["video_script"] = "[VISUAL] Tech is wild | [AUDIO] Did you know your fridge might be judging your snack choices?"
        
        return state

    def ghostwriter_node(self, state: AgentState) -> AgentState:
        """
        Agent 2: The Ghostwriter (Blogger Node)
        
        Tool: None needed.
        Prompt: "You are a witty, charismatic tech blogger writing a Medium post. 
        Take the research provided in the current state and write a 600-word draft. 
        Write like you are spilling the tea to a friend over drinks. No dry software 
        development jargon. Use short paragraphs, humor, and rhetorical questions. 
        Absolutely do NOT use words like 'delve', 'moreover', or 'revolutionize'."
        """
        print("✍️ Executing Ghostwriter node - writing blog post...")
        
        research = state.get("research_data", "")
        
        prompt = f"""You are a witty, charismatic tech blogger writing a Medium post. 
Take the research provided below and write a 600-word draft. 

Rules:
- Write like you are spilling the tea to a friend over drinks
- No dry software development jargon
- Use short paragraphs, humor, and rhetorical questions
- ABSOLUTUTLY do NOT use words like 'delve', 'moreover', or 'revolutionize'
- Make it engaging and relatable

Research:
{research}"""

        try:
            response = self.model.invoke([HumanMessage(content=prompt)])
            state["blog_draft"] = response.content
            print("✅ Blog post written")
        except Exception as e:
            print(f"⚠️ Blog writing failed: {e}")
            state["blog_draft"] = "Your smart devices are probably talking about you behind your back..."
        
        return state

    def hypeman_node(self, state: AgentState) -> AgentState:
        """
        Agent 3: The Hype Man (Social Media Node)
        
        Tool: None needed.
        Prompt: "Take the drafted blog post and write: 
        1) A 4-part Twitter thread that starts with a controversial or funny hook about the tech. 
        2) A LinkedIn post with plenty of white space that turns the tech trend into a relatable life lesson."
        """
        print("📱 Executing Hype Man node - creating social media content...")
        
        blog_content = state.get("blog_draft", "")
        
        prompt = f"""Take the drafted blog post and create social media content:

1) A 4-part Twitter thread that starts with a controversial or funny hook about the tech.
2) A LinkedIn post with plenty of white space that turns the tech trend into a relatable life lesson.

Format your response as:
---TWITTER THREAD---
[Your 4-part thread here]

---LINKEDIN POST---
[Your LinkedIn post here]

Blog Post:
{blog_content}"""

        try:
            response = self.model.invoke([HumanMessage(content=prompt)])
            content = response.content
            
            # Parse Twitter thread and LinkedIn post
            twitter_start = content.find("---TWITTER THREAD---")
            linkedin_start = content.find("---LINKEDIN POST---")
            
            if twitter_start != -1 and linkedin_start != -1:
                twitter_content = content[twitter_start + 18:linkedin_start].strip()
                linkedin_content = content[linkedin_start + 17:].strip()
                state["social_drafts"] = [twitter_content, linkedin_content]
            else:
                state["social_drafts"] = [content]
            
            print("✅ Social media content created")
        except Exception as e:
            print(f"⚠️ Social media creation failed: {e}")
            state["social_drafts"] = ["Check out this wild tech trend! 🤯"]
        
        return state
    
    def run(self, initial_state: AgentState) -> AgentState:
        """Run the workflow with the given state."""
        result = self.workflow.invoke(initial_state)
        print("🎉 Workflow completed!")
        return result


# Singleton instance
_agent_instance = None


def get_agent() -> ContentCreatorAgent:
    """Get or create the ContentCreatorAgent singleton instance."""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = ContentCreatorAgent()
    return _agent_instance
