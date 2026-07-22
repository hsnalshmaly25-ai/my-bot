
import telebot
import yt_dlp
import os

API_TOKEN = '8905285460:AAHQ8lj2QXu5iOFnWN9EXJhFeCxHpPtvr18'
bot = telebot.TeleBot(API_TOKEN)

# 📢 تم وضع معرف قناتك "متاهات العقل والقلب" هنا بشكل صحيح جاهز
CHANNEL_USERNAME = '@Mind_Heart_1'

def check_sub(user_id):
    try:
        member = bot.get_chat_member(CHANNEL_USERNAME, user_id)
        if member.status in ['member', 'administrator', 'creator']:
            return True
        return False
    except Exception:
        # يمرر العضو مؤقتاً لو لم يتم رفع البوت مديراً بالقناة بعد
        return True

@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_id = message.from_user.id
    if not check_sub(user_id):
        bot.reply_to(message, f"❌ عذراً عزيزي، يجب عليك الاشتراك في قناة (مَتَاهَاتُ العَقْلِ وَالقَلْبِ) أولاً لاستخدام البوت! 🧠🫀🖤\n\n📢 اشترك في القناة هنا: {CHANNEL_USERNAME}\n\nبعد الاشتراك، أرسل أمر /start مجدداً لتفعيل البوت. 🚀")
        return
        
    bot.reply_to(message, "أهلاً بك في بوت التحميل الذكي المطور الخاص بالقناة! 🚀\nأرسل لي أي رابط فيديو (تيك توك، إنستغرام، يوتيوب، فيسبوك) وسأقوم بتحميله لك فوراً بدون علامة مائية.")

@bot.message_handler(func=lambda message: message.text.startswith(('http://', 'https://')))
def download_video(message):
    user_id = message.from_user.id
    if not check_sub(user_id):
        bot.reply_to(message, f"❌ عذراً، لا يمكنك تحميل الفيديوهات قبل الاشتراك في قناة (مَتَاهَاتُ العَقْلِ وَالقَلْبِ)! 🧠🫀🖤\n\n📢 اشترك هنا أولاً: {CHANNEL_USERNAME}\n\nثم عد وأرسل الرابط مجدداً.")
        return

    url = message.text
    status_msg = bot.reply_to(message, "⏳ جاري جلب الفيديو ومعالجته، يرجى الانتظار...")
    
    ydl_opts = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': 'downloaded_video.%(ext)s',
        'no_warnings': True,
        'quiet': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            
        bot.delete_message(message.chat.id, status_msg.message_id)
        with open(filename, 'rb') as video:
            bot.send_video(message.chat.id, video, caption="✨ تم التحميل بنجاح بدون علامة مائية بواسطة بوت القناة!")
            
        os.remove(filename)
        
    except Exception as e:
        bot.delete_message(message.chat.id, status_msg.message_id)
        bot.reply_to(message, "❌ عذراً، تعذر تحميل هذا الرابط. تأكد أن الحساب ليس خاصاً أو أن الرابط صحيح.")

print("⚡ بوت القناة الذكي يعمل الآن بنجاح مع ميزة الاشتراك الإجباري...")
bot.infinity_polling()

