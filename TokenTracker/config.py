"""
Configuration management for the Telegram bot
Handles environment variables and default settings
"""

import os
from typing import Optional

class Config:
    """Configuration class for bot settings"""
    
    def __init__(self):
        # Telegram Bot Configuration
        self.BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
        self.CHANNEL_ID: str = os.getenv("TELEGRAM_CHANNEL_ID", "1002838480121")
        # Override with working channel format
        if self.CHANNEL_ID == "1002838480121":
            self.CHANNEL_ID = "@blast_trendings"
        
        # API Configuration - Updated endpoints for better data
        self.API_ENDPOINT: str = os.getenv(
            "API_ENDPOINT", 
            "https://steep-thunder-1d39.vapexmeli1.workers.dev/"
        )
        
        # API endpoint configurations for different token categories
        self.GRADUATING_ENDPOINT = self.API_ENDPOINT.rstrip('/') + "/?category=graduating&sortField=bondingCurve&sortDirection=DESC&pageSize=3"
        self.GRADUATED_ENDPOINT = self.API_ENDPOINT.rstrip('/') + "/?category=graduated&sortField=lastTradeAt&sortDirection=DESC&pageSize=2"
        self.BONDING_CURVE_ENDPOINT = self.API_ENDPOINT.rstrip('/') + "/?category=graduating&sortField=bondingCurve&sortDirection=DESC&pageSize=2"
        self.API_TIMEOUT: int = int(os.getenv("API_TIMEOUT", "30"))
        
        # Scheduling Configuration - Changed to 1 minute intervals
        self.POST_INTERVAL_MINUTES: int = int(os.getenv("POST_INTERVAL_MINUTES", "1"))
        self.IMMEDIATE_START: bool = os.getenv("IMMEDIATE_START", "true").lower() == "true"
        
        # Message Configuration
        self.MAX_TOKENS_DISPLAY: int = int(os.getenv("MAX_TOKENS_DISPLAY", "5"))
        self.ENABLE_EMOJIS: bool = os.getenv("ENABLE_EMOJIS", "true").lower() == "true"
        
        # Error Handling Configuration
        self.MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))
        self.RETRY_DELAY: int = int(os.getenv("RETRY_DELAY", "5"))
        
        # Rate Limiting
        self.MESSAGE_RATE_LIMIT: float = float(os.getenv("MESSAGE_RATE_LIMIT", "1.0"))
        
        # Image Configuration
        self.POST_IMAGE_PATH: str = os.getenv("POST_IMAGE_PATH", "./attached_assets/photo_2025-08-20_20-03-04_1755713017425.jpg")
        
    def validate(self) -> bool:
        """Validate required configuration"""
        required_fields = [
            ("TELEGRAM_BOT_TOKEN", self.BOT_TOKEN),
            ("TELEGRAM_CHANNEL_ID", self.CHANNEL_ID),
        ]
        
        missing_fields = [field for field, value in required_fields if not value]
        
        if missing_fields:
            print(f"Missing required configuration: {', '.join(missing_fields)}")
            return False
            
        return True
    
    def get_schedule_time(self) -> str:
        """Get schedule time in HH:MM format"""
        schedule_time = os.getenv("SCHEDULE_TIME", "09:00")
        return schedule_time
    
    def is_debug_mode(self) -> bool:
        """Check if debug mode is enabled"""
        return os.getenv("DEBUG", "false").lower() == "true"
    
    def __str__(self) -> str:
        """String representation of config (excluding sensitive data)"""
        return f"""
Bot Configuration:
- Channel ID: {self.CHANNEL_ID}
- API Endpoint: {self.API_ENDPOINT}
- Post Interval: {self.POST_INTERVAL_HOURS} hours
- Max Tokens: {self.MAX_TOKENS_DISPLAY}
- Debug Mode: {self.is_debug_mode()}
"""
