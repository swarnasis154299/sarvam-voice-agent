"""
Sarvam AI Voice Agent — powered by LiveKit
Reads config dynamically from config.json on each new connection.
"""
import json
import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from livekit.agents import JobContext, WorkerOptions, cli, llm, TurnHandlingOptions
from livekit.agents.voice import Agent, AgentSession
from livekit.plugins import sarvam

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("sarvam-voice-agent")

CONFIG_FILE = Path(__file__).parent / "config.json"

DEFAULT_CONFIG = {
    "instructions": "You are AVA, a warm helpful voice assistant. Keep responses short and conversational.",
    "speaker": "aditya",
    "language": "unknown",
    "tts_language": "en-IN",
    "model": "sarvam-105b-conversations",
    "greeting": "Hello! I'm AVA, your Sarvam AI voice assistant. How can I help you today?",
}


def load_config() -> dict:
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, encoding="utf-8") as f:
            return {**DEFAULT_CONFIG, **json.load(f)}
    return DEFAULT_CONFIG.copy()


def _normalize_messages(messages: list) -> list:
    """
    Sarvam requires strict alternation: system → user → assistant → user → …
    This normalizer:
      1. Keeps system messages at the front
      2. Drops any assistant/tool messages that appear before the first user message
      3. Merges consecutive same-role messages into one (joins content with newline)
    """
    def get_content(m) -> str:
        c = getattr(m, "content", None)
        if c is None:
            return ""
        if isinstance(c, str):
            return c
        if isinstance(c, list):
            return " ".join(
                p.get("text", "") if isinstance(p, dict) else str(p) for p in c
            )
        return str(c)

    role_of = lambda m: str(getattr(m, "role", "")).lower()

    system = [m for m in messages if role_of(m) == "system"]
    conv   = [m for m in messages if role_of(m) != "system"]

    # Drop leading non-user messages (e.g. stray assistant turns before first user)
    while conv and role_of(conv[0]) != "user":
        conv.pop(0)

    # Merge consecutive same-role messages
    merged = []
    for m in conv:
        if merged and role_of(merged[-1]) == role_of(m):
            # must stay a real ChatMessage: LiveKit reads fields like .type from it
            merged[-1] = llm.ChatMessage(
                role=role_of(m),
                content=[get_content(merged[-1]) + "\n" + get_content(m)],
            )
        else:
            merged.append(m)

    return system + merged


class SarvamVoiceAgent(Agent):
    def __init__(self, config: dict) -> None:
        super().__init__(
            instructions=config["instructions"],

            stt=sarvam.STT(
                language=config["language"],
                model="saaras:v3",
                mode="transcribe",
                flush_signal=True,
            ),

            # Native Sarvam plugin — built for LiveKit conversations
            llm=sarvam.LLM(model=config["model"]),

            tts=sarvam.TTS(
                target_language_code=config["tts_language"],
                model="bulbul:v3",
                speaker=config["speaker"],
            ),
        )
        self._greeting = config.get("greeting", "")

    async def on_enter(self) -> None:
        logger.info("User joined — sending greeting")
        if self._greeting:
            # add_to_chat_ctx=False: speaks greeting but does NOT add it to
            # message history, so the LLM always sees user-first ordering.
            await self.session.say(
                self._greeting,
                allow_interruptions=True,
                add_to_chat_ctx=False,
            )

    async def llm_node(self, chat_ctx, tools, model_settings):
        """Normalize message history before every LLM call for Sarvam compatibility."""
        raw = chat_ctx.messages
        messages = raw() if callable(raw) else list(raw)
        normalized = _normalize_messages(messages)

        if len(normalized) != len(messages):
            logger.debug(f"Normalized {len(messages)} → {len(normalized)} messages")

        # Patch the context object in-place (try known internal attribute names)
        import copy as _copy
        try:
            new_ctx = _copy.deepcopy(chat_ctx)
            for attr in ("_messages", "messages_list", "_items"):
                if hasattr(new_ctx, attr):
                    object.__setattr__(new_ctx, attr, normalized)
                    break
            chat_ctx = new_ctx
        except Exception as e:
            logger.warning(f"Could not patch chat_ctx: {e}")

        async for chunk in super().llm_node(chat_ctx, tools, model_settings):
            yield chunk


async def entrypoint(ctx: JobContext) -> None:
    config = load_config()
    logger.info(f"Room: {ctx.room.name} | speaker: {config['speaker']} | lang: {config['language']}")

    session = AgentSession(
        turn_handling=TurnHandlingOptions(
            turn_detection="stt",
            endpointing={"min_delay": 0.07},
        ),
    )

    await session.start(
        agent=SarvamVoiceAgent(config=config),
        room=ctx.room,
    )


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))
