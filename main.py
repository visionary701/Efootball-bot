import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message, CallbackQuery
from aiogram.enums import ChatMemberStatus

from config import BOT_TOKEN, ADMIN_ID, CHANNEL_USERNAME
from database import init_db, close_db, save_ad, get_ad, update_ad_status
from states import AdStates
import texts
import keyboards as kb

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())


async def is_subscribed(user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_USERNAME, user_id=user_id)
        return member.status in (
            ChatMemberStatus.MEMBER,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.CREATOR,
        )
    except Exception as e:
        logging.error(f"Obuna tekshirishda xatolik: {e}")
        return False


async def send_preview(target: Message, state: FSMContext):
    data = await state.get_data()
    caption = texts.build_ad_caption(data)
    await target.answer_photo(
        photo=data["photo_id"],
        caption=f"{caption}\n\n{texts.MSG_READY_PREVIEW}",
        reply_markup=kb.preview_kb(),
    )
    await state.set_state(AdStates.preview)


# --- /start ---
@dp.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(texts.MSG_SUBSCRIBE, reply_markup=kb.sub_kb())


# --- Obunani tasdiqlash ---
@dp.callback_query(F.data == "check_sub")
async def cb_check_sub(call: CallbackQuery):
    if await is_subscribed(call.from_user.id):
        await call.message.edit_text(
            texts.MSG_SUB_CONFIRMED,
            reply_markup=kb.start_menu_kb(),
        )
    else:
        await call.answer(texts.MSG_NOT_SUBSCRIBED, show_alert=True)


# --- Bekor qilish ---
@dp.callback_query(F.data == "cancel_ad")
async def cb_cancel(call: CallbackQuery, state: FSMContext):
    await state.clear()
    try:
        await call.message.edit_text(texts.MSG_CANCELLED)
    except Exception:
        await call.message.answer(texts.MSG_CANCELLED)
    await call.answer()


# --- E'lon yaratish ---
@dp.callback_query(F.data == "create_ad")
async def cb_create_ad(call: CallbackQuery, state: FSMContext):
    await state.clear()
    await state.set_state(AdStates.waiting_photo)
    await call.message.edit_text(texts.MSG_SEND_PHOTO)
    await call.answer()


# --- 1 ta rasm qabul qilish ---
@dp.message(AdStates.waiting_photo, F.photo)
async def handle_photo(message: Message, state: FSMContext):
    if message.media_group_id:
        await message.answer(texts.MSG_ONLY_PHOTO)
        return
    await state.update_data(photo_id=message.photo[-1].file_id)
    await state.set_state(AdStates.waiting_type)
    await message.answer(texts.MSG_TYPE_CHOICE, reply_markup=kb.ad_type_kb())


@dp.message(AdStates.waiting_photo)
async def handle_not_photo(message: Message):
    await message.answer(texts.MSG_ONLY_PHOTO)


# --- Sotish / Obmen ---
@dp.callback_query(AdStates.waiting_type, F.data == "type_sell")
async def cb_type_sell(call: CallbackQuery, state: FSMContext):
    await state.update_data(ad_type="Sotish")
    await state.set_state(AdStates.waiting_price)
    await call.message.edit_text(texts.MSG_SEND_PRICE)
    await call.answer()


@dp.callback_query(AdStates.waiting_type, F.data == "type_obmen")
async def cb_type_obmen(call: CallbackQuery, state: FSMContext):
    await state.update_data(ad_type="Obmen", price="Obmen")
    await state.set_state(AdStates.waiting_binding)
    await call.message.edit_text(
        texts.MSG_BINDING_CHOICE,
        reply_markup=kb.binding_kb(prefix="bind"),
    )
    await call.answer()


# --- Narx ---
@dp.message(AdStates.waiting_price, F.text)
async def handle_price(message: Message, state: FSMContext):
    await state.update_data(price=message.text.strip())
    await state.set_state(AdStates.waiting_binding)
    await message.answer(
        texts.MSG_BINDING_CHOICE,
        reply_markup=kb.binding_kb(prefix="bind"),
    )


# --- Ulanish ---
@dp.callback_query(AdStates.waiting_binding, F.data.startswith("bind_"))
async def cb_binding(call: CallbackQuery, state: FSMContext):
    binding = call.data.replace("bind_", "")
    await state.update_data(binding=binding)
    await state.set_state(AdStates.waiting_contact)
    await call.message.edit_text(texts.MSG_SEND_CONTACT)
    await call.answer()


# --- Murojaat ---
@dp.message(AdStates.waiting_contact, F.text)
async def handle_contact(message: Message, state: FSMContext):
    await state.update_data(contact=message.text.strip())
    await state.set_state(AdStates.waiting_extra_choice)
    await message.answer(
        texts.MSG_EXTRA_CHOICE,
        reply_markup=kb.extra_choice_kb(prefix="extra"),
    )


# --- Qo'shimcha ma'lumot ---
@dp.callback_query(AdStates.waiting_extra_choice, F.data == "extra_none")
async def cb_extra_none(call: CallbackQuery, state: FSMContext):
    await state.update_data(extra_info="yo'q")
    await call.answer()
    await send_preview(call.message, state)


@dp.callback_query(AdStates.waiting_extra_choice, F.data == "extra_write")
async def cb_extra_write(call: CallbackQuery, state: FSMContext):
    await state.set_state(AdStates.waiting_extra_text)
    await call.message.edit_text(texts.MSG_SEND_EXTRA)
    await call.answer()


@dp.message(AdStates.waiting_extra_text, F.text)
async def handle_extra_text(message: Message, state: FSMContext):
    await state.update_data(extra_info=message.text.strip())
    await send_preview(message, state)


# --- Tahrirlash menyusi ---
@dp.callback_query(AdStates.preview, F.data == "edit_ad")
async def cb_edit_menu(call: CallbackQuery, state: FSMContext):
    await state.set_state(AdStates.edit_menu)
    await call.message.answer(texts.MSG_EDIT_MENU, reply_markup=kb.edit_menu_kb())
    await call.answer()


@dp.callback_query(AdStates.edit_menu, F.data == "back_to_preview")
async def cb_back_preview(call: CallbackQuery, state: FSMContext):
    await call.answer()
    await send_preview(call.message, state)


@dp.callback_query(AdStates.edit_menu, F.data == "edit_field_photo")
async def cb_edit_photo(call: CallbackQuery, state: FSMContext):
    await state.set_state(AdStates.edit_photo)
    await call.message.edit_text(texts.MSG_SEND_PHOTO)
    await call.answer()


@dp.message(AdStates.edit_photo, F.photo)
async def handle_edit_photo(message: Message, state: FSMContext):
    await state.update_data(photo_id=message.photo[-1].file_id)
    await send_preview(message, state)


@dp.callback_query(AdStates.edit_menu, F.data == "edit_field_price")
async def cb_edit_price(call: CallbackQuery, state: FSMContext):
    await state.set_state(AdStates.edit_price)
    await call.message.edit_text(texts.MSG_SEND_PRICE)
    await call.answer()


@dp.message(AdStates.edit_price, F.text)
async def handle_edit_price(message: Message, state: FSMContext):
    await state.update_data(price=message.text.strip())
    await send_preview(message, state)


@dp.callback_query(AdStates.edit_menu, F.data == "edit_field_binding")
async def cb_edit_binding(call: CallbackQuery, state: FSMContext):
    await state.set_state(AdStates.edit_binding)
    await call.message.edit_text(
        texts.MSG_BINDING_CHOICE,
        reply_markup=kb.binding_kb(prefix="ebind"),
    )
    await call.answer()


@dp.callback_query(AdStates.edit_binding, F.data.startswith("ebind_"))
async def handle_edit_binding(call: CallbackQuery, state: FSMContext):
    binding = call.data.replace("ebind_", "")
    await state.update_data(binding=binding)
    await call.answer()
    await send_preview(call.message, state)


@dp.callback_query(AdStates.edit_menu, F.data == "edit_field_contact")
async def cb_edit_contact(call: CallbackQuery, state: FSMContext):
    await state.set_state(AdStates.edit_contact)
    await call.message.edit_text(texts.MSG_SEND_CONTACT)
    await call.answer()


@dp.message(AdStates.edit_contact, F.text)
async def handle_edit_contact(message: Message, state: FSMContext):
    await state.update_data(contact=message.text.strip())
    await send_preview(message, state)


@dp.callback_query(AdStates.edit_menu, F.data == "edit_field_extra")
async def cb_edit_extra(call: CallbackQuery, state: FSMContext):
    await state.set_state(AdStates.edit_extra_choice)
    await call.message.edit_text(
        texts.MSG_EXTRA_CHOICE,
        reply_markup=kb.extra_choice_kb(prefix="eextra"),
    )
    await call.answer()


@dp.callback_query(AdStates.edit_extra_choice, F.data == "eextra_none")
async def handle_edit_extra_none(call: CallbackQuery, state: FSMContext):
    await state.update_data(extra_info="yo'q")
    await call.answer()
    await send_preview(call.message, state)


@dp.callback_query(AdStates.edit_extra_choice, F.data == "eextra_write")
async def handle_edit_extra_write(call: CallbackQuery, state: FSMContext):
    await state.set_state(AdStates.edit_extra_text)
    await call.message.edit_text(texts.MSG_SEND_EXTRA)
    await call.answer()


@dp.message(AdStates.edit_extra_text, F.text)
async def handle_edit_extra_text(message: Message, state: FSMContext):
    await state.update_data(extra_info=message.text.strip())
    await send_preview(message, state)


# --- Yuborish (Adminga) ---
@dp.callback_query(AdStates.preview, F.data == "submit_ad")
async def cb_submit_ad(call: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    ad_id = await save_ad(data, call.from_user.id, call.from_user.username)
    caption = texts.build_ad_caption(data)

    if ADMIN_ID:
        await bot.send_photo(
            chat_id=ADMIN_ID,
            photo=data["photo_id"],
            caption=f"Yangi e'lon (#{ad_id}) | User ID: {call.from_user.id}\n\n{caption}",
            reply_markup=kb.admin_kb(ad_id),
        )

    await state.clear()
    await call.message.answer(texts.MSG_SENT_TO_ADMIN)
    await call.answer()


# --- Admin tasdiqlash / rad etish ---
@dp.callback_query(F.data.startswith("admin_approve_"))
async def cb_admin_approve(call: CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        await call.answer("Ruxsat yo'q", show_alert=True)
        return

    ad_id = int(call.data.replace("admin_approve_", ""))
    ad = await get_ad(ad_id)
    if not ad:
        await call.answer("E'lon bazadan topilmadi", show_alert=True)
        return

    caption = texts.build_ad_caption(dict(ad))
    await bot.send_photo(
        chat_id=CHANNEL_USERNAME,
        photo=ad["photo_id"],
        caption=caption,
    )
    await update_ad_status(ad_id, "approved")

    try:
        await bot.send_message(ad["user_id"], "E'loningiz tasdiqlandi va kanalga joylandi!")
    except Exception:
        pass

    await call.message.edit_caption(caption=f"{caption}\n\n[TASDIQLANDI]")
    await call.answer("Kanalga joylandi!")


@dp.callback_query(F.data.startswith("admin_reject_"))
async def cb_admin_reject(call: CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        await call.answer("Ruxsat yo'q", show_alert=True)
        return

    ad_id = int(call.data.replace("admin_reject_", ""))
    ad = await get_ad(ad_id)
    if ad:
        await update_ad_status(ad_id, "rejected")
        try:
            await bot.send_message(ad["user_id"], "Afsuski, e'loningiz admin tomonidan rad etildi.")
        except Exception:
            pass

    await call.message.edit_caption(caption=f"{call.message.caption}\n\n[RAD ETILDI]")
    await call.answer("Rad etildi")


async def main():
    await init_db()
    try:
        await dp.start_polling(bot)
    finally:
        await close_db()


if __name__ == "__main__":
    asyncio.run(main())
