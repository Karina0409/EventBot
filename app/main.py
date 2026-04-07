import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from app.config import config
from app.handlers import registration, team_commands, admin_commands
from app.services.match_scheduler import check_and_notify_matches
from app.database import AsyncSessionLocal, init_db

async def notification_loop(bot: Bot):
    while True:
        try:
            async with AsyncSessionLocal() as session:
                await check_and_notify_matches(bot, session)
        except Exception as e:
            print(f"Ошибка в цикле уведомлений: {e}")
        await asyncio.sleep(60)

async def main():
    try:
        await init_db()
        
        # Без прокси - просто бот
        bot = Bot(token=config.BOT_TOKEN)
        dp = Dispatcher(storage=MemoryStorage())
        
        dp.include_router(registration.router)
        dp.include_router(team_commands.router)
        dp.include_router(admin_commands.router)
        
        asyncio.create_task(notification_loop(bot))
        
        print("🚀 Бот успешно запущен!")
        await dp.start_polling(bot)
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    asyncio.run(main())