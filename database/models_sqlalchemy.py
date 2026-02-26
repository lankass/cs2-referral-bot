"""
SQLAlchemy модели для базы данных
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, BigInteger
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class User(Base):
    __tablename__ = 'users'
    
    user_id = Column(BigInteger, primary_key=True)
    username = Column(String, nullable=True)
    first_name = Column(String, nullable=False)
    trade_url = Column(String, nullable=True)
    referrer_id = Column(BigInteger, ForeignKey('users.user_id'), nullable=True)
    referral_count = Column(Integer, default=0)
    skin_received = Column(Integer, default=0)  # Для обратной совместимости
    skins_claimed = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    referrals = relationship('Referral', foreign_keys='Referral.referrer_id', back_populates='referrer')
    referred_by = relationship('Referral', foreign_keys='Referral.referred_id', back_populates='referred')
    transactions = relationship('SkinTransaction', back_populates='user')


class Referral(Base):
    __tablename__ = 'referrals'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    referrer_id = Column(BigInteger, ForeignKey('users.user_id'), nullable=False)
    referred_id = Column(BigInteger, ForeignKey('users.user_id'), nullable=False)
    is_valid = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    referrer = relationship('User', foreign_keys=[referrer_id], back_populates='referrals')
    referred = relationship('User', foreign_keys=[referred_id], back_populates='referred_by')


class SkinTransaction(Base):
    __tablename__ = 'skin_transactions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey('users.user_id'), nullable=False)
    item_name = Column(String, nullable=False)
    price_rub = Column(Integer, nullable=False)
    trade_id = Column(String, nullable=True)
    status = Column(String, default='pending')
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship('User', back_populates='transactions')


class PostedNews(Base):
    __tablename__ = 'posted_news'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    news_link = Column(String, unique=True, nullable=False)
    news_title = Column(String, nullable=False)
    posted_at = Column(DateTime, default=datetime.utcnow)


class BotSettings(Base):
    __tablename__ = 'bot_settings'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String, unique=True, nullable=False)
    value = Column(String, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
