"""RainReady — Fetch.ai / ASI:One specialist agent for Merry Shipmas 2026.

Hire it to scout live rain & flood risk for any city. It acknowledges
immediately (Agent Chat Protocol), runs a real Open-Meteo lookup, and replies
with a structured risk card well under the 20-second SLA.

Run:
    AGENT_SEED=<private stable seed> python3 agent.py
Local logic test (no uAgents needed):
    python3 agent.py --local-test "Check rain and flood risk in Jakarta tonight"
"""
from __future__ import annotations

import asyncio
import os
import sys
from datetime import datetime, timezone
from uuid import uuid4

from core import scout

AGENT_NAME = "rainready-flood-scout"
SLA_SECONDS = float(os.environ.get("AGENT_SLA_SECONDS", "15"))
EXAMPLE_PROMPT = "Check rain and flood risk in Jakarta tonight"

# Bounded per-sender memory so follow-ups like "and tomorrow?" keep the city.
_memory: dict[str, str] = {}


def handle_text(sender: str, text: str) -> str:
    reply, city = scout(text, last_city=_memory.get(sender))
    if city:
        if len(_memory) > 500:
            _memory.clear()
        _memory[sender] = city
    return reply


def build_agent():
    """Construct the uAgent. Imported lazily so --local-test needs no deps."""
    from uagents import Agent, Context, Protocol
    from uagents_core.contrib.protocols.chat import (
        ChatAcknowledgement,
        ChatMessage,
        TextContent,
        chat_protocol_spec,
    )

    seed = os.environ.get("AGENT_SEED", "").strip()
    if not seed:
        raise SystemExit(
            "Set AGENT_SEED to a private stable seed first "
            "(python3 -c \"import secrets; print(secrets.token_hex(24))\"), "
            "and keep the same seed all week so the agent1q... address never changes."
        )

    agent = Agent(
        name=AGENT_NAME,
        seed=seed,
        port=int(os.environ.get("AGENT_PORT", "8001")),
        mailbox=True,
        publish_agent_details=True,
    )
    protocol = Protocol(spec=chat_protocol_spec)

    @protocol.on_message(ChatMessage)
    async def handle_message(ctx: Context, sender: str, msg: ChatMessage):
        # Immediate acknowledgement — never leave ASI:One hanging.
        await ctx.send(
            sender,
            ChatAcknowledgement(
                timestamp=datetime.now(timezone.utc),
                acknowledged_msg_id=msg.msg_id,
            ),
        )
        text = " ".join(
            item.text for item in msg.content
            if isinstance(item, TextContent) and item.text
        ).strip()
        try:
            reply = await asyncio.wait_for(
                asyncio.to_thread(handle_text, sender, text),
                timeout=SLA_SECONDS,
            )
        except asyncio.TimeoutError:
            reply = (
                "Live weather source is slow right now — ask me again in a "
                f"few seconds. Example: \"{EXAMPLE_PROMPT}\""
            )
        await ctx.send(
            sender,
            ChatMessage(
                timestamp=datetime.now(timezone.utc),
                msg_id=uuid4(),
                content=[TextContent(type="text", text=reply)],
            ),
        )

    @protocol.on_message(ChatAcknowledgement)
    async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
        pass

    agent.include(protocol, publish_manifest=True)
    return agent


if __name__ == "__main__":
    if "--local-test" in sys.argv:
        idx = sys.argv.index("--local-test")
        prompt = sys.argv[idx + 1] if idx + 1 < len(sys.argv) else EXAMPLE_PROMPT
        print(handle_text("local-test", prompt))
    else:
        agent = build_agent()
        print(f"RainReady agent address: {agent.address}")
        print(f"Agentverse profile: https://agentverse.ai/agents/details/{agent.address}/profile")
        print(f"Example prompt: {EXAMPLE_PROMPT}")
        agent.run()
