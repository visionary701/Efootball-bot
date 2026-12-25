from config import CHANNEL_USERNAME

MSG_SUBSCRIBE = "Assalomu aleykum. Botdan foydalanish uchun quyidagi kanalga obuna bo'ling"
MSG_SUB_CONFIRMED = (
    "Ajoyib, obunangiz tasdiqlandi!\n"
    'E\'lon yaratishni boshlash uchun "e\'lon yaratish" tugmasini bosing'
)
MSG_CANCELLED = (
    "E'lon yaratish bekor qilindi.\n"
    "Qaytadan boshlash uchun /start ni bosing."
)
MSG_SEND_PHOTO = "E'lon yaratish uchun akkauntingizni rasmini yuboring"
MSG_ONLY_PHOTO = "Iltimos, faqat 1 ta rasm yuboring."
MSG_TYPE_CHOICE = "E'lon sotish uchunmi yoki obmen"
MSG_SEND_PRICE = "Akkauntingizni narxini yuboring"
MSG_BINDING_CHOICE = "Google play va Game center ulanganmi"
MSG_SEND_CONTACT = "Siz bilan bog'lanish uchun useringizni yuboring"
MSG_EXTRA_CHOICE = "Qo'shimcha ma'lumot kiritishni xohlaysizmi"
MSG_SEND_EXTRA = "Qo'shimcha ma'lumot yozishingiz mumkin"
MSG_READY_PREVIEW = "E'lon kanalga yuborish uchun tayyor."
MSG_EDIT_MENU = "Qaysi maydonni tahrirlamoqchisiz?"
MSG_SENT_TO_ADMIN = (
    "E'loningiz adminga tasdiqlash uchun yuborildi.\n"
    "Tasdiqlangach kanalga joylanadi."
)
MSG_NOT_SUBSCRIBED = "Siz hali kanalga obuna bo'lmagansiz. Iltimos, obuna bo'lib qayta tekshiring."


def build_ad_caption(data: dict) -> str:
    """Kanalga chiqadigan va preview'dagi asosiy e'lon shabloni."""
    return (
        f"Narxi: {data['price']}\n"
        f"Google play va Game center: {data['binding']}\n"
        f"Murojaat: {data['contact']}\n\n"
        f"Qo'shimcha ma'lumot: {data['extra_info']}\n\n"
        f"{CHANNEL_USERNAME}"
    )
