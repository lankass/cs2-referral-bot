#!/usr/bin/env python3
"""
Тест определения CS2 новостей
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bot.news_poster import NewsPoster

async def test_cs2_detection():
    """Тестируем определение CS2 новостей"""
    news_poster = NewsPoster()
    
    print("🔍 Получаю новости из RSS...")
    
    # Получаем CS2 новости
    cs2_news = await news_poster.fetch_rss_news(cs2_only=True)
    
    print(f"\n✅ Найдено CS2 новостей: {len(cs2_news)}\n")
    
    if cs2_news:
        print("📰 Первые 10 CS2 новостей:\n")
        for i, news in enumerate(cs2_news[:10], 1):
            print(f"{i}. {news['title'][:80]}")
            print(f"   Источник: {news['source']}")
            print(f"   Картинка: {'✅' if news.get('image') else '❌'}")
            print()
    else:
        print("❌ CS2 новостей не найдено!")
        print("\n🔍 Проверяю общие новости...")
        
        all_news = await news_poster.fetch_rss_news(cs2_only=False)
        print(f"\n📊 Всего новостей: {len(all_news)}\n")
        
        if all_news:
            print("📰 Первые 10 новостей:\n")
            for i, news in enumerate(all_news[:10], 1):
                is_cs2 = news_poster.is_cs2_related(news['title'], news.get('summary', ''))
                print(f"{i}. {news['title'][:80]}")
                print(f"   CS2: {'✅' if is_cs2 else '❌'}")
                print(f"   Источник: {news['source']}")
                print()

if __name__ == '__main__':
    asyncio.run(test_cs2_detection())
