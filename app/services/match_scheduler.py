from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from aiogram import Bot
from app.models import Match, User, Team
from app.config import config

async def check_and_notify_matches(bot: Bot, session: AsyncSession):
    try:
        now = datetime.utcnow()
        
        # Уведомление за день
        day_threshold = now + timedelta(days=config.NOTIFICATION_DAYS_BEFORE)
        day_matches = await session.execute(
            select(Match).where(
                and_(
                    Match.start_time <= day_threshold,
                    Match.start_time > now,
                    Match.notified_day_before == False
                )
            )
        )
        
        for match in day_matches.scalars().all():
            await notify_match(bot, session, match, "day")
            match.notified_day_before = True
            await session.commit()
        
        # Уведомление за N минут
        minute_threshold = now + timedelta(minutes=config.NOTIFICATION_MINUTES_BEFORE)
        minute_matches = await session.execute(
            select(Match).where(
                and_(
                    Match.start_time <= minute_threshold,
                    Match.start_time > now,
                    Match.notified_minutes_before == False
                )
            )
        )
        
        for match in minute_matches.scalars().all():
            await notify_match(bot, session, match, "minute")
            match.notified_minutes_before = True
            await session.commit()
            
    except Exception as e:
        # Логируем ошибку, но не даём боту упасть
        print(f"Ошибка при проверке матчей: {e}")

async def notify_match(bot: Bot, session: AsyncSession, match: Match, notification_type: str):
    try:
        # Получаем команды
        team_a = await session.get(Team, match.team_a_id)
        team_b = await session.get(Team, match.team_b_id)
        
        if not team_a or not team_b:
            print(f"Команды не найдены для матча {match.id}")
            return
        
        # Получаем всех участников обеих команд
        users_result = await session.execute(
            select(User).where(
                (User.team_id == match.team_a_id) | (User.team_id == match.team_b_id)
            )
        )
        users = users_result.scalars().all()
        
        if notification_type == "day":
            text = (
                f"📅 Напоминание! Завтра в {match.start_time.strftime('%H:%M')} матч:\n"
                f"⚔️ {team_a.name} vs {team_b.name}\n"
                f"🕒 Начало: {match.start_time.strftime('%d.%m.%Y %H:%M')}\n"
                f"Подготовьтесь к игре!"
            )
        else:
            text = (
                f"⚠️ ВНИМАНИЕ! Матч через {config.NOTIFICATION_MINUTES_BEFORE} минут!\n"
                f"⚔️ {team_a.name} vs {team_b.name}\n"
                f"🕒 Начало: {match.start_time.strftime('%H:%M')}\n"
                f"Не опаздывайте!"
            )
        
        for user in users:
            try:
                await bot.send_message(user.tg_id, text)
            except Exception as e:
                print(f"Не удалось отправить уведомление пользователю {user.tg_id}: {e}")
                
    except Exception as e:
        print(f"Ошибка в notify_match: {e}")