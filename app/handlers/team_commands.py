from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models import User, Team, Match

router = Router()

@router.message(Command("myteam"))
async def my_team(message: Message):
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.tg_id == message.from_user.id))
        user = result.scalar_one_or_none()
        
        if not user:
            await message.answer("❌ Вы не зарегистрированы. Используйте /start")
            return
        
        if not user.team_id:
            await message.answer("👥 Вы ещё не распределены в команду. Ожидайте решения администратора.")
            return
        
        team = await session.get(Team, user.team_id)
        members_result = await session.execute(select(User).where(User.team_id == team.id))
        members = members_result.scalars().all()
        
        members_list = "\n".join([f"👤 {m.full_name} ({m.experience})" for m in members])
        
        await message.answer(
            f"🏆 Ваша команда: *{team.name}*\n\n"
            f"Состав:\n{members_list}\n\n"
            f"Всего игроков: {len(members)}/5",
            parse_mode="Markdown"
        )

@router.message(Command("matches"))
async def my_matches(message: Message):
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.tg_id == message.from_user.id))
        user = result.scalar_one_or_none()
        
        if not user or not user.team_id:
            await message.answer("❌ Вы не в команде")
            return
        
        matches_result = await session.execute(
            select(Match).where(
                (Match.team_a_id == user.team_id) | (Match.team_b_id == user.team_id)
            ).order_by(Match.start_time)
        )
        matches = matches_result.scalars().all()
        
        if not matches:
            await message.answer("📅 У вашей команды пока нет запланированных матчей.")
            return
        
        matches_text = "📋 *Расписание матчей:*\n\n"
        for match in matches:
            team_a = await session.get(Team, match.team_a_id)
            team_b = await session.get(Team, match.team_b_id)
            status = "⏳ Предстоит"
            if match.start_time < datetime.utcnow():
                status = "✅ Прошёл"
            
            matches_text += f"{status}: {team_a.name} vs {team_b.name}\n"
            matches_text += f"🕒 {match.start_time.strftime('%d.%m.%Y %H:%M')}\n\n"
        
        await message.answer(matches_text, parse_mode="Markdown")

@router.message(Command("help"))
async def help_command(message: Message):
    help_text = (
        "📚 *Доступные команды:*\n\n"
        "/start - Начать регистрацию\n"
        "/myteam - Информация о вашей команде\n"
        "/matches - Расписание матчей вашей команды\n"
        "/help - Эта справка\n\n"
        "*Для администраторов:*\n"
        "/distribute - Автораспределение игроков\n"
        "/addmatch - Добавить матч\n"
        "/teams - Список всех команд\n"
        "/stats - Статистика мероприятия"
    )
    await message.answer(help_text, parse_mode="Markdown")
