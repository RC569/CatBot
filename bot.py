import requests
import json
import os

import discord
from discord import app_commands
from discord.ext import commands

from pprint import pprint

from urllib.parse import unquote
import random
import string

# Settings
discord_token = os.getenv("DISCORD_BOT_TOKEN")

koito_base_url = os.getenv("KOITO_BASEURL")
koito_api_url = koito_base_url + "/apis/web/v1"
koito_api_key = os.getenv("KOITO_APIKEY")
KOITO_AUTH_HEADER = {
    "Authorization": f"Token {koito_api_key}"
}

copyparty_base_url = os.getenv("COPYPARTY_BASEURL")
copyparty_username = os.getenv("COPYPARTY_USERNAME") # not sure how this works on parties not using --usernames and im not gonna test it
copyparty_password = os.getenv("COPYPARTY_PASSWORD")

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
    result = get_current_track()

    print(result)

    itsover = result.get("itsover", False)
    is_playing = result.get("is_playing", False)
    title = result.get("title", "Unknown title")
    artist = result.get("artist", "Unknown Artist")
    albumid = result.get("albumid", "")
    imageurl = result.get("imageurl", "")

    if itsover == True:
        await ctx.send(f"[It's over.](https://i.ibb.co/v6sw4cp4/its-over.jpg)")
        return

    if is_playing != True:
        await ctx.send(f"<@!{ctx.author.id}> is not listening to anything.")
        return

    if albumid:
        r = requests.get(f"{koito_api_url}/album/{albumid}", headers=KOITO_AUTH_HEADER)
        data = r.json()

        album = data["title"] # TODO - bit messy to have this here instead of get_current_track(), but whatever.

        print(f"\nalbum id data\n{data}")
        listendata = f"{artist} • {album}"
        if album == None:
            listendata = f"{artist}"
    else:
        listendata = f"{artist}"

    embed=discord.Embed(title=f"{title}")
    embed.set_thumbnail(url=imageurl)
    embed.add_field(name=listendata, value="", inline=False)
    await ctx.send(embed=embed)

@discord.app_commands.allowed_installs(guilds=True, users=True)
@discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@bot.hybrid_command(name="me", description="perform action")
@app_commands.describe(action="thing to do")
async def me(ctx: commands.Context, action: str):
    await ctx.send(f"\\* <@!{ctx.author.id}> {action}")

@discord.app_commands.allowed_installs(guilds=True, users=True)
@discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@bot.hybrid_command(name="link_track", description="WIP: Link currently playing song")
async def link_track(ctx: commands.Context):
    print("OK lets get the data.")
    result = get_current_track()

    itsover = result.get("itsover", False)
    is_playing = result.get("is_playing", False)
    title = result.get("title", "Unknown title")
    artist = result.get("artist", "Unknown Artist")
    albumid = result.get("albumid", "")

    if itsover == True:
        await ctx.send(f"[It's over.](https://i.ibb.co/v6sw4cp4/its-over.jpg)")
        return

    if is_playing != True:
        await ctx.send(f"<@!{ctx.author.id}> is not listening to anything.")
        return

    copyparty_search_url = f"{copyparty_base_url}/?srch"
    copyparty_share_url = f"{copyparty_base_url}/?share"

    copyparty_headers = {
        'Content-Type': 'text/plain',
    }
    

    if albumid:
        r = requests.get(f"{koito_api_url}/album/{albumid}", headers=KOITO_AUTH_HEADER)
        data = r.json()
        album = data["title"]
        print(album)
        if album == None:
            searchdata = {
                "q": f'name like "*{title}*" and name like *.flac* and tags like "*{artist}*"', # TODO - Figure out how to search with song tags, not path and file names
                "n": 1
            }
        searchdata = {
            #"q": f'path like "*{artist}*" and name like "*{title}*" and name like *.flac', # TODO - Figure out how to search with song tags, not path and file names
            "q": f'path like "*{album}*" and name like "*{title}*" and name like *.flac* and tags like "*{artist}*"', # TODO - Figure out how to search with song tags, not path and file names
            "n": 1
        }
    else:
        searchdata = {
            #"q": f'path like "*{artist}*" and name like "*{title}*" and name like *.flac', # TODO - Figure out how to search with song tags, not path and file names
            "q": f'name like "*{title}*" and name like *.flac* and tags like "*{artist}*"', # TODO - Figure out how to search with song tags, not path and file names
            "n": 1
        }
    
    r = requests.post(copyparty_search_url, json=searchdata, auth=(copyparty_username, copyparty_password), headers=copyparty_headers)
    
    print(r.status_code)
    print(r.text)
    # add error checking for if copyparty fucks us over

    data = r.json()

    # TODO - Add check if no results are found, UNATCO - Ambient works for this
    copyparty_path = data["hits"][0]["rp"]
    print(copyparty_path)

    # URL decode, copyparty will not create a share if it is URL encoded
    copyparty_path = f'/{unquote(copyparty_path)}'
    print(copyparty_path)

    # Now we have to make a share in copyparty
    sharedata = {
        "k": f"catbot_{randomword(8)}", # Share name
        "vp": [copyparty_path], # Path to share
        "pw": "", # Password
        "exp": "1440", # Expiration date in seconds
        "perms": ["get"]
    }

    shr_r = requests.post(copyparty_share_url, json=sharedata, auth=(copyparty_username, copyparty_password), headers=copyparty_headers)
    print(shr_r.status_code) # if not 201, return and say something happened. Can be easily tested by making a share with the exact same name
    print(shr_r.text) # Created share: (URL)

    share_url = shr_r.text.replace("created share: ", "")
    print(share_url)

    await ctx.send(f"**{artist}** - [**{title}**]({share_url})")

def get_current_track():
    r = requests.get(f"{koito_api_url}/now-playing", headers=KOITO_AUTH_HEADER)
    if r.status_code == 200:
        data = r.json()
        if data["currently_playing"] != True:
            is_playing = False
            return locals()
        else:
            is_playing = data["currently_playing"]
            title = data["track"]["title"]
            artist = data["track"]["artists"][0]["name"]
            albumid = data["track"]["album_id"]
            imageurl = koito_base_url + data["track"]["image"]["large"]

            # TODO - add a function to get the album name in here instead of outside of here

            return locals()

    else:
        print(f"{koito_api_url}/now-playing")
        print(r.status_code)
        print("It's over")
        itsover = True
        return locals()

def randomword(length):
   letters = string.ascii_lowercase
   return ''.join(random.choice(letters) for i in range(length))

bot.run(discord_token)
