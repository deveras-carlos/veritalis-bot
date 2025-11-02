import os
import re
import discord
from discord.ext import commands

ART_CHANNEL = os.getenv("ART_CHANNEL") or "arte-e-progresso"
VISITOR_ROLE = os.getenv("VISITOR_ROLE") or "Visitante"
MOD_ROLE = os.getenv("MOD_ROLE") or "Guardião do Silêncio"

BADWORDS_PATH = os.path.join("data", "badwords.txt")

def load_badwords():
    if not os.path.exists(BADWORDS_PATH):
        # lista mínima — personalize com cuidado e contexto
        defaults = ["xenofobia", "racismo", "machista", "lgbtfób", "capacitista"]  # exemplos genéricos
        with open(BADWORDS_PATH, "w", encoding="utf-8") as f:
            f.write("\n".join(defaults))
        return defaults
    with open(BADWORDS_PATH, "r", encoding="utf-8") as f:
        return [w.strip() for w in f if w.strip()]

BADWORDS = load_badwords()

class Listeners(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # Auto-role ao entrar
    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        role = discord.utils.get(member.guild.roles, name=VISITOR_ROLE)
        if role:
            try:
                await member.add_roles(role, reason="Auto role on join")
            except discord.Forbidden:
                pass  # sem permissão para atribuir

        channel = discord.utils.get(member.guild.text_channels, name=os.getenv("WELCOME_CHANNEL") or "boas-vindas")
        if channel:
            await channel.send(f"Bem-vindo(a), {member.mention} 🌿 Sente-se, respire. O café ainda está quente.")

    # Auto-thread em #arte-e-progresso quando houver imagem
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot:
            return

        # Anti-toxicity simples (case-insensitive, busca por padrão)
        content_lower = message.content.lower()
        if any(re.search(rf"\b{re.escape(bw)}", content_lower) for bw in BADWORDS):
            try:
                await message.add_reaction("⚠️")
            except discord.HTTPException:
                pass
            mod_role = discord.utils.get(message.guild.roles, name=MOD_ROLE)
            text = (f"⚠️ Possível termo sensível detectado em {message.channel.mention} por {message.author.mention}.\n"
                    f"Mensagem: “{message.content[:300]}”")
            for m in message.guild.members:
                if mod_role in m.roles:
                    try:
                        await m.send(text)
                    except:
                        pass

        # Auto-thread se for no canal de arte e tiver anexo imagem
        if message.channel.name == ART_CHANNEL and (message.attachments or message.embeds):
            has_image = any(att.content_type and att.content_type.startswith("image/") for att in message.attachments)
            if not has_image:
                # algumas imagens chegam como embed (links do IG/Twitter etc.)
                has_image = any(getattr(e, "thumbnail", None) or getattr(e, "image", None) for e in message.embeds)
            if has_image and message.channel.permissions_for(message.guild.me).create_public_threads:
                try:
                    thread = await message.create_thread(name=f"Feedback — {message.author.display_name}")
                    await thread.send("💬 Compartilhe impressões com carinho. O que te tocou nessa obra?")
                except discord.HTTPException:
                    pass

async def setup(bot):
    await bot.add_cog(Listeners(bot))
