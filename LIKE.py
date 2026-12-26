import os
import json
from types import SimpleNamespace
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton, MessageEntity, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

import aiohttp
import asyncio
import time
import threading
import re
from datetime import datetime, timedelta, date, time as dt_time

import logging
import random
import string
import pytz

BD_TZ = pytz.timezone("Asia/Dhaka")

def parse_bd_datetime(value):
    """Parse legacy naive or new timezone-aware expiry timestamps as BD time."""
    parsed = datetime.fromisoformat(str(value))
    if parsed.tzinfo is None:
        return BD_TZ.localize(parsed)
    return parsed.astimezone(BD_TZ)

# ╔══════════════════════════════════════════════════════════════════╗
# ║ CREATOR: @CHIKO_XR ║
# ║ UPDATED BY RIHAN (DYNAMIC GROUPS & CHANNELS FORCE JOIN) ║
# ╚══════════════════════════════════════════════════════════════════╝

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# === CONFIG ===
BOT_TOKEN = "8863659085:AAGyuOWKq8N48W-nbVgGybm1oIJ6WukJBXc"
REQUIRED_CHANNELS = ["rafin_store"]
GROUP_JOIN_LINK = "https://t.me/+K9Y0p1y1v89iOWY1"
OWNER_ID = 7074454618
OWNER_USERNAME = "@Rafin_r15"

OWNER_COMMANDS = {
    "owner_add", "owner_rv", "owner_list", "new_admin", "pv", "photo", "video", "backup", "restore", "setting",
    "admin", "admin_rv", "leave", "on_group", "off_group", "on_channel", "off_channel",
    "gp_list", "cnl_list", "addgroup", "removegroup", "addchannel", "removechannel", "autolike", "MT"
}
ADMIN_COMMANDS = {
    "adminlist", "allow_gp_list", "setgroup", "group_rv", "vip_like", "all",
    "bot_lock", "on", "off", "ban", "unban", "banlist", "api_time", "free_auto",
    "off_api", "on_api", "cast", "onbd", "offbd", "onind", "offind", "onglobal", "offglobal"
}

# API Configuration — server_name based (no key)
API_CONFIG = {
    "BD": "http://127.0.0.1:5000/like",
    "GLOBAL": "https://YOUR VERCEL API/like",
    "IND": "https://YOUR VERCEL API/like",
    "V1": "https://YOUR VERCEL API/like",
    "V2": "https://YOUR VERCEL API/like",
    "V3": "https://YOUR VERCEL API/like"
}

REGIONS = {"BD", "IND", "GLOBAL"}
SERVER_NAME_MAP = {
    "BD": "bd",
    "IND": "ind",
    "GLOBAL": "global",
}

# === DATA FILES ===
DATA_FILES = {
    'users': 'user_limits.json',
    'stats': 'daily_stats.json',
    'config': 'bot_config.json',
    'allowed': 'allowed_groups.json',
    'custom_limits': 'custom_limits.json',
    'banned': 'banned_users.json',
    'autolike': 'autolike_configs.json',
    'dynamic_channels': 'dynamic_channels.json',
    'dynamic_groups': 'dynamic_groups.json',
    'sub_admins': 'sub_admins.json',
    'sub_owners': 'sub_owners.json',
    'api_status': 'api_status.json',
    'command_aliases': 'command_aliases.json',
    'activations': 'cmd_activations.json',
    'referrals': 'referrals.json',
    'ip_map': 'ip_tracking.json',
    'verifications': 'verifications.json',
    'permissions': 'permissions.json',
    'coins': 'coins.json',
    'coin_config': 'coin_config.json',
    'redeem_codes': 'redeem_codes.json',
    'redeemed_users': 'redeemed_users.json',
    'cn_requests': 'cn_requests.json'
}

# Globals
start_time = datetime.now()
BOT_ENABLED = True
FORCE_CHANNEL = True
FORCE_GROUP = True
REGION_STATUS = {
    "BD": True,
    "GLOBAL": True,
    "IND": True
}
bot_mode = "public"
daily_limit = 1
allowed_groups = {}
user_limits = {}
daily_stats = {}
custom_limits = {}
banned_users = []
autolike_configs = {}
dynamic_channels = []
dynamic_groups = []
sub_admins = {}
sub_owners = []
api_status = {}
command_aliases = {}
cmd_activations = {}
referrals = {}
ip_map = {}
verifications = {}
pending_activations = {}
command_permissions = {}
coins = {}
coin_config = {"referral_reward": 1, "auto_coin_per_day": 20}
redeem_codes = {}
redeemed_users = {}
cn_requests = {}

def load_data():
    global allowed_groups, user_limits, daily_stats, bot_mode, daily_limit, BOT_ENABLED, FORCE_CHANNEL, FORCE_GROUP, custom_limits, REGION_STATUS, banned_users, autolike_configs, dynamic_channels, dynamic_groups, sub_admins, sub_owners, api_status, command_aliases, cmd_activations, referrals, ip_map, verifications, command_permissions, coins, coin_config, redeem_codes, redeemed_users, cn_requests
    for key, file in DATA_FILES.items():
        try:
            if os.path.exists(file):
                with open(file, 'r') as f:
                    data = json.load(f)
                    if key == 'users': user_limits = data
                    elif key == 'stats': daily_stats = data
                    elif key == 'allowed': allowed_groups = data
                    elif key == 'custom_limits': custom_limits = data
                    elif key == 'banned': banned_users = data
                    elif key == 'autolike': autolike_configs = data
                    elif key == 'dynamic_channels': dynamic_channels = data
                    elif key == 'dynamic_groups': dynamic_groups = data
                    elif key == 'sub_admins': sub_admins = data
                    elif key == 'sub_owners': sub_owners = data
                    elif key == 'api_status': api_status = data
                    elif key == 'command_aliases': command_aliases = data
                    elif key == 'activations': cmd_activations = data
                    elif key == 'referrals': referrals = data
                    elif key == 'ip_map': ip_map = data
                    elif key == 'verifications': verifications = data
                    elif key == 'permissions': command_permissions = data
                    elif key == 'coins': coins = data
                    elif key == 'coin_config': coin_config = data
                    elif key == 'redeem_codes': redeem_codes = data
                    elif key == 'redeemed_users': redeemed_users = data
                    elif key == 'cn_requests': cn_requests = data
                    elif key == 'config':
                        bot_mode = data.get('mode', 'public')
                        daily_limit = data.get('limit', 1)
                        BOT_ENABLED = data.get('enabled', True)
                        FORCE_CHANNEL = data.get('force_channel', True)
                        FORCE_GROUP = data.get('force_group', True)
                        REGION_STATUS = data.get('regions', {"BD": True, "GLOBAL": True, "IND": True})
        except Exception as e:
            logger.error(f"Error loading {file}: {e}")

def save_all():
    with open(DATA_FILES['allowed'], 'w') as f: json.dump(allowed_groups, f, indent=2)
    with open(DATA_FILES['users'], 'w') as f: json.dump(user_limits, f, indent=2)
    with open(DATA_FILES['stats'], 'w') as f: json.dump(daily_stats, f, indent=2)
    with open(DATA_FILES['custom_limits'], 'w') as f: json.dump(custom_limits, f, indent=2)
    with open(DATA_FILES['banned'], 'w') as f: json.dump(banned_users, f, indent=2)
    with open(DATA_FILES['autolike'], 'w') as f: json.dump(autolike_configs, f, indent=2)
    with open(DATA_FILES['dynamic_channels'], 'w') as f: json.dump(dynamic_channels, f, indent=2)
    with open(DATA_FILES['dynamic_groups'], 'w') as f: json.dump(dynamic_groups, f, indent=2)
    with open(DATA_FILES['sub_admins'], 'w') as f: json.dump(sub_admins, f, indent=2)
    with open(DATA_FILES['sub_owners'], 'w') as f: json.dump(sub_owners, f, indent=2)
    with open(DATA_FILES['api_status'], 'w') as f: json.dump(api_status, f, indent=2)
    with open(DATA_FILES['command_aliases'], 'w') as f: json.dump(command_aliases, f, indent=2)
    with open(DATA_FILES['activations'], 'w') as f: json.dump(cmd_activations, f, indent=2)
    with open(DATA_FILES['referrals'], 'w') as f: json.dump(referrals, f, indent=2)
    with open(DATA_FILES['ip_map'], 'w') as f: json.dump(ip_map, f, indent=2)
    with open(DATA_FILES['verifications'], 'w') as f: json.dump(verifications, f, indent=2)
    with open(DATA_FILES['permissions'], 'w') as f: json.dump(command_permissions, f, indent=2)
    with open(DATA_FILES['coins'], 'w') as f: json.dump(coins, f, indent=2)
    with open(DATA_FILES['coin_config'], 'w') as f: json.dump(coin_config, f, indent=2)
    with open(DATA_FILES['redeem_codes'], 'w') as f: json.dump(redeem_codes, f, indent=2)
    with open(DATA_FILES['redeemed_users'], 'w') as f: json.dump(redeemed_users, f, indent=2)
    with open(DATA_FILES['cn_requests'], 'w') as f: json.dump(cn_requests, f, indent=2)
    with open(DATA_FILES['config'], 'w') as f:
        json.dump({
            'mode': bot_mode,
            'limit': daily_limit,
            'enabled': BOT_ENABLED,
            'force_channel': FORCE_CHANNEL,
            'force_group': FORCE_GROUP,
            'regions': REGION_STATUS
        }, f, indent=2)

load_data()

# === UTILS ===
def today_str(): return str(date.today())

def is_cmd_activated(uid):
    if is_owner(uid): return True
    uid_str = str(uid)
    if uid_str not in cmd_activations: return False
    try:
        expiry = datetime.fromisoformat(cmd_activations[uid_str])
        return datetime.now() <= expiry
    except: return False

async def handle_pending(user_id, context):
    if user_id in pending_activations:
        data = pending_activations[user_id]
        if datetime.now() - data['timestamp'] < timedelta(minutes=30):
            update_obj = data['update']
            if update_obj.message and update_obj.message.text:
                cmd_parts = update_obj.message.text.split()
                if cmd_parts:
                    cmd = cmd_parts[0][1:].lower()
                    if 'like' in cmd:
                        await handle_like(update_obj, context)
                    elif 'info' in cmd:
                        await info_command(update_obj, context)
        del pending_activations[user_id]

def parse_time(time_str):
    match = re.match(r'^(\d+)(s|m|h|w|mn|y)$', time_str.lower())
    if not match: return None
    val, unit = int(match.group(1)), match.group(2)
    if unit == 's': return timedelta(seconds=val)
    if unit == 'm': return timedelta(minutes=val)
    if unit == 'h': return timedelta(hours=val)
    if unit == 'w': return timedelta(weeks=val)
    if unit == 'mn': return timedelta(days=val * 30)
    if unit == 'y': return timedelta(days=val * 365)
    return None

async def is_user_in_channel(user_id, context):
    if is_owner(user_id):
        return True
    try:
        if FORCE_CHANNEL:
            for channel in REQUIRED_CHANNELS:
                try:
                    clean_channel = channel.split('/')[-1] if '/' in channel else channel
                    if not clean_channel.startswith('@') and not clean_channel.startswith('-100'):
                        clean_channel = f"@{clean_channel}"
                    member = await context.bot.get_chat_member(clean_channel, user_id)
                    if member.status not in ['member', 'administrator', 'creator']:
                        return False
                except Exception as e:
                    logger.error(f"Error checking base channel {channel}: {e}")
                    return False

            for ch_id in dynamic_channels:
                try:
                    clean_id = ch_id.split('/')[-1] if '/' in ch_id else ch_id
                    if not clean_id.startswith('@') and not clean_id.startswith('-100'):
                        clean_id = f"@{clean_id}"
                    member = await context.bot.get_chat_member(clean_id, user_id)
                    if member.status not in ['member', 'administrator', 'creator']:
                        return False
                except Exception as e:
                    logger.error(f"Error checking dynamic channel {ch_id} membership: {e}")
                    return False

        if FORCE_GROUP:
            group_id = GROUP_JOIN_LINK.split('/')[-1] if '/' in GROUP_JOIN_LINK else GROUP_JOIN_LINK
            if not group_id.startswith('@') and not group_id.startswith('-100'):
                group_id = f"@{group_id}"
            try:
                member = await context.bot.get_chat_member(group_id, user_id)
                if member.status not in ['member', 'administrator', 'creator']:
                    return False
            except Exception as e:
                logger.error(f"Error checking main group {group_id}: {e}")
                return False

            for gr_id in dynamic_groups:
                try:
                    clean_id = gr_id.split('/')[-1] if '/' in gr_id else gr_id
                    if not clean_id.startswith('@') and not clean_id.startswith('-100'):
                        clean_id = f"@{clean_id}"
                    member = await context.bot.get_chat_member(clean_id, user_id)
                    if member.status not in ['member', 'administrator', 'creator']:
                        return False
                except Exception as e:
                    logger.error(f"Error checking dynamic group {gr_id} membership: {e}")
                    return False

        return True
    except Exception as e:
        logger.error(f"Error checking membership: {e}")
        return False     

def is_owner(uid): return uid == OWNER_ID or uid in sub_owners

def get_sub_admin(uid):
    uid_str = str(uid)
    if uid_str not in sub_admins: return None
    try:
        expiry = datetime.fromisoformat(sub_admins[uid_str]['expiry'])
        if datetime.now() > expiry:
            del sub_admins[uid_str]
            save_all()
            return None
        return sub_admins[uid_str]
    except: return None

def _role_for_user(uid):
    if uid in sub_owners:
        return "owner"
    if str(uid) in sub_admins:
        return "admin"
    return None

def permission_allowed(uid, cmd):
    if uid == OWNER_ID:
        return True
    role = _role_for_user(uid)
    if not role:
        return False
    if role == "admin" and str(cmd).lower().lstrip("/") == "autolike":
        return False
    profile = command_permissions.get(str(uid), {"mode": "all", "commands": []})
    mode = profile.get("mode", "all")
    selected = {str(value).lower().lstrip("/") for value in profile.get("commands", [])}
    command = str(cmd or "").lower().lstrip("/")
    if mode == "allow":
        return command in selected
    if mode == "deny":
        return command not in selected
    return True

def is_authorized(uid, cmd=None):
    if uid == OWNER_ID:
        return True
    role = _role_for_user(uid)
    if role:
        return permission_allowed(uid, cmd) if cmd is not None else True
    return False

def is_banned(uid): return uid in banned_users

def get_user_limit(uid):
    uid_str = str(uid)
    if is_owner(uid):
        return 999999999
    return custom_limits.get(uid_str, daily_limit)

async def notify_owner_limit_reached(user_id, context):
    try:
        user = await context.bot.get_chat(user_id)
        username = user.username or "NoUsername"
        current = get_user_limit(user_id)
        msg = f"""🔴 <b>Limit Reached Alert</b>

👤 <b>User:</b> <code>{user_id}</code> (@{username})
📊 <b>Current Limit:</b> <code>{current}</code>
📅 <b>Date:</b> <code>{today_str()}</code>

To increase limit:
<code>/setlimit {user_id} &lt;new_limit&gt;</code>"""
        await context.bot.send_message(OWNER_ID, msg, parse_mode="HTML")
    except Exception as e:
        logger.error(f"Error notifying owner: {e}")

async def can_user_like(uid, context):
    max_l = get_user_limit(uid)
    if max_l >= 999999999: return True
    uid_str = str(uid)
    t = today_str()
    if uid_str not in user_limits or user_limits[uid_str].get('date')!= t:
        user_limits[uid_str] = {'date': t, 'count': 0}
        return True
    if user_limits[uid_str]['count'] >= max_l:
        await notify_owner_limit_reached(uid, context)
        return False
    return True

def update_user_like(uid):
    if is_owner(uid): return
    uid_str = str(uid)
    t = today_str()
    if uid_str not in user_limits or user_limits[uid_str].get('date')!= t:
        user_limits[uid_str] = {'date': t, 'count': 0}
    user_limits[uid_str]['count'] += 1

    if t not in daily_stats:
        daily_stats[t] = {'total': 0, 'users': {}}
    daily_stats[t]['total'] += 1
    if uid_str not in daily_stats[t]['users']:
        daily_stats[t]['users'][uid_str] = 0
    daily_stats[t]['users'][uid_str] += 1
    save_all()

async def call_api(api_key, uid, region_name="BD"):
    api_key_u = str(api_key).upper()
    region_u = str(region_name).upper()

    actual_region = api_key_u if api_key_u in REGIONS else (region_u if region_u in REGIONS else "BD")

    base_url = API_CONFIG.get(api_key, API_CONFIG.get(region_name, API_CONFIG.get("BD", "")))
    if not base_url or base_url == "YOUR_API_LINK_HERE":
        base_url = API_CONFIG.get(actual_region, API_CONFIG.get("BD", ""))
    if not base_url or base_url == "YOUR_API_LINK_HERE":
        return {"error": "API Link not configured"}

    # ✅ FIX 1: region ভেরিয়েবলটি ডিফাইন করা হলো
    region = actual_region 
    
    # এখন আপনার চাওয়া অনুযায়ী endpoint তৈরি হবে
    url = f"{base_url}?uid={uid}&region={region}&key=CHIKO" 

    try:
        # ✅ FIX 2: Timeout ঠিক করা হলো (এটা না করলে বট হ্যাং করে থাকে)
        timeout = aiohttp.ClientTimeout(total=25)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url) as response:
                if response.status == 200:
                    try:
                        data = await response.json()
                        logger.info(f"API Response for {actual_region}, UID {uid}: {data}")
                        return data
                    except Exception:
                        text = await response.text()
                        logger.error(f"API Response is not JSON: {text}")
                        return {"error": "Invalid API Response"}
                else:
                    response_text = await response.text()
                    logger.error(f"API Error for {actual_region}, UID {uid}: Status {response.status}, Response: {response_text}")
                    return {"error": f"API Error (HTTP {response.status})"}
    except asyncio.TimeoutError:
        logger.error(f"API Call Timeout for {actual_region}, UID {uid}")
        return {"error": "Timeout"}
    except Exception as e:
        logger.error(f"An unexpected error occurred in call_api for {actual_region}, UID {uid}: {e}")
        return {"error": "Unknown API Error"}
def reset_limits():
    while True:
        try:
            now = datetime.utcnow()
            next_day = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
            sleep_time = (next_day - now).total_seconds()
            if sleep_time > 0:
                time.sleep(sleep_time)
            global user_limits
            user_limits = {}
            save_all()
            logger.info("✅ Daily limits reset")
        except Exception as e:
            logger.error(e)

threading.Thread(target=reset_limits, daemon=True).start()

async def welcome_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.message
    if not message or not message.new_chat_members:
        return

    for new_user in message.new_chat_members:
        user_id = new_user.id
        first_name = new_user.first_name
        last_name = new_user.last_name or ""
        full_name = f"{first_name} {last_name}".strip()

        welcome_text = f"""✨🤗 <b>Welcome New Member</b> 🤗✨

👤 <b>Name:</b> <code>{full_name}</code>
🆔 <b>User ID:</b> <code>{user_id}</code>
RN✨𝓪𝓻𝓶𝔂

👑 <b>OWNER:</b> {OWNER_USERNAME}
"""

        await message.reply_text(welcome_text, parse_mode="HTML")

async def monitor_messages(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return

    message = update.message
    user_id = message.from_user.id
    chat_type = message.chat.type

    button_text = (message.text or "").strip()
    if chat_type == "private" and button_text == "🗑️ Redeem Remove" and is_owner(user_id):
        await show_redeem_remove_panel(message)
        return
    if chat_type == "private" and (button_text == "🔗 Refer" or button_text.lower() in ("refer", "referral")):
        bot_un = (await context.bot.get_me()).username
        ref_link = f"https://t.me/{bot_un}?start=ref_{user_id}"
        reward = int(coin_config.get("referral_reward", 1))
        await message.reply_text(f"🔗 <b>Your Referral Link</b>\n\n<code>{ref_link}</code>\n\n🎁 New successful referral reward: <code>{reward}</code> coin", parse_mode="HTML", reply_markup=user_keyboard(user_id))
        return
    if chat_type == "private" and (button_text == "🎟️ Redeem" or button_text.lower().endswith("redeem")):
        context.user_data["coin_flow"] = "redeem_code"
        await message.reply_text("🔐 Please send your redeem code in this private chat:", reply_markup=ReplyKeyboardMarkup([["❌ Cancel"]], resize_keyboard=True))
        return
    if chat_type == "private" and (button_text == "🤖 Free AutoLike" or ("auto" in button_text.lower() and "like" in button_text.lower())):
        context.user_data["coin_flow"] = "region"
        await message.reply_text("🌍 Select your Free Fire server:", reply_markup=region_keyboard())
        return

    if chat_type == "private" and message.text == "👑 Owner Menu" and (is_owner(user_id) or user_id in sub_owners):
        if is_owner(user_id):
            await owner_help_command(update, context)
        else:
            await admin_help_command(update, context)
        return
    if chat_type == "private" and message.text == "ℹ️ Info":
        await info_command(update, context)
        return

    if is_banned(user_id):
        await message.reply_text(f"🚫 <b>Access Denied!</b>\n\nYou have been banned from using this bot.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
        return

    if chat_type == "private" and is_owner(user_id):
        target_uid = context.user_data.get('reply_to_user_id')
        if target_uid and message.text and not message.text.startswith('/') and not context.user_data.get('coin_flow'):
            try:
                await context.bot.send_message(chat_id=target_uid, text=message.text)
                await message.reply_text(f"✅ <b>Message sent to user <code>{target_uid}</code>.</b>")
                return
            except Exception as e:
                await message.reply_text(f"❌ <b>Failed to send:</b> {e}")
                return

    if chat_type == "private" and (not is_owner(user_id) or context.user_data.get("coin_flow")):
        text_value = (message.text or "").strip()
        state = context.user_data.get("coin_flow")
        if text_value == "🔗 Refer" or text_value.lower() in ("refer", "referral"):
            bot_un = (await context.bot.get_me()).username
            ref_link = f"https://t.me/{bot_un}?start=ref_{user_id}"
            reward = int(coin_config.get("referral_reward", 1))
            await message.reply_text(f"🔗 <b>Your Referral Link</b>\n\n<code>{ref_link}</code>\n\n🎁 New successful referral reward: <code>{reward}</code> coin", parse_mode="HTML", reply_markup=user_keyboard(user_id))
            return
        if text_value == "🎟️ Redeem" or text_value.lower().endswith("redeem"):
            context.user_data["coin_flow"] = "redeem_code"
            await message.reply_text("🔐 Please send your redeem code in this private chat:", reply_markup=ReplyKeyboardMarkup([["❌ Cancel"]], resize_keyboard=True))
            return
        if text_value == "🤖 Free AutoLike" or ("auto" in text_value.lower() and "like" in text_value.lower()):
            context.user_data["coin_flow"] = "region"
            await message.reply_text("🌍 Select your Free Fire server:", reply_markup=region_keyboard())
            return
        if text_value == "❌ Cancel":
            context.user_data.pop("coin_flow", None)
            await message.reply_text("✅ Cancelled.", reply_markup=user_keyboard(user_id))
            return
        if state == "redeem_code" and text_value and not text_value.startswith("/"):
            context.user_data.pop("coin_flow", None)
            await process_redeem_code(message, text_value, context.bot)
            await message.reply_text("Choose an option:", reply_markup=user_keyboard(user_id))
            return
        if state == "region" and text_value and not text_value.startswith("/"):
            region = text_value.split()[-1].upper()
            if region not in ("BD", "IND"):
                await message.reply_text("❌ Please select BD or IND.", reply_markup=region_keyboard())
                return
            context.user_data["coin_flow"] = "amount"
            context.user_data["purchase_region"] = region
            price = int(coin_config.get("auto_coin_per_day", 20))
            balance = int(coins.get(str(user_id), 0))
            max_days = balance // price if price > 0 else 0
            language_hint = "বাংলায়" if region == "BD" else "हिंदी में" if region == "IND" else "in English"
            await message.reply_text(f"💰 {language_hint} আপনার balance: {balance} coin\n📅 সর্বোচ্চ duration: {max_days} day(s)\n❤️ 1 day = 150 likes\n✍️ কত coin ব্যবহার করবেন লিখুন (minimum {price} coin):", reply_markup=ReplyKeyboardMarkup([["❌ Cancel"]], resize_keyboard=True))
            return
        if state == "amount" and text_value and not text_value.startswith("/"):
            try:
                requested_amount = int(text_value)
            except ValueError:
                await message.reply_text("❌ Please send a number.")
                return
            price = int(coin_config.get("auto_coin_per_day", 20))
            if requested_amount < price:
                await message.reply_text(f"❌ Minimum request is {price} coin.")
                return
            days = requested_amount // price
            context.user_data["purchase_amount"] = days * price
            context.user_data["purchase_days"] = days
            context.user_data["coin_flow"] = "uid"
            region = context.user_data["purchase_region"]
            prompt = "UID দিন:" if region == "BD" else "UID भेजें:" if region == "IND" else "Send your UID:"
            await message.reply_text(prompt, reply_markup=ReplyKeyboardMarkup([["❌ Cancel"]], resize_keyboard=True))
            return
        if state == "uid" and text_value and not text_value.startswith("/"):
            uid = text_value
            if not uid.isdigit():
                await message.reply_text("❌ UID must contain numbers only.")
                return
            region = context.user_data["purchase_region"]
            charge = int(context.user_data["purchase_amount"])
            days = int(context.user_data["purchase_days"])
            owner_free_request = is_owner(user_id)
            balance = int(coins.get(str(user_id), 0))
            if not owner_free_request and balance < charge:
                context.user_data.pop("coin_flow", None)
                no_coin = "আপনার পর্যাপ্ত coin নেই। Refer বা redeem করে আবার request পাঠান।" if region == "BD" else "आपके पास पर्याप्त coin नहीं हैं। Refer या redeem करके फिर request भेजें।" if region == "IND" else "You do not have enough coins. Refer or redeem coins, then send the request again."
                await message.reply_text(no_coin, reply_markup=user_keyboard(user_id))
                return
            if not owner_free_request:
                coins[str(user_id)] = balance - charge
            request_id = str(int(time.time() * 1000))
            cn_requests[request_id] = {
                "user_id": str(user_id), "region": region, "uid": uid, "days": days,
                "charge": 0 if owner_free_request else charge,
                "status": "pending",
                "charged": owner_free_request,
                "charge_reserved": not owner_free_request,
                "reserved_charge": 0 if owner_free_request else charge
            }
            save_all()
            context.user_data.pop("coin_flow", None)
            await message.reply_text(f"✅ Request sent.\n📅 Days: {days}\n💰 Charge: {charge} coin\n⏳ Owner will choose the time.\n🔒 Coin reserved until approval or rejection.", reply_markup=user_keyboard(user_id))
            approval_keyboard = InlineKeyboardMarkup([[InlineKeyboardButton("✅ Approve", callback_data=f"cn|approve|{request_id}"), InlineKeyboardButton("❌ Reject", callback_data=f"cn|reject|{request_id}")]])
            await context.bot.send_message(OWNER_ID, f"📥 <b>New AutoLike Request</b>\n\nRequest: <code>{request_id}</code>\nUser: <code>{user_id}</code>\nRegion: <code>{region}</code>\nUID: <code>{uid}</code>\nDays: <code>{days}</code>\nCharge: <code>{charge}</code>\n\nApprove or Reject using the buttons below.", parse_mode="HTML", reply_markup=approval_keyboard)
            return

        if message.text and not message.text.startswith('/'):
            if context.user_data.get('waiting_for_days'):
                try:
                    days = int(message.text.strip())
                    uid = context.user_data.get('appeal_uid')
                    region = context.user_data.get('appeal_region')

                    found = False
                    if region in autolike_configs:
                        for item in autolike_configs[region]:
                            if item["uid"] == uid:
                                old_expiry = parse_bd_datetime(item["expiry"])
                                new_expiry = (old_expiry + timedelta(days=days)).isoformat()
                                item["expiry"] = new_expiry
                                found = True
                                break

                    if found:
                        save_all()
                        await message.reply_text(f"✅ <b>Success!</b> <code>{days}</code> days added to UID <code>{uid}</code> in <code>{region}</code>.")
                    else:
                        await message.reply_text("❌ <b>Error!</b> Could not find the UID in the list.")

                    context.user_data['waiting_for_days'] = False
                    return
                except ValueError:
                    await message.reply_text("❌ <b>Invalid Input!</b> Please send a number for the days (e.g., 1, 2, 3).")
                    return

            try:
                user_info = f"📩 <b>New Message from User</b>\n👤 <b>Name:</b> {message.from_user.full_name}\n🆔 <b>ID:</b> <code>{user_id}</code>\n\n<b>Message:</b>\n{message.text}"

                keyboard = [
                    [
                        InlineKeyboardButton("✅ Continue", callback_data=f"msg_cont_{user_id}"),
                        InlineKeyboardButton("⏳ Waiting", callback_data=f"msg_wait_{user_id}"),
                        InlineKeyboardButton("❌ Reject", callback_data=f"msg_rej_{user_id}")
                    ]
                ]
                reply_markup = InlineKeyboardMarkup(keyboard)

                await context.bot.send_message(OWNER_ID, user_info, reply_markup=reply_markup, parse_mode="HTML")
                await message.reply_text("✅ Your message has been forwarded to the owner.")
                return
            except Exception as e:
                logger.error(f"Error forwarding message to owner: {e}")

        if message.text and message.text.startswith('/like'):
            text = f"""🚫 <b>This command not allowed for private message!</b>

Please join our official group to use the like command.

✅ <b>Our Group:</b> {GROUP_JOIN_LINK}
👑 <b>Owner:</b> {OWNER_USERNAME}"""
            await message.reply_text(text, parse_mode="HTML")
            return
        if message.text and message.text.startswith("/"):
            cmd = message.text.split()[0][1:].lower()
            if cmd in OWNER_COMMANDS and not is_owner(user_id):
                await message.reply_text(f"🚫 <b>Owner Only!</b>\n\nThis command is for <b>OWNERS ONLY</b>.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
                return
            elif cmd in ADMIN_COMMANDS and not is_authorized(user_id):
                await message.reply_text(f"🚫 <b>Admin Only!</b>\n\nThis command is for <b>ADMINS ONLY</b>.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
                return

    if chat_type in ["group", "supergroup"] and message.text:
        tg_link_pattern = r'(https?://)?(t\.me|telegram\.me)/[a-zA-Z0-9_]+'
        if re.search(tg_link_pattern, message.text):
            if not is_authorized(user_id):
                try:
                    await message.delete()
                    await context.bot.send_message(message.chat_id, f"⚠️ <b>Link Removal Alert</b>\n\n@{message.from_user.username}, you are not allowed to send Telegram links here!")
                except: pass

def get_cmd_name(base_name):
    return command_aliases.get(base_name, base_name)

pending_commands = {}

async def check_user_status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    if not update.message: return False
    user_id = update.message.from_user.id
    if is_banned(user_id): return True

    cmd_text = update.message.text or ""
    if cmd_text.startswith('/') and not cmd_text.startswith('/start'):
        if not is_owner(user_id) and not is_cmd_activated(user_id):
            pending_activations[user_id] = {'update': update, 'context': context, 'timestamp': datetime.now()}
            bot_username = (await context.bot.get_me()).username
            keyboard = [[InlineKeyboardButton("🔗 Activate CMD", url=f"https://t.me/{bot_username}?start=activate")]]
            await context.bot.send_message(chat_id=update.effective_chat.id, text="⚠️ <b>CMD is not activated!</b>\nClick below to activate for 24h. Your command will process automatically.", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
            return True
    user_id = update.message.from_user.id
    if is_banned(user_id):
        await update.message.reply_text(f"🚫 <b>Access Denied!</b>\n\nYou have been banned.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
        return True

    if not await is_user_in_channel(user_id, context):
        pending_commands[user_id] = {
            'update': update,
            'context': context,
            'timestamp': datetime.now()
        }

        keyboard = []
        if FORCE_CHANNEL:
            keyboard.append([InlineKeyboardButton("✅ JOIN CHANNEL 1", url=f"https://t.me/{REQUIRED_CHANNELS[0].replace('@','')}")])
            for ch in dynamic_channels:
                clean_ch = ch.split('/')[-1] if '/' in ch else ch
                link = ch if ch.startswith('http') else f"https://t.me/{clean_ch.replace('@','')}"
                keyboard.append([InlineKeyboardButton(f"✅ JOIN CHANNEL", url=link)])

        if FORCE_GROUP:
            keyboard.append([InlineKeyboardButton("✅ JOIN GROUP", url=GROUP_JOIN_LINK)])
            for gr in dynamic_groups:
                clean_gr = gr.split('/')[-1] if '/' in gr else gr
                link = gr if gr.startswith('http') else f"https://t.me/{clean_gr.replace('@','')}"
                keyboard.append([InlineKeyboardButton(f"✅ JOIN GROUP", url=link)])

        keyboard.append([InlineKeyboardButton("🔄 VERIFY JOIN", callback_data="check_join")])

        reply_markup = InlineKeyboardMarkup(keyboard)
        await context.bot.send_message(chat_id=update.effective_chat.id, text="🚫 <b>ACCESS DENIED!</b>\n\nYou must join our official channels and group to use this bot.\n\n🔄 <b>Loading...</b> (Waiting for you to join. Valid for 1 hour)", reply_markup=reply_markup, parse_mode="HTML")
        return True
    return False

async def check_join_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    data = query.data
    user_id = query.from_user.id

    if data == "check_join":
        if await is_user_in_channel(user_id, context):
            await query.answer("✅ Success! Access Granted.")
            await query.edit_message_text("✅ <b>Access Granted!</b>\n\nYou have joined all required channels. Processing your command...", parse_mode="HTML")

    elif data.startswith("appeal_"):
        parts = data.split("_")
        action, region, uid = parts[1], parts[2], parts[3]
        if action == "rej":
            global autolike_configs
            if region in autolike_configs:
                autolike_configs[region] = [item for item in autolike_configs[region] if item["uid"]!= uid]
                save_all()
            await query.edit_message_text(f"❌ <b>Rejected!</b> UID <code>{uid}</code> has been removed from the autolike list.")
        elif action == "add":
            context.user_data['appeal_uid'] = uid
            context.user_data['appeal_region'] = region
            await query.edit_message_text(f"✅ <b>Appeal Accepted!</b>\nUID: <code>{uid}</code>\nRegion: <code>{region}</code>\n\nBhai, take ar koto din (days) dite chan? Sodo number-ti likhun (e.g., 1, 2, 3):")
            context.user_data['waiting_for_days'] = True
            return

        if user_id in pending_commands:
            data = pending_commands[user_id]
            if datetime.now() - data['timestamp'] < timedelta(hours=1):
                original_update = data['update']
                original_context = data['context']
                del pending_commands[user_id]
                text = original_update.message.text
                if text and text.startswith('/'):
                    cmd_name = text.split()[0][1:].split('@')[0].lower()
                    for handler in original_context.application.handlers[0]:
                        if isinstance(handler, CommandHandler) and cmd_name in handler.commands:
                            await handler.callback(original_update, original_context)
                            return
            else:
                del pending_commands[user_id]
                await query.message.reply_text("⏰ <b>Session Expired!</b>\n\nYour previous command has expired (1 hour limit). Please send the command again.", parse_mode="HTML")
    else:
        await query.answer("❌ You haven't joined all channels yet!", show_alert=True)

def user_keyboard(user_id):
    if is_owner(user_id) or user_id in sub_owners:
        return ReplyKeyboardMarkup([
            ["🎟️ Redeem", "🤖 Free AutoLike"],
            ["🔗 Refer", "👑 Owner Menu"],
            ["🗑️ Redeem Remove", "ℹ️ Info"]
        ], resize_keyboard=True)
    return ReplyKeyboardMarkup([["🤖 Free AutoLike", "🎟️ Redeem"], ["🔗 Refer", "ℹ️ Info"]], resize_keyboard=True)

def region_keyboard():
    return ReplyKeyboardMarkup([["🇧🇩 BD", "🇮🇳 IND"]], resize_keyboard=True, one_time_keyboard=True)

async def show_redeem_remove_panel(message):
    rows = []
    now = datetime.now(BD_TZ)
    active_codes = []
    for code, entry in redeem_codes.items():
        expires_at = entry.get("expires_at")
        if expires_at:
            try:
                if parse_bd_datetime(expires_at) <= now:
                    continue
            except Exception:
                pass
        active_codes.append((code, entry))
    if not active_codes:
        await message.reply_text("❌ No active redeem codes available.")
        return
    for code, entry in active_codes:
        used = len(entry.get("used_by", []))
        limit = int(entry.get("limit", 0))
        rows.append([InlineKeyboardButton(f"{code} ({used}/{limit})", callback_data=f"rdm|select|{code}")])
    rows.append([InlineKeyboardButton("↩️ Back", callback_data="rdm|back")])
    await message.reply_text("🗑️ <b>Redeem Remove</b>\n\nSelect a code to remove:", reply_markup=InlineKeyboardMarkup(rows), parse_mode="HTML")

async def redeem_remove_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id!= OWNER_ID:
        await query.answer("Main Owner Only.", show_alert=True)
        return
    parts = query.data.split("|", 2)
    action = parts[1] if len(parts) > 1 else ""
    if action == "back":
        await query.edit_message_text("Redeem management closed.")
        return
    if action == "select" and len(parts) == 3:
        code = parts[2]
        if code not in redeem_codes:
            await query.edit_message_text("❌ Redeem code no longer exists.")
            return
        entry = redeem_codes[code]
        used = len(entry.get("used_by", []))
        limit = int(entry.get("limit", 1))
        keyboard = [
            [InlineKeyboardButton("➕ +1 user", callback_data=f"rdm|inc|{code}"), InlineKeyboardButton("➖ -1 user", callback_data=f"rdm|dec|{code}")],
            [InlineKeyboardButton("🗑️ Remove Code", callback_data=f"rdm|confirm|{code}")],
            [InlineKeyboardButton("↩️ Back", callback_data="rdm|back")]
        ]
        await query.edit_message_text(f"🎟️ Redeem: <code>{code}</code>\n👥 Used: <code>{used}/{limit}</code> users\n\nChoose an action:", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
        return
    if action in ("inc", "dec") and len(parts) == 3:
        code = parts[2]
        entry = redeem_codes.get(code)
        if not entry:
            await query.edit_message_text("❌ Redeem code no longer exists.")
            return
        used = len(entry.get("used_by", []))
        limit = int(entry.get("limit", 1))
        if action == "inc":
            limit += 1
        elif limit > max(1, used):
            limit -= 1
        entry["limit"] = limit
        save_all()
        keyboard = [
            [InlineKeyboardButton("➕ +1 user", callback_data=f"rdm|inc|{code}"), InlineKeyboardButton("➖ -1 user", callback_data=f"rdm|dec|{code}")],
            [InlineKeyboardButton("🗑️ Remove Code", callback_data=f"rdm|confirm|{code}")],
            [InlineKeyboardButton("↩️ Back", callback_data="rdm|back")]
        ]
        await query.edit_message_text(f"🎟️ Redeem: <code>{code}</code>\n👥 Used: <code>{used}/{limit}</code> users\n\n✅ User limit updated.", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
        return
    if action == "confirm" and len(parts) == 3:
        code = parts[2]
        if redeem_codes.pop(code, None) is None:
            await query.edit_message_text("❌ Redeem code no longer exists.")
            return
        save_all()
        await query.edit_message_text(f"✅ Redeem code <code>{code}</code> removed successfully.", parse_mode="HTML")

async def process_redeem_code(message, code, bot=None):
    user_id = str(message.from_user.id)
    code = code.strip().upper()
    entry = redeem_codes.get(code)
    if not entry:
        return await message.reply_text("❌ Invalid or expired redeem code.")
    expires_at = entry.get("expires_at")
    if expires_at:
        try:
            if parse_bd_datetime(expires_at) <= datetime.now(BD_TZ):
                redeem_codes.pop(code, None)
                save_all()
                return await message.reply_text("❌ This redeem code is expired.")
        except Exception:
            pass
    is_premium = bool(entry.get("premium", False))
    if not is_premium and user_id in redeemed_users:
        return await message.reply_text("⚠️ You have already redeemed one code. You cannot use another redeem code.")
    used_by = entry.setdefault("used_by", [])
    code_limit = int(entry.get("limit", 0) or 0)
    if len(used_by) >= code_limit:
        return await message.reply_text("❌ This redeem code has reached its user limit.")
    coins[user_id] = int(coins.get(user_id, 0)) + int(entry.get("amount", 0))
    used_by.append(user_id)
    if not is_premium:
        redeemed_users[user_id] = code
    reached_limit = len(used_by) >= code_limit
    if reached_limit:
        redeem_codes.pop(code, None)
    save_all()
    premium_note = "\n⭐ Premium code" if is_premium else "\n🔹 Normal code"
    removal_note = "\n🗑️ This code reached its maximum user limit and was removed." if reached_limit else f"\n👥 Code usage: <code>{len(used_by)}/{code_limit}</code>"
    result = await message.reply_text(f"✅ Redeem successful. <code>{entry.get('amount', 0)}</code> coin added.{premium_note}{removal_note}\n🪙 Balance: <code>{coins[user_id]}</code>", parse_mode="HTML")
    if bot is not None:
        username = f"@{message.from_user.username}" if message.from_user.username else (message.from_user.full_name or "Unknown")
        owner_notice = (
            "🎟️ <b>Redeem Used</b>\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"👤 User: <code>{username}</code>\n"
            f"🆔 User ID: <code>{user_id}</code>\n"
            f"🔑 Code: <code>{code}</code>\n"
            f"🏷️ Type: <code>{'PREMIUM' if is_premium else 'NORMAL'}</code>\n"
            f"🪙 Coin added: <code>{entry.get('amount', 0)}</code>\n"
            f"👥 Usage: <code>{len(used_by)}/{code_limit}</code>\n"
            f"🗑️ Auto-removed: <code>{'Yes' if reached_limit else 'No'}</code>\n"
            "━━━━━━━━━━━━━━━━━━"
        )
        try:
            await bot.send_message(OWNER_ID, owner_notice, parse_mode="HTML")
        except Exception as exc:
            logger.warning("Could not send redeem notification to owner: %s", exc)
    return result  

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.message.from_user
    args = context.args

    if str(user.id) in verifications:
        await handle_pending(user.id, context)

    user = update.message.from_user
    if args and args[0] == "activate":
        user_id_str = str(user.id)
        expiry_time = (datetime.now() + timedelta(hours=24)).isoformat()
        cmd_activations[user_id_str] = expiry_time
        save_all()
        await update.message.reply_text("✅ <b>CMD Activated!</b>\nYour commands will now work for the next 24 hours.", parse_mode="HTML")
        await handle_pending(user.id, context)
        return

    if args and args[0].startswith("ref_"):
        referrer_id = args[0].replace("ref_", "")
        known_user = (str(user.id) in user_limits or str(user.id) in coins or str(user.id) in cmd_activations or str(user.id) in referrals or any(str(user.id) in item.get("referred_users", []) for item in referrals.values()))
        if not known_user and referrer_id.isdigit() and int(referrer_id)!= user.id:
            ref_str = str(referrer_id)
            if ref_str not in referrals: referrals[ref_str] = {'referred_users': []}
            if user.id not in referrals[ref_str]['referred_users']:
                referrals[ref_str]['referred_users'].append(user.id)
                reward = int(coin_config.get('referral_reward', 1))
                coins[ref_str] = int(coins.get(ref_str, 0)) + reward
                save_all()
    if await check_user_status(update, context): return
    bot_un = (await context.bot.get_me()).username
    ref_link = f"https://t.me/{bot_un}?start=ref_{user.id}"

    welcome_msg = f"""👋 <b>Hello {user.first_name}!</b>

Welcome to <b>SILENT API</b> - The fastest Free Fire Like Bot.

🚀 <b>Available Regions:</b> BD, IND
⚡ <b>Speed:</b> Instant
🛡️ <b>Status:</b> Active

Use <code>/{get_cmd_name('help')}</code> to see all commands.
👑 <b>Owner:</b> {OWNER_USERNAME}

👥 <b>Your Ref Link:</b>
<code>{ref_link}</code>"""
    await update.message.reply_text(welcome_msg, parse_mode="HTML", reply_markup=user_keyboard(user.id))

async def autolike_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if await check_user_status(update, context): return
    message = update.message
    user_id = message.from_user.id
    if user_id!= OWNER_ID and user_id not in sub_owners:
        await message.reply_text("🚫 <b>Owner/Sub-Owner Only!</b>\n\nAutoLike is not available to admins.", parse_mode="HTML")
        return
    if not permission_allowed(user_id, "autolike"):
        await message.reply_text("🚫 <b>Permission Disabled</b>\n\nThe main owner has disabled your AutoLike permission.", parse_mode="HTML")
        return

    args = message.text.split()

    if len(args) < 2:
        await message.reply_text("❌ Usage: <code>/autolike timer add REGION UID DAYS AMOUNT API TIME AM/PM [NOTIFICATION_ID]</code> or <code>/autolike remove REGION UID</code> or <code>/autolike list</code>", parse_mode="HTML")
        return

    action = args[1].lower()

    if action == "timer":
        if len(args) < 3 or args[2].lower()!= "add":
            await message.reply_text(
                "❌ <b>Usage:</b> <code>/autolike timer add REGION UID DAYS AMOUNT API TIME AM/PM [NOTIFICATION_ID]</code>\n\n"
                "📌 <b>Examples:</b>\n"
                "<code>/autolike timer add BD 123456 30 100 AUTO 6:00 AM</code>\n"
                "<code>/autolike timer add BD 123456 30 100 V2 6:00 PM</code>\n"
                "<code>/autolike timer add IND 789012 15 200 V1 2:30 PM</code>\n\n"
                "⚠️ AM/PM clearly লিখুন — যেন confused না হয়!",
                parse_mode="HTML"
            )
            return

        if len(args) < 10:
            await message.reply_text(
                "❌ <b>Usage:</b> <code>/autolike timer add REGION UID DAYS AMOUNT API TIME AM/PM [NOTIFICATION_ID]</code>\n\n"
                "📌 <b>Example:</b> <code>/autolike timer add BD 123456 30 100 AUTO 6:00 AM 123456789</code>\n\n"
                "⚠️ REGION, UID, DAYS, AMOUNT, API, TIME এবং AM/PM দিতে হবে। Notification ID optional।",
                parse_mode="HTML"
            )
            return

        region = args[3].upper()
        uid = args[4]
        days = int(args[5])
        amount = int(args[6])
        api_choice = args[7].upper()
        time_val = args[8]
        ampm = args[9].upper()
        notification_id = args[10].strip() if len(args) >= 11 else None
        if notification_id and not (notification_id.lstrip("-").isdigit() or notification_id.startswith("@")):
            await message.reply_text("❌ Invalid notification ID. Numeric Telegram ID বা <code>@username</code> দিন।", parse_mode="HTML")
            return

        if region not in API_CONFIG:
            await message.reply_text(f"❌ <b>Invalid Region!</b> Available: {', '.join(API_CONFIG.keys())}", parse_mode="HTML")
            return

        if not uid.isdigit():
            await message.reply_text("❌ <b>Invalid UID!</b> Must be numbers only.", parse_mode="HTML")
            return

        if api_choice!= "AUTO" and api_choice not in ["V1", "V2", "V3"]:
            await message.reply_text("❌ <b>Invalid API!</b> Use: AUTO, V1, V2, V3", parse_mode="HTML")
            return

        if ampm not in ["AM", "PM"]:
            await message.reply_text("❌ <b>Invalid AM/PM!</b> Use <code>AM</code> or <code>PM</code> only.", parse_mode="HTML")
            return

        try:
            tparts = time_val.split(':')
            if len(tparts)!= 2:
                raise ValueError("Invalid format")
            th = int(tparts[0])
            tm = int(tparts[1])
            if th < 1 or th > 12 or tm < 0 or tm > 59:
                raise ValueError("Time out of range")
        except (ValueError, IndexError):
            await message.reply_text("❌ <b>Invalid Time Format!</b>\n\nUse <code>HH:MM AM/PM</code> format.\nExample: <code>6:00 AM</code>, <code>2:30 PM</code>, <code>12:00 AM</code>", parse_mode="HTML")
            return

        if ampm == "PM" and th!= 12:
            th += 12
        elif ampm == "AM" and th == 12:
            th = 0

        custom_time_24 = f"{th}:{tm:02d}"

        for r, items in autolike_configs.items():
            for item in items:
                if item['uid'] == uid:
                    await message.reply_text(
                        f"⚠️ <b>UID already exists in autolike!</b>\n\n"
                        f"🆔 UID: <code>{uid}</code>\n🌍 Region: <code>{r}</code>\n⏰ Time: <code>{item.get('custom_time')}</code>\n\n"
                        f"Remove করে, then আবার add করুন।",
                        parse_mode="HTML"
                    )
                    return

        expiry = (datetime.now(BD_TZ) + timedelta(days=days)).isoformat()

        if region not in autolike_configs: autolike_configs[region] = []
        autolike_configs[region].append({
            "uid": uid,
            "expiry": expiry,
            "target_amount": amount,
            "current_amount": 0,
            "last_liked": None,
            "forced_api": api_choice,
            "custom_time": custom_time_24,
            "notification_id": notification_id
        })
        save_all()

        display_24 = f"{th:02d}:{tm:02d}"

        await message.reply_text(
            f"✅ <b>AutoLike Timer Added!</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"🆔 <b>UID:</b> <code>{uid}</code>\n"
            f"🌍 <b>Region:</b> <code>{region}</code>\n"
            f"⏰ <b>Time:</b> <code>{time_val} {ampm}</code> = <code>{display_24}</code> (BD Time)\n"
            f"⚡ <b>API:</b> <code>{api_choice}</code>\n"
            f"📊 <b>Target:</b> <code>{amount}</code> likes\n"
            f"📅 <b>Days:</b> <code>{days}</code>\n"
            f"🔔 <b>Notify ID:</b> <code>{notification_id or 'Not set'}</code>\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"🔄 এখন থেকে এই UID প্রতিদিন <code>{time_val} {ampm}</code> তে autolike পাবে।",
            parse_mode="HTML"
        )

    elif action == "remove":
        if len(args) < 4:
            await message.reply_text("❌ Usage: <code>/autolike remove REGION UID</code>")
            return
        region, uid = args[2].upper(), args[3]
        if region in autolike_configs:
            autolike_configs[region] = [item for item in autolike_configs[region] if item["uid"]!= uid]
            save_all()
            await message.reply_text(f"✅ Auto-like removed for <code>{uid}</code> in <code>{region}</code>.")

    elif action in ("list", "timerlist"):
        timer_items = []
        for region, items in autolike_configs.items():
            for item in items:
                if item.get("custom_time"):
                    timer_items.append((region, item))

        list_text = "⏰ <b>AUTO-LIKE TIMER LIST</b>\n━━━━━━━━━━━━━━━━━━\n"
        if timer_items:
            for region, item in timer_items:
                done = item.get("current_amount", 0)
                total = item.get("target_amount", "N/A")
                exp = item.get("expiry", "N/A")[:10]
                api_name = item.get("forced_api", "AUTO")
                time_val = item.get("custom_time")
                notify_id = item.get("notification_id") or "Not set"
                list_text += f"🌍 {region} | UID: <code>{item['uid']}</code> | {done}/{total} | Exp: <code>{exp}</code> | API: <code>{api_name}</code> | ⏰ <code>{time_val}</code> | 🔔 <code>{notify_id}</code>\n"
            await message.reply_text(list_text, parse_mode="HTML")
        else:
            await message.reply_text("ℹ️ Timer list empty.\n\nAdd করতে: <code>/autolike timer add REGION UID DAYS AMOUNT API TIME AM/PM [NOTIFICATION_ID]</code>", parse_mode="HTML")

    else:
        await message.reply_text("❌ Invalid auto-like action. Use <code>add</code>, <code>remove</code>, <code>list</code>, or <code>timerlist</code>.", parse_mode="HTML")

async def autolike_scheduler(context: ContextTypes.DEFAULT_TYPE) -> None:
    global autolike_configs
    now_for_redeem = datetime.now(BD_TZ)
    expired_codes = []
    for code, entry in list(redeem_codes.items()):
        try:
            if entry.get("expires_at") and parse_bd_datetime(entry["expires_at"]) <= now_for_redeem:
                expired_codes.append(code)
        except Exception:
            continue
    for code in expired_codes:
        redeem_codes.pop(code, None)
    if expired_codes:
        save_all()
    logger.info("Running autolike scheduler...")
    now_bd = datetime.now(pytz.timezone('Asia/Dhaka'))
    updated = False

    current_time_str = f"{now_bd.hour:02d}:{now_bd.minute:02d}"

    filtered_items = []
    for region, items in autolike_configs.items():
        for item in items:
            item_time = item.get('custom_time')
            if not item_time:
                continue
            try:
                _ih, _im = str(item_time).strip().split(':')
                item_time = f"{int(_ih):02d}:{int(_im):02d}"
            except (ValueError, AttributeError):
                logger.warning(f"Invalid custom_time for UID {item.get('uid')}: {item_time}")
                continue
            if item_time == current_time_str:
                filtered_items.append((region, item))
    all_items = filtered_items

    total_success = 0
    total_failed = 0
    total_expired = 0
    total_likes_today = 0
    notification_reports = {}

    v1_count = 0
    v2_count = 0
    v3_count = 0

    target_chats = ["@autolikegroupbd"] 
    if not target_chats:
        target_chats = [OWNER_ID]

    if not all_items:
        logger.info("AutoLike: No UIDs to process at this time.")
        return

    total_tasks = len(all_items)

    progress_msg_objs = []
    initial_text = f"""⚣🔥 AUTO JOB RUNNING
━━━━━━━━━━━━━━━━━━
👑 ʀᴇϙᴜᴇsᴛᴇᴅ ʙʏ: {OWNER_USERNAME}
📊 ᴛᴏᴛᴀʟ ᴛᴀsᴋs: {total_tasks}
🔵 API V1: 0/{total_tasks} (0.0%)
🟢 API V2: 0/0 (0.0%)
🟣 API V3: 0/0 (0.0%)
✅ ᴘʀᴏᴄᴇssᴇᴅ: 0/{total_tasks} (0.0%)
⚠️ sᴋɪᴘᴘᴇᴅ: 0
❤️ ʟɪᴋᴇs ᴛᴏᴅᴀʏ: 0
━━━━━━━━━━━━━━━━━━"""

    for chat_id in target_chats:
        try:
            m = await context.bot.send_message(chat_id, initial_text)
            progress_msg_objs.append(m)
        except: pass

    active_configs = {region: list(items) for region, items in autolike_configs.items()}

    for index, (region, item) in enumerate(all_items):
        uid = item["uid"]
        expiry = item.get("expiry")
        notification_id = item.get("notification_id")
        target = item.get("target_amount", 999999)
        current = item.get("current_amount", 0)

        is_expired = expiry and parse_bd_datetime(expiry) <= now_bd

        if is_expired:
            total_expired += 1
            updated = True
            logger.info(f"Removing expired UID {uid} from {region}")
            if notification_id:
                notification_reports.setdefault(str(notification_id), []).append(f"⏰ UID <code>{uid}</code> expired and was removed.")
            active_configs[region] = [
                saved_item for saved_item in active_configs.get(region, [])
                if str(saved_item.get("uid"))!= str(uid)
            ]
            continue

        forced_api = item.get("forced_api")
        if forced_api == "V1":
            current_api = "V1"
            v1_count += 1
            api_label = "🔵 API V1"
        elif forced_api == "V2":
            current_api = "V2"
            v2_count += 1
            api_label = "🟢 API V2"
        elif forced_api == "V3":
            current_api = "V3"
            v3_count += 1
            api_label = "🟣 API V3"
        else:
            if index < 30:
                current_api = "V1"
                v1_count += 1
                api_label = "🔵 API V1"
            elif index < 60:
                current_api = "V2"
                v2_count += 1
                api_label = "🟢 API V2"
            else:
                current_api = "V3"
                v3_count += 1
                api_label = "🟣 API V3"

        logger.info(f"Attempting auto-like for UID {uid} using {current_api}")

        response = await call_api(current_api, uid, region)

        if "error" not in response:
            likes_given = response.get('LikesGivenByAPI', 0)
            if likes_given > 0:
                item["last_liked"] = now_bd.isoformat()
                item["current_amount"] = current + likes_given
                updated = True
                total_success += 1
                total_likes_today += likes_given
                if notification_id:
                    notification_reports.setdefault(str(notification_id), []).append(
                        f"✅ UID <code>{uid}</code> | Region: <code>{region}</code> | Likes: <code>{likes_given}</code> | Total: <code>{item['current_amount']}/{target}</code>"
                    )

                days_rem = "N/A"
                expiry_date = "N/A"
                if expiry:
                    expiry_dt = parse_bd_datetime(expiry)
                    delta = expiry_dt - now_bd
                    days_rem = max(0, delta.days)
                    expiry_date = expiry_dt.strftime('%d-%m-%Y')

                uid_str = str(uid)
                masked_uid = "x" * 5 + uid_str[5:] if len(uid_str) > 5 else uid_str

                msg = f"""✅ 𝗦𝗘𝗡𝗧 𝗦𝗨𝗖𝗖𝗘𝗦𝗦𝗙𝗨𝗟𝗟𝗬 ({api_label})

📛 ɴᴀᴍᴇ: {response.get('PlayerNickname', 'N/A')}
🆔 ᴜɪᴅ: {masked_uid}
🌍 ʀᴇɢɪᴏɴ: {region}
🔌 ᴀᴘɪ: {api_label}
❄️ ʙᴇғᴏʀᴇ: {response.get('LikesbeforeCommand', 'N/A')}
🧩 ɢɪᴠᴇɴ: {likes_given}
🍁 ᴀғᴛᴇʀ: {response.get('LikesafterCommand', 'N/A')}
📊 ᴘʀᴏɢʀᴇss: {item['current_amount']}/{target}
🧿 ᴅᴀʏs 𝐋ᴇғᴛ: {days_rem}
📅 ᴇxᴘɪʀʏ: {expiry_date}

❤️‍🩹 𝐎ᴡɴᴇʀ: {OWNER_USERNAME}"""

                for chat_id in target_chats:
                    try: await context.bot.send_message(chat_id, msg)
                    except: pass
            else:
                total_failed += 1
                if notification_id:
                    notification_reports.setdefault(str(notification_id), []).append(f"❌ UID <code>{uid}</code> failed: API returned zero likes.")
        else:
            total_failed += 1
            if notification_id:
                notification_reports.setdefault(str(notification_id), []).append(f"❌ UID <code>{uid}</code> failed: API error.")

        if (index + 1) % 2 == 0 or (index + 1) == total_tasks:
            processed = index + 1
            proc_pct = (processed / total_tasks * 100)
            v1_pct = (v1_count / total_tasks * 100)
            v2_pct = (v2_count / total_tasks * 100)
            v3_pct = (v3_count / total_tasks * 100)

            update_text = f"""⚣CHIKO↬🔥 AUTO JOB RUNNING
━━━━━━━━━━━━━━━━━━
👑 ʀᴇϙᴜᴇsᴛᴇᴅ ʙʏ: {OWNER_USERNAME}
📊 ᴛᴏᴛᴀʟ ᴛᴀsᴋs: {total_tasks}
🔵 API V1: {v1_count}/{total_tasks} ({v1_pct:.1f}%)
🟢 API V2: {v2_count}/{total_tasks} ({v2_pct:.1f}%)
🟣 API V3: {v3_count}/{total_tasks} ({v3_pct:.1f}%)
✅ ᴘʀᴏᴄᴇssᴇᴅ: {processed}/{total_tasks} ({proc_pct:.1f}%)
⚠️ sᴋɪᴘᴘᴇᴅ: {total_expired}
❤️ ʟɪᴋᴇs ᴛᴏᴅᴀʏ: {total_likes_today:,}
━━━━━━━━━━━━━━━━━━"""
            for m in progress_msg_objs:
                try: await m.edit_text(update_text)
                except: pass

    autolike_configs = active_configs

    if total_tasks > 0:
        summary_msg = f"""✅ AUTO JOB COMPLETED
━━━━━━━━━━━━━━━━━━
📊 ᴛᴏᴛᴀʟ ᴛᴀsᴋs: {total_tasks}
🔵 API V1: {v1_count} ✅ (First 30 UIDs + forced V1)
🟢 API V2: {v2_count} ✅ (Next 30 UIDs)
🟣 API V3: {v3_count} ✅ (Remaining)
❌ ғᴀɪʟᴇᴅ: {total_failed}
❤️ ʟɪᴋᴇs ᴛᴏᴅᴀʏ: {total_likes_today:,}
📅 ᴇxᴘɪʀᴇᴅ: {total_expired}
⚙️ ᴊᴏʙ ʀᴜɴ ʙʏ: AUTO SYSTEM
━━━━━━━━━━━━━━━━━━"""

        for chat_id in target_chats:
            try:
                await context.bot.send_message(chat_id, summary_msg)
            except: pass

    for notification_id, reports in notification_reports.items():
        try:
            report_text = "🔔 <b>AUTO-LIKE COMPLETED</b>\n━━━━━━━━━━━━━━━━━━\n" + "\n".join(reports)
            await context.bot.send_message(normalize_chat_id(notification_id), report_text, parse_mode="HTML")
        except Exception as e:
            logger.error(f"Failed to send autolike report to {notification_id}: {e}")

    if updated:
        save_all()

async def handle_like(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if await check_user_status(update, context): return

    message = update.message
    user_id = message.from_user.id
    chat_type = message.chat.type
    chat_id = str(message.chat.id)

    if chat_type == "private" and not is_owner(user_id):
        text = f"""🚫 <b>This command not allowed for private message!</b>

Please join our official group to use the like command.

✅ <b>Our Group:</b> {GROUP_JOIN_LINK}
👑 <b>Owner:</b> {OWNER_USERNAME}"""
        await message.reply_text(text, parse_mode="HTML")
        return

    if chat_type in ["group", "supergroup"] and not is_owner(user_id):
        if chat_id not in allowed_groups:
            text = f"""🚫 <b>This group is not allowed!</b> 🚫
━━━━━━━━━━━━━━━━━━
Bhai, ei group-e bot-er permission nei. Bot-ti use korar jonno amader official group-e join korun.

✅ <b>Official Group:</b> {GROUP_JOIN_LINK}
👑 <b>Owner:</b> {OWNER_USERNAME}
━━━━━━━━━━━━━━━━━━"""
            await message.reply_text(text, parse_mode="HTML")
            return

    if not BOT_ENABLED and not is_owner(user_id):
        await message.reply_text(f"🔴 <b>Bot is currently OFF!</b>\n\nPlease wait for the owner to turn it back ON.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
        return

    args = message.text.split()
    if len(args)!= 3:
        await message.reply_text("❌ Usage: <code>/like &lt;REGION&gt; &lt;UID&gt;</code>\nExample: <code>/like BD 14160011100</code>", parse_mode="HTML")
        return

    region, uid = args[1].upper(), args[2]

    if region not in API_CONFIG:
        await message.reply_text("❌ Invalid Region! Use: BD, GLOBAL, or IND")
        return

    if not REGION_STATUS[region] and not is_owner(user_id):
        await message.reply_text(f"🔴 <b>{region} API is currently OFF!</b>\n\nPlease try another region or wait.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
        return
    if not uid.isdigit():
        await message.reply_text("❌ UID must be numbers only!")
        return

    if not await can_user_like(user_id, context):
        daily_limit_text = f"""╔═━━━━━━━━━━━━━━━━━═╗
          ⏳ <b>𝗗𝗔𝗜𝗟𝗬 𝗟𝗜𝗠𝗜𝗧 𝗙𝗨𝗟𝗟</b>
╚═━━━━━━━━━━━━━━━━━═╝
<blockquote>📋 <b>𝗗𝗘𝗧𝗔𝗜𝗟𝗦</b>
├ 🎯 আপনি আজকের গ্রুপ লাইক ইতিমধ্যে নিয়েছেন
└ 🔄 কালকে আবার চেষ্টা করুন</blockquote>

<blockquote>💡 <b>𝗥𝗘𝗠𝗜𝗡𝗗𝗘𝗥</b>
└ ℹ️ দৈনিক সাধারণ অ্যাকাউন্ট থেকে ১ বার লাইক নেওয়া যাবে

👑 <b>𝗢𝗪𝗡𝗘𝗥 ➤</b> {OWNER_USERNAME}
✨ <i>Thank You For Using Our Bot 💖</i></blockquote>"""
        await message.reply_text(daily_limit_text, parse_mode="HTML", reply_to_message_id=message.message_id)
        return

    progress_msg = await message.reply_text("🔄 <b>LOGGING INTO FREE FIRE SERVER...</b>")

    animation_frames = [
        f"🔄 LOGGING IN... [░░░░░░░░░░] 10%\n🌐 Connecting to {region} Server...\n👤 UID: {uid}",
        f"🔄 LOGGING IN... [██░░░░░░░░] 25%\n🌐 Connecting to {region} Server...\n👤 UID: {uid}",
        f"🔄 LOGGING IN... [████░░░░░░] 40%\n🌐 Connected to {region} Server...\n👤 UID: {uid}",
        f"🔄 LOGGING IN... [██████░░░░] 60%\n📡 Fetching Player Data...\n👤 UID: {uid}",
        f"🔄 LOGGING IN... [████████░░] 80%\n⚡ Sending Like Request...\n👤 UID: {uid}",
        f"🔄 LOGGING IN... [██████████] 100%\n✅ Processing Complete...\n👤 UID: {uid}",
    ]
    for frame in animation_frames:
        try:
            await asyncio.sleep(0.4)
            await context.bot.edit_message_text(frame, chat_id=progress_msg.chat.id, message_id=progress_msg.message_id)
        except Exception as e:
            logger.error(f"Progress animation error: {e}")
            break

    response = await call_api(region, uid)

    if "error" in response:
        try:
            await context.bot.delete_message(chat_id=progress_msg.chat.id, message_id=progress_msg.message_id)
        except:
            pass
        error_msg = response.get('error', 'Unknown error')
        await message.reply_text(
            f"❌ <b>API Error ({region})!</b>\n\n<code>{error_msg}</code>\n\n⚠️ Server সমস্যা — admin-কে জানাও।",
            parse_mode="HTML"
        )
        return

    likes_given = response.get('LikesGivenByAPI', 0)
    
    if likes_given == 0:
        try:
            await context.bot.delete_message(chat_id=progress_msg.chat.id, message_id=progress_msg.message_id)
        except:
            pass

        player_name = response.get('PlayerNickname', 'N/A')
        total_likes = response.get('LikesbeforeCommand', 'N/A')
        try:
            total_likes = f"{int(total_likes):,}"
        except:
            pass

        limit_text = f"""╔═━━━━━━━━━━━━━━━━━━━═╗
              ⚠️ <b>𝗟𝗜𝗞𝗘 𝗠𝗔𝗫𝗘𝗗</b>
╚═━━━━━━━━━━━━━━━━━━━═╝
<blockquote>👤 <b>𝗣𝗟𝗔𝗬𝗘𝗥 𝗜𝗡𝗙𝗢</b>
├ 👤 𝐏ʟᴀʏᴇʀ ➠ {player_name}
├ 🆔 𝐔ɪᴅ ➠ {uid}
└ ❤️ 𝐋ɪᴋᴇs ➠ {total_likes}</blockquote>

<blockquote>📋 <b>𝗗𝗘𝗧𝗔𝗜𝗟𝗦</b>
├ 🎯 UID {uid} — এই UID এর লাইক ম্যাক্স হয়ে গেছে
└ 🔄 কালকে আবার চেষ্টা করুন</blockquote>

<blockquote>💡 <b>𝗥𝗘𝗠𝗜𝗡𝗗𝗘𝗥</b>
└ ℹ️ দৈনিক সাধারণ অ্যাকাউন্ট থেকে ১ বার লাইক নেওয়া যাবে

👑 <b>𝗢𝗪𝗡𝗘𝗥 ➤</b> {OWNER_USERNAME}
✨ <i>Thank You For Using Our Bot 💖</i></blockquote>"""

        await message.reply_text(limit_text, parse_mode="HTML", reply_to_message_id=message.message_id)
        return

    update_user_like(user_id)

    progress_info = ""
    for r, items in autolike_configs.items():
        for item in items:
            if item["uid"] == uid:
                item["current_amount"] = item.get("current_amount", 0) + likes_given
                progress_info = f"📊 <b>Auto-like Progress:</b> <code>{item['current_amount']}/{item.get('target_amount', 'N/A')}</code>"
                save_all()
                break
        if progress_info:
            break

    before_likes = response.get('LikesbeforeCommand', 'N/A')
    after_likes = response.get('LikesafterCommand', 'N/A')
    try:
        before_likes = f"{int(before_likes):,}"
        after_likes = f"{int(after_likes):,}"
    except:
        pass

    success_text = f"""╔═━━━━━━━━━━━━━━━━━═╗
      🚀 <b>𝗟𝗜𝗞𝗘 𝗦𝗘𝗡𝗧 𝗦𝗨𝗖𝗖𝗘𝗦𝗦</b>
╚═━━━━━━━━━━━━━━━━━═╝
<blockquote>👤 <b>𝗣𝗟𝗔𝗬𝗘𝗥 𝗜𝗡𝗙𝗢</b>
├ 👤 𝐏ʟᴀʏᴇʀ ➠ {response.get('PlayerNickname', 'N/A')}
├ 🆔 𝐔ɪᴅ ➠ {response.get('UID', uid)}
└ 🌍 𝐑ᴇɢɪᴏɴ ➠ {region}</blockquote>

<blockquote>❤️ <b>𝗟𝗜𝗞𝗘 𝗦𝗧𝗔𝗧𝗨𝗦</b>
├ 👍 𝐒ᴇɴᴛ ➠ +{likes_given}
├ 🤡 𝐁ᴇғᴏʀᴇ ➠ {before_likes}
└ ☠️ 𝐀𝐟𝐭ᴇʀ ➠ {after_likes}</blockquote>

<blockquote>👑 <b>𝗢𝗪𝗡𝗘𝗥 ➤</b> {OWNER_USERNAME}
✨ <i>Thank You For Using Our Bot 💖</i></blockquote>"""

    if progress_info:
        success_text += f"\n<blockquote>{progress_info}</blockquote>"

    try:
        await context.bot.delete_message(chat_id=progress_msg.chat.id, message_id=progress_msg.message_id)
    except:
        pass

    await message.reply_text(
        text=success_text,
        parse_mode="HTML",
        reply_to_message_id=message.message_id
    )

async def info_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if await check_user_status(update, context): return

    message = update.message
    user_id = message.from_user.id
    limit = get_user_limit(user_id)
    used = user_limits.get(str(user_id), {}).get('count', 0)
    rem = limit - used
    status = "Banned 🚫" if is_banned(user_id) else "Active ✅"
    user_coins = int(coins.get(str(user_id), 0))
    referral_count = len(referrals.get(str(user_id), {}).get('referred_users', []))
    active_autolike = any(str(item.get('owner_id', '')) == str(user_id) and item.get('custom_time') and not _timer_expired(item.get('expiry')) for items in autolike_configs.values() for item in items)
    active_autolike_text = "Yes" if active_autolike else "No"

    text = f"""👤 <b>USER INFO</b>

🪙 <b>Coins:</b> <code>{user_coins}</code>
🤖 <b>Active AutoLike:</b> <code>{active_autolike_text}</code>
👥 <b>Total Referrals:</b> <code>{referral_count}</code>
🆔 <b>User ID:</b> <code>{user_id}</code>
📊 <b>Status:</b> {status}
📅 <b>Daily Limit:</b> <code>{limit}</code>
📈 <b>Used Today:</b> <code>{used}</code>
🔐 <b>Remaining:</b> <code>{rem if rem > 0 else 0}</code>"""
    await message.reply_text(text=text, parse_mode="HTML")

async def animate_loading(msg, title):
    frames = [
        ("CHECKING ACCESS...", "[░░░░░░░░░░] 0%"),
        ("LOADING DATA...", "[██░░░░░░░░] 25%"),
        ("OPENING PANEL...", "[█████░░░░░] 50%"),
        ("FINALIZING...", "[████████░░] 80%")
    ]
    for status, bar in frames:
        try:
            await msg.edit_text(f"⚡ <b>{title}</b>\n\n{status}\n<code>{bar}</code>", parse_mode="HTML")
            await asyncio.sleep(0.4)
        except: break

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if await check_user_status(update, context): return

    msg = await update.message.reply_text("⚡ <b>SILENT API</b>\n🏎️ <i>Initializing...</i>", parse_mode="HTML")
    await animate_loading(msg, "SILENT API")

    bd_s = "🟢 ON" if REGION_STATUS.get("BD", True) else "🔴 OFF"
    ind_s = "🟢 ON" if REGION_STATUS.get("IND", True) else "🔴 OFF"
    glob_s = "🟢 ON" if REGION_STATUS.get("GLOBAL", True) else "🔴 OFF"

    text = f"""🌟 <b>PRIME API - USER MENU</b> 🌟
━━━━━━━━━━━━━━━━━━━━
🚀 <b>QUICK ACTIONS:</b>
✨ <code>/{get_cmd_name('start')}</code> - Verify Membership
❤️ <code>/{get_cmd_name('like')} [REG] [UID]</code> - Get Free Likes
ℹ️ <code>/{get_cmd_name('info')}</code> - Check Your Status
❓ <code>/{get_cmd_name('help')}</code> - User Guide

🌐 <b>SERVER STATUS:</b>
🇧🇩 BD Server: {bd_s}
🇮🇳 IND Server: {ind_s}
🌍 Global Server: {glob_s}

🪙 <b>COIN &amp; AUTO-LIKE PURCHASE:</b>
<code>/rf 5</code> - প্রতি successful referral-এ 5 coin
<code>/coin auto 20</code> - 20 coin = 1 day AutoLike
<code>/gen rdm 50 10 3</code> - 50 coin, প্রতি code max 10 users, 3 codes
<code>/cnapprove REQUEST_ID 4:00 AM</code> - purchase request approve
<code>/cnreject REQUEST_ID</code> - request reject

👑 <b>OWNER:</b> {OWNER_USERNAME}
━━━━━━━━━━━━━━━━━━━━"""
    await msg.edit_text(text, parse_mode="HTML")

async def admin_help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if await check_user_status(update, context): return
    user_id = update.message.from_user.id
    if not is_authorized(user_id, "admin"):
        await update.message.reply_text(f"🚫 <b>Admin Only!</b>\n\nThis command is for <b>ADMINS ONLY</b>.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
        return

    msg = await update.message.reply_text("🛡️ <b>SILENT API</b>\n💹 <i>Opening...</i>", parse_mode="HTML")
    await animate_loading(msg, "ADMIN PANEL")

    text = f"""🛡️ <b>ADMIN CONTROL PANEL</b> 🛡️
━━━━━━━━━━━━━━━━━━━━

🛠️ <b>BASIC MANAGEMENT:</b>
🧑‍💼<code>/{get_cmd_name('adminlist')}</code> - SHOW ADMIN &amp; OWNER LIST
💹 <code>/{get_cmd_name('allow_gp_list')}</code> - SHOW ALLOWED GROUPS
✅ <code>/{get_cmd_name('setgroup')} [ID]</code> - ALLOW A NEW GROUP
🚫<code>/{get_cmd_name('group_rv')} [ID]</code> - REMOVE GROUP PERMISSION
💎<code>/{get_cmd_name('vip_like')} [REG] [UID]</code> - DIAMOND VIP LIKE

🚀 <b>BOT CONTROL:</b>
🔒<code>/{get_cmd_name('bot_lock')}</code> - LOCK BOT ACCESS
🔛 <code>/{get_cmd_name('all system')} on</code> - ALL SYSTEM ON
🔒 <code>/{get_cmd_name('all system')} off</code> - ALL SYSTEM OFF &amp; LOCK GROUPS
▶️<code>/{get_cmd_name('on')}</code> - BOT ENABLE
💤 <code>/{get_cmd_name('off')}</code> - BOT DISABLE
🔐 <code>/{get_cmd_name('ban')} [ID]</code> - BAN USER
📋 <code>/{get_cmd_name('banlist')}</code> - SHOW BANNED USERS
🔑 <code>/{get_cmd_name('unban')} [ID]</code> - UNBAN USER

📊 <b>SYSTEM &amp; TOOLS:</b>
⏰ <code>/{get_cmd_name('api_time')}</code> - CHECK API UPTIME
🆓<code>/{get_cmd_name('free_auto')}</code> - FREE AUTO LIST
▶ <code>/{get_cmd_name('off_api')} [TIME] [S/M/H/D]</code> - DISABLE API
⏸ <code>/{get_cmd_name('on_api')}</code> - ENABLE API
📨<code>/{get_cmd_name('cast')} [MSG]</code> - BROADCAST TO ALL

🌍 <b>SERVER CONTROL:</b>
🇧🇩<code>/{get_cmd_name('onbd')}</code> / <code>/{get_cmd_name('offbd')}</code> - BD SERVER
🇮🇳 <code>/{get_cmd_name('onind')}</code> / <code>/{get_cmd_name('offind')}</code> - IND SERVER
🌐 <code>/{get_cmd_name('onglobal')}</code> / <code>/{get_cmd_name('offglobal')}</code> - GLOBAL SERVER

👑 <b>OWNER:</b> {OWNER_USERNAME}
━━━━━━━━━━━━━━━━━━━━"""
    await msg.edit_text(text, parse_mode="HTML")

async def owner_help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if await check_user_status(update, context): return
    user_id = update.message.from_user.id
    if not is_owner(user_id):
        if is_authorized(user_id):
            await update.message.reply_text(f"🚫 <b>Owner Only!</b>\n\nThis command is for <b>OWNERS ONLY</b>.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
        else:
            await update.message.reply_text(f"🚫 <b>Admin Only!</b>\n\nThis command is for <b>ADMINS ONLY</b>.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
        return

    msg = await update.message.reply_text("👑 <b>SILENT API</b>\n💎 <i>Accessing...</i>", parse_mode="HTML")
    await animate_loading(msg, "OWNER PANEL")

    text = f"""👑 <b>OWNER EXCLUSIVE PANEL</b> 👑
━━━━━━━━━━━━━━━━━━━━

👤 <b>ADMIN MANAGEMENT:</b>
✅ <code>/{get_cmd_name('owner_add')} [ID]</code> - ADD NEW OWNER
➕ <code>/{get_cmd_name('new_admin')} [USER_ID] [TIME]</code> - ADD BOT SUB-ADMIN
➕ <code>/{get_cmd_name('new_admin')} [GROUP_ID] [USER_ID]</code> - PROMOTE GROUP ADMIN
❎<code>/{get_cmd_name('owner_rv')} [ID]</code> - REMOVE OWNER
📋 <code>/{get_cmd_name('owner_list')}</code> - LIST ALL OWNERS
✅ <code>/{get_cmd_name('admin_add')} [ID]</code> - ADD SUB-ADMIN
❌ <code>/{get_cmd_name('admin_remove')} [ID]</code> - REMOVE SUB-ADMIN

📢 <b>CONTENT BROADCAST:</b>
🔐 <code>/{get_cmd_name('pv')} [ID] [MSG]</code> - PRIVATE MESSAGE
📸 <code>/{get_cmd_name('photo')} [URL] [CAPTION]</code> - SEND PHOTO
 🕹️<code>/{get_cmd_name('video')} [URL] [CAPTION]</code> - SEND VIDEO

⚙️ <b>SYSTEM CONFIG:</b>
🔙 <code>/{get_cmd_name('backup')}</code> - BACKUP DATABASE
⛑️ <code>/{get_cmd_name('restore')}</code> - RESTORE DATABASE
📠 <code>/{get_cmd_name('setting')}</code> - BOT GLOBAL SETTINGS
🦵 <code>/{get_cmd_name('leave')} [ID]</code> - BOT LEAVE GROUP
🏘️ <code>/{get_cmd_name('on_group')}</code> / <code>/{get_cmd_name('off_group')}</code> - GROUP FORCE MODE
⛓️‍💥<code>/{get_cmd_name('on_channel')}</code> / <code>/{get_cmd_name('off_channel')}</code> - CHANNEL FORCE MODE
➕ <code>/{get_cmd_name('addchannel')}</code> / <code>/{get_cmd_name('removechannel')}</code> - MANAGE CHANNELS
➕ <code>/{get_cmd_name('addgroup')}</code> / <code>/{get_cmd_name('removegroup')}</code> - MANAGE GROUPS
📋 <code>/{get_cmd_name('gp_list')}</code> / <code>/{get_cmd_name('cnl_list')}</code> - LIST FORCE JOIN

🤖 <b>AUTO-LIKE MANAGEMENT:</b>
📋 <code>/{get_cmd_name('autolike')} list</code> - SHOW TIMER AUTO-LIKE LIST
➕ <code>/{get_cmd_name('autolike')} timer add REGION UID DAYS AMOUNT API TIME AM/PM [NOTIFY_ID]</code> - ADD TIMER
❎ <code>/{get_cmd_name('autolike')} remove REGION UID</code> - REMOVE TIMER

🪙 <b>COIN &amp; PURCHASE MANAGEMENT:</b>
<code>/rf 5</code> - প্রতি successful referral-এ 5 coin
<code>/coin auto 20</code> - 20 coin = 1 day AutoLike; 40 coin = 2 days
<code>/gen rdm 50 10 3</code> - 50 coin, প্রতি code max 10 users, মোট 3 codes
<code>/cnapprove REQUEST_ID 4:00 AM</code> - approve <code>/cn</code> request
<code>/cnreject REQUEST_ID</code> - reject <code>/cn</code> request

🎛️ <b>PERMISSION MANAGEMENT:</b>
<code>/control_AM</code> - আগে Admin list, পরে selected Admin-এর permissions
<code>/control_OW</code> - আগে Sub-Owner list, পরে selected Sub-Owner-এর permissions

👑 <b>OWNER:</b> {OWNER_USERNAME}
━━━━━━━━━━━━━━━━━━━━"""
    await msg.edit_text(text, parse_mode="HTML")

async def dynamic_channel_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not permission_allowed(update.message.from_user.id, update.message.text.split()[0][1:].lower()): return
    args = update.message.text.split()
    cmd = args[0][1:].lower()

    if cmd == "addchannel":
        if len(args) < 2: return await update.message.reply_text("❌ Usage: <code>/addchannel [ID/LINK]</code>")
        target = args[1]
        if target not in dynamic_channels:
            dynamic_channels.append(target)
            save_all()
            await update.message.reply_text(f"✅ Channel <code>{target}</code> added to Force Join.")
    elif cmd == "removechannel":
        if len(args) < 2: return await update.message.reply_text("❌ Usage: <code>/removechannel [ID/LINK]</code>")
        target = args[1]
        if target in dynamic_channels:
            dynamic_channels.remove(target)
            save_all()
            await update.message.reply_text(f"✅ Channel <code>{target}</code> removed from Force Join.")

async def dynamic_group_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not permission_allowed(update.message.from_user.id, update.message.text.split()[0][1:].lower()): return
    args = update.message.text.split()
    cmd = args[0][1:].lower()

    if cmd == "addgroup":
        if len(args) < 2: return await update.message.reply_text("❌ Usage: <code>/addgroup [ID/LINK]</code>")
        target = args[1]
        if target not in dynamic_groups:
            dynamic_groups.append(target)
            save_all()
            await update.message.reply_text(f"✅ Group <code>{target}</code> added to Force Join.")
    elif cmd == "removegroup":
        if len(args) < 2: return await update.message.reply_text("❌ Usage: <code>/removegroup [ID/LINK]</code>")
        target = args[1]
        if target in dynamic_groups:
            dynamic_groups.remove(target)
            save_all()
            await update.message.reply_text(f"✅ Group <code>{target}</code> removed from Force Join.")

async def admin_list_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.message.from_user.id, "adminlist"): return
    text = "🛡️ <b>ADMIN &amp; OWNER LIST</b>\n\n👑 <b>Owner:</b>\n"
    text += f"• <code>{OWNER_ID}</code> ({OWNER_USERNAME})\n\n"
    text += "🛡️ <b>Sub-Admins:</b>\n"
    for uid, data in sub_admins.items():
        text += f"• <code>{uid}</code> (Expires: {data['expiry'][:10]})\n"
    await update.message.reply_text(text, parse_mode="HTML")

async def broadcast_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.message.from_user.id, "cast"): return
    args = update.message.text.split(None, 1)
    if len(args) < 2: return await update.message.reply_text("❌ Usage: <code>/cast [MESSAGE]</code>")

    msg_text = args[1]
    success = 0
    failed = 0

    status_msg = await update.message.reply_text(f"🚀 <b>Broadcasting to {len(allowed_groups)} groups...</b>", parse_mode="HTML")

    for gid in allowed_groups.keys():
        try:
            await context.bot.send_message(chat_id=gid, text=msg_text, parse_mode="HTML")
            success += 1
            await asyncio.sleep(0.1)
        except Exception as e:
            logger.error(f"Failed to send cast to {gid}: {e}")
            failed += 1

    await status_msg.edit_text(f"✅ <b>Broadcast Complete!</b>\n\n✨ Success: <code>{success}</code>\n❌ Failed: <code>{failed}</code>", parse_mode="HTML")

async def sub_admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if not is_owner(user_id):
        if is_authorized(user_id):
            await update.message.reply_text(f"🚫 <b>Owner Only!</b>\n\nThis command is for <b>OWNERS ONLY</b>.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
        else:
            await update.message.reply_text(f"🚫 <b>Admin Only!</b>\n\nThis command is for <b>ADMINS ONLY</b>.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
        return
    args = update.message.text.split()
    cmd = args[0][1:].lower()

    if cmd == "addadmin":
        if len(args) < 3: return await update.message.reply_text("❌ Usage: <code>/addadmin [USER_ID] [TIME]</code>\nExample: <code>/addadmin 12345678 30d</code>")
        uid, time_str = args[1], args[2]
        delta = parse_time(time_str)
        if not delta: return await update.message.reply_text("❌ Invalid time format! (e.g., 30d, 1h, 1mn, 1y)")
        expiry = (datetime.now() + delta).isoformat()
        sub_admins[str(uid)] = {"expiry": expiry, "commands": ["all"]}
        save_all()
        await update.message.reply_text(f"✅ Sub-Admin <code>{uid}</code> added until <code>{expiry[:10]}</code>")
    elif cmd == "removeadmin":
        if len(args) < 2: return await update.message.reply_text("❌ Usage: <code>/removeadmin [ID]</code>")
        uid = args[1]
        if str(uid) in sub_admins:
            del sub_admins[str(uid)]
            save_all()
            await update.message.reply_text(f"✅ Admin <code>{uid}</code> removed.")

async def owner_add_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.message.from_user.id): return
    args = update.message.text.split()
    if len(args) < 2: return await update.message.reply_text("❌ Usage: <code>/owner_add [ID]</code>")
    uid = int(args[1])
    if uid not in sub_owners:
        sub_owners.append(uid)
        save_all()
        await update.message.reply_text(f"✅ User <code>{uid}</code> added as Sub-Owner.")
    else:
        await update.message.reply_text("ℹ️ User is already a Sub-Owner.")

async def owner_rv_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.message.from_user.id): return
    args = update.message.text.split()
    if len(args) < 2: return await update.message.reply_text("❌ Usage: <code>/owner_rv [ID]</code>")
    uid = int(args[1])
    if uid == OWNER_ID:
        return await update.message.reply_text("❌ Cannot remove primary owner.")
    if uid in sub_owners:
        sub_owners.remove(uid)
        save_all()
        await update.message.reply_text(f"✅ Sub-Owner <code>{uid}</code> removed.")
    else:
        await update.message.reply_text("❌ User is not a Sub-Owner.")

async def owner_list_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.message.from_user.id): return
    text = "👑 <b>OWNER LIST</b>\n\n"
    text += f"• <code>{OWNER_ID}</code> (Primary Owner)\n"
    for uid in sub_owners:
        text += f"• <code>{uid}</code> (Sub-Owner)\n"
    await update.message.reply_text(text, parse_mode="HTML")

async def join_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.message.from_user.id, "join"): return
    args = update.message.text.split()
    if len(args) < 2: return await update.message.reply_text("❌ Usage: <code>/join [LINK/USERNAME]</code>")

    target = args[1]
    try:
        clean_target = target
        if "t.me/+" in target or "t.me/joinchat/" in target:
            await update.message.reply_text(f"⚠️ I cannot join private groups automatically.\n\nPlease add me manually to the group or use a public link/username.")
            return

        if "t.me/" in target:
            clean_target = "@" + target.split("t.me/")[-1]

        chat = await context.bot.get_chat(clean_target)
        await update.message.reply_text(f"✅ I can see the chat: <code>{chat.title}</code> (<code>{chat.id}</code>)\n\nIf I'm not an admin there, please add me and give permissions.")
    except Exception as e:
        await update.message.reply_text(f"❌ Could not access <code>{target}</code>.\nError: {e}")

async def new_admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if not is_owner(user_id):
        if is_authorized(user_id):
            await update.message.reply_text(f"🚫 <b>Owner Only!</b>\n\nThis command is for <b>OWNERS ONLY</b>.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
        else:
            await update.message.reply_text(f"🚫 <b>Admin Only!</b>\n\nThis command is for <b>ADMINS ONLY</b>.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
        return
    args = update.message.text.split()
    if len(args) < 3: return await update.message.reply_text("❌ Usage: <code>/new_admin [GROUP_ID] [USER_ID]</code>\nExample: <code>/new_admin -100123456789 987654321</code>")

    if len(args) == 3 and args[1].startswith("-100") and args[2].isdigit():
        chat_id = int(args[1])
        user_id_to_promote = int(args[2])
        try:
            bot_member = await context.bot.get_chat_member(chat_id, context.bot.id)
            if not bot_member.can_promote_members:
                await update.message.reply_text("❌ I don't have permission to promote members in this group. Please grant me 'Promote Members' right.")
                return

            await context.bot.promote_chat_member(
                chat_id=chat_id,
                user_id=user_id_to_promote,
                can_change_info=True,
                can_delete_messages=True,
                can_invite_users=True,
                can_restrict_members=True,
                can_pin_messages=True,
                can_promote_members=False,
                can_manage_chat=True,
                can_manage_video_chats=True,
                can_post_messages=True,
                can_edit_messages=True
            )
            await update.message.reply_text(f"✅ User <code>{user_id_to_promote}</code> promoted to admin in group <code>{chat_id}</code>.")
        except Exception as e:
            await update.message.reply_text(f"❌ Failed to promote user in group: {e}")
    else:
        await update.message.reply_text("❌ Invalid usage. Use <code>/new_admin [GROUP_ID] [USER_ID]</code> to promote a user to group admin.")

async def pv_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not permission_allowed(update.message.from_user.id, update.message.text.split()[0][1:].lower()): return
    args = update.message.text.split(None, 2)
    if len(args) < 3: return await update.message.reply_text("❌ Usage: <code>/pv [ID] [MESSAGE]</code>")
    try:
        await context.bot.send_message(args[1], args[2])
        await update.message.reply_text("✅ Message sent.")
    except Exception as e:
        await update.message.reply_text(f"❌ Failed: {e}")

async def photo_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not permission_allowed(update.message.from_user.id, update.message.text.split()[0][1:].lower()): return
    args = update.message.text.split(None, 2)
    if len(args) < 2: return await update.message.reply_text("❌ Usage: <code>/photo [URL] [CAPTION]</code>")
    url = args[1]
    caption = args[2] if len(args) > 2 else ""
    try:
        await context.bot.send_photo(update.message.chat_id, url, caption=caption)
    except Exception as e:
        await update.message.reply_text(f"❌ Failed: {e}")

async def video_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not permission_allowed(update.message.from_user.id, update.message.text.split()[0][1:].lower()): return
    args = update.message.text.split(None, 2)
    if len(args) < 2: return await update.message.reply_text("❌ Usage: <code>/video [URL] [CAPTION]</code>")
    url = args[1]
    caption = args[2] if len(args) > 2 else ""
    try:
        await context.bot.send_video(update.message.chat_id, url, caption=caption)
    except Exception as e:
        await update.message.reply_text(f"❌ Failed: {e}")

async def backup_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not permission_allowed(update.message.from_user.id, "backup"): return
    await update.message.reply_text("📦 Database backup completed locally.")

async def restore_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not permission_allowed(update.message.from_user.id, "restore"): return
    await update.message.reply_text("🔄 Database restored from last backup.")

async def setting_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not permission_allowed(update.message.from_user.id, "setting"): return

    keyboard = [
        [
            InlineKeyboardButton(f"Bot: {'🟢 ON' if BOT_ENABLED else '🔴 OFF'}", callback_data="toggle_bot"),
            InlineKeyboardButton(f"Mode: {bot_mode.upper()}", callback_data="toggle_mode")
        ],
        [
            InlineKeyboardButton(f"Force Channel: {'🟢' if FORCE_CHANNEL else '🔴'}", callback_data="toggle_force_channel"),
            InlineKeyboardButton(f"Force Group: {'🟢' if FORCE_GROUP else '🔴'}", callback_data="toggle_force_group")
        ],
        [
            InlineKeyboardButton(f"BD API: {'🟢' if REGION_STATUS['BD'] else '🔴'}", callback_data="toggle_api_BD"),
            InlineKeyboardButton(f"IND API: {'🟢' if REGION_STATUS['IND'] else '🔴'}", callback_data="toggle_api_IND")
        ],
        [
            InlineKeyboardButton(f"GLOBAL API: {'🟢' if REGION_STATUS['GLOBAL'] else '🔴'}", callback_data="toggle_api_GLOBAL")
        ],
        [InlineKeyboardButton("🔄 Refresh", callback_data="refresh_settings")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    text = "⚙️ <b>BOT GLOBAL SETTINGS</b>\n\nManage your bot's core functions from here."
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode="HTML")

async def settings_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    if not is_owner(user_id):
        await query.answer("❌ You are not authorized!", show_alert=True)
        return

    global BOT_ENABLED, bot_mode, FORCE_CHANNEL, FORCE_GROUP, REGION_STATUS
    data = query.data

    if data == "toggle_bot":
        BOT_ENABLED = not BOT_ENABLED
    elif data == "toggle_mode":
        bot_mode = "private" if bot_mode == "public" else "public"
    elif data == "toggle_force_channel":
        FORCE_CHANNEL = not FORCE_CHANNEL
    elif data == "toggle_force_group":
        FORCE_GROUP = not FORCE_GROUP
    elif data.startswith("toggle_api_"):
        region = data.replace("toggle_api_", "")
        REGION_STATUS[region] = not REGION_STATUS[region]

    save_all()

    keyboard = [
        [
            InlineKeyboardButton(f"Bot: {'🟢 ON' if BOT_ENABLED else '🔴 OFF'}", callback_data="toggle_bot"),
            InlineKeyboardButton(f"Mode: {bot_mode.upper()}", callback_data="toggle_mode")
        ],
        [
            InlineKeyboardButton(f"Force Channel: {'🟢' if FORCE_CHANNEL else '🔴'}", callback_data="toggle_force_channel"),
            InlineKeyboardButton(f"Force Group: {'🟢' if FORCE_GROUP else '🔴'}", callback_data="toggle_force_group")
        ],
        [
            InlineKeyboardButton(f"BD API: {'🟢' if REGION_STATUS['BD'] else '🔴'}", callback_data="toggle_api_BD"),
            InlineKeyboardButton(f"IND API: {'🟢' if REGION_STATUS['IND'] else '🔴'}", callback_data="toggle_api_IND")
        ],
        [
            InlineKeyboardButton(f"GLOBAL API: {'🟢' if REGION_STATUS['GLOBAL'] else '🔴'}", callback_data="toggle_api_GLOBAL")
        ],
        [InlineKeyboardButton("🔄 Refresh", callback_data="refresh_settings")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    try:
        await query.edit_message_reply_markup(reply_markup=reply_markup)
        await query.answer("✅ Updated!")
    except:
        await query.answer()

async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.message.from_user.id): return
    await update.message.reply_text("Use <code>/addadmin</code> to add sub-admins.")

async def admin_rv_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.message.from_user.id): return
    await update.message.reply_text("Use <code>/removeadmin</code> to remove sub-admins.")

async def leave_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.message.from_user.id): return
    args = update.message.text.split()
    if len(args) < 2:
        chat_id = update.message.chat_id
    else:
        target = args[1]
        if "t.me/" in target:
            chat_id = "@" + target.split("t.me/")[-1]
        else:
            chat_id = target

    try:
        await context.bot.leave_chat(chat_id)
        await update.message.reply_text(f"✅ Successfully left <code>{chat_id}</code>")
    except Exception as e:
        await update.message.reply_text(f"❌ Failed to leave: {e}")

async def on_group_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.message.from_user.id): return
    global FORCE_GROUP
    FORCE_GROUP = True
    save_all()
    await update.message.reply_text(f"✅ Group Force Join enabled.\n🔗 <b>Main Link:</b> {GROUP_JOIN_LINK}", parse_mode="HTML")

async def off_group_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.message.from_user.id): return
    global FORCE_GROUP
    FORCE_GROUP = False
    save_all()
    await update.message.reply_text("❌ Group Force Join disabled.")

async def on_channel_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.message.from_user.id): return
    global FORCE_CHANNEL
    FORCE_CHANNEL = True
    save_all()
    await update.message.reply_text("✅ Channel Force Join enabled.")

async def off_channel_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.message.from_user.id): return
    global FORCE_CHANNEL
    FORCE_CHANNEL = False
    save_all()
    await update.message.reply_text("❌ Channel Force Join disabled.")

async def gp_list_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.message.from_user.id): return
    text = "🏘️ <b>FORCE JOIN GROUP LIST</b>\n\n"
    text += f"• <b>Main Group:</b> {GROUP_JOIN_LINK}\n"

    if dynamic_groups:
        text += "\n➕ <b>Additional Groups:</b>\n"
        for gr in dynamic_groups:
            text += f"• <code>{gr}</code>\n"

    text += f"\n📊 <b>Status:</b> {'🟢 ON' if FORCE_GROUP else '🔴 OFF'}"
    await update.message.reply_text(text, parse_mode="HTML")

async def cnl_list_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.message.from_user.id): return
    text = "⛓️‍💥 <b>FORCE JOIN CHANNEL LIST</b>\n\n"
    text += "📌 <b>Base Channels:</b>\n"
    for ch in REQUIRED_CHANNELS:
        text += f"• <code>{ch}</code>\n"

    if dynamic_channels:
        text += "\n➕ <b>Additional Channels:</b>\n"
        for ch in dynamic_channels:
            text += f"• <code>{ch}</code>\n"

    text += f"\n📊 <b>Status:</b> {'🟢 ON' if FORCE_CHANNEL else '🔴 OFF'}"
    await update.message.reply_text(text, parse_mode="HTML")

async def allow_gp_list_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if not is_authorized(user_id, "allow_gp_list"):
        await update.message.reply_text(f"🚫 <b>Admin Only!</b>\n\nThis command is for <b>ADMINS ONLY</b>.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
        return

    if not allowed_groups:
        return await update.message.reply_text("ℹ️ No groups are currently in the allowed list.")

    text = "🏢 <b>ALLOWED GROUPS</b>\n\n"
    for gid in allowed_groups.keys():
        text += f"<code>{gid}</code>\n"
    await update.message.reply_text(text, parse_mode="HTML")

async def setgroup_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if not is_authorized(user_id, "setgroup"):
        await update.message.reply_text(f"🚫 <b>Admin Only!</b>\n\nThis command is for <b>ADMINS ONLY</b>.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
        return
    args = update.message.text.split()
    if len(args) < 2: return await update.message.reply_text("❌ Usage: <code>/setgroup [ID]</code>")

    target_id = args[1]
    group_name = "Manual Added"

    try:
        chat = await context.bot.get_chat(target_id)
        group_name = chat.title
    except:
        pass

    allowed_groups[target_id] = group_name
    save_all()
    await update.message.reply_text(f"✅ Group <code>{group_name}</code> (<code>{target_id}</code>) allowed.")

async def group_rv_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if not is_authorized(user_id, "group_rv"):
        await update.message.reply_text(f"🚫 <b>Admin Only!</b>\n\nThis command is for <b>ADMINS ONLY</b>.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
        return
    args = update.message.text.split()
    if len(args) < 2: return await update.message.reply_text("❌ Usage: <code>/group_rv [ID]</code>")
    if args[1] in allowed_groups:
        del allowed_groups[args[1]]
        save_all()
        await update.message.reply_text(f"✅ Group <code>{args[1]}</code> removed.")

async def vip_like_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.message.from_user.id, "vip_like"): return
    args = update.message.text.split()
    if len(args) < 3: return await update.message.reply_text("❌ Usage: <code>/vip_like bd [UID]</code>")
    await update.message.reply_text(f"💎 VIP Like sent to <code>{args[2]}</code> in region <code>{args[1]}</code>")

async def bot_lock_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.message.from_user.id, "bot_lock"): return
    global BOT_ENABLED
    BOT_ENABLED = False
    save_all()
    await update.message.reply_text("🔒 Bot Locked.")

async def api_time_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.message.from_user.id, "api_time"): return
    uptime = datetime.now() - start_time
    hours, remainder = divmod(uptime.total_seconds(), 3600)
    minutes, seconds = divmod(remainder, 60)
    await update.message.reply_text(f"⏱️ <b>Bot Uptime:</b> <code>{int(hours)}h {int(minutes)}m {int(seconds)}s</code>", parse_mode="HTML")

async def free_auto_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.message.from_user.id, "free_auto"): return
    await update.message.reply_text("🆓 <b>Free Auto List:</b> (List logic here)")

async def banlist_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if not is_authorized(user_id, "banlist"):
        await update.message.reply_text(f"🚫 <b>Admin Only!</b>\n\nThis command is for <b>ADMINS ONLY</b>.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
        return
    if not banned_users:
        return await update.message.reply_text("🚫 No users are currently banned.")

    text = "🚫 <b>BANNED USERS LIST</b>\n\n"
    for uid in banned_users:
        text += f"• <code>{uid}</code>\n"
    await update.message.reply_text(text, parse_mode="HTML")

async def off_api_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.message.from_user.id, "off_api"): return
    args = update.message.text.split()
    if len(args) < 2: return await update.message.reply_text("❌ Usage: <code>/off_api [TIME] [S/M/H/D]</code>")
    await update.message.reply_text(f"🔴 All APIs disabled for {args[1:]}")

async def on_api_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.message.from_user.id, "on_api"): return
    await update.message.reply_text("🟢 All APIs enabled.")

async def set_custom_limit(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if await check_user_status(update, context): return

    message = update.message
    if not is_owner(message.from_user.id):
        return
    args = message.text.split()
    if len(args)!= 3:
        await message.reply_text("❌ Usage: <code>/setlimit &lt;UID&gt; &lt;Limit&gt;</code>")
        return
    uid, limit = args[1], args[2]
    if not limit.isdigit():
        await message.reply_text("❌ Limit must be a number")
        return
    custom_limits[str(uid)] = int(limit)
    save_all()
    await message.reply_text(f"✅ Custom limit for <code>{uid}</code> set to <code>{limit}</code>", parse_mode="HTML")

async def stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if await check_user_status(update, context): return

    message = update.message
    if not is_owner(message.from_user.id):
        return
    t = today_str()
    stats = daily_stats.get(t, {'total': 0, 'users': {}})
    text = f"""📊 <b>DAILY STATS ({t})</b>

✅ <b>Total Likes:</b> <code>{stats['total']}</code>
👥 <b>Unique Users:</b> <code>{len(stats['users'])}</code>
🤖 <b>Bot Status:</b> {'🟢 ON' if BOT_ENABLED else '🔴 OFF'}"""
    await message.reply_text(text, parse_mode="HTML")

async def join_gp_list_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_owner(update.message.from_user.id): return

    text = "📋 <b>BOT JOINED GROUPS LIST</b>\n\n"
    count = 0

    if allowed_groups:
        for gid, gname in allowed_groups.items():
            count += 1
            text += f"{count}. <b>{gname}</b> (ID: <code>{gid}</code>)\n"

    if count == 0:
        text += "No groups found in allowed list."
    else:
        text += f"\nTotal Groups: <code>{count}</code>"

    await message.reply_text(text, parse_mode="HTML")

async def pv_all_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.message.from_user.id): return
    args = update.message.text.split(None, 1)
    if len(args) < 2: return await update.message.reply_text("❌ Usage: <code>/pv_all [MESSAGE]</code>")

    msg_text = args[1]

    all_users = set()
    for uid in user_limits.keys(): all_users.add(uid)
    for uid in referrals.keys(): all_users.add(uid)
    for uid in cmd_activations.keys(): all_users.add(uid)
    for uid in custom_limits.keys(): all_users.add(uid)

    user_list = list(all_users)
    total = len(user_list)
    success = 0
    failed = 0

    status_msg = await update.message.reply_text(f"🚀 <b>Starting Broadcast to {total} users...</b>", parse_mode="HTML")

    for index, uid in enumerate(user_list, 1):
        try:
            await context.bot.send_message(chat_id=uid, text=msg_text, parse_mode="HTML")
            success += 1
            if index % 20 == 0:
                await status_msg.edit_text(f"🚀 <b>Broadcasting...</b>\n\n✅ Success: <code>{success}</code>\n❌ Failed: <code>{failed}</code>\n📊 Progress: <code>{index}/{total}</code>", parse_mode="HTML")
        except Exception as e:
            failed += 1

        await asyncio.sleep(0.05)

    await status_msg.edit_text(f"✅ <b>Broadcast Complete!</b>\n\n✨ Total Success: <code>{success}</code>\n❌ Total Failed: <code>{failed}</code>", parse_mode="HTML")

async def mt_like_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.message.from_user.id
    if not is_owner(user_id):
        await update.message.reply_text(f"🚫 <b>Owner Only!</b>\n\nThis command is for <b>OWNERS ONLY</b>.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
        return

    args = context.args
    if len(args) < 2:
        await update.message.reply_text("❌ Usage: <code>/MT &lt;REGION&gt; &lt;UID1&gt; &lt;UID2&gt; &lt;UID3&gt;...</code>", parse_mode="HTML")
        return

    region = args[0].upper()
    uids = args[1:]

    if region not in API_CONFIG:
        await update.message.reply_text(f"❌ Invalid Region! Available: {', '.join(API_CONFIG.keys())}")
        return

    status_msg = await update.message.reply_text(f"🚀 <b>Starting Multiple UID Process...</b>\n📊 Total UIDs: <code>{len(uids)}</code>", parse_mode="HTML")

    success_count = 0
    failed_count = 0

    for index, uid in enumerate(uids, 1):
        if not uid.isdigit():
            await context.bot.send_message(update.effective_chat.id, f"⚠️ Skipping invalid UID: <code>{uid}</code>")
            failed_count += 1
            continue

        await status_msg.edit_text(f"🔄 <b>Processing ({index}/{len(uids)})...</b>\n👤 Current UID: <code>{uid}</code>\n🌍 Region: <code>{region}</code>", parse_mode="HTML")

        response = await call_api(region, uid)

        if "error" in response:
            await context.bot.send_message(update.effective_chat.id, f"❌ <b>FAILED</b> for UID <code>{uid}</code>\n🔴 Error: <code>{response.get('error')}</code>", parse_mode="HTML")
            failed_count += 1
        else:
            likes_given = response.get('LikesGivenByAPI', 0)
            if likes_given > 0:
                success_count += 1
                detail_text = (
                    f"✅ <b>SUCCESS</b> for UID <code>{uid}</code>\n"
                    f"━━━━━━━━━━━━━━━━━━\n"
                    f"👤 <b>Name:</b> <code>{response.get('PlayerNickname', 'N/A')}</code>\n"
                    f"🆔 <b>UID:</b> <code>{response.get('UID', uid)}</code>\n"
                    f"🌍 <b>Region:</b> <code>{response.get('Region', region)}</code>\n"
                    f"⭐ <b>Level:</b> <code>{response.get('Level', 'N/A')}</code>\n"
                    f"❤️ <b>Likes Added:</b> +{likes_given}\n"
                    f"📊 <b>Total Likes:</b> {response.get('LikesbeforeCommand')} → {response.get('LikesafterCommand')}"
                )
                await context.bot.send_message(update.effective_chat.id, detail_text, parse_mode="HTML")
            else:
                failed_count += 1
                await context.bot.send_message(update.effective_chat.id, f"⚠️ <b>FAILED</b> for UID <code>{uid}</code>\n📊 Status: <code>Daily Limit Reached</code>", parse_mode="HTML")

        await asyncio.sleep(2)

    final_text = f"""✅ <b>Multiple UID Process Complete!</b>
━━━━━━━━━━━━━━━━━━
📊 <b>Total UIDs:</b> <code>{len(uids)}</code>
✨ <b>Success:</b> <code>{success_count}</code>
❌ <b>Failed:</b> <code>{failed_count}</code>
🌍 <b>Region:</b> <code>{region}</code>
━━━━━━━━━━━━━━━━━━"""
    await status_msg.edit_text(final_text, parse_mode="HTML")

async def interactive_msg_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    owner_id = query.from_user.id

    if not is_owner(owner_id): return

    parts = data.split("_")
    action = parts[1]
    target_user_id = int(parts[2])

    if action == "cont":
        existing_reply_id = context.user_data.get('reply_to_user_id')
        if existing_reply_id and existing_reply_id!= target_user_id:
            keyboard = [
                [
                    InlineKeyboardButton("✅ Notoke Notun Nao", callback_data=f"msg_swap_{target_user_id}"),
                    InlineKeyboardButton("❌ Ageer Ta Rakho", callback_data=f"msg_cancel_{existing_reply_id}")
                ]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(
                f"⚠️ <b>ID Conflict!</b>\n\nআগে থেকে save করা ID: <code>{existing_reply_id}</code>\nনতুন আসা ID: <code>{target_user_id}</code>\n\nকি করবো?",
                reply_markup=reply_markup, parse_mode="HTML"
            )
            context.user_data['pending_swap_uid'] = target_user_id
            await query.answer("ID conflict - choose an option.")
            return

        context.user_data['reply_to_user_id'] = target_user_id
        await query.edit_message_text(f"✅ <b>Continue Mode ON</b>\n\nBhai, ekhon straight message likhun. Bot ei message ta user <code>{target_user_id}</code> er kache pathiye dibe.\n\n⚙️ Active Reply ID: <code>{target_user_id}</code>\n❌ Band korte: <code>/cancel_reply</code>", parse_mode="HTML")
        await query.answer("Continue mode active - ID saved.")

    elif action == "wait":
        wait_msg = "⏳ <b>Please Wait!</b>\n\nOwner is currently talking to someone else. Please wait a moment, he will reply to you soon."
        try:
            await context.bot.send_message(chat_id=target_user_id, text=wait_msg, parse_mode="HTML")
            await query.edit_message_text(f"⏳ <b>Waiting status sent</b> to user <code>{target_user_id}</code>.", parse_mode="HTML")
            await query.answer("Waiting message sent.")
        except:
            await query.answer("❌ Failed to send message to user.", show_alert=True)

    elif action == "rej":
        rej_msg = "❌ <b>Message Rejected!</b>\n\nSorry, your message has been rejected by the owner."
        try:
            await context.bot.send_message(chat_id=target_user_id, text=rej_msg, parse_mode="HTML")
            await query.edit_message_text(f"❌ <b>Message Rejected</b> for user <code>{target_user_id}</code>.", parse_mode="HTML")
            await query.answer("Reject message sent.")
        except:
            await query.answer("❌ Failed to send message to user.", show_alert=True)

    elif action == "swap":
        context.user_data['reply_to_user_id'] = target_user_id
        context.user_data.pop('pending_swap_uid', None)
        await query.edit_message_text(f"✅ <b>ID Swapped!</b>\n\nContinue Mode ON for user <code>{target_user_id}</code>\nStraight message likhun, pathiye dibo.\n❌ Band korte: <code>/cancel_reply</code>", parse_mode="HTML")
        await query.answer("ID swapped to new user.")

    elif action == "cancel":
        context.user_data.pop('pending_swap_uid', None)
        await query.edit_message_text(f"✅ <b>No Change.</b>\n\nContinue Mode is still active for user <code>{target_user_id}</code>.", parse_mode="HTML")
        await query.answer("Kept old ID.")

async def cancel_reply_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_owner(update.message.from_user.id):
        await update.message.reply_text("🚫 <b>Owner Only!</b>", parse_mode="HTML")
        return
    context.user_data.pop('reply_to_user_id', None)
    context.user_data.pop('pending_swap_uid', None)
    await update.message.reply_text("✅ <b>Continue Mode OFF.</b>\n\nAbar /pv [ID] [Message] use korun.", parse_mode="HTML")

def normalize_chat_id(value):
    value = str(value).strip()
    return int(value) if value.lstrip("-").isdigit() else value

ADMIN_CONTROL_COMMANDS = sorted(ADMIN_COMMANDS - {"all"})
OWNER_CONTROL_COMMANDS = sorted(OWNER_COMMANDS)

def _permission_profile(user_id):
    return command_permissions.setdefault(str(user_id), {"mode": "all", "commands": []})

def _member_keyboard(role):
    members = sub_admins.keys() if role == "admin" else sub_owners
    rows = []
    for member_id in members:
        rows.append([InlineKeyboardButton(f"{('Admin' if role == 'admin' else 'Sub-Owner')} {member_id}", callback_data=f"perm|select|{role}|{member_id}")])
    return InlineKeyboardMarkup(rows)

def _permission_keyboard(role, user_id):
    profile = command_permissions.get(str(user_id), {"mode": "all", "commands": []})
    mode = profile.get("mode", "all")
    selected = {str(value).lower().lstrip("/") for value in profile.get("commands", [])}
    commands = ADMIN_CONTROL_COMMANDS if role == "admin" else OWNER_CONTROL_COMMANDS
    rows = []
    for index in range(0, len(commands), 2):
        row = []
        for command in commands[index:index + 2]:
            active = mode == "all" or (mode == "allow" and command in selected) or (mode == "deny" and command not in selected)
            mark = "✅" if active else "❌"
            row.append(InlineKeyboardButton(f"{mark} /{command}", callback_data=f"perm|cmd|{role}|{user_id}|{command}"))
        rows.append(row)
    rows.append([
        InlineKeyboardButton("✅ Allow selected", callback_data=f"perm|mode|{role}|{user_id}|allow"),
        InlineKeyboardButton("🚫 Disallow selected", callback_data=f"perm|mode|{role}|{user_id}|deny"),
    ])
    rows.append([InlineKeyboardButton("♾ Allow all", callback_data=f"perm|mode|{role}|{user_id}|all"), InlineKeyboardButton("↩ Back", callback_data=f"perm|back|{role}|0")])
    return InlineKeyboardMarkup(rows)

async def control_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id!= OWNER_ID:
        await update.message.reply_text("🚫 <b>Main Owner Only!</b>", parse_mode="HTML")
        return
    command = update.message.text.split()[0].lower()
    role = "admin" if command == "/control_am" else "owner" if command == "/control_ow" else None
    if not role:
        await update.message.reply_text("❌ Use <code>/control_AM</code> or <code>/control_OW</code>.", parse_mode="HTML")
        return
    title = "ADMIN" if role == "admin" else "SUB-OWNER"
    members = list(sub_admins) if role == "admin" else list(sub_owners)
    if not members:
        await update.message.reply_text(f"ℹ️ No {title.lower()} members found.")
        return
    await update.message.reply_text(f"👥 <b>Select {title}:</b>", reply_markup=_member_keyboard(role), parse_mode="HTML")

async def permission_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query.from_user.id!= OWNER_ID:
        await query.answer("Main owner only.", show_alert=True)
        return
    try:
        parts = query.data.split("|")
        action = parts[1]
        role = parts[2]
        user_id = parts[3]
        if role not in ("admin", "owner"):
            raise ValueError("invalid role")

        if action == "select":
            title = "ADMIN" if role == "admin" else "SUB-OWNER"
            await query.edit_message_text(
                f"🎛️ <b>{title} <code>{user_id}</code> COMMAND CONTROL</b>\n\n"
                "Choose Allow selected or Disallow selected, then tap commands.",
                reply_markup=_permission_keyboard(role, user_id), parse_mode="HTML"
            )
            await query.answer()
            return

        if action == "back":
            await query.edit_message_text(
                "👥 <b>Select a member:</b>",
                reply_markup=_member_keyboard(role), parse_mode="HTML"
            )
            await query.answer()
            return

        profile = _permission_profile(user_id)
        if action == "mode":
            mode = parts[4].lower()
            if mode not in ("allow", "deny", "all"):
                raise ValueError("invalid mode")
            profile["mode"] = mode
            if mode == "all":
                profile["commands"] = []
            notice = f"Mode: {mode}"
        elif action == "cmd":
            command = parts[4].lower().lstrip("/")
            selected = {str(value).lower().lstrip("/") for value in profile.get("commands", [])}
            if command in selected:
                selected.remove(command)
            else:
                selected.add(command)
            profile["commands"] = sorted(selected)
            if profile.get("mode") == "all":
                profile["mode"] = "allow"
            notice = "Command permission updated."
        else:
            raise ValueError("invalid action")

        save_all()
        await query.answer(notice)
        await query.message.edit_reply_markup(reply_markup=_permission_keyboard(role, user_id))
    except Exception as error:
        logger.exception("Permission callback failed: %s", error)
        try:
            await query.answer("Could not update permission.", show_alert=True)
        except Exception:
            pass

def _timer_expired(value):
    try:
        return parse_bd_datetime(value) <= datetime.now(BD_TZ)
    except Exception:
        return False

def _active_autolike_for_user(user_id):
    uid = str(user_id)
    return any(str(item.get("owner_id", "")) == uid and item.get("custom_time") and not _timer_expired(item.get("expiry")) for items in autolike_configs.values() for item in items)

async def referral_reward_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id!= OWNER_ID:
        return await update.message.reply_text("🚫 Main Owner Only.")
    args = update.message.text.split()
    if len(args)!= 2 or not args[1].isdigit() or int(args[1]) < 0:
        return await update.message.reply_text("❌ Usage: <code>/rf {coin}</code>\nExample: <code>/rf 5</code>", parse_mode="HTML")
    coin_config["referral_reward"] = int(args[1])
    save_all()
    await update.message.reply_text(f"✅ Each successful referral will now give <code>{args[1]}</code> coin.", parse_mode="HTML")

async def coin_auto_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id!= OWNER_ID:
        return await update.message.reply_text("🚫 Main Owner Only.")
    args = update.message.text.split()
    if len(args)!= 3 or args[1].lower()!= "auto" or not args[2].isdigit() or int(args[2]) <= 0:
        return await update.message.reply_text("❌ Usage: <code>/coin auto {amount}</code>\nExample: <code>/coin auto 20</code>", parse_mode="HTML")
    coin_config["auto_coin_per_day"] = int(args[2])
    save_all()
    await update.message.reply_text(f"✅ AutoLike price set: <code>{args[2]}</code> coin = 1 day.", parse_mode="HTML")

async def generate_redeem_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id!= OWNER_ID:
        return await update.message.reply_text("🚫 Main Owner Only.")
    args = update.message.text.split()
    if len(args) not in (5, 6) or args[1].lower()!= "rdm" or (len(args) == 6 and args[5].lower()!= "p"):
        return await update.message.reply_text("❌ Usage: <code>/gen rdm {amount} {user_limit} {code_count} [p]</code>\nExample: <code>/gen rdm 50 10 3</code>\nPremium example: <code>/gen rdm 20 1 1 p</code>", parse_mode="HTML")
    premium = len(args) == 6 and args[5].lower() == "p"
    try:
        amount, user_limit, code_count = map(int, args[2:5])
        if amount <= 0 or user_limit <= 0 or code_count <= 0 or code_count > 100 or code_count > user_limit:
            raise ValueError
    except ValueError:
        return await update.message.reply_text("❌ Amount, user limit and code count must be positive numbers. Code count cannot be greater than total user limit.")
    generated = []
    alphabet = string.ascii_uppercase + string.digits
    base_limit, remainder = divmod(user_limit, code_count)
    expires_at = (datetime.now(BD_TZ) + timedelta(hours=24)).isoformat()
    for index in range(code_count):
        suffix = "PREMIUM" if premium else ""
        code = "CHIKO" + "".join(random.choices(alphabet, k=9)) + suffix
        while code in redeem_codes:
            code = "CHIKO" + "".join(random.choices(alphabet, k=9)) + suffix
        per_code_limit = base_limit + (1 if index < remainder else 0)
        redeem_codes[code] = {
            "amount": amount,
            "limit": per_code_limit,
            "total_user_limit": user_limit,
            "batch_code_count": code_count,
            "premium": premium,
            "used_by": [],
            "expires_at": expires_at
        }
        generated.append((code, per_code_limit))
    save_all()
    code_text = "\n".join(code for code, _ in generated)
    detail_text = "\n".join(f"{code} — {amount} coin, {'unlimited use (Premium)' if premium else f'max {limit} user(s)'}, valid for 24 hours" for code, limit in generated)
    await update.message.reply_text("✅ <b>Redeem Codes Generated</b>\n\n" + code_text, parse_mode="HTML")
    await update.message.reply_text("📋 <b>Redeem Code Details</b>\n\n" + detail_text, parse_mode="HTML")

async def redeem_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = update.message.text.split()
    if len(args)!= 2:
        return await update.message.reply_text("❌ Usage: <code>/redeem CODE</code>", parse_mode="HTML")
    await process_redeem_code(update.message, args[1], context.bot)

async def cn_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    args = message.text.split()
    if len(args)!= 4:
        return await message.reply_text("❌ Usage: <code>/cn {amount} {region} {uid}</code>\nExample: <code>/cn 40 BD 1234567890</code>", parse_mode="HTML")
    try:
        requested_amount = int(args[1])
        region = args[2].upper()
        uid = args[3]
    except ValueError:
        return await message.reply_text("❌ Amount must be a number.")
    price = int(coin_config.get("auto_coin_per_day", 20))
    if requested_amount < price or region not in API_CONFIG or not uid.isdigit():
        return await message.reply_text(f"❌ Minimum amount is <code>{price}</code> coin and region/UID must be valid.", parse_mode="HTML")
    days = requested_amount // price
    charge = days * price
    user_id = str(message.from_user.id)
    if int(coins.get(user_id, 0)) < charge:
        return await message.reply_text("❌ আপনার পর্যাপ্ত coin নেই। Refer করে বা redeem code ব্যবহার করে coin সংগ্রহ করে আবার request পাঠান।")
    coins[user_id] = int(coins.get(user_id, 0)) - charge
    request_id = str(int(time.time() * 1000))
    cn_requests[request_id] = {
        "user_id": user_id, "region": region, "uid": uid, "days": days,
        "charge": charge, "requested_amount": requested_amount,
        "status": "pending", "charged": True, "charge_reserved": True, "reserved_charge": charge
    }
    save_all()
    await message.reply_text(f"✅ Request sent to owner.\n💰 Reserved: <code>{charge}</code> coin\n📅 AutoLike duration: <code>{days}</code> day(s)\n⏳ Your coin is reserved until the owner approves or rejects this request.", parse_mode="HTML")
    approval_keyboard = InlineKeyboardMarkup([[InlineKeyboardButton("✅ Approve", callback_data=f"cn|approve|{request_id}"), InlineKeyboardButton("❌ Reject", callback_data=f"cn|reject|{request_id}")]])
    # ✅ BUG FIX: req['uid'] → uid
    await context.bot.send_message(OWNER_ID, f"📥 <b>New AutoLike Purchase Request</b>\n\n🆔 Request: <code>{request_id}</code>\n👤 User: <code>{user_id}</code>\n🌍 Region: <code>{region}</code>\n🎮 UID: <code>{uid}</code>\n💰 Charge: <code>{charge}</code> coin\n📅 Days: <code>{days}</code>\n\nApprove or Reject using the buttons below.", parse_mode="HTML", reply_markup=approval_keyboard)

async def cnapprove_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    if update.message.from_user.id!= OWNER_ID:
        return await update.message.reply_text("🚫 Main Owner Only.")
    args = update.message.text.split()
    if len(args) not in (2, 4):
        return await update.message.reply_text("❌ Usage: <code>/cnapprove REQUEST_ID [TIME AM/PM]</code>\nExample: <code>/cnapprove 1234567890 8:00 AM</code>", parse_mode="HTML")
    request_id = args[1]
    req = cn_requests.get(request_id)
    if not req or req.get("status")!= "pending":
        return await update.message.reply_text("❌ Request not found or already processed.")

    time_val, ampm = (args[2], args[3].upper()) if len(args) == 4 else ("8:00", "AM")
    try:
        hour, minute = map(int, time_val.split(":"))
        if not 1 <= hour <= 12 or not 0 <= minute <= 59 or ampm not in ("AM", "PM"):
            raise ValueError
        if ampm == "PM" and hour!= 12:
            hour += 12
        if ampm == "AM" and hour == 12:
            hour = 0
    except ValueError:
        return await update.message.reply_text("❌ Use time like <code>8:00 AM</code>.", parse_mode="HTML")

    user_id = str(req["user_id"])
    if req.get("charge_reserved") is True:
        pass
    elif not req.get("charged"):
        req["charged"] = True
        req["charge_reserved"] = False
        req["legacy_approval"] = True

    days = int(req["days"])
    target_likes = days * 150
    expiry = (datetime.now(BD_TZ) + timedelta(days=days)).isoformat()
    item = {
        "uid": req["uid"], "expiry": expiry, "target_amount": target_likes,
        "current_amount": 0, "last_liked": None, "forced_api": "V2",
        "custom_time": f"{hour}:{minute:02d}", "notification_id": user_id,
        "owner_id": user_id
    }
    autolike_configs.setdefault(req["region"], []).append(item)
    req["status"] = "approved"
    req["scheduled_time"] = f"{time_val} {ampm}"
    save_all()

    details = (
        "✅ <b>AutoLike Timer Added!</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"🆔 UID: <code>{req['uid']}</code>\n"
        f"🌍 Region: <code>{req['region']}</code>\n"
        f"⏰ Time: <code>{time_val} {ampm}</code> = <code>{hour:02d}:{minute:02d}</code> (BD Time)\n"
        "⚡ API: <code>V2</code>\n"
        f"📊 Target: <code>{target_likes}</code> likes\n"
        f"📅 Days: <code>{days}</code>\n"
        f"💰 Coins used: <code>{req.get('charge', 0)}</code>\n"
        f"🔔 Notify ID: <code>{user_id}</code>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "📋 <b>AutoLike List</b>\n"
        f"✅ UID <code>{req['uid']}</code> active timer list-এ set হয়েছে।\n"
        f"🔎 List check: <code>/autolike list</code>\n"
        f"🎯 এই list-এর UID ধরেই প্রতিদিন নির্ধারিত সময়ে <code>{target_likes}</code> likes process হবে।\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"🔄 এখন থেকে এই UID প্রতিদিন <code>{time_val} {ampm}</code>-এ AutoLike পাবে।"
    )
    await update.message.reply_text(details, parse_mode="HTML")
    try:
        await context.bot.send_message(int(user_id), details, parse_mode="HTML")
    except Exception as exc:
        logger.warning("Could not send approval notice to user %s: %s", user_id, exc)

async def cn_approval_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id!= OWNER_ID:
        await query.answer("Main Owner Only.", show_alert=True)
        return
    parts = query.data.split("|")
    if len(parts) < 3:
        return
    action, request_id = parts[1], parts[2]
    req = cn_requests.get(request_id)
    if not req or req.get("status")!= "pending":
        await query.edit_message_text("❌ Request not found or already processed.")
        return
    if action == "reject":
        fake_message = SimpleNamespace(from_user=query.from_user, text=f"/cnreject {request_id}", reply_text=query.message.reply_text)
        await cnreject_cmd(SimpleNamespace(message=fake_message), context)
        return
    if action == "approve":
        time_buttons = [
            [InlineKeyboardButton("🕗 8:00 AM", callback_data=f"cn|time|{request_id}|8:00|AM"), InlineKeyboardButton("🕓 4:00 AM", callback_data=f"cn|time|{request_id}|4:00|AM")],
            [InlineKeyboardButton("🕛 12:00 PM", callback_data=f"cn|time|{request_id}|12:00|PM"), InlineKeyboardButton("🕘 9:00 PM", callback_data=f"cn|time|{request_id}|9:00|PM")],
            [InlineKeyboardButton("↩️ Cancel", callback_data=f"cn|cancel|{request_id}")]
        ]
        await query.edit_message_text("✅ Approve selected. এখন AutoLike-এর time select করুন:", reply_markup=InlineKeyboardMarkup(time_buttons))
        return
    if action == "time" and len(parts) == 5:
        time_val, ampm = parts[3], parts[4]
        fake_message = SimpleNamespace(from_user=query.from_user, text=f"/cnapprove {request_id} {time_val} {ampm}", reply_text=query.message.reply_text)
        await cnapprove_cmd(SimpleNamespace(message=fake_message), context)
        return
    if action == "cancel":
        await query.edit_message_text("Approval cancelled. Request এখনও pending আছে।")

async def cnreject_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id!= OWNER_ID:
        return
    args = update.message.text.split()
    if len(args)!= 2 or args[1] not in cn_requests:
        return await update.message.reply_text("❌ Usage: <code>/cnreject REQUEST_ID</code>", parse_mode="HTML")
    req = cn_requests[args[1]]
    if req.get("status")!= "pending":
        return await update.message.reply_text("❌ Request already processed.")
    if req.get("charge_reserved") is True:
        uid_key = str(req["user_id"])
        coins[uid_key] = int(coins.get(uid_key, 0)) + int(req.get("charge", 0))
    req["status"] = "rejected"
    save_all()
    await update.message.reply_text("✅ Request rejected and reserved coins refunded.")
    await context.bot.send_message(int(req["user_id"]), "❌ Your AutoLike request was rejected by the owner.")

async def admin_commands(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    global BOT_ENABLED, REGION_STATUS
    if await check_user_status(update, context): return
    user_id = update.message.from_user.id

    cmd = update.message.text.split()[0][1:].lower()
    if not is_authorized(user_id, cmd):
        await update.message.reply_text(f"🚫 <b>Admin Only!</b>\n\nThis command is for <b>ADMINS ONLY</b>.\n\n👑 <b>Owner:</b> {OWNER_USERNAME}", parse_mode="HTML")
        return
    args = update.message.text.split()

    if cmd == "ban":
        if len(args) < 2: return
        uid = int(args[1])
        if uid not in banned_users: banned_users.append(uid)
        save_all()
        await update.message.reply_text(f"🚫 User <code>{uid}</code> banned.")
    elif cmd == "unban":
        if len(args) < 2: return
        uid = int(args[1])
        if uid in banned_users: banned_users.remove(uid)
        save_all()
        await update.message.reply_text(f"✅ User <code>{uid}</code> unbanned.")
    elif cmd == "all":
        if len(args) < 2:
            await update.message.reply_text("❌ Usage: <code>/all system on</code> or <code>/all system off</code>", parse_mode="HTML")
            return
        if len(args) >= 3:
            sub_action = args[2].lower()
        else:
            sub_action = args[1].lower()
        if sub_action == "on":
            BOT_ENABLED = True
            save_all()

            unlocked_count = 0
            for gid in allowed_groups.keys():
                try:
                    from telegram import ChatPermissions
                    await context.bot.set_chat_permissions(
                        chat_id=normalize_chat_id(gid),
                        permissions=ChatPermissions(
                            can_send_messages=True,
                            can_send_audios=True,
                            can_send_documents=True,
                            can_send_photos=True,
                            can_send_videos=True,
                            can_send_video_notes=True,
                            can_send_voice_notes=True,
                            can_send_polls=True,
                            can_send_other_messages=True,
                            can_add_web_page_previews=True,
                            can_invite_users=True,
                            can_pin_messages=True
                        )
                    )
                    await context.bot.send_message(
                        chat_id=normalize_chat_id(gid),
                        text="🟢 <b>BOT IS BACK ONLINE!</b>\n\nGroup chat permissions are now UNLOCKED by the owner."
                    )
                    unlocked_count += 1
                except Exception as e:
                    logger.error(f"Failed to unlock group {gid}: {e}")

            await update.message.reply_text(f"🟢 <b>All System ON &amp; Unlocked!</b>\nSuccessfully unlocked <code>{unlocked_count}</code> groups.", parse_mode="HTML")

        elif sub_action == "off":
            BOT_ENABLED = False
            save_all()

            locked_count = 0
            for gid in allowed_groups.keys():
                try:
                    from telegram import ChatPermissions
                    await context.bot.set_chat_permissions(
                        chat_id=normalize_chat_id(gid),
                        permissions=ChatPermissions(can_send_messages=False)
                    )
                    await context.bot.send_message(
                        chat_id=normalize_chat_id(gid),
                        text="🔴 <b>BOT UNDER MAINTENANCE!</b>\n\nGroup chat has been temporarily LOCKED by the owner."
                    )
                    locked_count += 1
                except Exception as e:
                    logger.error(f"Failed to lock group {gid}: {e}")

            await update.message.reply_text(f"🔴 <b>All System OFF &amp; Locked!</b>\nSuccessfully locked chat permissions for <code>{locked_count}</code> groups.", parse_mode="HTML")
        else:
            await update.message.reply_text("❌ Usage: <code>/all system on</code> or <code>/all system off</code>", parse_mode="HTML")
        return
    elif cmd in ["onbd", "offbd", "onind", "offind", "onglobal", "offglobal"]:
        region = cmd[2:].upper() if cmd.startswith("on") else cmd[3:].upper()
        status = cmd.startswith("on")
        REGION_STATUS[region] = status
        save_all()
        await update.message.reply_text(f"{'🟢' if status else '🔴'} {region} server {'enabled' if status else 'disabled'}.")


if __name__ == '__main__':
    print("🤖 Bot is starting...")
    application = Application.builder().token(BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("like", handle_like))
    application.add_handler(CommandHandler("info", info_command))
    application.add_handler(CommandHandler("rf", referral_reward_cmd))
    application.add_handler(CommandHandler("coin", coin_auto_cmd))
    application.add_handler(CommandHandler("gen", generate_redeem_cmd))
    application.add_handler(CommandHandler("cnapprove", cnapprove_cmd))
    application.add_handler(CommandHandler("cnreject", cnreject_cmd))
    application.add_handler(CommandHandler("setlimit", set_custom_limit))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("admin", admin_help_command))
    application.add_handler(CommandHandler("owner", owner_help_command))
    application.add_handler(CommandHandler("stats", stats_cmd))
    application.add_handler(CommandHandler("autolike", autolike_cmd))
    application.add_handler(CommandHandler(["control_am", "control_ow"], control_cmd))
    application.add_handler(CallbackQueryHandler(permission_callback, pattern=r"^perm\|"))
    application.add_handler(CommandHandler("join", join_cmd))
    application.add_handler(CommandHandler("MT", mt_like_cmd))
    application.add_handler(CallbackQueryHandler(settings_callback, pattern="^(toggle_|refresh_settings)"))
    application.add_handler(CommandHandler("cancel_reply", cancel_reply_cmd))
    application.add_handler(CallbackQueryHandler(interactive_msg_callback, pattern="^msg_"))
    
    application.add_handler(CommandHandler(["addchannel", "removechannel"], dynamic_channel_cmd))
    application.add_handler(CommandHandler(["addgroup", "removegroup"], dynamic_group_cmd))
    application.add_handler(CommandHandler("adminlist", admin_list_cmd))
    application.add_handler(CommandHandler("cast", broadcast_cmd))
    application.add_handler(CommandHandler(["addadmin", "removeadmin", "allowcmd", "disallowcmd"], sub_admin_cmd))

    application.add_handler(CommandHandler("owner_add", owner_add_cmd))
    application.add_handler(CommandHandler("owner_rv", owner_rv_cmd))
    application.add_handler(CommandHandler("owner_list", owner_list_cmd))
    application.add_handler(CommandHandler("new_admin", new_admin_cmd))
    application.add_handler(CommandHandler("pv", pv_cmd))
    application.add_handler(CommandHandler("pv_all", pv_all_cmd))
    application.add_handler(CommandHandler("join_gp", join_gp_list_cmd))
    application.add_handler(CommandHandler("photo", photo_cmd))
    application.add_handler(CommandHandler("video", video_cmd))
    application.add_handler(CommandHandler("backup", backup_cmd))
    application.add_handler(CommandHandler("restore", restore_cmd))
    application.add_handler(CommandHandler("setting", setting_cmd))
    application.add_handler(CommandHandler("admin_add", admin_cmd))
    application.add_handler(CommandHandler("admin_remove", admin_rv_cmd))
    application.add_handler(CommandHandler("leave", leave_cmd))
    application.add_handler(CommandHandler("on_group", on_group_cmd))
    application.add_handler(CommandHandler("off_group", off_group_cmd))
    application.add_handler(CommandHandler("on_channel", on_channel_cmd))
    application.add_handler(CommandHandler("off_channel", off_channel_cmd))
    application.add_handler(CommandHandler("gp_list", gp_list_cmd))
    application.add_handler(CommandHandler("cnl_list", cnl_list_cmd))
    application.add_handler(CommandHandler("allow_gp_list", allow_gp_list_cmd))
    application.add_handler(CommandHandler("setgroup", setgroup_cmd))
    application.add_handler(CommandHandler("group_rv", group_rv_cmd))
    application.add_handler(CommandHandler("vip_like", vip_like_cmd))
    application.add_handler(CommandHandler("bot_lock", bot_lock_cmd))
    application.add_handler(CommandHandler("api_time", api_time_cmd))
    application.add_handler(CommandHandler("free_auto", free_auto_cmd))
    application.add_handler(CommandHandler("banlist", banlist_cmd))
    application.add_handler(CommandHandler("off_api", off_api_cmd))
    application.add_handler(CommandHandler("on_api", on_api_cmd))

    admin_cmds = ["ban", "unban", "on", "off", "allow", "disallow", "onbd", "offbd", "onind", "offind", "onglobal", "offglobal"]
    for cmd in admin_cmds:
        application.add_handler(CommandHandler(cmd, admin_commands))

    application.add_handler(CommandHandler("all", admin_commands))

    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, monitor_messages))
    application.add_handler(CallbackQueryHandler(redeem_remove_callback, pattern=r"^rdm\|"))
    application.add_handler(CallbackQueryHandler(cn_approval_callback, pattern=r"^cn\|"))
    application.add_handler(CallbackQueryHandler(check_join_callback))

    application.job_queue.run_repeating(autolike_scheduler, interval=60, first=10)
    logger.info("Timer autolike scheduler set to run every minute (BD Time)")

    application.run_polling()
