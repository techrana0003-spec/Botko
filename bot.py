import os
import time
import random
import asyncio
import aiohttp
import logging
from colorama import Fore, init
from telethon import TelegramClient, events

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
FORWARD_USER_ID = 5998427438
SOURCE_BOT_USERNAME = "MasterOrderRobot"  # শুধুমাত্র এই বট থেকে মেসেজ নেবে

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
    url = MSG_URL + text.replace(" ", "%20")
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=TIMEOUT) as response:
                print(Fore.YELLOW + f"🌐 Message forwarded to API: {text[:50]}...")
    except Exception as e:
        print(Fore.RED + f"❌ API Error: {e}")

# ✅ Telegram Copy Paste BOT (Fixed Logic)
@client.on(events.NewMessage(incoming=True))
async def handler(event):
    try:
        # শুধুমাত্র @MasterOrderRobot থেকে মেসেজ নিবে
        sender = await event.get_sender()
        
        # বট চেক করা
        if not sender or not hasattr(sender, 'username'):
            return
            
        if sender.username != SOURCE_BOT_USERNAME.replace("@", ""):
            print(Fore.YELLOW + f"⚠️ Ignored message from: @{sender.username}")
            return

        # Admin থেকে মেসেজ ignore করা
        if event.sender_id == ADMIN_USER_ID:
            return

        # Forward user নিজে মেসেজ করলে ignore করা
        if event.sender_id == FORWARD_USER_ID:
            return

        # মেসেজ ফরওয়ার্ড করা
        if event.raw_text:
            await client.send_message(FORWARD_USER_ID, event.raw_text)
            
            # API তে পাঠানো
            await send_message_to_url(event.raw_text)
            
            print(Fore.CYAN + f"📩 Message Copied from @{SOURCE_BOT_USERNAME}")
            print(Fore.GREEN + f"✅ Forwarded to User ID: {FORWARD_USER_ID}")

    except Exception as e:
        print(Fore.RED + f"❌ Handler Error: {e}")

# ✅ Main Function
async def main():
    print(Fore.MAGENTA + "="*60)
    print(Fore.CYAN + "🚀 System Started: Auto-request + Telegram Copy Bot")
    print(Fore.MAGENTA + "="*60)
    print(Fore.YELLOW + f"📡 Source Bot: @{SOURCE_BOT_USERNAME}")
    print(Fore.YELLOW + f"👤 Forward to User ID: {FORWARD_USER_ID}")
    print(Fore.YELLOW + f"🔄 Auto Request Interval: {MIN_INTERVAL}-{MAX_INTERVAL}s")
    print(Fore.MAGENTA + "="*60)
    
    await client.start()
    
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
