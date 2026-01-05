
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import sqlite3
from datetime import datetime
import os

# ================= CONFIG (SETTING) =================
BOT_TOKEN = "8277642134:AAF_wyJ3-G8TKHYorjp2FrPmTqMEr1HYDMI"
ADMIN_ID = 8298061727
SUPPORT_USERNAME = "Yourtezy"

# 1. CHANNELS
FORCE_SUB_CHANNEL_ID = "@youtezy" 
FORCE_SUB_CHANNEL_LINK = "https://t.me/youtezy"
PAID_CHANNEL_LINK = "https://t.me/+V_D7QVQ05A9hYzdl"

# 2. FILES & LINKS
BANNER_FILE = "1000202404.jpg" # Aapki di hui image ka naam
QR_FILE_NAME = "qr.jpg"
REVIEWS_LINK = "https://youtube.com/@yourtezyaudios?si=PR0JG1D9Ow16B0eH"
PREVIEW_VIDEO = "https://youtu.be/LMVpDSwlJ_U?si=0kENhD6m8WKnfMcl"
FREE_MATERIAL_LINK = "https://t.me/youtezy" 

# 3. REWARDS & DISCOUNTS
REFERRAL_REWARD = 50 # Per invite ₹50 balance
COUPONS = {"FIRST100": 100, "YOURTEZY20": 20} # Coupon Code aur Discount Amount

# ===================================================

bot = telebot.TeleBot(BOT_TOKEN)

# ================= DATABASE SETUP =================
conn = sqlite3.connect("users.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    course TEXT,
    status TEXT,
    date TEXT,
    banned INTEGER DEFAULT 0,
    referrer_id INTEGER,
    balance INTEGER DEFAULT 0,
    referrals_count INTEGER DEFAULT 0
)
""")
conn.commit()

# ================= PRODUCTS LIST =================
PRODUCTS = {
    "bundle": {
        "name": "✅ FULL COURSE BUNDLE (All 3 Videos)", 
        "price": 490, 
        "desc": "🇺🇸 *Includes:*\n1. FL Studio Mobile Guide\n2. Edit Audio Like Me\n3. Copyright Free Editing\n\n🇮🇳 *Isme milega:*\nTeeno video courses ek saath (Full Package).",
        "preview": PREVIEW_VIDEO
    },
    "sfx": {
        "name": "🔥 PREMIUM SFX PACK (100+ Sounds)", 
        "price": 399, 
        "desc": "🇺🇸 High Quality Sound Effects for Professional Editing.\n\n🇮🇳 *Detail:*\nEditing ke liye best Sound Effects ka collection.",
        "preview": PREVIEW_VIDEO
    }
}

pending_users = {} 
payment_steps = {} 

# ================= HELPER FUNCTIONS =================
def is_banned(user_id):
    cursor.execute("SELECT banned FROM users WHERE user_id=?", (user_id,))
    res = cursor.fetchone()
    return res and res[0] == 1

def check_subscription(user_id):
    try:
        member = bot.get_chat_member(FORCE_SUB_CHANNEL_ID, user_id)
        return member.status in ['creator', 'administrator', 'member']
    except: return True

# ---------- START COMMAND ----------
@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.chat.id
    if is_banned(user_id):
        bot.send_message(user_id, "🚫 *You are BANNED.*", parse_mode="Markdown")
        return

    # Referral Logic
    text = message.text.split()
    referrer = int(text[1]) if len(text) > 1 and text[1].isdigit() else None

    cursor.execute("SELECT user_id FROM users WHERE user_id=?", (user_id,))
    if not cursor.fetchone():
        ref_id = referrer if referrer and referrer != user_id else None
        cursor.execute("INSERT INTO users (user_id, status, date, referrer_id) VALUES (?, ?, ?, ?)", 
                       (user_id, "VISITOR", datetime.now().strftime("%d-%m-%Y"), ref_id))
        if ref_id:
            cursor.execute("UPDATE users SET balance = balance + ?, referrals_count = referrals_count + 1 WHERE user_id=?", (REFERRAL_REWARD, ref_id))
            bot.send_message(ref_id, f"🎊 *New Referral!* Aapke link se kisi ne join kiya. Aapko ₹{REFERRAL_REWARD} mile!")
        conn.commit()

    if not check_subscription(user_id):
        kb = InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("📢 Join Channel First", url=FORCE_SUB_CHANNEL_LINK))
        kb.add(InlineKeyboardButton("✅ I have Joined", callback_data="check_sub"))
        bot.send_message(user_id, "🛑 *Access Denied!* \n\nBot use karne ke liye pehle hamara Channel Join karein.", reply_markup=kb, parse_mode="Markdown")
    else:
        show_main_menu(user_id)

# ---------- MAIN MENU ----------
def show_main_menu(user_id):
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("📚 Course Bundle (₹490)", callback_data="info_bundle"))
    kb.add(InlineKeyboardButton("🔥 SFX Pack (₹399)", callback_data="info_sfx"))
    kb.add(InlineKeyboardButton("🎁 Free Demo", url=FREE_MATERIAL_LINK), InlineKeyboardButton("⭐ Reviews", url=REVIEWS_LINK))
    kb.add(InlineKeyboardButton("👤 My Profile & Referral", callback_data="my_profile"))
    kb.add(InlineKeyboardButton("💬 Send Feedback", callback_data="send_feedback"))
    kb.add(InlineKeyboardButton("📞 Help (Madad)", url=f"https://t.me/{SUPPORT_USERNAME}"))

    caption = (
        "👋 *Welcome to Yourtezy Store!*\n\n"
        "🇺🇸 Learn Audio Editing & Grow Your Channel.\n"
        "🇮🇳 Audio Editing seekhein aur apna channel grow karein.\n\n"
        "👇 *Select what you want:*"
    )

    if os.path.exists(BANNER_FILE):
        with open(BANNER_FILE, 'rb') as f:
            bot.send_photo(user_id, f, caption=caption, reply_markup=kb, parse_mode="Markdown")
    else:
        bot.send_message(user_id, caption, reply_markup=kb, parse_mode="Markdown")

# ---------- PROFILE & REFERRAL PAGE ----------
@bot.callback_query_handler(func=lambda c: c.data == "my_profile")
def my_profile_page(call):
    user_id = call.from_user.id
    cursor.execute("SELECT balance, referrals_count, status, course FROM users WHERE user_id=?", (user_id,))
    data = cursor.fetchone()
    ref_link = f"https://t.me/{(bot.get_me()).username}?start={user_id}"
    
    msg = (f"👤 *My Profile*\n\n"
           f"💰 Wallet Balance: ₹{data[0]}\n"
           f"👥 Total Referrals: {data[1]}\n"
           f"📊 Order Status: {data[2]}\n"
           f"📦 Item: {data[3] if data[3] else 'None'}\n\n"
           f"🔗 *Your Referral Link:* \n`{ref_link}`\n\n"
           f"Share karein aur har join par ₹{REFERRAL_REWARD} kamayein!")
    
    kb = InlineKeyboardMarkup().add(InlineKeyboardButton("🔙 Back", callback_data="back_to_main"))
    bot.edit_message_caption(msg, call.message.chat.id, call.message.message_id, reply_markup=kb, parse_mode="Markdown")

# ---------- PRODUCT INFO & CHECKOUT ----------
@bot.callback_query_handler(func=lambda c: c.data.startswith("info_"))
def show_info(call):
    prod_key = call.data.replace("info_", "")
    item = PRODUCTS[prod_key]
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🎬 Watch Preview", url=item['preview']))
    kb.add(InlineKeyboardButton(f"💳 Buy Now (₹{item['price']})", callback_data=f"checkout_{prod_key}"))
    kb.add(InlineKeyboardButton("🔙 Back", callback_data="back_to_main"))
    bot.edit_message_caption(f"🛒 *{item['name']}*\n\n{item['desc']}", call.message.chat.id, call.message.message_id, reply_markup=kb, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda c: c.data.startswith("checkout_"))
def checkout_options(call):
    prod_key = call.data.replace("checkout_", "")
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🎟️ Apply Coupon", callback_data=f"apply_cp_{prod_key}"))
    kb.add(InlineKeyboardButton("💰 Pay Full Price", callback_data=f"terms_{prod_key}_0"))
    bot.edit_message_caption("Discount ke liye coupon apply karein ya seedha payment karein:", call.message.chat.id, call.message.message_id, reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data.startswith("apply_cp_"))
def ask_coupon(call):
    prod_key = call.data.replace("apply_cp_", "")
    msg = bot.send_message(call.message.chat.id, "📝 *Enter Coupon Code:*", parse_mode="Markdown")
    bot.register_next_step_handler(msg, validate_coupon, prod_key)

def validate_coupon(message, prod_key):
    code = message.text.upper()
    discount = COUPONS.get(code, 0)
    if discount > 0:
        bot.send_message(message.chat.id, f"✅ *Coupon Applied!* Aapko ₹{discount} ki chhoot mili.", parse_mode="Markdown")
        show_terms_final(message.chat.id, prod_key, discount)
    else:
        bot.send_message(message.chat.id, "❌ Invalid Coupon Code. Reverting to full price.")
        show_terms_final(message.chat.id, prod_key, 0)

def show_terms_final(chat_id, prod_key, discount):
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("✅ I AGREE", callback_data=f"buy_{prod_key}_{discount}"))
    kb.add(InlineKeyboardButton("❌ Cancel", callback_data="back_to_main"))
    bot.send_message(chat_id, "⚠️ *Terms:*\n1. No Refund.\n2. Fake SS = BAN.\n\nAgree?", reply_markup=kb, parse_mode="Markdown")

# ---------- PAYMENT SCREENSHOT & UTR ----------
@bot.callback_query_handler(func=lambda c: c.data.startswith("buy_"))
def send_qr_final(call):
    data = call.data.split("_")
    prod_key = data[1]
    discount = int(data[2])
    item = PRODUCTS[prod_key]
    final_price = item['price'] - discount
    pending_users[call.from_user.id] = {"prod": prod_key, "price": final_price}

    caption = f"🛒 Buying: {item['name']}\n💰 Amount to Pay: ₹{final_price}\n\n👇 Scan QR & Send Screenshot:"
    if os.path.exists(QR_FILE_NAME):
        bot.delete_message(call.message.chat.id, call.message.message_id)
        with open(QR_FILE_NAME, 'rb') as f:
            bot.send_photo(call.from_user.id, f, caption=caption)
    else: bot.send_message(call.from_user.id, "QR missing, contact Admin.")

@bot.message_handler(content_types=['photo'])
def handle_screenshot(message):
    uid = message.from_user.id
    if uid in pending_users:
        payment_steps[uid] = {'photo': message.photo[-1].file_id, 'info': pending_users[uid]}
        bot.reply_to(message, "✅ Screenshot Received!\n\n🆔 *Step 2:* Apna 12-Digit UTR Number bhejein:")

@bot.message_handler(func=lambda m: m.chat.id in payment_steps)
def handle_utr(message):
    uid = message.chat.id
    utr = message.text
    data = payment_steps.pop(uid)
    prod_info = data['info']
    
    # Update DB to pending
    cursor.execute("UPDATE users SET course=?, status='PENDING' WHERE user_id=?", (PRODUCTS[prod_info['prod']]['name'], uid))
    conn.commit()

    admin_kb = InlineKeyboardMarkup()
    admin_kb.add(InlineKeyboardButton("✅ Approve", callback_data=f"approve_{uid}"), InlineKeyboardButton("❌ Reject", callback_data=f"reject_{uid}"))
    bot.send_photo(ADMIN_ID, data['photo'], caption=f"🚨 *NEW ORDER*\nUser: `{uid}`\nUTR: `{utr}`\nPrice: ₹{prod_info['price']}", reply_markup=admin_kb, parse_mode="Markdown")
    bot.send_message(uid, "⏳ Verification ke liye bhej diya gaya hai. Admin check kar rahe hain.")

# ---------- ADMIN ACTIONS ----------
@bot.callback_query_handler(func=lambda c: c.data.startswith(("approve_", "reject_")))
def admin_verify(call):
    if call.from_user.id != ADMIN_ID: return
    action, uid = call.data.split("_")
    if action == "approve":
        cursor.execute("UPDATE users SET status='APPROVED' WHERE user_id=?", (uid,))
        bot.send_message(uid, f"🎉 *Success!* Payment approved.\n🔗 Join Link: {PAID_CHANNEL_LINK}", parse_mode="Markdown")
    else:
        cursor.execute("UPDATE users SET status='REJECTED' WHERE user_id=?", (uid,))
        bot.send_message(uid, "❌ Payment Rejected. Valid details bhejein.")
    conn.commit()
    bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)

# ---------- FEEDBACK, SUB CHECK & BACK ----------
@bot.callback_query_handler(func=lambda c: c.data == "check_sub")
def check_sub_btn(call):
    if check_subscription(call.from_user.id):
        bot.delete_message(call.message.chat.id, call.message.message_id)
        show_main_menu(call.from_user.id)
    else: bot.answer_callback_query(call.id, "❌ Pehle Join Karein!", show_alert=True)

@bot.callback_query_handler(func=lambda c: c.data == "back_to_main")
def back_btn(call):
    bot.delete_message(call.message.chat.id, call.message.message_id)
    show_main_menu(call.from_user.id)

@bot.callback_query_handler(func=lambda c: c.data == "send_feedback")
def feedback_start(call):
    msg = bot.send_message(call.message.chat.id, "📝 Apna message likhein (Cancel likhne par radd ho jayega):")
    bot.register_next_step_handler(msg, feedback_process)

def feedback_process(message):
    if message.text.lower() == "cancel": return
    bot.send_message(ADMIN_ID, f"📩 *Feedback*\nFrom: `{message.chat.id}`\nMsg: {message.text}", parse_mode="Markdown")
    bot.reply_to(message, "✅ Sent to Admin.")

# ---------- OTHER ADMIN TOOLS (Broadcast, Stats, Reply) ----------
@bot.message_handler(commands=['broadcast'])
def broadcast(m):
    if m.from_user.id != ADMIN_ID: return
    msg = m.text.replace("/broadcast", "").strip()
    cursor.execute("SELECT user_id FROM users")
    for u in cursor.fetchall():
        try: bot.send_message(u[0], f"📢 *UPDATE:*\n\n{msg}", parse_mode="Markdown")
        except: pass

@bot.message_handler(commands=['reply'])
def reply_admin(m):
    if m.from_user.id != ADMIN_ID: return
    try:
        _, uid, text = m.text.split(maxsplit=2)
        bot.send_message(uid, f"📩 *Admin Reply:*\n\n{text}", parse_mode="Markdown")
    except: bot.reply_to(m, "Usage: `/reply ID Message`")

print("Bot is Running...")
bot.infinity_polling()
