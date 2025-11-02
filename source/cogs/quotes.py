import json
import random
import os
import discord
from discord.ext import commands
from discord import app_commands

DATA_PATH = os.path.join("data", "quotes.json")

class Quotes(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.quotes = self._load_quotes()

    def _load_quotes(self):
        if not os.path.exists(DATA_PATH):
            return [
                {"author": "Nero Nero", "text": "não. o mundo só chove."},
                {"author": "Senhor Fio", "text": "às vezes eu penso alto só pra me ouvir."},
                {"author": "Nero Nero", "text": "o tempo anda. quem corre é você."}
            ]
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            return json.load(f)

    @app_commands.command(name="quote", description="Solta uma frase breve do universo Fio & Nero")
    async def quote(self, interaction: discord.Interaction):
        q = random.choice(self.quotes)
        await interaction.response.send_message(f"**{q['author']}**: “{q['text']}”")

async def setup(bot):
    await bot.add_cog(Quotes(bot))
