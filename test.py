import os
import time
import random
import asyncio
import aiohttp
import logging
from colorama import Fore, init
from telethon import TelegramClient, events
from telethon.tl.types import User, Channel

# Color init
init(autoreset=True)

# Request Config
AUTO_URL = "https://mastertopupbazar.shop/smtp/mail.php"
MSG_URL = "https://mastertopupbazar.top/smtp/test.php?msg="
MIN_INTERVAL = 10
MAX_INTERVAL = 20
TIMEOUT = aiohttp.ClientTimeout(total=30)

USER_AGENTS = [
    "Mozilla/5.0 Chrome/120.0",
    "Mozilla/5.0 Android Mobile Safari/537.36",
    "Mozilla/5.0 Mac OS Safari/537.36"
]

PROXY = os.getenv("HTTP_PROXY")

# Stats
stats = {"success": 0, "failure": 0}

# Telegram Config
api_id = 17349
api_hash = "344583e45741c457fe1862106095a5eb"
session_file = "my_main_account"
client = TelegramClient(session_file, api_id, api_hash)

ADMIN_USER_ID = 8072333394
FORWARD_USERNAME = "replace_with_username"  # এখানে username দিন (যেমন: @username বা শুধু username)
SOURCE_BOT_USERNAME = "MasterOrderRobot"

# Global variable to store forward user entity
forward_user_entity = None

# ✅ Auto HTTP Worker
async def auto_request_worker():
    async with aiohttp.ClientSession() as session:
        while True:
            try:
                headers = {"User-Agent": random.choice(USER_AGENTS)}
                async with session.get(AUTO_URL, headers=headers, proxy=PROXY, timeout=TIMEOUT) as response:
                    if response.status == 200:
                        stats["success"] += 1
                        print(Fore.GREEN + f"✅ Auto Request Success | Total: {stats['success']}")
                    else:
                        stats["failure"] += 1
                        print(Fore.RED + f"❌ Auto Request Failed | Status: {response.status}")
            except Exception as e:
                stats["failure"] += 1
                print(Fore.RED + f"❌ Connection Error: {e}")

            await asyncio.sleep(random.uniform(MIN_INTERVAL, MAX_INTERVAL))

# ✅ Send message to API
async def send_message_to_url(text):
    url = MSG_URL + text.replace(" ", "%20").replace("\n", "%0A")
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=TIMEOUT) as response:
                if response.status == 200:
                    print(Fore.YELLOW + f"🌐 API Success: {text[:40]}...")
                else:
                    print(Fore.RED + f"❌ API Failed: Status {response.status}")
    except Exception as e:
        print(Fore.RED + f"❌ API Error: {e}")

# ✅ Get forward user entity
async def get_forward_user():
    global forward_user_entity
    try:
        # Username দিয়ে entity খুঁজবে
        forward_user_entity = await client.get_entity(FORWARD_USERNAME)
        print(Fore.GREEN + f"✅ Forward user found: {forward_user_entity.first_name} (@{forward_user_entity.username})")
        return True
    except Exception as e:
        print(Fore.RED + f"❌ Could not find forward user: {e}")
        print(Fore.YELLOW + f"💡 Please make sure you have chatted with @{FORWARD_USERNAME} before")
        return False

# ✅ Telegram Copy Paste BOT (Fixed Logic)
@client.on(events.NewMessage(incoming=True))
async def handler(event):
    global forward_user_entity
    
    try:
        # Forward user entity না থাকলে skip করবে
        if not forward_user_entity:
            return
            
        # Sender তথ্য নেওয়া
        sender = await event.get_sender()
        
        # বট না হলে return
        if not sender or not hasattr(sender, 'username'):
            return
        
        # শুধুমাত্র MasterOrderRobot থেকে মেসেজ নেবে
        if sender.username != SOURCE_BOT_USERNAME.replace("@", ""):
            return

        # Admin থেকে মেসেজ ignore
        if event.sender_id == ADMIN_USER_ID:
            return

        # Forward user নিজে মেসেজ করলে ignore
        if hasattr(forward_user_entity, 'id') and event.sender_id == forward_user_entity.id:
            return

        # মেসেজ forward করা
        if event.raw_text:
            # Entity দিয়ে send করা
            await client.send_message(forward_user_entity, event.raw_text)
            
            # API তে পাঠানো
            await send_message_to_url(event.raw_text)
            
            print(Fore.CYAN + f"📩 Message from @{SOURCE_BOT_USERNAME}")
            print(Fore.GREEN + f"✅ Forwarded successfully")

    except Exception as e:
        print(Fore.RED + f"❌ Handler Error: {e}")

# ✅ Main Function
async def main():
    print(Fore.MAGENTA + "="*60)
    print(Fore.CYAN + "🚀 Telegram Auto Request Bot Starting...")
    print(Fore.MAGENTA + "="*60)
    
    # Client start
    await client.start()
    print(Fore.GREEN + "✅ Client connected")
    
    # Forward user entity খুঁজে নেওয়া
    if not await get_forward_user():
        print(Fore.RED + "⚠️ Bot will not forward messages until forward user is found")
        print(Fore.YELLOW + f"💡 Please send a message to @{FORWARD_USERNAME} first")
    
    print(Fore.MAGENTA + "="*60)
    print(Fore.YELLOW + f"📡 Source Bot: @{SOURCE_BOT_USERNAME}")
    print(Fore.YELLOW + f"👤 Forward to: @{FORWARD_USERNAME}")
    print(Fore.YELLOW + f"🔄 Auto Request Interval: {MIN_INTERVAL}-{MAX_INTERVAL}s")
    print(Fore.MAGENTA + "="*60)
    
    # Auto request worker চালু করা
    asyncio.create_task(auto_request_worker())
    
    print(Fore.GREEN + "✅ Bot is running... Press Ctrl+C to stop")
    await client.run_until_disconnected()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(Fore.RED + "\n🛑 Shutdown Complete")
        print(Fore.CYAN + f"📊 Final Stats - Success: {stats['success']} | Failure: {stats['failure']}")
