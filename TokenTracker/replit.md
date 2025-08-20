# Overview

A fully functional Telegram bot that automatically posts trending cryptocurrency token data from blast.fun to a Telegram channel. The bot connects to specialized blast.fun API endpoints (graduating and graduated tokens), processes real market data including market cap, price changes, and bonding curve progress, then formats this information into a clean, numbered list with clickable token names linking to blast.fun token pages. Features include automated scheduling every 1 minute for real-time updates, message editing instead of new posts to keep channels clean, comprehensive error handling, retry mechanisms, and real-time data processing with authentic market values.

# User Preferences

Preferred communication style: Simple, everyday language.
Image support: Posts can include images with the trending tokens data as caption.

# System Architecture

## Core Components

**Event-Driven Architecture**: The system uses an asynchronous, scheduled architecture with the following main components:

- **Main Entry Point** (`main.py`): Handles application startup, configuration validation, and error handling
- **Telegram Bot** (`telegram_bot.py`): Manages message sending, API integration, and Telegram-specific operations
- **API Client** (`api_client.py`): Handles HTTP requests to blast.fun with connection pooling and retry logic
- **Scheduler** (`scheduler.py`): Manages automated posting intervals using APScheduler
- **Message Formatter** (`formatters.py`): Creates structured, emoji-rich messages for Telegram
- **Configuration** (`config.py`): Centralized environment-based configuration management

**Asynchronous Design**: Built entirely on Python's asyncio framework for efficient I/O operations and concurrent request handling.

**Error Recovery**: Multi-layer error handling including API retries, Telegram rate limiting, and graceful degradation when services are unavailable.

## Data Flow

1. **Scheduler** triggers periodic updates based on configured intervals
2. **API Client** fetches trending token data from blast.fun endpoint
3. **Message Formatter** processes raw data into structured Telegram messages
4. **Telegram Bot** sends formatted messages to the configured channel
5. **Error handlers** manage failures at each step with appropriate fallbacks

## Configuration Management

Environment-variable driven configuration system supporting:
- Bot credentials and channel settings
- API endpoints and timeout configurations
- Posting schedules and message formatting options
- Error handling and retry parameters
- Feature toggles (emojis, immediate start, etc.)

## Message Processing

**Template-Based Formatting**: Uses structured message templates with:
- Header sections with timestamps
- Numbered token listings with metrics
- Emoji indicators for status and trends
- Footer sections with disclaimers
- Error message templates for failure scenarios

# External Dependencies

## Core Services
- **Telegram Bot API**: Primary message delivery platform via python-telegram-bot library
- **blast.fun API**: Source for trending cryptocurrency token data via custom HTTP client

## Python Libraries
- **aiohttp**: Async HTTP client for API requests
- **python-telegram-bot**: Telegram Bot API wrapper
- **APScheduler**: Job scheduling and automation
- **asyncio**: Core async framework

## Infrastructure Requirements
- Environment variables for configuration (BOT_TOKEN, CHANNEL_ID, API_ENDPOINT)
- File system access for logging
- Network connectivity for API and Telegram services
- Python 3.7+ runtime environment