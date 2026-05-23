import os
import asyncio
import discord
import traceback
from env import parse_env
from datetime import datetime
from discord.ext import commands

parse_env()

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix=None, intents=intents)

os.makedirs(os.path.abspath("backups"), exist_ok=True)

now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
backup_path = f"backups/{now}"

os.makedirs(os.path.abspath(backup_path), exist_ok=True)

def sanitize_linux_filename(name):
    name = name.replace("/", "_").replace("\0", "_")
    name = name.strip()

    # This should be impossible, but implementing the edge case just incase
    if not name:
        name = "unnamed"

    return name

def sanitize_windows_filename(name):
    # For Windows users, to be implemented:
    # https://stackoverflow.com/a/31976060
    raise NotImplementedError("Windows filename sanitization has not been implemented yet.")

def sanitize_name(name):
    if os.name == "posix":
        return sanitize_linux_filename(name)
    elif os.name == "nt":
        return sanitize_windows_filename(name)
    else:
        raise NotImplementedError("Unsupported operating system")

@bot.event
async def on_ready():
    print(f"{bot.user.name} is online!")

    guild = bot.get_guild(int(os.environ["guild_id"]))
    traceback_file = os.path.abspath(f"{now}_traceback.txt")

    if guild is None:
        print("Guild not found")

    else:
        for channel in guild.channels:
            if channel.type != discord.ChannelType.text:
                continue

            if channel.id == int(os.environ["announce_channel"]):
                await channel.send(f"Running server backup...")
            
            channel_folder = f"{backup_path}/{channel.id}_{sanitize_name(channel.name)}"
            attachments_folder = f"{channel_folder}/attachments"
            
            os.makedirs(os.path.abspath(channel_folder), exist_ok=True)
            os.makedirs(os.path.abspath(attachments_folder), exist_ok=True)

            print(f"Made channel folder : {channel_folder}")

            messages_file = os.path.abspath(f"{channel_folder}/messages.txt")

            try:
                with open(messages_file, "w") as f:
                    f.write("[time] author_name (author_id): message\n")
                    async for message in channel.history(limit=int(os.environ["message_limit"]), oldest_first=True):
                        timestamp = message.created_at.strftime("%Y-%m-%d %H:%M:%S")
                        author = f"{message.author} ({message.author.id})"
                        content = message.content

                        f.write(f"[{timestamp}] {author}: {content}\n")

                        for attachment in message.attachments:
                            file_path = f"{attachments_folder}/{message.id}_{sanitize_name(attachment.filename)}"

                            try:
                                await attachment.save(file_path)
                                f.write(f"\t[attachment saved] {file_path}\n")
                            except Exception as e:
                                f.write(
                                    f"    [attachment failed] "
                                    f"{attachment.url} | {e}\n"
                                )
                        
                        f.write("\n")

                print(f"Backed up #{channel.name}")
            
            except Exception:
                trace = traceback.format_exc()
                with open(traceback_file, "a") as f:
                    f.write(f"{trace}\n")
                print(trace)
                
            print("Waiting for 10 seconds...")
            await asyncio.sleep(10)

    await bot.close()

bot.run(os.environ["token"])