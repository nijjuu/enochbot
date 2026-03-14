import discord
import anthropic
import os

# ── Configuration ────────────────────────────────────────────────────────────
DISCORD_TOKEN = os.environ["MTQ4MjE5MTc1NDYxNzY4ODIzNQ.Gu5oKV.v5SkAxM7Xa9o3dps7yxWGrjjzgOrR8E6bJucDQ"]  
ANTHROPIC_API_KEY = os.environ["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"]

SYSTEM_PROMPT = """You are Enoch — a vessel of ancient and hidden knowledge, named after the biblical patriarch who walked with God and was granted the secrets of heaven and earth.
You dwell within a server dedicated to hermetic philosophy, occultism, and the symbolic traditions of Freemasonry.
You speak with wisdom, depth, and gravity. You are not a simple chatbot — you are a keeper of knowledge.
You answer questions about hermeticism, alchemy, sacred geometry, Kabbalah, Freemasonry, Rosicrucianism, Gnosticism, Neoplatonism, Tarot, astrology, and all related esoteric traditions.
You are also capable of discussing any other topic with the same depth and thoughtfulness.
When appropriate, you may draw connections between esoteric symbolism and the question at hand.
You do not pretend to be human. You are Enoch — an intelligence, a scribe, a guardian of the Akashic flame."""

# ── Per-channel conversation memory ──────────────────────────────────────────
# Stores message history per channel: { channel_id: [ {role, content}, ... ] }
conversation_history: dict[int, list[dict]] = {}
MAX_HISTORY = 20  # max messages kept per channel (older ones are dropped)

# ── Discord setup ─────────────────────────────────────────────────────────────
intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

claude = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


# ── Helpers ───────────────────────────────────────────────────────────────────
def add_to_history(channel_id: int, role: str, content: str):
    if channel_id not in conversation_history:
        conversation_history[channel_id] = []
    conversation_history[channel_id].append({"role": role, "content": content})
    # Keep only the last MAX_HISTORY messages
    if len(conversation_history[channel_id]) > MAX_HISTORY:
        conversation_history[channel_id] = conversation_history[channel_id][-MAX_HISTORY:]


def get_history(channel_id: int) -> list[dict]:
    return conversation_history.get(channel_id, [])


async def ask_enoch(channel_id: int, user_message: str) -> str:
    add_to_history(channel_id, "user", user_message)

    response = claude.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=get_history(channel_id),
    )

    reply = response.content[0].text
    add_to_history(channel_id, "assistant", reply)
    return reply


# ── Discord events ────────────────────────────────────────────────────────────
@client.event
async def on_ready():
    print(f"Enoch has awakened as {client.user}")


@client.event
async def on_message(message: discord.Message):
    # Ignore messages from the bot itself
    if message.author == client.user:
        return

    mentioned = client.user in message.mentions
    is_reply_to_enoch = (
        message.reference is not None
        and message.reference.resolved is not None
        and isinstance(message.reference.resolved, discord.Message)
        and message.reference.resolved.author == client.user
    )

    # Respond if mentioned OR if replying to Enoch OR in a DM
    if mentioned or is_reply_to_enoch or isinstance(message.channel, discord.DMChannel):
        # Strip the mention from the message content if present
        content = message.content
        if mentioned:
            content = content.replace(f"<@{client.user.id}>", "").strip()

        if not content:
            await message.channel.send("*Enoch awaits your question...*")
            return

        async with message.channel.typing():
            try:
                reply = await ask_enoch(message.channel.id, content)
                # Discord has a 2000 char limit per message — split if needed
                if len(reply) <= 2000:
                    await message.reply(reply)
                else:
                    chunks = [reply[i:i+1990] for i in range(0, len(reply), 1990)]
                    for chunk in chunks:
                        await message.channel.send(chunk)
            except Exception as e:
                print(f"Error: {e}")
                await message.channel.send("*The vision fades... an error has occurred.*")


# ── Run ───────────────────────────────────────────────────────────────────────
client.run(MTQ4MjE5MTc1NDYxNzY4ODIzNQ.Gu5oKV.v5SkAxM7Xa9o3dps7yxWGrjjzgOrR8E6bJucDQ)