#!/usr/bin/env python3
"""
Telegram Bot for Blast.fun Trending Tokens
Main entry point for the bot application
"""

import asyncio
import logging
import sys
from datetime import datetime

from config import Config
from telegram_bot import TrendingTokensBot
from scheduler import BotScheduler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('bot.log')
    ]
)

logger = logging.getLogger(__name__)

async def main():
    """Main function to start the Telegram bot"""
    try:
        # Initialize configuration
        config = Config()
        
        # Validate required environment variables
        if not config.BOT_TOKEN:
            logger.error("TELEGRAM_BOT_TOKEN is required but not set")
            sys.exit(1)
            
        if not config.CHANNEL_ID:
            logger.error("TELEGRAM_CHANNEL_ID is required but not set")
            sys.exit(1)

        logger.info("Starting Blast.fun Trending Tokens Bot...")
        logger.info(f"Target channel: {config.CHANNEL_ID}")
        logger.info(f"Posting interval: {config.POST_INTERVAL_MINUTES} minutes")
        
        # Initialize bot
        bot = TrendingTokensBot(config)
        
        # Test API connection
        logger.info("Testing API connection...")
        test_data = await bot.api_client.get_trending_tokens()
        if test_data:
            logger.info(f"API connection successful. Found {len(test_data)} tokens")
        else:
            logger.warning("API connection test returned no data")
        
        # Send initial message to verify bot works
        logger.info("Sending initial test message...")
        await bot.send_trending_update()
        
        # Start scheduler
        logger.info("Starting automated scheduler...")
        scheduler = BotScheduler(bot, config)
        await scheduler.start()
        
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nBot stopped by user")
    except Exception as e:
        print(f"Error starting bot: {e}")
        sys.exit(1)
