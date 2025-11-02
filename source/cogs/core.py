import os
import discord
from discord.ext import commands
from discord import app_commands

WELCOME_CHANNEL = os.getenv("WELCOME_CHANNEL") or "boas-vindas"

WELCOME_TEXT = (
    "🎨 Bem-vindo(a) ao **Veritalis — o lar das ideias livres** 🕯️\n\n"
    "🐈 **Nero Nero:** Senhor Fio... há alguém novo na porta.\n"
    "🧵 **Senhor Fio:** Deixe entrar, Nero. Aqui, ninguém precisa bater — basta chegar com calma.\n"
    "🐈 **Nero Nero:** Só espero que saiba preparar um bom café... ou pelo menos ouvir o silêncio.\n"
    "🧵 **Senhor Fio:** O resto, o tempo ensina.\n\n"
    "🌱 Apresente-se em **🧵│apresentacoes** e diga o que te inspira.\n"
    "💭 Compartilhe seus pensamentos em **💭│reflexoes-diarias**.\n"
    "🎨 E, se já cria algo, o **🎨│arte-e-progresso** está aberto.\n\n"
    "☕ Sinta-se em casa. Aqui, a pressa não entra — só a curiosidade."
)

class Core(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    # /welcome — posta a mensagem poética
    @app_commands.command(name="welcome", description="Posta a mensagem de boas-vindas do Veritalis")
    async def welcome(self, interaction: discord.Interaction):
        channel = discord.utils.get(interaction.guild.text_channels, name=WELCOME_CHANNEL)
        if channel:
            await channel.send(WELCOME_TEXT)
            await interaction.response.send_message("Mensagem de boas-vindas enviada.", ephemeral=True)
        else:
            await interaction.response.send_message(f"Canal #{WELCOME_CHANNEL} não encontrado.", ephemeral=True)

    # /roles — explica cargos
    @app_commands.command(name="roles", description="Mostra os cargos e seus significados no Veritalis")
    async def roles(self, interaction: discord.Interaction):
        desc = (
            "**Cargos do Veritalis**\n"
            "🌿 **Fio Inspirado** — membro que compartilha ideias e arte.\n"
            "☕ **Habitante do Café** — presença frequente; participa de voz e criação.\n"
            "🐈 **Guardião do Silêncio** — moderador; zela pelo tom calmo e acolhedor.\n"
            "🪶 **Tecelão** — criador colaborador (arte, texto, música).\n"
            "🌙 **Luz do Fio** — apoiador no financiamento coletivo.\n"
            "🔥 **Chama do Atelier** — equipe administrativa.\n"
            "👁️ **Visitante** — quem acabou de chegar.\n"
        )
        await interaction.response.send_message(desc, ephemeral=True)

async def setup(bot: commands.Bot):
    await bot.add_cog(Core(bot))
