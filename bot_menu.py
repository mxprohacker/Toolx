import telebot
from telebot import types
import requests
import socket

# --- ማስተካከያ (Configurations) ---
# የቦትህን Token እና የቻናል ስም እዚህ ጋር በትክክል ማስገባትህን አረጋግጥ
BOT_TOKEN = "8306622908:AAHTQybdH4LwkgQ4jiZsicp_VxO6R-e5FRI"
CHANNEL_USERNAME = "@Zero_X_Net"
OWNER_ID = 7813450584

bot = telebot.TeleBot(BOT_TOKEN)

# --- ውጤትን ወደ ቻናል መላኪያ ተግባር (Helper Function) ---
def send_to_channel(title, content, user):
    username = f"@{user.username}" if user.username else user.first_name
    user_info = f"👤 **Requested by:** {username}"
    
    report = f"☬ {title} ☬\n"
    report += "━━━━━━━━━━━━━━━━━━━━━━\n"
    report += content + "\n"
    report += "━━━━━━━━━━━━━━━━━━━━━━\n"
    report += user_info
    
    try:
        bot.send_message(CHANNEL_USERNAME, report, parse_mode='Markdown')
    except Exception as e:
        print(f"Error sending to channel: {e}")

# --- ዋና ሜኑ (Inline Keyboard) ---
def main_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    buttons = [
        types.InlineKeyboardButton("🌐 Full Scan", callback_data="full_scan"),
        types.InlineKeyboardButton("🔍 Subdomain Finder", callback_data="subdomain"),
        types.InlineKeyboardButton("📡 CDN Finder", callback_data="cdn"),
        types.InlineKeyboardButton("🚀 VIP Payloads", callback_data="payload"),
        types.InlineKeyboardButton("🔄 Reverse Lookup", callback_data="reverse"),
        types.InlineKeyboardButton("👨‍💻 Contact Owner", callback_data="contact_owner")
    ]
    markup.add(*buttons)
    return markup

# --- Start Command ---
@bot.message_handler(commands=['start'])
def welcome(message):
    welcome_msg = "☬ **𝗠𝗫 𝗡𝗘𝗧𝗪𝗢𝗥𝗞 Master** ☬\n\nእንኳን ደህና መጡ! ሁሉም ውጤቶች በቀጥታ ወደ @Zero_X_Net ይላካሉ!"
    bot.send_message(message.chat.id, welcome_msg, reply_markup=main_menu(), parse_mode='Markdown')

# --- Button Clicks (Callback Handlers) ---
@bot.callback_query_handler(func=lambda call: True)
def callback_inline(call):
    chat_id = call.message.chat.id
    if call.data == "full_scan":
        msg = bot.send_message(chat_id, "🔍 Enter Domain to Scan (e.g: google.com):")
        bot.register_next_step_handler(msg, process_full_scan)
    elif call.data == "payload":
        msg = bot.send_message(chat_id, "🚀 Enter Host for Payload (e.g: fast.com):")
        bot.register_next_step_handler(msg, generate_vip_payloads)
    elif call.data == "subdomain":
        msg = bot.send_message(chat_id, "🎯 Enter Domain for Subdomains:")
        bot.register_next_step_handler(msg, find_subdomains)
    elif call.data == "cdn":
        msg = bot.send_message(chat_id, "🌐 Enter domain for CDN Check:")
        bot.register_next_step_handler(msg, find_cdn)
    elif call.data == "reverse":
        msg = bot.send_message(chat_id, "🔄 Enter IP or Domain:")
        bot.register_next_step_handler(msg, reverse_lookup)
    elif call.data == "contact_owner":
        msg = bot.send_message(chat_id, "✍️ አስተያየትዎን እዚህ ይጻፉ፦")
        bot.register_next_step_handler(msg, send_to_owner)

# --- 1. Full Scan Logic ---
def process_full_scan(message):
    domain = message.text.strip().replace("https://", "").replace("http://", "").split("/")[0]
    try:
        ip_addr = socket.gethostbyname(domain)
        geo = requests.get(f"http://ip-api.com/json/{ip_addr}?fields=isp,country,city").json()
        
        content = (f"🖥️ **Domain:** `{domain}`\n"
                   f"📍 **IP:** `{ip_addr}`\n"
                   f"🏙️ **City:** {geo.get('city', 'Unknown')}\n"
                   f"🏢 **ISP:** {geo.get('isp', 'Unknown')}")
        
        send_to_channel("FULL SCAN RESULT", content, message.from_user)
        bot.send_message(message.chat.id, "✅ ተከናውኗል! ውጤቱን @Zero_X_Net ላይ ይመልከቱ።", reply_markup=main_menu())
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ ስህተት ተከስቷል: {e}", reply_markup=main_menu())

# --- 2. VIP Payload Logic ---
def generate_vip_payloads(message):
    h = message.text.strip()
    c = "[crlf]"
    payload = f"GET / HTTP/1.1{c}Host: {h}{c}Upgrade: websocket{c}Connection: Upgrade{c}{c}"
    
    content = f"🚀 **Host:** `{h}`\n\n**VIP Payload:**\n`{payload}`"
    send_to_channel("VIP PAYLOAD GEN", content, message.from_user)
    bot.send_message(message.chat.id, "✅ Payload ወደ ቻናሉ ተልኳል!", reply_markup=main_menu())

# --- 3. Subdomain Finder Logic ---
def find_subdomains(message):
    domain = message.text.strip().replace("https://", "").replace("http://", "").split("/")[0]
    bot.send_message(message.chat.id, "🔎 በመፈለግ ላይ... ጥቂት ይጠብቁ")
    try:
        res = requests.get(f"https://api.hackertarget.com/hostsearch/?q={domain}").text
        content = f"🎯 **Domain:** `{domain}`\n\n**Subdomains:**\n`{res[:600]}`"
        
        send_to_channel("SUBDOMAIN FINDER", content, message.from_user)
        bot.send_message(message.chat.id, "✅ ተገኝቷል! @Zero_X_Net ላይ ይመልከቱ።", reply_markup=main_menu())
    except:
        bot.send_message(message.chat.id, "❌ ማግኘት አልተቻለም።", reply_markup=main_menu())

# --- 4. CDN Finder Logic ---
def find_cdn(message):
    domain = message.text.strip()
    try:
        cname = socket.gethostbyname_ex(domain)
        content = f"🌐 **Domain:** `{domain}`\n**Alias/CNAME:** `{cname[1]}`"
        send_to_channel("CDN FINDER", content, message.from_user)
        bot.send_message(message.chat.id, "✅ መረጃው ተልኳል!", reply_markup=main_menu())
    except:
        bot.send_message(message.chat.id, "❌ መረጃ ማግኘት አልተቻለም።", reply_markup=main_menu())

# --- 5. Reverse Lookup Logic ---
def reverse_lookup(message):
    target = message.text.strip()
    try:
        ip = socket.gethostbyname(target)
        content = f"🔄 **Target:** `{target}`\n**Resolved IP:** `{ip}`"
        send_to_channel("REVERSE LOOKUP", content, message.from_user)
        bot.send_message(message.chat.id, "✅ ውጤቱ ወደ ቻናሉ ተልኳል!", reply_markup=main_menu())
    except:
        bot.send_message(message.chat.id, "❌ አልተሳካም። በትክክል ያስገቡ።", reply_markup=main_menu())

# --- 6. Contact Owner Logic ---
def send_to_owner(message):
    user_info = f"👤 **From:** {message.from_user.first_name} (@{message.from_user.username})\n🆔 **ID:** `{message.from_user.id}`"
    bot.send_message(OWNER_ID, f"📩 **አዲስ መልዕክት:**\n\n{user_info}\n\n📝 **ይዘት:**\n{message.text}")
    bot.send_message(message.chat.id, "✅ መልዕክትዎ ለባለቤቱ ደርሷል!", reply_markup=main_menu())

# --- ቦቱን ማስነሻ (Main Entry) ---
if __name__ == "__main__":
    print("🚀 ቦቱ በሰላም ስራ ጀምሯል...")
    bot.infinity_polling()
    except: bot.send_message(message.chat.id, "❌ ስህተት! ጎራውን በትክክል ያስገቡ።", reply_markup=main_menu())

def generate_vip_payloads(message):
    h = message.text.strip()
    c = "[crlf]"
    payload = f"GET / HTTP/1.1{c}Host: {h}{c}Upgrade: websocket{c}Connection: Upgrade{c}{c}"
    content = f"🚀 **Host:** `{h}`\n\n**VIP Payload:**\n`{payload}`"
    send_to_channel("VIP PAYLOAD GEN", content, message.from_user)
    bot.send_message(message.chat.id, "✅ Payload ወደ ቻናሉ ተልኳል!", reply_markup=main_menu())

def find_subdomains(message):
    domain = message.text.strip().replace("https://", "").replace("http://", "").split("/")[0]
    bot.send_message(message.chat.id, "🔎 በመፈለግ ላይ...")
    try:
        res = requests.get(f"https://api.hackertarget.com/hostsearch/?q={domain}").text
        content = f"🎯 **Domain:** `{domain}`\n\n**Subdomains:**\n`{res[:600]}`"
        send_to_channel("SUBDOMAIN FINDER", content, message.from_user)
        bot.send_message(message.chat.id, "✅ ተገኝቷል! @Zero_X_Net ላይ ይመልከቱ።", reply_markup=main_menu())
    except: bot.send_message(message.chat.id, "❌ ማግኘት አልተቻለም።", reply_markup=main_menu())

def find_cdn(message):
    domain = message.text.strip()
    try:
        cname = socket.gethostbyname_ex(domain)
        content = f"🌐 **Domain:** `{domain}`\n**Alias/CNAME:** `{cname[1]}`"
        send_to_channel("CDN FINDER", content, message.from_user)
        bot.send_message(message.chat.id, "✅ የ CDN መረጃ ተልኳል!", reply_markup=main_menu())
    except: bot.send_message(message.chat.id, "❌ መረጃ የለም።", reply_markup=main_menu())

def reverse_lookup(message):
    target = message.text.strip()
    try:
        ip = socket.gethostbyname(target)
        content = f"🔄 **Target:** `{target}`\n**IP:** `{ip}`"
        send_to_channel("REVERSE LOOKUP", content, message.from_user)
        bot.send_message(message.chat.id, "✅ ውጤቱ ተልኳል!", reply_markup=main_menu())
    except: bot.send_message(message.chat.id, "❌ አልተሳካም።", reply_markup=main_menu())

def send_to_owner(message):
    user_info = f"👤 **From:** {message.from_user.first_name} (@{message.from_user.username})\n🆔 **ID:** `{message.from_user.id}`"
    bot.send_message(OWNER_ID, f"📩 **አዲስ መልዕክት:**\n\n{user_info}\n\n📝 **ይዘት:**\n{message.text}")
    bot.send_message(message.chat.id, "✅ መልዕክትዎ ለባለቤቱ ደርሷል!", reply_markup=main_menu())

# --- አንድ ጊዜ ብቻ ይነሳ ---
if __name__ == "__main__":
    print("🚀 ቦቱ ስራ ጀምሯል...")
    bot.infinity_polling()
    c = "[crlf]"
    p_text = f"GET / HTTP/1.1{c}Host: {h}{c}Upgrade: websocket{c}{c}"
    content = f"🚀 **Host:** `{h}`\n\n**Payload:**\n`{p_text}`"
    send_to_channel("VIP PAYLOAD GEN", content, message.from_user)
    bot.send_message(message.chat.id, "✅ Payload sent to @Zero_X_Net", reply_markup=main_menu())

# --- 3. Subdomains ---
def find_subdomains(message):
    domain = message.text.strip()
    try:
        res = requests.get(f"https://api.hackertarget.com/hostsearch/?q={domain}").text
        content = f"🎯 **Domain:** `{domain}`\n\n**Results:**\n`{res[:500]}`" # Limit length
        send_to_channel("SUBDOMAIN FINDER", content, message.from_user)
        bot.send_message(message.chat.id, "✅ Subdomains sent to @Zero_X_Net", reply_markup=main_menu())
    except: bot.send_message(message.chat.id, "❌ Error!")

# --- 4. CDN Finder ---
def find_cdn(message):
    domain = message.text.strip()
    try:
        cname = socket.gethostbyname_ex(domain)
        content = f"🌐 **Domain:** `{domain}`\n**CNAME/Alias:** `{cname[1]}`"
        send_to_channel("CDN FINDER", content, message.from_user)
        bot.send_message(message.chat.id, "✅ CDN Info sent to @Zero_X_Net", reply_markup=main_menu())
    except: bot.send_message(message.chat.id, "❌ Error!")

# --- 5. Reverse Lookup ---
def reverse_lookup(message):
    target = message.text.strip()
    try:
        ip = socket.gethostbyname(target)
        content = f"🔄 **Input:** `{target}`\n**Resolved IP:** `{ip}`"
        send_to_channel("REVERSE LOOKUP", content, message.from_user)
        bot.send_message(message.chat.id, "✅ Result sent to @Zero_X_Net", reply_markup=main_menu())
    except: bot.send_message(message.chat.id, "❌ Error!")

print("🚀 ቦቱ በሁለገብ ሁኔታ ስራ ጀምሯል...")
bot.infinity_polling()
    try:
        ip_addr = socket.gethostbyname(domain)
        geo = requests.get(f"http://ip-api.com/json/{ip_addr}?fields=isp,as,country,city").json()
        
        report = f"☬ 𝗠𝗫 🌐 FULL SCAN RESULT ☬\n"
        report += "━━━━━━━━━━━━━━━━━━━━━━\n"
        report += f"🖥️ **Domain:** `{domain}`\n"
        report += f"📍 **IP:** `{ip_addr}`\n"
        report += f"🏙️ **City:** {geo.get('city', 'Unknown')}\n"
        report += f"🏢 **ISP:** {geo.get('isp', 'Unknown')}\n"
        
        open_ports = []
        for port in [80, 443, 8080]:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(0.5)
                if s.connect_ex((ip_addr, port)) == 0: open_ports.append(str(port))
        report += f"🔌 **Ports:** `{', '.join(open_ports) if open_ports else 'None'}`\n"
        
        try:
            res = requests.get(f"http://{domain}", timeout=5)
            report += f"📝 **Status:** `{res.status_code} {res.reason}`\n"
            report += f"☁️ **Server:** {res.headers.get('Server', 'Hidden')}\n"
        except: report += "⚠️ **Web:** Connection Failed\n"
        
        report += "━━━━━━━━━━━━━━━━━━━━━━\n"
        report += f"👤 **Requested by:** @{message.from_user.username}\n"

        bot.send_message(CHANNEL_USERNAME, report, parse_mode='Markdown')
        bot.send_message(chat_id, "✅ Scanning finished! Check @Zero_X_Net", reply_markup=main_menu())
    except Exception as e:
        bot.send_message(chat_id, f"❌ Error: {e}", reply_markup=main_menu())

# --- 2. 🚀 VIP Payload Logic ---
def generate_vip_payloads(message):
    h = message.text.strip()
    c = "[crlf]"
    ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    
    payloads = {
        "💎 Cloudflare Trace + WS": f"GET /cdn-cgi/trace HTTP/1.1{c}Host: {c}{c}GET-RAY / HTTP/1.1{c}Host: {h}{c}Connection: Upgrade{c}User-Agent: {ua}{c}Upgrade: websocket{c}{c}",
        "🔥 Pure WebSocket": f"GET / HTTP/1.1{c}Host: {h}{c}Upgrade: websocket{c}Connection: Upgrade{c}{c}",
        "⚡ Front Query": f"GET http://{h}/ HTTP/1.1{c}Host: {h}{c}Connection: Keep-Alive{c}{c}"
    }
    
    res = f"💎 **VIP Payloads for:** `{h}`\n⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
    for name, p in payloads.items():
        res += f"{name}\n`{p}`\n\n"
    bot.send_message(message.chat.id, res, parse_mode="Markdown", reply_markup=main_menu())

# --- 3. 🔍 Subdomain Finder Logic (የተስተካከለ) ---
def find_subdomains(message):
    domain = message.text.strip().replace("https://", "").replace("http://", "").split("/")[0]
    bot.send_message(message.chat.id, "🔎 Subdomains በመፈለግ ላይ... ጥቂት ሰከንዶች ይጠብቁ።")
    
    try:
        # በ hackertarget API በመጠቀም (ይበልጥ ፈጣን ነው)
        url = f"https://api.hackertarget.com/hostsearch/?q={domain}"
        response = requests.get(url, timeout=15)
        
        if response.status_code == 200 and "error" not in response.text.lower():
            # ውጤቱን ማጽዳት (IPዎቹን አጥፍቶ ስሞቹን ብቻ መውሰድ)
            lines = response.text.split("\n")
            subdomains = [line.split(",")[0] for line in lines if line]
            
            if subdomains:
                formatted_subs = "\n".join(subdomains[:25]) # እስከ 25 ውጤት
                bot.send_message(message.chat.id, f"✅ **የተገኙ Subdomains ({domain}):**\n\n`{formatted_subs}`", parse_mode="Markdown", reply_markup=main_menu())
            else:
                bot.send_message(message.chat.id, "❌ ምንም Subdomain አልተገኘም።", reply_markup=main_menu())
        else:
            bot.send_message(message.chat.id, "⚠️ መረጃውን ማግኘት አልተቻለም። ጎራው ትክክል መሆኑን ያረጋግጡ።", reply_markup=main_menu())
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ ስህተት: {str(e)}", reply_markup=main_menu())

# --- 4. 🌐 CDN Finder Logic ---
def find_cdn(message):
    domain = message.text.strip().replace("https://", "").replace("http://", "").split("/")[0]
    try:
        cname_info = socket.gethostbyname_ex(domain)
        cdn_providers = {'cloudflare': 'Cloudflare', 'cloudfront': 'Amazon CloudFront', 'akamai': 'Akamai', 'fastly': 'Fastly'}
        found = False
        for alias in cname_info[1]:
            for key, name in cdn_providers.items():
                if key in alias.lower():
                    bot.send_message(message.chat.id, f"✅ **CDN Detected:** {name}\n🔗 Host: `{alias}`", parse_mode="Markdown", reply_markup=main_menu())
                    found = True; break
        if not found: bot.send_message(message.chat.id, "ℹ️ No known CDN detected for this host.", reply_markup=main_menu())
    except: bot.send_message(message.chat.id, "❌ Error looking up CDN.", reply_markup=main_menu())

# --- 5. 🔄 Reverse Lookup Logic ---
def reverse_lookup(message):
    target = message.text.strip()
    try:
        if target.replace('.', '').isdigit():
            res = socket.gethostbyaddr(target)[0]
            bot.send_message(message.chat.id, f"✅ **Hostname:** `{res}`", parse_mode="Markdown", reply_markup=main_menu())
        else:
            res = socket.gethostbyname(target)
            bot.send_message(message.chat.id, f"✅ **IP Address:** `{res}`", parse_mode="Markdown", reply_markup=main_menu())
    except: bot.send_message(message.chat.id, "❌ Invalid input.", reply_markup=main_menu())

# --- 6. 👨‍💻 Contact Owner Logic ---
def send_to_owner(message):
    user_info = f"👤 **From:** {message.from_user.first_name} (@{message.from_user.username})\n🆔 **ID:** `{message.from_user.id}`"
    bot.send_message(OWNER_ID, f"📩 **New Message:**\n\n{user_info}\n\n📝 **Content:**\n{message.text}", parse_mode="Markdown")
    bot.send_message(message.chat.id, "✅ መልዕክትዎ ለባለቤቱ ደርሷል!", reply_markup=main_menu())

# --- Start Polling ---
print("🚀 MX Master Bot is Online...")
bot.infinity_polling()
bot.infinity_polling()        bot.send_message(chat_id, "✅ scanning finished see on channel the result")

    except Exception as e:
        bot.send_message(chat_id, f"❌ error on longjs codes: {e}")

# 'About' Section
@bot.message_handler(func=lambda m: m.text == "ℹ️ About me")
def about_dev(message):
    bot.send_message(message.chat.id, "☬ 𝗠𝗫 𝘴𝘤𝘢𝘯𝘯𝘦𝘳 \nDev: @Zero_X_Net\n𝘥𝘦𝘷𝘦𝘭𝘰𝘱𝘦𝘥 𝘣𝘺 @officialcoders for any work dm 🙏.")

print("✅ ቦቱ ስራ ጀምሯል ጀለሴ...")
bot.infinity_polling()    
    try:
        ip_addr = socket.gethostbyname(domain)
        geo = requests.get(f"http://ip-api.com/json/{ip_addr}?fields=isp,as,country,city").json()
        
        report = f"☬ 𝗠𝗫 🌐 FULL SCAN RESULT ☬\n"
        report += "━━━━━━━━━━━━━━━━━━━━━━\n"
        report += f"🖥️ **Domain:** `{domain}`\n"
        report += f"📍 **IP:** `{ip_addr}`\n"
        report += f"🏙️ **City:** {geo.get('city', 'Unknown')}\n"
        report += f"🏢 **ISP:** {geo.get('isp', 'Unknown')}\n"
        
        # Open Ports Check
        open_ports = []
        for port in [80, 443, 8080]:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(0.5)
                if s.connect_ex((ip_addr, port)) == 0: open_ports.append(str(port))
        report += f"🔌 **Ports:** `{', '.join(open_ports) if open_ports else 'None'}`\n"
        
        # Web Server Status
        try:
            res = requests.get(f"http://{domain}", timeout=5)
            report += f"📝 **Status:** `{res.status_code} {res.reason}`\n"
            report += f"☁️ **Server:** {res.headers.get('Server', 'Hidden')}\n"
        except: report += "⚠️ **Web:** Connection Failed\n"
        
        report += "━━━━━━━━━━━━━━━━━━━━━━\n"
        report += f"👤 **Requested by:** @{message.from_user.username}\n"

        bot.send_message(CHANNEL_USERNAME, report, parse_mode='Markdown')
        bot.send_message(chat_id, "✅ Scanning finished! Check the channel for results.", reply_markup=main_menu())

    except Exception as e:
        bot.send_message(chat_id, f"❌ Error: {e}", reply_markup=main_menu())

# --- 2. 🚀 VIP Payload Logic ---
def generate_vip_payloads(message):
    h = message.text.strip()
    c = "[crlf]"
    ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    
    payloads = {
        "💎 Cloudflare Trace + WS": f"GET /cdn-cgi/trace HTTP/1.1{c}Host: {c}{c}GET-RAY / HTTP/1.1{c}Host: {h}{c}Connection: Upgrade{c}User-Agent: {ua}{c}Upgrade: websocket{c}{c}",
        "🔥 Pure WebSocket": f"GET / HTTP/1.1{c}Host: {h}{c}Upgrade: websocket{c}Connection: Upgrade{c}{c}",
        "⚡ Front Query": f"GET http://{h}/ HTTP/1.1{c}Host: {h}{c}Connection: Keep-Alive{c}{c}"
    }
    
    res = f"💎 **VIP Payloads for:** `{h}`\n⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
    for name, p in payloads.items():
        res += f"{name}\n`{p}`\n\n"
    
    bot.send_message(message.chat.id, res, parse_mode="Markdown", reply_markup=main_menu())

# --- 3. 🔍 Subdomain Finder Logic ---
def find_subdomains(message):
    domain = message.text.strip()
    bot.send_message(message.chat.id, "🔎 Searching subdomains... please wait.")
    try:
        url = f"https://crt.sh/?q={domain}&output=json"
        data = requests.get(url, timeout=15).json()
        subs = "\n".join(set([item['name_value'] for item in data[:15]]))
        bot.send_message(message.chat.id, f"✅ **Subdomains Found:**\n\n`{subs}`", parse_mode="Markdown", reply_markup=main_menu())
    except:
        bot.send_message(message.chat.id, "❌ No subdomains found or service down.", reply_markup=main_menu())

# --- 4. 🌐 CDN Finder Logic ---
def find_cdn(message):
    domain = message.text.strip()
    try:
        # Check CNAME
        cname_info = socket.gethostbyname_ex(domain)
        cdn_providers = {'cloudflare': 'Cloudflare', 'cloudfront': 'Amazon CloudFront', 'akamai': 'Akamai', 'fastly': 'Fastly'}
        found = False
        for alias in cname_info[1]:
            for key, name in cdn_providers.items():
                if key in alias.lower():
                    bot.send_message(message.chat.id, f"✅ **CDN:** {name}\n🔗 Host: `{alias}`", parse_mode="Markdown", reply_markup=main_menu())
                    found = True; break
        if not found: bot.send_message(message.chat.id, "ℹ️ No known CDN detected.", reply_markup=main_menu())
    except: bot.send_message(message.chat.id, "❌ Error looking up CDN.", reply_markup=main_menu())

# --- 5. 🔄 Reverse Lookup Logic ---
def reverse_lookup(message):
    target = message.text.strip()
    try:
        if target.replace('.', '').isdigit():
            res = socket.gethostbyaddr(target)[0]
            bot.send_message(message.chat.id, f"✅ **Hostname:** `{res}`", parse_mode="Markdown", reply_markup=main_menu())
        else:
            res = socket.gethostbyname(target)
            bot.send_message(message.chat.id, f"✅ **IP Address:** `{res}`", parse_mode="Markdown", reply_markup=main_menu())
    except: bot.send_message(message.chat.id, "❌ Invalid IP or Domain.", reply_markup=main_menu())

# --- 6. 👨‍💻 Contact Owner Logic ---
def send_to_owner(message):
    user_info = f"👤 **From:** {message.from_user.first_name} (@{message.from_user.username})\n🆔 **ID:** `{message.from_user.id}`"
    bot.send_message(OWNER_ID, f"📩 **New Feedback:**\n\n{user_info}\n\n📝 **Message:**\n{message.text}", parse_mode="Markdown")
    bot.send_message(message.chat.id, "✅ Your message has been sent to the owner!", reply_markup=main_menu())

# --- Start Polling ---
print("🚀 MX Master Bot is Online...")
bot.infinity_polling()
