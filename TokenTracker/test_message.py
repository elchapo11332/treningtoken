#!/usr/bin/env python3
"""
Test script to show what the bot's formatted messages look like
"""
import asyncio
import sys
import os
sys.path.append('.')

from api_client import BlastFunAPIClient
from formatters import MessageFormatter
from config import Config

async def test_message_format():
    """Test and display the formatted message"""
    print("🧪 Testing bot message formatting...")
    print("=" * 50)
    
    # Initialize components
    config = Config()
    api_client = BlastFunAPIClient(
        api_endpoint=config.API_ENDPOINT,
        timeout=config.API_TIMEOUT,
        max_retries=config.MAX_RETRIES
    )
    formatter = MessageFormatter(config)
    
    try:
        # Fetch real data from blast.fun
        print("📡 Fetching live data from blast.fun...")
        tokens = await api_client.get_trending_tokens()
        
        if not tokens:
            print("❌ No tokens received from API")
            return
        
        print(f"✅ Successfully fetched {len(tokens)} tokens")
        print("=" * 50)
        
        # Format the message
        print("📝 Formatting Telegram message...")
        print("=" * 50)
        
        message = formatter.format_trending_tokens_message(tokens)
        
        print("📱 TELEGRAM MESSAGE PREVIEW:")
        print("=" * 50)
        print(message)
        print("=" * 50)
        
        # Show token details
        print("\n📊 TOKEN DETAILS:")
        print("-" * 50)
        for i, token in enumerate(tokens[:5], 1):
            print(f"{i}. {token.get('name', 'Unknown')} ({token.get('symbol', 'N/A')})")
            print(f"   💰 Price: ${token.get('currentPriceUsd', 0):.8f}")
            print(f"   📊 Market Cap: ${token.get('marketCapUsd', 0):,.2f}")
            print(f"   📈 24h Change: {token.get('priceChange24hPercent', 0):.2f}%")
            print(f"   🔗 Progress: {token.get('bondingCurveProgress', 0):.1f}%")
            print()
        
    except Exception as e:
        print(f"❌ Error during test: {e}")
    
    finally:
        if hasattr(api_client, 'session') and api_client.session:
            await api_client.session.close()

if __name__ == "__main__":
    asyncio.run(test_message_format())