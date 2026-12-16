import requests
import json
import os

import discord
from discord import app_commands
from discord.ext import commands

from pprint import pprint

from urllib.parse import unquote
import time
import random
import string

import koito
#import listenbrainz

# Settings
discord_token = os.getenv("DISCORD_BOT_TOKEN")

koito_base_url = os.getenv("KOITO_BASEURL")
koito_api_url = koito_base_url + "/apis/web/v1"
koito_api_key = os.getenv("KOITO_APIKEY")
koito_headers = {
    "Authorization": f"Token {koito_api_key}"
}

listenbrainz_api_url = os.getenv("LISTENBRAINZ_APIURL")
listenbrainz_username = os.getenv("LISTENBRAINZ_USERNAME")
listenbrainz_dev_email = os.getenv("LISTENBRAINZ_DEVEMAIL")
LISTENBRAINZ_HEADERS = {
    "Accept": "application/json",
    "User-Agent": f"discord_catbot/1.0 ( {listenbrainz_dev_email} )"
}

copyparty_base_url = os.getenv("COPYPARTY_BASEURL")
copyparty_username = os.getenv("COPYPARTY_USERNAME") # not sure how this works on parties not using --usernames and im not gonna test it
copyparty_password = os.getenv("COPYPARTY_PASSWORD")
copyparty_headers = {
    'Content-Type': 'text/plain'
}

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='?', intents=intents)
tree = bot.tree

@bot.event
async def on_ready():
    print(f'logged in as {bot.user}')

@bot.command()
@commands.is_owner()
async def sync(ctx: commands.Context) -> None:
    """Sync commands"""
    synced = await ctx.bot.tree.sync()
    await ctx.send(f"Synced {len(synced)} commands globally")

@discord.app_commands.allowed_installs(guilds=True, users=True)
@discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@bot.hybrid_command(name="meow", description="Speak as a cat")
@app_commands.describe(message="thing to say")
async def meow(ctx: commands.Context, message: str):
    await ctx.send(message)

@discord.app_commands.allowed_installs(guilds=True, users=True)
@discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@bot.hybrid_command(name="fm", description="/fm for cats")
async def fm(ctx: commands.Context):
    if ctx.interaction:
        await ctx.interaction.response.defer()

    result = koito.get_current_track(koito_base_url, koito_api_url, koito_headers)
    #result = listenbrainz.get_current_track(listenbrainz_api_url, LISTENBRAINZ_HEADERS, listenbrainz_username)

    print(result)

    itsover = result.get("itsover", False)
    is_playing = result.get("is_playing", False)

    album = result.get("album", "")
    artist = result.get("artist", "Unknown Artist")
    title = result.get("title", "Unknown title")

    albumid = result.get("albumid", "")
    imageurl = result.get("imageurl", "")

    if itsover == True:
        await ctx.send(f"[It's over.](https://i.ibb.co/v6sw4cp4/its-over.jpg)", ephemeral=True)
        return

    if is_playing != True:
        await ctx.send(f"<@!{ctx.author.id}> is not listening to anything.", ephemeral=True)
        return

    listendata = f"*{artist}*"
    if album == None:
        return
    else:
        listendata = f"**{artist}** • *{album}*"

    embed=discord.Embed(title=f"{title}")
    if imageurl:
        embed.set_thumbnail(url=imageurl)
    embed.add_field(name="", value=listendata, inline=False)

    await ctx.send(embed=embed)

@discord.app_commands.allowed_installs(guilds=True, users=True)
@discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@bot.hybrid_command(name="me", description="perform action")
@app_commands.describe(action="thing to do")
async def me(ctx: commands.Context, action: str):
    await ctx.send(f"\\* <@!{ctx.author.id}> {action}")

@discord.app_commands.allowed_installs(guilds=True, users=True)
@discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@bot.hybrid_command(name="link_track", description="Link the currently playing song")
async def link_track(ctx: commands.Context):
    if ctx.interaction:
        await ctx.interaction.response.defer()

    result = koito.get_current_track(koito_base_url, koito_api_url, koito_headers)
    #result = listenbrainz.get_current_track(listenbrainz_api_url, LISTENBRAINZ_HEADERS, listenbrainz_username)

    itsover = result.get("itsover", False)
    is_playing = result.get("is_playing", False)
    title = result.get("title", "Unknown title")
    artist = result.get("artist", "Unknown Artist")
    albumid = result.get("albumid", "")
    album = result.get("album", "")

    if itsover == True:
        await ctx.send(f"[It's over.](https://i.ibb.co/v6sw4cp4/its-over.jpg)", ephemeral=True)
        return

    if is_playing != True:
        await ctx.send(f"<@!{ctx.author.id}> is not listening to anything.", ephemeral=True)
        return

    copyparty_search_url = f"{copyparty_base_url}/?srch"

    searchquery = f'tags like "*{artist}*" and tags like "*{title}*" and not name like *.opus*'
    if album == None:
        print(f"searching artist: {artist} |  title: {title}")
        return
    else:
        print(f"searching artist: {artist} | album: {album} | title: {title}")
        searchquery = f'tags like "*{album}*" and tags like "*{artist}*" and tags like "*{title}*" and not name like *.opus*'

    searchdata = {
        "q": searchquery,
        "n": 1 # Number of results
    }
    
    r = requests.post(copyparty_search_url, json=searchdata, auth=(copyparty_username, copyparty_password), headers=copyparty_headers)
    
    if r.status_code != 200:
        await ctx.send(f"It's over", ephemeral=True)
        print(r.status_code)
        print(r.text)
        return

    data = r.json()
    hits = data["hits"]

    if not hits:
        await ctx.send(f"Copyparty returned no files: `{searchquery}`\nYou might have to rescan the directory. If the file is .opus, then it won't be sent.", ephemeral=True)
        return

    copyparty_path = hits[0]["rp"]
    copyparty_path = f'/{unquote(copyparty_path)}' # URL decode, copyparty will not create a share if it is URL encoded

    # Now we have to make a share in copyparty

    share_result = create_share_link(copyparty_path)

    is_ok = share_result.get("is_ok", "")
    share_url = share_result.get("share_url", "")
    link_expiration = share_result.get("link_expiration", "")

    if is_ok == False or share_url == "":
        await ctx.send("it's over", ephemeral=True)
        return

    await ctx.send(f"**{artist}** - [**{title}**]({share_url})\n-# Link expires <t:{link_expiration}:R> ")

def create_share_link(copyparty_path):
    copyparty_share_url = f"{copyparty_base_url}/?share"

    expire_mins = 1440
    sharedata = {
        "k": f"catbot_{randomword(8)}", # Share name
        "vp": [copyparty_path], # Path to share
        "pw": "", # Password
        "exp": expire_mins, # Time until expiry
        "perms": ["get"]
    }

    shr_r = requests.post(copyparty_share_url, json=sharedata, auth=(copyparty_username, copyparty_password), headers=copyparty_headers)
    if shr_r.status_code != 201:
        is_ok = False
        print(shr_r.status_code)
        print(shr_r.text)
        return

    share_url = shr_r.text.replace("created share: ", "")
    print(share_url)

    link_expiration = int(time.time()) + expire_mins * 60
    return locals()


def randomword(length):
   letters = string.ascii_lowercase
   return ''.join(random.choice(letters) for i in range(length))

bot.run(discord_token)
