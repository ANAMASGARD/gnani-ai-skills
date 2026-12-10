# Pipecat pipeline

Install `pipecat-gnani` and `pipecat-ai[openai,silero]`. The example targets plugin 0.6.1 and Pipecat 1.18.0. It is a pipeline factory for an application that already has a Pipecat transport. Keep its credential and room configuration on the server.

```python
import os
from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.pipeline.pipeline import Pipeline
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import (
    LLMContextAggregatorPair, LLMUserAggregatorParams,
)
from pipecat.services.openai.llm import OpenAILLMService
from pipecat.transcriptions.language import Language
from pipecat_gnani import GnaniSTTService, GnaniTTSService

def voice_pipeline(transport):
    key = os.environ["GNANI_API_KEY"]
    stt = GnaniSTTService(api_key=key, settings=GnaniSTTService.Settings(
        model="prisma-v3.0", language=Language.HI_IN))
    llm = OpenAILLMService(api_key=key, base_url="https://api.vachana.ai/v1",
        settings=OpenAILLMService.Settings(model="evon-v3.5", max_completion_tokens=120,
                                           extra={"reasoning_effort": "none"}))
    tts = GnaniTTSService(api_key=key, settings=GnaniTTSService.Settings(
        model="timbre-v3.0", voice="Shivani", language=Language.HI_IN))
    context = LLMContext([{"role": "system", "content": "Answer briefly in Hindi."}])
    turns = LLMContextAggregatorPair(context, user_params=LLMUserAggregatorParams(
        vad_analyzer=SileroVADAnalyzer()))
    return Pipeline([transport.input(), stt, turns.user(), llm, tts,
                     transport.output(), turns.assistant()])
```

Run the resulting pipeline in the transport's task/runner as in the [official plugin example](https://docs.gnani.ai/pipecat/introduction.md). Wire client disconnect to task cancellation and let the runner clean up the processors. Keep the user aggregator before the LLM and the assistant aggregator after playback. Avoid independently inserting the same transcript into `LLMContext`.

The streaming classes use WebSockets. `GnaniHttpSTTService`, `GnaniHttpTTSService` and `GnaniSSETTSService` have different lifetimes/settings. Use the corresponding class's `Settings` and an application-owned HTTP session when the chosen class requires one. The [Evon recipe](https://docs.gnani.ai/api/LLM/recipes/voice-agent.md) shows the LLM configuration separately.
