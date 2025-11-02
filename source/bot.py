import os
import logging
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = os.getenv("GUILD_ID")  # "1434277012867907656"

logging.basicConfig(level=logging.INFO)

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

class VeritalisBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.initial_cogs = ["cogs.core", "cogs.quotes", "cogs.admin", "cogs.listeners", "cogs.roles"]

    async def setup_hook(self):
        # Carregar cogs
        for ext in self.initial_cogs:
            try:
                await self.load_extension(ext)
                print(f"Cog carregada: {ext}")
            except Exception as e:
                print(f"Falha ao carregar {ext}: {e}")

        # Tenta sync imediato por GUILD se informado
        await self.try_sync(guild_first=True)

    async def try_sync(self, guild_first: bool = True):
        try:
            if GUILD_ID and GUILD_ID.isdigit() and guild_first:
                gid = int(GUILD_ID)
                synced = await self.tree.sync(guild=discord.Object(id=gid))
                print(f"Sincronizados {len(synced)} comandos (guild {gid}).")
            else:
                synced = await self.tree.sync()
                print(f"Sincronizados {len(synced)} comandos (global).")
        except discord.Forbidden as e:
            # Sem acesso de applications.commands ou bot não convidado com o escopo certo
            print(f"Erro ao sincronizar (Forbidden): {e}")
            print("→ Reconvide o bot com escopos: 'bot' + 'applications.commands'. Caindo para sync global…")
            try:
                synced = await self.tree.sync()
                print(f"Sincronizados {len(synced)} comandos (global).")
            except Exception as ee:
                print(f"Falha ao sincronizar globalmente: {ee}")
        except Exception as e:
            print(f"Erro ao sincronizar comandos: {e}")

    async def on_ready(self):
        print(f"Logado como {self.user} (ID: {self.user.id})")
        print("Servidores visíveis:")
        for g in self.guilds:
            print(f"- {g.name} ({g.id})")

    async def on_guild_available(self, guild: discord.Guild):
        # Quando o guild fica disponível no cache, forçamos a sync por guild (instantânea)
        if GUILD_ID and GUILD_ID.isdigit() and guild.id == int(GUILD_ID):
            print(f"Guild disponível: {guild.name} — sincronizando comandos neste guild…")
            await self.try_sync(guild_first=True)

bot = VeritalisBot()
if not TOKEN:
    raise SystemExit("Falta DISCORD_TOKEN no .env")
bot.run(TOKEN)
