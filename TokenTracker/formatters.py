"""
Message formatting utilities for Telegram bot
Handles creation of formatted messages with emojis and proper layout
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone

from config import Config

logger = logging.getLogger(__name__)

class MessageFormatter:
    """Formats messages for Telegram channel posts"""
    
    def __init__(self, config: Config):
        self.config = config
        self.emojis_enabled = config.ENABLE_EMOJIS
        
        # Emoji mappings
        self.status_emojis = {
            'trending': '📈',
            'up': '🟢',
            'down': '🔴',
            'neutral': '⚪',
            'graduated': '🎓',
            'bonding': '🔗',
            'new': '🆕',
            'warning': '⚠️',
            'error': '❌',
            'success': '✅',
            'info': 'ℹ️',
            'fire': '🔥',
            'rocket': '🚀',
            'chart': '📊'
        }
    
    def format_trending_tokens_message(self, tokens: List[Dict[str, Any]], bonding_tokens: Optional[List[Dict[str, Any]]] = None) -> str:
        """Format trending tokens into a clean numbered list with bonding curve section"""
        
        # Header with trophy emoji, title and timestamp
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        header = "🏆 <b>Top Trending Coins on SUI:</b>\n"
        header += f"🕒 Last updated: {timestamp}\n\n"
        
        # Main token entries - clean numbered format
        token_entries = []
        for i, token in enumerate(tokens[:self.config.MAX_TOKENS_DISPLAY], 1):
            entry = self._format_token_entry(token, i)
            token_entries.append(entry)
        
        message = header + "\n".join(token_entries)
        
        # Add bonding curve section if we have bonding tokens
        if bonding_tokens:
            message += "\n\n🔗 <b>Bonding Curve (2 tokens):</b>\n"
            for i, token in enumerate(bonding_tokens[:2], 1):
                bonding_entry = self._format_bonding_token_entry(token, i)
                message += f"\n{bonding_entry}"
        
        return message
    
    def _format_token_entry(self, token: Dict[str, Any], rank: int) -> str:
        """Format a single token entry matching the image design"""
        
        # Get token data
        name = token.get('name', 'Unknown')
        symbol = token.get('symbol', 'N/A')
        pool_id = token.get('pool_id', token.get('poolId', ''))
        
        # Price change and market cap data
        price_change_24h = token.get('price_change_24h', 0)
        market_cap = token.get('market_cap', 0)
        
        # Format price change with + or -
        if price_change_24h > 0:
            change_str = f"+{price_change_24h:.2f}%"
        elif price_change_24h < 0:
            change_str = f"{price_change_24h:.2f}%"
        else:
            change_str = "0%"
        
        # Format market cap in K/M format
        if market_cap >= 1_000_000:
            market_cap_str = f"{market_cap / 1_000_000:.2f}M"
        elif market_cap >= 1_000:
            market_cap_str = f"{market_cap / 1_000:.2f}K"
        else:
            market_cap_str = f"{market_cap:.0f}"
        
        # Get ranking emoji based on position
        rank_emoji = self._get_rank_emoji(rank)
        
        # Create clickable token name with link to blast.fun
        if pool_id:
            token_link = f'<a href="https://blast.fun/token/{pool_id}">{symbol}</a>'
        else:
            token_link = symbol
        
        # Format: "🥇 SYMBOL | +X.XX% | XXK"
        return f"{rank_emoji} {token_link} | {change_str} | {market_cap_str}"
    
    def _format_bonding_token_entry(self, token: Dict[str, Any], rank: int) -> str:
        """Format a bonding curve token entry with progress info"""
        
        # Get token data
        symbol = token.get('symbol', 'N/A')
        pool_id = token.get('pool_id', token.get('poolId', ''))
        
        # Get bonding curve progress
        bonding_progress = token.get('graduation_progress', 0)
        
        # Create clickable token name with link
        if pool_id:
            token_link = f'<a href="https://blast.fun/token/{pool_id}">{symbol}</a>'
        else:
            token_link = symbol
        
        # Create progress bar
        progress_bar = self._create_progress_bar(bonding_progress)
        
        # Format: "1. SYMBOL [████████░░] 75.5%"
        return f"{rank}. {token_link} {progress_bar} {bonding_progress:.1f}%"
    
    def _create_progress_bar(self, percentage: float, length: int = 10) -> str:
        """Create a visual progress bar"""
        if percentage < 0:
            percentage = 0
        elif percentage > 100:
            percentage = 100
            
        filled = int((percentage / 100) * length)
        empty = length - filled
        
        bar = "█" * filled + "░" * empty
        return f"[{bar}]"
    
    def _get_rank_emoji(self, rank: int) -> str:
        """Get emoji for ranking position matching the image design"""
        rank_emojis = {
            1: "🥇",  # Gold medal
            2: "🥈",  # Silver medal  
            3: "🥉",  # Bronze medal
            4: "4️⃣",  # Number 4
            5: "5️⃣",  # Number 5
            6: "6️⃣",  # Number 6
            7: "7️⃣",  # Number 7
            8: "8️⃣",  # Number 8
            9: "9️⃣",  # Number 9
            10: "🔟", # Number 10
        }
        
        # For ranks beyond 10, just use the number
        if rank <= 10:
            return rank_emojis.get(rank, f"{rank}️⃣")
        else:
            return f"{rank}"
    
    def _format_number(self, value: float, max_decimals: int = 2) -> str:
        """Format number with appropriate precision"""
        if value == 0:
            return "0"
        elif value < 0.000001:
            return f"{value:.2e}"
        elif value < 0.01:
            return f"{value:.{max_decimals}f}".rstrip('0').rstrip('.')
        elif value < 1:
            return f"{value:.4f}".rstrip('0').rstrip('.')
        else:
            return f"{value:,.{max_decimals}f}".rstrip('0').rstrip('.')
    
    def _format_large_number(self, value: float) -> str:
        """Format large numbers with K, M, B suffixes"""
        if value >= 1e9:
            return f"{value/1e9:.2f}B"
        elif value >= 1e6:
            return f"{value/1e6:.2f}M"
        elif value >= 1e3:
            return f"{value/1e3:.2f}K"
        else:
            return f"{value:.2f}"
    
    def _format_percentage(self, value: float) -> str:
        """Format percentage change"""
        sign = "+" if value > 0 else ""
        return f"{sign}{value:.2f}%"
    
    def _get_change_emoji(self, change: float) -> str:
        """Get emoji based on price change"""
        if change > 5:
            return self._get_emoji('rocket')
        elif change > 0:
            return self._get_emoji('up')
        elif change < -5:
            return self._get_emoji('down')
        elif change < 0:
            return self._get_emoji('down')
        else:
            return self._get_emoji('neutral')
    
    def _get_emoji(self, key: str) -> str:
        """Get emoji if enabled, otherwise return empty string"""
        if self.emojis_enabled:
            return self.status_emojis.get(key, '')
        return ''
    
    def format_error_message(self, title: str, description: str) -> str:
        """Format error message"""
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        
        message = f"{self._get_emoji('error')} <b>{title}</b>\n"
        message += f"📅 {timestamp}\n\n"
        message += f"{description}\n\n"
        message += f"{self._get_emoji('info')} The bot will retry automatically."
        
        return message
    
    def format_empty_state_message(self) -> str:
        """Format message when no tokens are available"""
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        
        message = f"{self._get_emoji('info')} <b>No Trending Tokens Available</b>\n"
        message += f"📅 {timestamp}\n\n"
        message += "No trending tokens data is currently available from blast.fun.\n"
        message += "This could be due to:\n"
        message += "• API maintenance\n"
        message += "• No active trading activity\n"
        message += "• Temporary data processing delay\n\n"
        message += f"{self._get_emoji('info')} Updates will resume automatically."
        
        return message
    
    def format_startup_message(self) -> str:
        """Format bot startup message"""
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        
        message = f"{self._get_emoji('success')} <b>Blast.fun Trending Bot Started</b>\n"
        message += f"📅 {timestamp}\n\n"
        message += f"🤖 Bot is now monitoring trending tokens\n"
        message += f"📊 Posting top {self.config.MAX_TOKENS_DISPLAY} tokens\n"
        message += f"⏰ Update interval: {self.config.POST_INTERVAL_MINUTES} minute(s)\n"
        message += f"🎯 Data source: blast.fun"
        
        return message
    
    def format_shutdown_message(self) -> str:
        """Format bot shutdown message"""
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        
        message = f"{self._get_emoji('warning')} <b>Bot Shutdown</b>\n"
        message += f"📅 {timestamp}\n\n"
        message += "The trending tokens bot has been stopped.\n"
        message += "Updates will resume when the bot is restarted."
        
        return message
