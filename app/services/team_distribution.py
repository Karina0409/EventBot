from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import User, Team

async def auto_distribute(session: AsyncSession, team_size: int = 5):
    # Получаем нераспределённых пользователей
    result = await session.execute(
        select(User).where(User.team_id == None).order_by(User.experience)
    )
    free_users = result.scalars().all()
    
    exp_order = {"Новичок": 1, "Любитель": 2, "Профи": 3}
    free_users.sort(key=lambda u: exp_order.get(u.experience, 2))
    
    # Разбиваем на команды
    for i in range(0, len(free_users), team_size):
        team_members = free_users[i:i+team_size]
        if not team_members:
            continue
        
        team_name = f"Team_{i//team_size + 1}"
        team = Team(name=team_name)
        session.add(team)
        await session.flush()
        
        for user in team_members:
            user.team_id = team.id
    
    await session.commit()
    return len(free_users) // team_size + (1 if len(free_users) % team_size else 0)