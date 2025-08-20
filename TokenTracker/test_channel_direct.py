#!/usr/bin/env python3
"""
Test the bot with @blast_trendings channel format
"""
import asyncio
import sys
sys.path.append('.')

from telegram_bot import TelegramBot
from config import Config

async def test_blast_trendings():
    """Test bot with @blast_trendings channel"""
    print("🧪 Testing @blast_trendings channel access...")
    
    # Create config with @blast_trendings
    config = Config()
    original_channel = config.CHANNEL_ID
    config.CHANNEL_ID = "@blast_trendings"  # Override with @ format
    
    print(f"Original channel: {original_channel}")
    print(f"Testing channel: {config.CHANNEL_ID}")
    
    try:
        # Create telegram bot instance
        telegram_bot = TelegramBot(config)
        
        # Try to send trending update
        print("📡 Attempting to send trending update...")
        success = await telegram_bot.send_trending_update()
        
        if success:
            print("✅ SUCCESS: Bot can access @blast_trendings!")
            print("✅ Trending tokens posted to channel")
        else:
            print("❌ Failed to send to @blast_trendings")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_blast_trendings())