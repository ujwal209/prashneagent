import asyncio
import logging
import os
from dotenv import load_dotenv

from livekit.agents import (
    AutoSubscribe,
    JobContext,
    WorkerOptions,
    cli,
    Agent,
    AgentSession  # ✅ Correct import
)
from livekit.plugins import groq, deepgram, silero

load_dotenv()

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("prashne-voice")

# --- 🧪 MOCK DATA ---
MOCK_CONTEXT = {
    "candidate_name": "Alex",
    "job_title": "Senior React Developer",
    "requirements": ["React", "TypeScript", "Performance Optimization", "Next.js"],
    "job_description": "We are looking for an expert in React to lead our frontend team."
}

async def entrypoint(ctx: JobContext):
    
    # 1. Connect to the room
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
    
    session_id = ctx.room.name
    logger.info(f"🚀 Agent joined session: {session_id}")

    # 2. Mock Context
    context = MOCK_CONTEXT
    candidate_name = context['candidate_name']
    job_title = context['job_title']
    skills = ", ".join(context['requirements'])

    # 3. Create System Prompt
    system_prompt = f"""
    You are Prashne AI, a professional Technical Recruiter.
    You are interviewing {candidate_name} for the role of {job_title}.
    JOB REQUIREMENTS: {skills}

    YOUR RULES:
    1. Ask ONE question at a time.
    2. Wait for the candidate to answer.
    3. Be concise (responses under 2 sentences).
    4. Start with a question about their experience with React.
    """

    # 4. Create the Interview Agent
    agent = Agent(
        instructions=system_prompt,
        llm=groq.LLM(
            model="llama-3.3-70b-versatile",
            api_key=os.getenv("GROQ_API_KEY")
        )
    )

    # 5. Create AgentSession for voice processing
    #    ⚠️ Agent is NOT passed here anymore
    session = AgentSession(
        vad=silero.VAD.load(),            # Voice activity detection
        stt=deepgram.STT(),               # Speech-to-text
        tts=deepgram.TTS(),               # Text-to-speech
        # ❌ 'agent=' parameter REMOVED from here
    )

    # 6. Wait for a participant and start the session
    participant = await ctx.wait_for_participant()
    logger.info(f"👋 User {participant.identity} joined. Starting interview.")
    
    # ✅ Agent is now passed correctly to session.start()
    await session.start(
        agent=agent,  # Pass agent here
        room=ctx.room
    )
    await session.generate_reply(
        instructions=f"Greet {candidate_name} and ask about their experience with React for the {job_title} position."
    )

if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))