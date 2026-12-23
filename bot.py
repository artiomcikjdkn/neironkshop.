
import os
import time
import requests

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID")

if not TOKEN:
    raise RuntimeError("BOT_TOKEN is missing")

API = f"https://api.telegram.org/bot{TOKEN}/"

products = {
    "spotify": ("🎵 Spotify Premium", "Цена уточняется"),
    "netflix": ("🎬 Netflix", "Цена уточняется"),
    "ai": ("🤖 AI подписки", "Цена уточняется"),
}

def send(chat_id, text, keyboard=None):
    data = {"chat_id": chat_id, "text": text}
    if keyboard:
        data["reply_markup"] = {"inline_keyboard": keyboard}
    requests.post(API + "sendMessage", json=data, timeout=20)

def menu():
    return [
        [{"text": "🛍 Каталог", "callback_data": "catalog"}],
        [{"text": "📦 Мои покупки", "callback_data": "orders"}],
        [{"text": "👨‍💻 Поддержка", "callback_data": "support"}]
    ]

offset = 0

while True:
    try:
        updates = requests.get(
            API + "getUpdates",
            params={"offset": offset, "timeout": 30},
            timeout=35
        ).json()

        for update in updates.get("result", []):
            offset = update["update_id"] + 1

            if "message" in update:
                msg = update["message"]
                chat_id = msg["chat"]["id"]

                if msg.get("text") == "/start":
                    send(
                        chat_id,
                        "🖤 NEIRONKSHOP\n\nДобро пожаловать в наш магазин!",
                        menu()
                    )

            if "callback_query" in update:
                q = update["callback_query"]
                chat_id = q["message"]["chat"]["id"]
                action = q["data"]

                requests.post(API + "answerCallbackQuery",
                              json={"callback_query_id": q["id"]})

                if action == "catalog":
                    keyboard = [
                        [{"text": p[0], "callback_data": key}]
                        for key, p in products.items()
                    ]
                    send(chat_id, "🛍 Наш каталог:", keyboard)

                elif action in products:
                    name, price = products[action]
                    send(
                        chat_id,
                        f"{name}\nЦена: {price}\n\nДля заказа напишите в поддержку."
                    )

                elif action == "orders":
                    send(chat_id, "📦 Ваши покупки появятся здесь.")

                elif action == "support":
                    send(chat_id, "👨‍💻 Напишите администратору магазина.")

    except Exception as e:
        print("Error:", e)
        time.sleep(5)
