from pydantic_ai import Agent, RunContext, BinaryContent
from pydantic import BaseModel
from dotenv import load_dotenv



load_dotenv()
class VisionAnalysis(BaseModel):
    detected_trend: str
    confidence_score: float
    summary: str

vision_agent=Agent(
    'google-gla:gemini-3-flash',
    system_prompt="""You are a Visual Financial Analyst. Analyze the provided image/chart 
    and identify patterns that text data might miss, such as support/resistance 
    levels or CEO body language in a video frame.""",
    result_type=VisionAnalysis

)


async def analyze_visual_data(file_path: str):

    with open(file_path, 'rb') as f:
        content=f.read()
    
    # Determine mime type based on extension
    mime_type = 'video/mp4' if file_path.endswith('.mp4') else 'image/png'
    
    result=await vision_agent.run(
        "Analyze this earnings slide for hidden risks.",
        message_indirect_cloud_data=[BinaryContent(data=content, mime_type=mime_type)]
    )
    return result.data