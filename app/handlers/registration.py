from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models import User

router = Router()

class RegState(StatesGroup):
    full_name = State()
    age = State()
    experience = State()

@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.tg_id == message.from_user.id))
        user = result.scalar_one_or_none()
        
        if user:
            await message.answer(f"✅ Вы уже зарегистрированы как {user.full_name}.\n"
                               f"Используйте /help для списка команд.")
            return
    
    await message.answer("🎮 Привет! Добро пожаловать на регистрацию мероприятия!\n\n"
                        "Введите ваши ФИО:")
    await state.set_state(RegState.full_name)

@router.message(RegState.full_name)
async def get_name(message: Message, state: FSMContext):
    if len(message.text) < 3:
        await message.answer("Пожалуйста, введите корректные ФИО (минимум 3 символа):")
        return
    
    await state.update_data(full_name=message.text)
    await message.answer("📅 Сколько вам лет?")
    await state.set_state(RegState.age)

@router.message(RegState.age)
async def get_age(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Пожалуйста, введите число:")
        return
    
    age = int(message.text)
    if age < 14 or age > 100:
        await message.answer("Возраст должен быть от 14 до 100 лет:")
        return
    
    await state.update_data(age=age)
    
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🟢 Новичок")],
            [KeyboardButton(text="🟡 Любитель")],
            [KeyboardButton(text="🔴 Профи")],
        ],
        resize_keyboard=True
    )
    await message.answer("⭐ Какой у вас опыт игры?", reply_markup=kb)
    await state.set_state(RegState.experience)

@router.message(RegState.experience)
async def get_exp(message: Message, state: FSMContext):
    exp_map = {
        "🟢 Новичок": "Новичок",
        "🟡 Любитель": "Любитель", 
        "🔴 Профи": "Профи"
    }
    
    experience = exp_map.get(message.text, message.text)
    
    data = await state.update_data(experience=experience)
    
    async with AsyncSessionLocal() as session:
        new_user = User(
            tg_id=message.from_user.id,
            full_name=data['full_name'],
            age=data['age'],
            experience=experience
        )
        session.add(new_user)
        await session.commit()
    
    await message.answer(
        "✅ Регистрация успешно завершена!\n\n"
        "🎯 Вы будете распределены в команду автоматически или администратором.\n"
        "Ожидайте уведомлений о матчах.",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.clear()