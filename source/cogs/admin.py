import os
import discord
from discord.ext import commands
from discord import app_commands

MOD_ROLE = os.getenv("MOD_ROLE") or "Guardião do Silêncio"

def is_admin_or_mod():
    def predicate(interaction: discord.Interaction):
        if interaction.user.guild_permissions.administrator:
            return True
        role = discord.utils.get(interaction.user.roles, name=MOD_ROLE)
        return role is not None
    return app_commands.check(predicate)

class Admin(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # /announce — envia anúncio em #novidades-do-fio
    @app_commands.command(name="announce", description="(Admin/Mod) Publica um anúncio em #novidades-do-fio")
    @is_admin_or_mod()
    async def announce(self, interaction: discord.Interaction, titulo: str, mensagem: str):
        channel = discord.utils.get(interaction.guild.text_channels, name="novidades-do-fio")
        if not channel:
            await interaction.response.send_message("Canal #novidades-do-fio não encontrado.", ephemeral=True)
            return
        embed = discord.Embed(title=titulo, description=mensagem, color=0xBFA47E)
        await channel.send(embed=embed)
        await interaction.response.send_message("Anúncio publicado.", ephemeral=True)

async def setup(bot):
    await bot.add_cog(Admin(bot))
