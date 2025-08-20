#!/usr/bin/env python3
"""
Quick script to test the @blast_trendings channel format
"""
import asyncio
import os
from telegram import Bot

async def test_channel_access():
    """Test if bot can access the channel with @ format"""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("❌ No bot token found")
        return
    
    bot = Bot(token=token)
    
    # Test both formats
    test_channels = [
        "@blast_trendings",
        "-1001002838480121",  # Standard format with -100 prefix
        "1002838480121"       # Current format
    ]
    
    for channel in test_channels:
        try:
            print(f"🧪 Testing channel: {channel}")
            
            # Try to get chat info
            chat = await bot.get_chat(chat_id=channel)
            print(f"✅ Found channel: {chat.title} (ID: {chat.id})")
            
            # Try sending a test message
            message = await bot.send_message(
                chat_id=channel,
                text="🧪 Bot connection test - please ignore"
            )
            print(f"✅ Message sent successfully! Message ID: {message.message_id}")
            
            # Delete the test message immediately
            await bot.delete_message(chat_id=channel, message_id=message.message_id)
            print("✅ Test message deleted")
            
            print(f"🎉 SUCCESS: Use channel ID '{channel}' in your configuration")
            break
            
        except Exception as e:
            print(f"❌ Failed for {channel}: {e}")
    
    print("\n📝 To update the bot configuration:")
    print("1. Update your TELEGRAM_CHANNEL_ID secret with the working format")
    print("2. The bot will automatically use the new channel ID")

if __name__ == "__main__":
    asyncio.run(test_channel_access())