# LiveKit worker

Use `livekit-plugins-gnani` with `livekit-agents[openai,silero]`. The example targets the 1.9.2 plugins and runs inside a LiveKit job. Set `GNANI_API_KEY` for the model services. For a real room the worker also needs the project's LiveKit URL and credentials.

```python
import os
from livekit.agents import Agent, AgentServer, AgentSession, JobContext, cli
from livekit.plugins import gnani, openai, silero

server = AgentServer()

@server.rtc_session()
async def entrypoint(ctx: JobContext):
    session = AgentSession(
        vad=silero.VAD.load(),
        stt=gnani.STT(model="prisma-v3.0", language=["hi-IN", "en-IN"]),
        llm=openai.LLM(model="evon-v3.5", base_url="https://api.vachana.ai/v1",
                       api_key=os.environ["GNANI_API_KEY"], reasoning_effort="none",
                       max_completion_tokens=120),
        tts=gnani.TTS(model="timbre-v3.0", voice="Shivani", language="auto",
                      synthesize_method="websocket"),
    )
    ctx.add_shutdown_callback(session.aclose)
    await session.start(room=ctx.room, agent=Agent(instructions=
        "Answer briefly in the caller's language. Speak only the answer."))

if __name__ == "__main__":
    cli.run_app(server)
```

With this file saved as `agent.py`, the framework's `python agent.py download-files` prepares VAD assets and `python agent.py console` gives a local microphone session. Reserve the microphone/room run for an authorized interactive test. In a running session exercise barge-in before and during TTS and listen for queued audio continuing after interruption.

The Gnani plugin accepts `language` on STT. The raw Prisma REST field is `language_code`. Model catalog numbers in intermediary plugin guides can lag the actual [voice catalog](https://docs.gnani.ai/api/TTS/available-voices.md). The example uses a voice common to the release and current catalog.

See [Gnani's LiveKit settings](https://docs.gnani.ai/livekit/introduction.md) and [voice-agent recipe](https://docs.gnani.ai/api/LLM/recipes/voice-agent.md).
