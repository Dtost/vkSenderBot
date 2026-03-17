import vk_api
import time
import random
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
import config

vk_session = vk_api.VkApi(token=config.TOKEN)
vk = vk_session.get_api()

longpoll = VkBotLongPoll(vk_session, vk.groups.getById()[0]['id'])


def send(user_id, text):
    try:
        vk.messages.send(
            user_id=user_id,
            message=text,
            random_id=random.randint(1, 2**31)
        )
    except Exception as e:
        print("Ошибка:", e)


def get_users():
    users = []
    offset = 0
    count = 200

    while True:
        data = vk.messages.getConversations(
            offset=offset,
            count=count
        )

        items = data["items"]

        if not items:
            break

        for item in items:
            peer = item["conversation"]["peer"]

            if peer["type"] == "user":
                users.append(peer["id"])

        offset += count

    return list(set(users))


def save_users(users):
    with open("users.txt", "w") as f:
        for u in users:
            f.write(str(u) + "\n")


def load_users():
    try:
        with open("users.txt") as f:
            return [int(x.strip()) for x in f]
    except:
        return []


def mailing(text):
    users = load_users()

    print("Рассылка:", len(users))

    success = 0
    fail = 0

    for user in users:

        try:
            send(user, text)
            success += 1
        except:
            fail += 1

        time.sleep(config.DELAY)

    print("Успешно:", success)
    print("Ошибка:", fail)


def update_users():

    users = get_users()

    save_users(users)

    print("База обновлена:", len(users))


print("Бот запущен")


for event in longpoll.listen():

    if event.type == VkBotEventType.MESSAGE_NEW:

        msg = event.object["message"]

        user_id = msg["from_id"]
        text = msg["text"]

        if user_id != config.ADMIN_ID:
            continue


        if text.startswith("/mail"):

            message = text.replace("/mail ", "")

            send(user_id, "Начинаю рассылку")

            mailing(message)

            send(user_id, "Рассылка завершена")


        elif text == "/update":

            send(user_id, "Обновляю базу пользователей")

            update_users()

            send(user_id, "Готово")


        elif text == "/stats":

            users = load_users()

            send(user_id, f"Пользователей в базе: {len(users)}")


        elif text == "/help":

            help_text = """
Команды:

/mail ТЕКСТ — сделать рассылку
/update — обновить базу пользователей
/stats — статистика
"""

            send(user_id, help_text)