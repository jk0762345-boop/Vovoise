import discord
from discord.ext import commands

TOKEN = "PASTE_TOKEN_HERE"
VOICE_TRIGGER_ID = 1111111111     # ID канала ➕ Создать комнату
MANAGER_CHANNEL_ID = 2222222222   # ID текстового канала #voice-manager

intents = discord.Intents.default()
intents.voice_states = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

user_rooms = {}

def get_user_voice(user):
    return user.voice.channel if user.voice else None

class VoiceManager(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(emoji="✏️", style=discord.ButtonStyle.secondary)
    async def rename(self, interaction, _):
        channel = get_user_voice(interaction.user)
        if not channel:
            return await interaction.response.send_message("❌ Ты не в голосе", ephemeral=True)
        await channel.edit(name=f"🎧 {interaction.user.name}")
        await interaction.response.send_message("✅ Название изменено", ephemeral=True)

    @discord.ui.button(emoji="👥", style=discord.ButtonStyle.secondary)
    async def limit(self, interaction, _):
        channel = get_user_voice(interaction.user)
        if not channel:
            return await interaction.response.send_message("❌ Ты не в голосе", ephemeral=True)
        await channel.edit(user_limit=2)
        await interaction.response.send_message("👥 Лимит: 2", ephemeral=True)

    @discord.ui.button(emoji="🔒", style=discord.ButtonStyle.secondary)
    async def lock(self, interaction, _):
        channel = get_user_voice(interaction.user)
        if not channel:
            return await interaction.response.send_message("❌ Ты не в голосе", ephemeral=True)
        await channel.set_permissions(interaction.guild.default_role, connect=False)
        await interaction.response.send_message("🔒 Комната закрыта", ephemeral=True)

    @discord.ui.button(emoji="⚙️", style=discord.ButtonStyle.secondary)
    async def info(self, interaction, _):
        channel = get_user_voice(interaction.user)
        if not channel:
            return await interaction.response.send_message("❌ Ты не в голосе", ephemeral=True)
        embed = discord.Embed(
            title="⚙️ Настройки комнаты",
            description=f"Имя: {channel.name}\nУчастники: {len(channel.members)}\nЛимит: {channel.user_limit}",
            color=0x5865F2
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @discord.ui.button(emoji="🗑", style=discord.ButtonStyle.danger)
    async def delete(self, interaction, _):
        channel = get_user_voice(interaction.user)
        if channel:
            await channel.delete()
            await interaction.response.send_message("🗑 Комната удалена", ephemeral=True)

@bot.event
async def on_ready():
    channel = bot.get_channel(MANAGER_CHANNEL_ID)
    embed = discord.Embed(
        title="VOICE MANAGEMENT",
        description="✏️ Переименовать\n👥 Лимит\n🔒 Закрыть\n⚙️ Инфо\n🗑 Удалить",
        color=0x2B2D31
    )
    await channel.send(embed=embed, view=VoiceManager())
    print("Bot ready")

@bot.event
async def on_voice_state_update(member, before, after):
    if after.channel and after.channel.id == VOICE_TRIGGER_ID:
        guild = member.guild
        channel = await guild.create_voice_channel(
            f"🎧 {member.name}",
            category=after.channel.category
        )
        await member.move_to(channel)
        user_rooms[member.id] = channel.id

    if before.channel and before.channel.id in user_rooms.values():
        if len(before.channel.members) == 0:
            await before.channel.delete()

bot.run(TOKEN)
