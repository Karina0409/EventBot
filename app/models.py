from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    tg_id = Column(Integer, unique=True, nullable=False)
    full_name = Column(String(200), nullable=False)
    age = Column(Integer)
    experience = Column(String(50))  # novice, intermediate, pro
    team_id = Column(Integer, ForeignKey("teams.id", ondelete="SET NULL"), nullable=True)
    registered_at = Column(DateTime, default=datetime.utcnow)
    
    team = relationship("Team", back_populates="members")

class Team(Base):
    __tablename__ = "teams"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    members = relationship("User", back_populates="team")
    home_matches = relationship("Match", foreign_keys="Match.team_a_id", back_populates="team_a")
    away_matches = relationship("Match", foreign_keys="Match.team_b_id", back_populates="team_b")

class Match(Base):
    __tablename__ = "matches"
    
    id = Column(Integer, primary_key=True)
    team_a_id = Column(Integer, ForeignKey("teams.id", ondelete="CASCADE"), nullable=False)
    team_b_id = Column(Integer, ForeignKey("teams.id", ondelete="CASCADE"), nullable=False)
    start_time = Column(DateTime, nullable=False)
    notified_day_before = Column(Boolean, default=False)
    notified_minutes_before = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    team_a = relationship("Team", foreign_keys=[team_a_id], back_populates="home_matches")
    team_b = relationship("Team", foreign_keys=[team_b_id], back_populates="away_matches")