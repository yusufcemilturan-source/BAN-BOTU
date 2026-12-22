import re

import discord
from discord.ext import commands
from config import token

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

REKLAM_DESENI = re.compile(
    r"(discord\.gg/|discord(app)?\.com/invite/|\bt\.me/)\S+",
    re.IGNORECASE,
)

async def otomatik_denetle(message):
    if message.author.bot or not isinstance(message.author, discord.Member):
        return False

    if (message.author == message.guild.owner
            or message.author.guild_permissions.manage_messages):
        return False

    if not REKLAM_DESENI.search(message.content):
        return False

    sebep = "Reklam yapmak"

    try:
        await message.delete()
    except (discord.Forbidden, discord.NotFound):
        pass

    try:
        await message.guild.ban(message.author, reason=sebep, delete_message_seconds=0)
        await message.channel.send(f"{message.author.name} banlandı. Sebep: {sebep}")
    except discord.Forbidden:
        await message.channel.send(
            f"{message.author.name} banlanamadı. Botun iznini ve rol sırasını kontrol edin."
        )
    return True


@bot.event
async def on_ready():
    print(f'Giriş yapıldı:  {bot.user.name}')

@bot.event
async def on_member_join(member):
    kanal = member.guild.system_channel
    if kanal:
        await kanal.send(f"{member.mention} tam banlamalık 😄")

@bot.event
async def on_message(message):
    if await otomatik_denetle(message):
        return
    await bot.process_commands(message)


@bot.event
async def on_message_edit(before, after):
    if before.content != after.content:
        await otomatik_denetle(after)


@bot.command()
async def start(ctx):
    await ctx.send("Merhaba! Ben bir sohbet yöneticisi botuyum!")


@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member = None):
    if member:
        if ctx.author.top_role <= member.top_role:
            await ctx.send("Eşit veya daha yüksek rütbeli bir kullanıcıyı banlamak mümkün değildir!")
        else:
            try:
                await ctx.guild.ban(member)
                await ctx.send(f"Kullanıcı {member.name} banlandı")
            except discord.Forbidden:
                await ctx.send("Bu kullanıcıyı banlamak için botun yetkisi yetmiyor.")
    else:
        await ctx.send("Bu komut banlamak istediğiniz kullanıcıyı işaret etmelidir. Örneğin: `!ban @user`")


@ban.error
async def ban_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("Bu komutu çalıştırmak için yeterli izniniz yok.")
    elif isinstance(error, commands.MemberNotFound):
        await ctx.send("Kullanıcı bulunamadı!")


bot.run(token)