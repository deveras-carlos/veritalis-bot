import json
import os
from typing import List, Dict

import discord
from discord.ext import commands
from discord import app_commands

ROLES_FILE = os.path.join("data", "roles.json")

# Map simplificado de nomes -> PermissionFlags
PERM_MAP = {
    "administrator":               "administrator",
    "manage_guild":                "manage_guild",
    "manage_roles":                "manage_roles",
    "manage_channels":             "manage_channels",
    "manage_messages":             "manage_messages",
    "manage_threads":              "manage_threads",
    "ban_members":                 "ban_members",
    "kick_members":                "kick_members",
    "mute_members":                "mute_members",
    "deafen_members":              "deafen_members",
    "move_members":                "move_members",
    "view_audit_log":              "view_audit_log",
    "send_messages":               "send_messages",
    "send_messages_in_threads":    "send_messages_in_threads",
    "create_public_threads":       "create_public_threads",
    "create_private_threads":      "create_private_threads",
    "embed_links":                 "embed_links",
    "attach_files":                "attach_files",
    "add_reactions":               "add_reactions",
    "read_message_history":        "read_message_history",
    "connect":                     "connect",
    "speak":                       "speak",
    "use_voice_activation":        "use_voice_activation"
}

def load_roles_config() -> List[Dict]:
    if not os.path.exists(ROLES_FILE):
        raise FileNotFoundError(f"Arquivo de configuração não encontrado: {ROLES_FILE}")
    with open(ROLES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def build_permissions(perm_names: List[str]) -> discord.Permissions:
    # começa sem nada e ativa as flags pedidas
    perms = discord.Permissions.none()
    for name in perm_names:
        key = PERM_MAP.get(name)
        if not key:
            # ignora silenciosamente se for perm desconhecida
            continue
        setattr(perms, key, True)
    return perms

def hex_to_color(hex_str: str) -> discord.Color:
    try:
        value = int(hex_str, 16)
        return discord.Color(value)
    except Exception:
        return discord.Color.default()

class Roles(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    async def ensure_role(
        self,
        guild: discord.Guild,
        name: str,
        color_hex: str,
        mentionable: bool,
        hoist: bool,
        perm_names: List[str]
    ) -> discord.Role:
        """
        Cria ou atualiza um cargo pelo nome.
        """
        perms = build_permissions(perm_names)
        color = hex_to_color(color_hex)

        role = discord.utils.get(guild.roles, name=name)
        if role is None:
            # criar
            role = await guild.create_role(
                name=name,
                permissions=perms,
                colour=color,
                hoist=hoist,
                mentionable=mentionable,
                reason="Auto-setup (Veritalis bot)"
            )
        else:
            # atualizar se mudou algo essencial
            needs_update = (
                role.permissions != perms
                or role.colour != color
                or role.mentionable != mentionable
                or role.hoist != hoist
            )
            if needs_update:
                await role.edit(
                    permissions=perms,
                    colour=color,
                    mentionable=mentionable,
                    hoist=hoist,
                    reason="Auto-sync (Veritalis bot)"
                )
        return role

    async def reorder_roles(self, guild: discord.Guild, ordered_names: List[str]):
        """
        Tenta reordenar os cargos conforme 'ordered_names' (do topo pra baixo).
        Observação: só funciona para cargos ABAIXO do cargo do bot.
        """
        # Mapeia nome -> role
        name_to_role = {r.name: r for r in guild.roles}
        positions = []
        # A ordem nativa do Discord é de cima (maior posição) pra baixo (menor).
        # Vamos construir uma lista de (role, position) desejada, respeitando limites.
        top_pos = max(r.position for r in guild.roles)  # posição mais alta existente
        desired = list(ordered_names)  # cópia

        # Mantém a ordem atual para cargos não listados
        # e só tenta mexer nos que estão no JSON.
        cursor = top_pos
        for name in desired:
            role = name_to_role.get(name)
            if not role:
                continue
            positions.append(discord.RolePosition(role=role, position=cursor))
            cursor -= 1

        if positions:
            try:
                await guild.edit_role_positions(positions=positions)
            except discord.Forbidden:
                # Sem permissão para reordenar (cargo do bot abaixo, etc.)
                pass

    # /setup_roles — cria tudo do zero (idempotente)
    @app_commands.command(name="setup_roles", description="Cria (ou atualiza) os cargos definidos em data/roles.json")
    @app_commands.checks.has_permissions(manage_roles=True)
    async def setup_roles(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True, thinking=True)
        cfg = load_roles_config()
        created_or_updated = []

        for item in cfg:
            role = await self.ensure_role(
                interaction.guild,
                name=item["name"],
                color_hex=item.get("color", "000000"),
                mentionable=item.get("mentionable", False),
                hoist=item.get("hoist", False),
                perm_names=item.get("permissions", [])
            )
            created_or_updated.append(role.name)

        # Ordenação (opcional, melhor esforço)
        # Usa position_hint para decidir prioridade: menor = mais alto
        ordered = sorted(cfg, key=lambda x: x.get("position_hint", 9999))
        await self.reorder_roles(interaction.guild, [x["name"] for x in ordered])

        await interaction.followup.send(
            f"✅ Cargos verificados: {', '.join(created_or_updated)}",
            ephemeral=True
        )

    # /sync_roles — reaplica cores/permissões sem reordenar
    @app_commands.command(name="sync_roles", description="Sincroniza cores e permissões dos cargos (sem reordenar)")
    @app_commands.checks.has_permissions(manage_roles=True)
    async def sync_roles(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True, thinking=True)
        cfg = load_roles_config()
        touched = []
        for item in cfg:
            role = await self.ensure_role(
                interaction.guild,
                name=item["name"],
                color_hex=item.get("color", "000000"),
                mentionable=item.get("mentionable", False),
                hoist=item.get("hoist", False),
                perm_names=item.get("permissions", [])
            )
            touched.append(role.name)
        await interaction.followup.send(f"🔄 Cargos sincronizados: {', '.join(touched)}", ephemeral=True)

    # /grant — atribui um cargo a alguém
    @app_commands.command(name="grant", description="(Mod/Admin) Atribui um cargo a um membro")
    @app_commands.describe(member="Quem receberá o cargo", role_name="Nome exato do cargo")
    @app_commands.checks.has_permissions(manage_roles=True)
    async def grant(self, interaction: discord.Interaction, member: discord.Member, role_name: str):
        role = discord.utils.get(interaction.guild.roles, name=role_name)
        if not role:
            await interaction.response.send_message("Cargo não encontrado.", ephemeral=True)
            return
        try:
            await member.add_roles(role, reason=f"Grant by {interaction.user}")
            await interaction.response.send_message(f"✅ {member.mention} recebeu **{role.name}**.", ephemeral=True)
        except discord.Forbidden:
            await interaction.response.send_message("Não tenho permissão para atribuir esse cargo.", ephemeral=True)

    # /revoke — remove um cargo de alguém
    @app_commands.command(name="revoke", description="(Mod/Admin) Remove um cargo de um membro")
    @app_commands.describe(member="Quem terá o cargo removido", role_name="Nome exato do cargo")
    @app_commands.checks.has_permissions(manage_roles=True)
    async def revoke(self, interaction: discord.Interaction, member: discord.Member, role_name: str):
        role = discord.utils.get(interaction.guild.roles, name=role_name)
        if not role:
            await interaction.response.send_message("Cargo não encontrado.", ephemeral=True)
            return
        try:
            await member.remove_roles(role, reason=f"Revoke by {interaction.user}")
            await interaction.response.send_message(f"♻️ **{role.name}** removido de {member.mention}.", ephemeral=True)
        except discord.Forbidden:
            await interaction.response.send_message("Não tenho permissão para remover esse cargo.", ephemeral=True)

    # /whohas — lista membros com certo cargo
    @app_commands.command(name="whohas", description="Lista quem possui um cargo")
    @app_commands.describe(role_name="Nome exato do cargo")
    async def whohas(self, interaction: discord.Interaction, role_name: str):
        role = discord.utils.get(interaction.guild.roles, name=role_name)
        if not role:
            await interaction.response.send_message("Cargo não encontrado.", ephemeral=True)
            return
        holders = [m.mention for m in role.members]
        if not holders:
            await interaction.response.send_message(f"Ninguém possui **{role.name}**.", ephemeral=True)
        else:
            await interaction.response.send_message(
                f"👥 Membros com **{role.name}** ({len(holders)}):\n" + ", ".join(holders),
                ephemeral=True
            )

async def setup(bot: commands.Bot):
    await bot.add_cog(Roles(bot))
