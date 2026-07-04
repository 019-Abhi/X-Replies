import yaml
import discord
import asyncio

with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

BOT_TOKEN = config["discord"]["bot_token"]
CHANNEL_ID = int(config["discord"]["channel_id"]) if config["discord"]["channel_id"].isdigit() else 0

async def send_to_channel(tweet_url, original_text, draft_reply):
    """Initializes a temporary client instance to drop the embed block into your server."""
    if not BOT_TOKEN or CHANNEL_ID == 0:
        print("❌ Discord configuration missing or incomplete in config.yaml.")
        return

    client = discord.Client(intents=discord.Intents.default())

    @client.event
    async def on_ready():
        channel = client.get_channel(CHANNEL_ID)
        if channel:
            embed = discord.Embed(
                title="🔥 New ReplyForge Draft Generated",
                description=f"**Original Tweet:** [Link to X]({tweet_url})\n> {original_text}\n\n**Draft Reply:**\n`{draft_reply}`",
                color=0x1DA1F2
            )
            embed.set_footer(text="Human-in-the-Loop Workflow • Copy and adjust if needed")
            await channel.send(embed=embed)
            print("🚀 Notification successfully pushed to your private Discord server!")
        else:
            print(f"❌ Error: Could not locate Discord channel with ID {CHANNEL_ID}")
        await client.close()

    try:
        await client.start(BOT_TOKEN)
    except Exception as e:
        print(f"❌ Discord API Connection Error: {e}")

def dispatch_notification(tweet_url, original_text, draft_reply):
    """Synchronous entry wrapper to execute the async bot runner smoothly."""
    asyncio.run(send_to_channel(tweet_url, original_text, draft_reply))