#!/usr/bin/env python3
"""
Send immediate test post to @blast_trendings
"""
import asyncio
import sys
import os
sys.path.append('.')

from config import Config
from telegram_bot import TrendingTokensBot

async def send_test_post():
    """Send test post to @blast_trendings immediately"""
    print("🚀 Sending test post to @blast_trendings...")
    
    # Override channel ID to use @blast_trendings
    os.environ['TELEGRAM_CHANNEL_ID'] = '@blast_trendings'
    
    # Create fresh config with updated channel
    config = Config()
    print(f"Target channel: {config.CHANNEL_ID}")
    
    try:
        # Create bot instance
        bot = TrendingTokensBot(config)
        
        # Send trending update
        print("📡 Fetching latest trending tokens...")
        success = await bot.send_trending_update()
        
        if success:
            print("✅ SUCCESS! Test post sent to @blast_trendings")
            print("Check your Telegram channel now!")
        else:
            print("❌ Failed to send test post")
            print("Make sure:")
            print("1. Bot is added as admin to @blast_trendings")
            print("2. Bot has 'Post Messages' permission")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Check bot permissions in @blast_trendings channel")

if __name__ == "__main__":
    asyncio.run(send_test_post())