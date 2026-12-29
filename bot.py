# -*- coding: utf-8 -*-
"""
گیم مستر — بات بازی بله (Bale)
چند بازی در یک بات + مینی‌اپ
اجرا:  python bot.py
توکن را در فایل .env بگذار:  BOT_TOKEN=xxxx
"""
import json
import os
import random
import time

import requests

# ---------- توکن ----------
def load_token():
    tok = os.environ.get("BOT_TOKEN")
    if tok:
        return tok.strip()
    if os.path.exists(".env"):
        with open(".env", encoding="utf-8") as f:
            for line in f:
                if line.strip().startswith("BOT_TOKEN="):
                    return line.split("=", 1)[1].strip()
    raise SystemExit("توکن پیدا نشد! فایل .env بساز و داخلش بنویس: BOT_TOKEN=توکن‌بات")

TOKEN = load_token()
BASE = "https://tapi.bale.ai/bot{}/".format(TOKEN)

MINIAPP_URL = "https://amirbaszadh2-cell.github.io/Bale-Game-Bot/"

# ---------- ذخیره امتیاز ----------
DATA_FILE = "data.json"

def load_data():
    try:
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_data(d):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)

DATA = load_data()

def user(uid, name=""):
    return DATA.setdefault(str(uid), {"name": name, "coin": 0, "diamond": 0})

def add_prize(uid, coin=0, diamond=0):
    u = user(uid)
    u["coin"] += coin
    u["diamond"] += diamond
    save_data(DATA)

def fa(n):
    return str(n).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))

# ---------- API بله ----------
def api(method, **params):
    try:
        r = requests.post(BASE + method, json=params, timeout=45)
        return r.json()
    except Exception as e:
        print("API error:", method, e)
        return {}

def send(chat_id, text, kb=None):
    params = {"chat_id": chat_id, "text": text}
    if kb:
        params["reply_markup"] = {"inline_keyboard": kb}
    return api("sendMessage", **params)

def edit(chat_id, message_id, text, kb=None):
    params = {"chat_id": chat_id, "message_id": message_id, "text": text}
    if kb:
        params["reply_markup"] = {"inline_keyboard": kb}
    return api("editMessageText", **params)

def answer_cb(cb_id, text=None):
    p = {"callback_query_id": cb_id}
    if text:
        p["text"] = text
    return api("answerCallbackQuery", **p)

def main_menu():
    return [
        [{"text": "✊ سنگ کاغذ قیچی", "callback_data": "rps"}],
        [{"text": "🔢 حدس عدد", "callback_data": "guess"}],
        [{"text": "🎲 تاس شانس", "callback_data": "dice"}],
        [{"text": "🧠 کوییز دانش", "callback_data": "quiz"}],
        [{"text": "🏆 پروفایل من", "callback_data": "profile"}],
        [{"text": "🎮 مینی‌اپ گیم مستر", "web_app": {"url": MINIAPP_URL}}],
    ]

# ---------- کوییز ----------
QUIZ = [
    {"q": "بزرگ‌ترین سیاره منظومه شمسی کدام است؟", "o": ["زمین", "مشتری", "مریخ", "زحل"], "a": 1},
    {"q": "سرعت نور تقریبا چند کیلومتر بر ثانیه است؟", "o": ["۳۰۰", "۳۰۰۰", "۳۰۰۰۰", "۳۰۰۰۰۰"], "a": 3},
    {"q": "کدام عنصر با نماد O شناخته می‌شود؟", "o": ["طلا", "اکسیژن", "نقره", "آهن"], "a": 1},
    {"q": "پایتخت ژاپن کدام شهر است؟", "o": ["اوساکا", "کیوتو", "توکیو", "ناگویا"], "a": 2},
    {"q": "مغز انسان چند درصد از بدن انرژی مصرف می‌کند؟", "o": ["حدود ۲۰٪", "حدود ۵٪", "حدود ۵۰٪", "حدود ۸۰٪"], "a": 0},
]

# ---------- وضعیت بازی‌ها ----------
GUESS = {}  # chat_id -> {"target": n, "tries": t}

def start_rps(chat_id):
    send(chat_id, "✊ سنگ کاغذ قیچی!\nیکی را انتخاب کن:", [
        [{"text": "🪨 سنگ", "callback_data": "rps_p:0"},
         {"text": "📄 کاغذ", "callback_data": "rps_p:1"},
         {"text": "✂️ قیچی", "callback_data": "rps_p:2"}],
    ])

def play_rps(chat_id, message_id, uid, pick):
    names = ["🪨 سنگ", "📄 کاغذ", "✂️ قیچی"]
    bot_pick = random.randrange(3)
    if pick == bot_pick:
        res, prize = "مساوی شد! 🤝", "این دست سکه‌ای نداشت"
    elif (pick - bot_pick) % 3 == 1:
        add_prize(uid, coin=5)
        res, prize = "بردی! 🎉", "+۵ سکه گرفتی"
    else:
        res, prize = "باختی! 😅", "دوباره تلاش کن"
    edit(chat_id, message_id,
         "تو: {}\nمن: {}\n\n{}\n{}".format(names[pick], names[bot_pick], res, prize),
         [[{"text": "🔄 دست جدید", "callback_data": "rps"}],
          [{"text": "🏠 منوی اصلی", "callback_data": "menu"}]])

def start_guess(chat_id):
    target = random.randint(1, 100)
    GUESS[str(chat_id)] = {"target": target, "tries": 0}
    send(chat_id, "🔢 یک عدد بین ۱ تا ۱۰۰ در ذهن دارم!\nحدست را بنویس (عدد را تایپ کن):")

def play_guess(chat_id, uid, text):
    g = GUESS.get(str(chat_id))
    if not g:
        return False
    try:
        n = int(text.strip().translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")))
    except ValueError:
        send(chat_id, "لطفا فقط یک عدد بفرست 🙂")
        return True
    g["tries"] += 1
    if n < g["target"]:
        send(chat_id, "برو بالاتر ⬆️")
    elif n > g["target"]:
        send(chat_id, "بیا پایین‌تر ⬇️")
    else:
        prize = max(10 - g["tries"], 2)
        add_prize(uid, coin=prize)
        del GUESS[str(chat_id)]
        send(chat_id, "درست بود! 🎉 عدد {} بود و در {} تلاش پیدایش کردی.\n+{} سکه گرفتی!\n\n🎮 بازی جدید: /guess".format(fa(g["target"]), fa(g["tries"]), fa(prize)))
    return True

def play_dice(chat_id, message_id, uid):
    d = random.randint(1, 6)
    if d == 6:
        add_prize(uid, coin=10, diamond=1)
        msg = "🎲 تاس: {}\nشش آوردی! 🎉 +۱۰ سکه و +۱ الماس".format(fa(d))
    elif d >= 4:
        add_prize(uid, coin=3)
        msg = "🎲 تاس: {}\nخوب بود! +۳ سکه".format(fa(d))
    else:
        msg = "🎲 تاس: {}\nاین دست نصیبت نشد، دوباره بنداز!".format(fa(d))
    edit(chat_id, message_id, msg,
         [[{"text": "🎲 تاس دیگر", "callback_data": "dice"}],
          [{"text": "🏠 منوی اصلی", "callback_data": "menu"}]])

def start_quiz(chat_id, uid):
    q = random.choice(QUIZ)
    qid = QUIZ.index(q)
    kb = [[{"text": o, "callback_data": "quiz_a:{}:{}".format(qid, i)}] for i, o in enumerate(q["o"])]
    kb.append([{"text": "🏠 منوی اصلی", "callback_data": "menu"}])
    send(chat_id, "🧠 " + q["q"], kb)

def quiz_answer(chat_id, message_id, uid, qid, opt):
    q = QUIZ[qid]
    if opt == q["a"]:
        add_prize(uid, coin=7)
        msg = "✅ درست بود! +۷ سکه\nپاسخ: " + q["o"][q["a"]]
    else:
        msg = "❌ اشتباه بود!\nپاسخ درست: " + q["o"][q["a"]]
    edit(chat_id, message_id, msg,
         [[{"text": "🧠 سوال جدید", "callback_data": "quiz"}],
          [{"text": "🏠 منوی اصلی", "callback_data": "menu"}]])

def show_profile(chat_id, message_id, uid):
    u = user(uid)
    edit(chat_id, message_id,
         "🏆 پروفایل {}\n\n🪙 سکه: {}\n💎 الماس: {}\n\nهر برد سکه دارد، تاسِ شش الماس!".format(u["name"] or "بازیکن", fa(u["coin"]), fa(u["diamond"])),
         [[{"text": "🏠 منوی اصلی", "callback_data": "menu"}]])

def handle_update(upd):
    msg = upd.get("message") or upd.get("channel_post")
    cb = upd.get("callback_query")
    if cb:
        chat_id = cb["message"]["chat"]["id"]
        message_id = cb["message"]["message_id"]
        uid = cb["from"]["id"]
        name = cb["from"].get("first_name", "")
        user(uid, name)
        data = cb.get("data", "")
        answer_cb(cb["id"])
        if data == "menu":
            edit(chat_id, message_id, "🎮 منوی گیم مستر:", main_menu())
        elif data == "rps":
            start_rps(chat_id)
        elif data.startswith("rps_p:"):
            play_rps(chat_id, message_id, uid, int(data.split(":")[1]))
        elif data == "guess":
            start_guess(chat_id)
        elif data == "dice":
            play_dice(chat_id, message_id, uid)
        elif data == "quiz":
            start_quiz(chat_id, uid)
        elif data.startswith("quiz_a:"):
            _, qid, opt = data.split(":")
            quiz_answer(chat_id, message_id, uid, int(qid), int(opt))
        elif data == "profile":
            show_profile(chat_id, message_id, uid)
        return
    if msg and msg.get("text"):
        chat_id = msg["chat"]["id"]
        uid = msg["from"]["id"]
        name = msg["from"].get("first_name", "")
        user(uid, name)
        text = msg["text"].strip()
        if text in ("/start", "/menu", "شروع", "منو"):
            send(chat_id,
                 "🎮 سلام {}! به گیم مستر خوش آمدی!\n\nچند بازی در یک بات، با سکه و الماس. یکی را انتخاب کن:".format(name),
                 main_menu())
        elif text in ("/guess", "حدس عدد"):
            start_guess(chat_id)
        elif text in ("/profile", "پروفایل"):
            u = user(uid)
            send(chat_id, "🏆 پروفایل {}\n🪙 سکه: {}\n💎 الماس: {}".format(name or "بازیکن", fa(u["coin"]), fa(u["diamond"])))
        elif text in ("/help", "راهنما"):
            send(chat_id, "راهنمای گیم مستر:\n/menu — منوی بازی‌ها\n/guess — حدس عدد\n/profile — پروفایل و امتیازها\n\nبرد = سکه 🪙، تاس شش = الماس 💎")
        else:
            if not play_guess(chat_id, uid, text):
                send(chat_id, "برای شروع /start را بزن 🎮")

def main():
    print("گیم مستر روشن شد ✅")
    offset = 0
    while True:
        res = api("getUpdates", offset=offset, timeout=30)
        for upd in res.get("result", []):
            offset = upd["update_id"] + 1
            try:
                handle_update(upd)
            except Exception as e:
                print("handle error:", e)

if __name__ == "__main__":
    main()
