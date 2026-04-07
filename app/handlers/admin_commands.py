from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from datetime import datetime
from sqlalchemy import select, func
from app.config import config
from app.database import AsyncSessionLocal
from app.models import User, Team, Match
from app.services.team_distribution import auto_distribute

router = Router()

def is_admin(user_id: int) -> bool:
    return user_id in config.ADMIN_IDS

@router.message(Command("distribute"))
async def cmd_distribute(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Доступно только администраторам")
        return
    
    async with AsyncSessionLocal() as session:
        teams_created = await auto_distribute(session)
        await message.answer(f"✅ Автораспределение завершено! Создано {teams_created} команд(ы)")

@router.message(Command("addmatch"))
async def cmd_add_match(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Доступно только администраторам")
        return
    
    # Формат: /addmatch 1 2 2025-04-10 15:00:00
    parts = message.text.split(maxsplit=4)
    if len(parts) != 5:
        await message.answer("❌ Неверный формат!\nИспользуйте: /addmatch team_a_id team_b_id '2025-04-10 15:00:00'")
        return
    
    try:
        team_a_id = int(parts[1])
        team_b_id = int(parts[2])
        start_time = datetime.strptime(parts[3] + " " + parts[4], "%Y-%m-%d %H:%M:%S")
        
        async with AsyncSessionLocal() as session:
            # Проверяем существование команд
            team_a = await session.get(Team, team_a_id)
            team_b = await session.get(Team, team_b_id)
            
            if not team_a or not team_b:
                await message.answer("❌ Одна или обе команды не найдены")
                return
            
            match = Match(team_a_id=team_a_id, team_b_id=team_b_id, start_time=start_time)
            session.add(match)
            await session.commit()
            
            await message.answer(
                f"✅ Матч добавлен!\n"
                f"{team_a.name} vs {team_b.name}\n"
                f"Время: {start_time.strftime('%d.%m.%Y %H:%M')}"
            )
    except Exception as e:
        await message.answer(f"❌ Ошибка: {str(e)}")

@router.message(Command("teams"))
async def cmd_teams(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Доступно только администраторам")
        return
    
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Team).order_by(Team.id))
        teams = result.scalars().all()
        
        if not teams:
            await message.answer("Пока нет созданных команд")
            return
        
        text = "🏆 *Список команд:*\n\n"
        for team in teams:
            members_count = await session.execute(
                select(func.count()).where(User.team_id == team.id)
            )
            count = members_count.scalar()
            text += f"*{team.id}. {team.name}* — {count} игроков\n"
        
        await message.answer(text, parse_mode="Markdown")

@router.message(Command("stats"))
async def cmd_stats(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Доступно только администраторам")
        return
    
    async with AsyncSessionLocal() as session:
        total_users = await session.execute(select(func.count()).select_from(User))
        users_in_teams = await session.execute(
            select(func.count()).where(User.team_id != None)
        )
        total_teams = await session.execute(select(func.count()).select_from(Team))
        total_matches = await session.execute(select(func.count()).select_from(Match))
        
        text = (
            "📊 *Статистика мероприятия:*\n\n"
            f"👥 Всего участников: {total_users.scalar()}\n"
            f"✅ В командах: {users_in_teams.scalar()}\n"
            f"🏆 Всего команд: {total_teams.scalar()}\n"
            f"⚔️ Запланировано матчей: {total_matches.scalar()}"
        )
        
        await message.answer(text, parse_mode="Markdown")