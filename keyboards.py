from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)


main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(
                text="🔎 Подобрать заведение"
            ),
            KeyboardButton(
                text="❤️ Мои предпочтения"
            )
        ],
        [
            KeyboardButton(
                text="⭐ Избранное"
            ),
            KeyboardButton(
                text="📋 Каталог заведений"
            )
        ],
        [
            KeyboardButton(
                text="🔄 Новый поиск"
            ),
            KeyboardButton(
                text="ℹ️ О проекте"
            )
        ]
    ],
    resize_keyboard=True,
    input_field_placeholder="Расскажи о своих пожеланиях..."
)


profile_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(
                text="💾 Сохранить предпочтения"
            )
        ],
        [
            KeyboardButton(
                text="🗑 Удалить профиль"
            )
        ],
        [
            KeyboardButton(
                text="⬅️ Главное меню"
            )
        ]
    ],
    resize_keyboard=True
)


def recommendation_keyboard(restaurants):

    buttons = []

    for restaurant in restaurants:

        buttons.append([
            InlineKeyboardButton(
                text=f"⭐ {restaurant['name']}",
                callback_data=f"fav_add:{restaurant['id']}"
            )
        ])

    ids = ",".join(
        str(restaurant["id"])
        for restaurant in restaurants
    )

    buttons.append([
        InlineKeyboardButton(
            text="👍 Понравилось",
            callback_data=f"feedback:positive:{ids}"
        ),
        InlineKeyboardButton(
            text="👎 Не понравилось",
            callback_data=f"feedback:negative:{ids}"
        )
    ])

    return InlineKeyboardMarkup(
        inline_keyboard=buttons
    )


def favorites_keyboard(restaurants):

    buttons = []

    for restaurant in restaurants:

        buttons.append([
            InlineKeyboardButton(
                text=f"❌ {restaurant['name']}",
                callback_data=f"fav_remove:{restaurant['id']}"
            )
        ])

    return InlineKeyboardMarkup(
        inline_keyboard=buttons
    )