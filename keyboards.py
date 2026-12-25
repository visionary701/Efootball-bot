from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import CHANNEL_URL


def sub_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Obuna bo'lish", url=CHANNEL_URL)],
        [InlineKeyboardButton(text="Obunani tasdiqlash", callback_data="check_sub")],
    ])


def start_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="E'lon yaratish", callback_data="create_ad")],
        [InlineKeyboardButton(text="Bekor qilish", callback_data="cancel_ad")],
    ])


def ad_type_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Sotish", callback_data="type_sell"),
            InlineKeyboardButton(text="Obmen", callback_data="type_obmen"),
        ],
        [InlineKeyboardButton(text="Bekor qilish", callback_data="cancel_ad")],
    ])


def binding_kb(prefix: str = "bind") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="toza", callback_data=f"{prefix}_toza"),
            InlineKeyboardButton(text="ulangan", callback_data=f"{prefix}_ulangan"),
        ]
    ])


def extra_choice_kb(prefix: str = "extra") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Yozish", callback_data=f"{prefix}_write"),
            InlineKeyboardButton(text="Shart emas", callback_data=f"{prefix}_none"),
        ]
    ])


def preview_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Yuborish", callback_data="submit_ad"),
            InlineKeyboardButton(text="Tahrirlash", callback_data="edit_ad"),
        ],
        [InlineKeyboardButton(text="Bekor qilish", callback_data="cancel_ad")],
    ])


def edit_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Rasm", callback_data="edit_field_photo"),
            InlineKeyboardButton(text="Narxi", callback_data="edit_field_price"),
        ],
        [
            InlineKeyboardButton(text="Google play / Game center", callback_data="edit_field_binding"),
        ],
        [
            InlineKeyboardButton(text="Murojaat", callback_data="edit_field_contact"),
            InlineKeyboardButton(text="Qo'shimcha ma'lumot", callback_data="edit_field_extra"),
        ],
        [InlineKeyboardButton(text="Orqaga", callback_data="back_to_preview")],
    ])


def admin_kb(ad_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Tasdiqlash", callback_data=f"admin_approve_{ad_id}"),
            InlineKeyboardButton(text="Rad etish", callback_data=f"admin_reject_{ad_id}"),
        ]
    ])
