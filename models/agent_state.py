from typing import TypedDict


class AgentState(TypedDict):
    """
    Represents the state of an AI agent throughout the content creation workflow.
    This class maintains the current state of various content outputs generated during
    the agent's execution, including research findings, blog content, social media variants,
    and video script materials.
    Attributes:
        topic: The topic for content generation.
        research_data: Raw research data collected for the content topic.
        blog_draft: The initial draft of the blog post content.
        social_drafts: Collection of draft posts tailored for social media platforms.
        video_script: Script content formatted for video presentation or narration.
    """
    topic: str
    research_data: str
    blog_draft: str
    social_drafts: list
    video_script: str
