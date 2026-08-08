import discord
from discord import app_commands

from modules.config import get_token
from modules.commands import register_commands


class DeobfuscatorBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.none()

        super().__init__(intents=intents)

        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        register_commands(self, self.tree)

        # Global command synchronization.
        await self.tree.sync()

        print("Slash commands synchronized.")


bot = DeobfuscatorBot()


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")


if __name__ == "__main__":
    bot.run(get_token())