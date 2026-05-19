import discord
import requests
import time
import os
from datetime import datetime
from flask import Flask
from threading import Thread

# ------------------ READ FROM ENVIRONMENT ------------------
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("CHAT_ID")

if not DISCORD_TOKEN or not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
    raise Exception("Missing environment variables: DISCORD_TOKEN, TELEGRAM_TOKEN, CHAT_ID")

# ------------------ SERVERS TO MONITOR ------------------
SERVERS = {
    "1196857788220067943": "Variational",
    "667044843901681675": "Optimism",
    "1364669301751283793": "Solflare",
    "925207817923743794": "SOL Decoder",
    "402910780124561410": "Compound",
    "978714252934258779": "Zcash",
    "1240797310196125857": "Lombard",
    "1255553987206447194": "OP_NET",
    "1296015181985349715": "STBL",
    "1381686363233194004": "Bullpen",
    "710897173927297116": "Polymarket",
    "1024239646357594122": "THENA",
    "1230430080514396161": "Yei Finance",
    "1209575590362095676": "Avalon Labs",
    "943473409541685319": "Camelot DEX",
    "1139242134495559801": "SPARK DotFi",
    "551050633898360852": "Fluid",
    "841556000632078378": "Bullet",
    "491256308461207573": "Algorand",
    "1329085279411245088": "Falcon Finance",
    "895116209958297631": "LoopScale",
    "793925570739044362": "Goldfinch",
    "885256081289379850": "Ledger OP3N",
    "1385014051272265868": "Shelby",
    "1219739501673451551": "MegaETH",
    "1443079201996410987": "Alien",
    "334085157441110017": "Horizen",
    "1165826384975908924": "Midnight Network",
    "473781666251538452": "Build on Circle",
    "933846070344167464": "Moonwell Fi",
    "839766295808311306": "Telcoin",
    "1270276651636232282": "Pharos",
}

IGNORE_SERVERS = {"703994580499955784", "1067165013397213286"}

def send_telegram(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    try:
        requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": text}, timeout=10)
    except Exception as e:
        print(f"Telegram error: {e}")

def account_age(created_at):
    now = datetime.utcnow()
    delta = now - created_at
    years = delta.days // 365
    months = (delta.days % 365) // 30
    days = delta.days % 30
    if years > 0:
        return f"{years}y {months}m {days}d"
    elif months > 0:
        return f"{months}m {days}d"
    else:
        return f"{days}d"

# ------------------ KEEP-ALIVE WEB SERVER ------------------
app = Flask(__name__)

@app.route('/')
def home():
    return "Join monitor is alive."

def run_webserver():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run_webserver)
    t.daemon = True
    t.start()

# ------------------ DISCORD CLIENT ------------------
client = discord.Client()

@client.event
async def on_ready():
    msg = f"✅ Bot online | Monitoring {len(SERVERS)} servers for joins"
    send_telegram(msg)
    print(msg)

@client.event
async def on_member_join(member):
    gid = str(member.guild.id)
    if gid in IGNORE_SERVERS or gid not in SERVERS:
        return
    server_name = SERVERS[gid]
    username = member.name
    display_name = member.display_name if member.display_name else username
    user_id = member.id
    joined_at = member.joined_at.strftime("%Y-%m-%d %H:%M:%S UTC") if member.joined_at else "Unknown"
    age = account_age(member.created_at)
    total_members = member.guild.member_count
    alert = (
        f"🚨 **NEW MEMBER JOINED**\n\n"
        f"🏠 Server: {server_name}\n"
        f"👤 Username: {username}\n"
        f"✨ Display name: {display_name}\n"
        f"🆔 User ID: {user_id}\n"
        f"📅 Joined at: {joined_at}\n"
        f"📆 Account age: {age}\n"
        f"👥 Total members: {total_members}\n\n"
        f"📍 Location: not available via Discord API"
    )
    send_telegram(alert)
    print(f"🔔 [{server_name}] {username} joined")

# ------------------ RUN ------------------
if __name__ == "__main__":
    keep_alive()
    print("Starting join monitor...")
    while True:
        try:
            client.run(DISCORD_TOKEN)
            break
        except Exception as e:
            print(f"Connection error: {e}. Retrying in 15s...")
            time.sleep(15)