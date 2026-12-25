from aiogram.fsm.state import State, StatesGroup


class AdStates(StatesGroup):
    waiting_photo = State()
    waiting_type = State()
    waiting_price = State()
    waiting_binding = State()
    waiting_contact = State()
    waiting_extra_choice = State()
    waiting_extra_text = State()
    preview = State()

    # Maydonni tanlab tahrirlash holatlari
    edit_menu = State()
    edit_photo = State()
    edit_price = State()
    edit_binding = State()
    edit_contact = State()
    edit_extra_choice = State()
    edit_extra_text = State()
