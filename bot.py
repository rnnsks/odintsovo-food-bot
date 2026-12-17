import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery

from config import BOT_TOKEN

from keyboards import (
    main_keyboard,
    profile_keyboard,
    recommendation_keyboard,
    favorites_keyboard
)

from llm.dialog import process_dialog
from llm.memory import clear_history
from llm.error_handler import get_error_message

from expert.catalog import load_restaurants

from storage.profile import (
    save_profile,
    format_profile
)

from storage.users import delete_user

from storage.favorites import (
    add_favorite,
    remove_favorite,
    get_favorites
)

from storage.feedback import (
    save_feedback,
    delete_user_feedback,
    get_feedback_stats
)


bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

user_locks = {}


def get_user_lock(user_id):

    return user_locks.setdefault(
        user_id,
        asyncio.Lock()
    )


# Главное меню
@dp.message(CommandStart())
async def start_handler(message: Message):

    count = len(load_restaurants())

    await message.answer(
        "Привет! 👋\n\n"
        "Я — Куда пойти? | Одинцово.\n\n"
        "Твой персональный помощник "
        "по выбору заведений.\n\n"
        f"В моём каталоге {count} заведений!\n\n"
        "Помогу найти подходящее место "
        "с учётом твоих предпочтений.\n\n"
        "Чем займёмся сегодня?",
        reply_markup=main_keyboard
    )


# Начало подбора
@dp.message(F.text == "🔎 Подобрать заведение")
async def search_handler(message: Message):

    user_id = message.from_user.id

    async with get_user_lock(user_id):

        clear_history(user_id)

        await message.answer(
            "Давай найдём подходящее место! 🍽\n\n"
            "Расскажи, чего тебе хочется сегодня?\n\n"
            "Например, позавтракать, сходить "
            "на свидание или поужинать с друзьями.",
            reply_markup=main_keyboard
        )


# Новый поиск
@dp.message(Command("reset"))
@dp.message(F.text == "🔄 Новый поиск")
async def reset_handler(message: Message):

    user_id = message.from_user.id

    async with get_user_lock(user_id):

        clear_history(user_id)

        await message.answer(
            "🔄 Начинаем новый поиск!\n\n"
            "История текущего разговора очищена.\n"
            "Сохранённый профиль не изменился.\n\n"
            "Расскажи, какое место ты ищешь?",
            reply_markup=main_keyboard
        )


# Персональный профиль
@dp.message(F.text == "❤️ Мои предпочтения")
async def preferences_handler(message: Message):

    user_id = message.from_user.id

    await message.answer(
        format_profile(user_id)
        + "\n\nНажми «Сохранить предпочтения», "
        "чтобы сохранить пожелания из текущего "
        "разговора для будущих поисков.",
        reply_markup=profile_keyboard
    )


# Сохранение предпочтений
@dp.message(F.text == "💾 Сохранить предпочтения")
async def save_profile_handler(message: Message):

    user_id = message.from_user.id

    async with get_user_lock(user_id):

        try:

            await bot.send_chat_action(
                chat_id=message.chat.id,
                action="typing"
            )

            profile = await asyncio.to_thread(
                save_profile,
                user_id
            )

            if profile is None:

                await message.answer(
                    "Пока нечего сохранять.\n\n"
                    "Сначала расскажи о своих "
                    "предпочтениях."
                )

                return

            await message.answer(
                "✅ Предпочтения сохранены!\n\n"
                + format_profile(user_id),
                reply_markup=profile_keyboard
            )

        except Exception as error:

            logging.exception(
                "Ошибка сохранения профиля"
            )

            await message.answer(
                get_error_message(error)
            )


# Удаление персональных данных
@dp.message(F.text == "🗑 Удалить профиль")
async def delete_profile_handler(message: Message):

    user_id = message.from_user.id

    async with get_user_lock(user_id):

        try:

            delete_user(user_id)
            delete_user_feedback(user_id)
            clear_history(user_id)

            await message.answer(
                "🗑 Профиль, избранное, оценки "
                "и память текущего диалога удалены "
                "из хранилища нашего бота.",
                reply_markup=main_keyboard
            )

        except Exception:

            logging.exception(
                "Ошибка удаления профиля"
            )

            await message.answer(
                "Не удалось полностью удалить профиль."
            )


# Главное меню
@dp.message(F.text == "⬅️ Главное меню")
async def menu_handler(message: Message):

    await message.answer(
        "Главное меню. Чем займёмся?",
        reply_markup=main_keyboard
    )


# Формирование списка избранного
async def show_favorites(message, user_id):

    restaurants = get_favorites(user_id)

    if not restaurants:

        await message.answer(
            "⭐ Твой список избранного пока пуст.\n\n"
            "Добавляй понравившиеся заведения "
            "из рекомендаций!"
        )

        return

    for start in range(0, len(restaurants), 10):

        group = restaurants[start:start + 10]

        lines = [
            "⭐ Твои избранные заведения:\n"
        ]

        for i, restaurant in enumerate(
            group,
            start + 1
        ):

            lines.append(
                f"{i}. {restaurant['name']}\n"
                f"⭐ Рейтинг: {restaurant['rating']}\n"
                f"💰 {restaurant['price_raw'] or 'Цена не указана'}\n"
                f"📍 {restaurant['address'] or 'Адрес не указан'}\n"
            )

        lines.append(
            "Нажми ❌, чтобы удалить заведение."
        )

        await message.answer(
            "\n".join(lines),
            reply_markup=favorites_keyboard(group)
        )


# Просмотр избранного
@dp.message(F.text == "⭐ Избранное")
async def favorites_handler(message: Message):

    await show_favorites(
        message,
        message.from_user.id
    )


# Добавление в избранное
@dp.callback_query(F.data.startswith("fav_add:"))
async def add_favorite_handler(callback: CallbackQuery):

    user_id = callback.from_user.id

    async with get_user_lock(user_id):

        try:

            restaurant_id = int(
                callback.data.split(":", 1)[1]
            )

            added = add_favorite(
                user_id,
                restaurant_id
            )

            if added:

                await callback.answer(
                    "⭐ Заведение добавлено!",
                    show_alert=True
                )

            else:

                await callback.answer(
                    "Уже в избранном или не найдено.",
                    show_alert=True
                )

        except Exception:

            logging.exception(
                "Ошибка добавления в избранное"
            )

            await callback.answer(
                "Не удалось добавить заведение.",
                show_alert=True
            )


# Удаление из избранного
@dp.callback_query(F.data.startswith("fav_remove:"))
async def remove_favorite_handler(callback: CallbackQuery):

    user_id = callback.from_user.id

    async with get_user_lock(user_id):

        try:

            restaurant_id = int(
                callback.data.split(":", 1)[1]
            )

            removed = remove_favorite(
                user_id,
                restaurant_id
            )

        except Exception:

            logging.exception(
                "Ошибка удаления из избранного"
            )

            await callback.answer(
                "Не удалось удалить заведение.",
                show_alert=True
            )

            return

        if removed:

            await callback.answer(
                "Заведение удалено!",
                show_alert=True
            )

        else:

            await callback.answer(
                "Заведения уже нет в избранном.",
                show_alert=True
            )

        if isinstance(callback.message, Message):

            try:

                await callback.message.edit_text(
                    "⭐ Список избранного обновлён."
                )

                await show_favorites(
                    callback.message,
                    user_id
                )

            except Exception:

                logging.exception(
                    "Ошибка обновления списка"
                )


# Оценка рекомендаций
@dp.callback_query(F.data.startswith("feedback:"))
async def feedback_handler(callback: CallbackQuery):

    user_id = callback.from_user.id

    async with get_user_lock(user_id):

        try:

            if not isinstance(callback.message, Message):

                await callback.answer(
                    "Подборка недоступна.",
                    show_alert=True
                )

                return

            _, rating, ids = callback.data.split(
                ":",
                2
            )

            restaurant_ids = [
                int(value)
                for value in ids.split(",")
                if value
            ]

            catalog_ids = {
                restaurant["id"]
                for restaurant in load_restaurants()
            }

            if not restaurant_ids or not all(
                value in catalog_ids
                for value in restaurant_ids
            ):

                raise ValueError(
                    "Некорректные ID заведений"
                )

            recommendation_id = (
                f"{callback.message.chat.id}:"
                f"{callback.message.message_id}"
            )

            save_feedback(
                user_id=user_id,
                recommendation_id=recommendation_id,
                restaurant_ids=restaurant_ids,
                rating=rating
            )

            if rating == "positive":

                answer = (
                    "👍 Спасибо! Рады, что "
                    "подборка понравилась."
                )

            else:

                answer = (
                    "👎 Спасибо за обратную связь! "
                    "Попробуй уточнить пожелания."
                )

            await callback.answer(
                answer,
                show_alert=True
            )

        except Exception:

            logging.exception(
                "Ошибка сохранения оценки"
            )

            await callback.answer(
                "Не удалось сохранить оценку.",
                show_alert=True
            )


# Статистика оценок
@dp.message(Command("stats"))
async def stats_handler(message: Message):

    stats = get_feedback_stats()

    satisfaction = (
        f"{stats['satisfaction']}%"
        if stats["total"]
        else "пока нет оценок"
    )

    await message.answer(
        "📊 Статистика рекомендаций\n\n"
        f"Всего оценок: {stats['total']}\n"
        f"👍 Положительных: {stats['positive']}\n"
        f"👎 Отрицательных: {stats['negative']}\n\n"
        f"Доля положительных: {satisfaction}"
    )


# Каталог заведений
@dp.message(F.text == "📋 Каталог заведений")
async def catalog_handler(message: Message):

    restaurants = load_restaurants()

    cuisines = sorted({
        cuisine
        for restaurant in restaurants
        for cuisine in restaurant["cuisines"]
    })

    await message.answer(
        "📋 Каталог заведений Одинцово\n\n"
        f"Количество заведений: {len(restaurants)}\n\n"
        "🍽 Категории кухни и питания:\n\n"
        + "\n".join(
            f"• {cuisine}" for cuisine in cuisines
        )
    )


# Информация о проекте
@dp.message(F.text == "ℹ️ О проекте")
async def about_handler(message: Message):

    await message.answer(
        "ℹ️ Куда пойти? | Одинцово\n\n"
        "Интеллектуальная система рекомендаций "
        "заведений общественного питания.\n\n"
        "🎓 Командный учебный проект.\n\n"
        "Возможности:\n"
        "• Интеллектуальный диалог\n"
        "• Персональные рекомендации\n"
        "• Сохранение предпочтений\n"
        "• Избранные заведения\n"
        "• Оценка рекомендаций\n\n"
        "Технологии:\n"
        "• Python\n"
        "• Telegram Bot API\n"
        "• Aiogram\n"
        "• Gemini AI\n"
        "• JSON\n"
        "• Взвешенный алгоритм рекомендаций\n\n"
        "Сообщения диалога и сохранённые "
        "предпочтения могут передаваться Gemini "
        "для обработки запроса.\n\n"
        "Не отправляй конфиденциальные данные.\n\n"
        "Цены и рейтинги могут отличаться "
        "от актуальных."
    )


# Неизвестные команды
@dp.message(F.text.startswith("/"))
async def unknown_command_handler(message: Message):

    await message.answer(
        "Неизвестная команда.\n\n"
        "Доступные команды:\n"
        "/start — главное меню\n"
        "/reset — новый поиск\n"
        "/stats — статистика оценок"
    )


# Интеллектуальный диалог
@dp.message(F.text)
async def dialog_handler(message: Message):

    user_id = message.from_user.id

    async with get_user_lock(user_id):

        try:

            await bot.send_chat_action(
                chat_id=message.chat.id,
                action="typing"
            )

            result = await asyncio.to_thread(
                process_dialog,
                user_id,
                message.text
            )

            text = result["text"]
            restaurants = result["restaurants"]

            keyboard = None

            if restaurants:

                keyboard = recommendation_keyboard(
                    restaurants
                )

                text += (
                    "\n\nПонравилась подборка? "
                    "Оцени рекомендации кнопками ниже."
                )

            parts = [
                text[i:i + 1800]
                for i in range(0, len(text), 1800)
            ]

            for part in parts[:-1]:

                await message.answer(part)

            await message.answer(
                parts[-1] if parts else "Уточни запрос.",
                reply_markup=keyboard
            )

        except Exception as error:

            logging.exception(
                "Ошибка обработки диалога"
            )

            await message.answer(
                get_error_message(error)
            )


# Обработка нетекстовых сообщений
@dp.message()
async def unsupported_message_handler(message: Message):

    await message.answer(
        "Пока я умею обрабатывать только "
        "текстовые сообщения.\n\n"
        "Напиши, какое заведение ты ищешь."
    )


# Запуск бота
async def main():

    logging.basicConfig(
        level=logging.INFO
    )

    await dp.start_polling(bot)


if __name__ == "__main__":

    asyncio.run(main())