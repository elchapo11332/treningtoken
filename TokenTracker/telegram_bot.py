"""
Telegram Bot implementation for sending trending token updates
Handles message formatting, sending, and error recovery
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

from telegram._bot import Bot
from telegram.error import TelegramError, RetryAfter, TimedOut

from config import Config
from api_client import BlastFunAPIClient
from formatters import MessageFormatter

logger = logging.getLogger(__name__)

class TrendingTokensBot:
    """Telegram bot for posting trending token updates"""
    
    def __init__(self, config: Config):
        self.config = config
        self.bot = Bot(token=config.BOT_TOKEN)
        self.api_client = BlastFunAPIClient(config)
        self.formatter = MessageFormatter(config)
        self.last_update_time: Optional[datetime] = None
        self.last_message_id: Optional[int] = None  # Store last message ID for editing
        
    async def send_trending_update(self) -> bool:
        """Send trending tokens update to channel"""
        try:
            logger.info("Fetching trending tokens data...")
            
            # Fetch trending tokens and bonding curve tokens in parallel
            tokens = await self.api_client.get_trending_tokens()
            bonding_tokens = await self.api_client.get_bonding_curve_tokens()
            
            if not tokens:
                logger.warning("No token data available, skipping update")
                return False
            
            # Limit to top N tokens
            top_tokens = tokens[:self.config.MAX_TOKENS_DISPLAY]
            
            if not top_tokens:
                logger.warning("No processed tokens available, skipping update")
                return False
            
            # Format message with bonding curve data
            message = self.formatter.format_trending_tokens_message(top_tokens, bonding_tokens)
            
            # Always try to edit existing message first, only send new if no message exists
            if self.last_message_id:
                success = await self._edit_message_with_retry(message)
            else:
                # Only send new message if this is the very first post - use photo with caption
                logger.info("No existing message found, sending initial post with image...")
                photo_path = self.config.POST_IMAGE_PATH
                success = await self._send_photo_with_retry(photo_path, message)
            
            if success:
                self.last_update_time = datetime.now()
                logger.info(f"Successfully updated message with {len(top_tokens)} tokens")
            
            return success
            
        except Exception as e:
            logger.error(f"Error sending trending update: {e}", exc_info=True)
            
            # Send error notification
            error_message = self.formatter.format_error_message(
                "🚨 Bot Error",
                f"Failed to send trending update: {str(e)}"
            )
            await self._send_message_with_retry(error_message)
            return False
    
    async def _send_photo_with_retry(self, photo_path: str, caption: str, max_retries: int = 3) -> bool:
        """Send photo message with retry logic"""
        import os
        if not os.path.exists(photo_path):
            logger.warning(f"Photo not found: {photo_path}, falling back to text message")
            return await self._send_message_with_retry(caption)
            
        for attempt in range(max_retries):
            try:
                # Rate limiting
                if attempt > 0:
                    await asyncio.sleep(self.config.MESSAGE_RATE_LIMIT)
                
                # Use simpler approach for sending photo
                with open(photo_path, 'rb') as photo_file:
                    response = await self.bot.send_photo(
                        chat_id=self.config.CHANNEL_ID,
                        photo=photo_file,
                        caption=caption,
                        parse_mode="HTML"
                    )
                
                self.last_message_id = response.message_id
                logger.info(f"Photo message sent successfully to {self.config.CHANNEL_ID}, ID: {self.last_message_id}")
                return True
                
            except RetryAfter as e:
                retry_after = float(e.retry_after) + 1
                logger.warning(f"Rate limited. Retrying after {retry_after} seconds")
                await asyncio.sleep(retry_after)
                
            except TimedOut:
                logger.warning(f"Photo send timeout (attempt {attempt + 1})")
                await asyncio.sleep(float(2 ** attempt))
                
            except TelegramError as e:
                if "chat not found" in str(e).lower():
                    logger.error(f"Channel not found: {self.config.CHANNEL_ID}")
                    return False
                else:
                    logger.warning(f"Telegram error: {e} (attempt {attempt + 1})")
                    await asyncio.sleep(2 ** attempt)
                    
            except Exception as e:
                logger.error(f"Unexpected error sending photo: {e}")
                logger.info("Falling back to text-only message...")
                return await self._send_message_with_retry(caption)
        
        logger.error(f"Failed to send photo after {max_retries} attempts, falling back to text")
        return await self._send_message_with_retry(caption)

    async def _send_message_with_retry(self, message: str, max_retries: int = 3) -> bool:
        """Send message with retry logic and rate limiting"""
        for attempt in range(max_retries):
            try:
                # Rate limiting
                if attempt > 0:
                    await asyncio.sleep(self.config.MESSAGE_RATE_LIMIT)
                
                sent_message = await self.bot.send_message(
                    chat_id=self.config.CHANNEL_ID,
                    text=message,
                    parse_mode="HTML",
                    disable_web_page_preview=True
                )
                
                # Store message ID for future edits
                self.last_message_id = sent_message.message_id
                logger.info(f"Message sent successfully to {self.config.CHANNEL_ID}, ID: {self.last_message_id}")
                return True
                
            except RetryAfter as e:
                retry_after = float(e.retry_after) + 1
                logger.warning(f"Rate limited. Retrying after {retry_after} seconds")
                await asyncio.sleep(retry_after)
                
            except TimedOut:
                logger.warning(f"Message send timeout (attempt {attempt + 1})")
                await asyncio.sleep(float(2 ** attempt))
                
            except TelegramError as e:
                if "chat not found" in str(e).lower():
                    logger.error(f"Channel not found: {self.config.CHANNEL_ID}")
                    return False
                elif "bot was blocked" in str(e).lower():
                    logger.error("Bot was blocked by the channel")
                    return False
                else:
                    logger.warning(f"Telegram error: {e} (attempt {attempt + 1})")
                    await asyncio.sleep(2 ** attempt)
                    
            except Exception as e:
                logger.error(f"Unexpected error sending message: {e}")
                await asyncio.sleep(2 ** attempt)
        
        logger.error(f"Failed to send message after {max_retries} attempts")
        return False
    
    async def _edit_message_with_retry(self, message: str, max_retries: int = 3) -> bool:
        """Edit existing message with retry logic"""
        if not self.last_message_id:
            logger.warning("No message ID stored, sending new message instead")
            return await self._send_message_with_retry(message)
            
        for attempt in range(max_retries):
            try:
                # Rate limiting
                if attempt > 0:
                    await asyncio.sleep(self.config.MESSAGE_RATE_LIMIT)
                
                await self.bot.edit_message_text(
                    chat_id=self.config.CHANNEL_ID,
                    message_id=self.last_message_id,
                    text=message,
                    parse_mode="HTML",
                    disable_web_page_preview=True
                )
                
                logger.info(f"Message edited successfully, ID: {self.last_message_id}")
                return True
                
            except RetryAfter as e:
                retry_after = float(e.retry_after) + 1
                logger.warning(f"Rate limited. Retrying after {retry_after} seconds")
                await asyncio.sleep(retry_after)
                
            except TimedOut:
                logger.warning(f"Message edit timeout (attempt {attempt + 1})")
                await asyncio.sleep(float(2 ** attempt))
                
            except TelegramError as e:
                if "message is not modified" in str(e).lower():
                    logger.info("Message content unchanged, skipping edit")
                    return True
                elif "message to edit not found" in str(e).lower():
                    logger.warning("Original message not found, sending new message")
                    self.last_message_id = None
                    return await self._send_message_with_retry(message)
                elif "chat not found" in str(e).lower():
                    logger.error(f"Channel not found: {self.config.CHANNEL_ID}")
                    return False
                else:
                    logger.warning(f"Telegram error: {e} (attempt {attempt + 1})")
                    await asyncio.sleep(2 ** attempt)
                    
            except Exception as e:
                logger.error(f"Unexpected error editing message: {e}")
                await asyncio.sleep(2 ** attempt)
        
        logger.error(f"Failed to edit message after {max_retries} attempts")
        # Fallback to sending new message
        self.last_message_id = None
        return await self._send_message_with_retry(message)
    
    async def send_startup_message(self) -> bool:
        """Send bot startup notification"""
        message = self.formatter.format_startup_message()
        return await self._send_message_with_retry(message)
    
    async def send_shutdown_message(self) -> bool:
        """Send bot shutdown notification"""
        message = self.formatter.format_shutdown_message()
        return await self._send_message_with_retry(message)
    
    async def test_connection(self) -> bool:
        """Test bot and API connections"""
        try:
            # Test Telegram bot
            bot_info = await self.bot.get_me()
            logger.info(f"Bot connected: @{bot_info.username}")
            
            # Test API
            async with self.api_client:
                tokens = await self.api_client.get_trending_tokens()
                logger.info(f"API connected: {len(tokens) if tokens else 0} tokens available")
            
            # Test channel access
            try:
                chat = await self.bot.get_chat(self.config.CHANNEL_ID)
                logger.info(f"Channel access confirmed: {chat.title}")
            except TelegramError as e:
                logger.error(f"Channel access error: {e}")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
    
    async def get_bot_status(self) -> Dict[str, Any]:
        """Get current bot status"""
        return {
            'last_update': self.last_update_time.isoformat() if self.last_update_time else None,
            'channel_id': self.config.CHANNEL_ID,
            'api_endpoint': self.config.API_ENDPOINT,
            'update_interval': f"{self.config.POST_INTERVAL_HOURS} hours",
            'max_tokens': self.config.MAX_TOKENS_DISPLAY
        }
    
    async def cleanup(self):
        """Clean up resources"""
        try:
            await self.api_client.close()
            logger.info("Bot cleanup completed")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
