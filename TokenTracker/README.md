# Blast.fun Trending Tokens Telegram Bot

A fully automated Telegram bot that posts trending cryptocurrency tokens from blast.fun to your Telegram channel every 6 hours.

## ✅ Current Status

- **API Connection**: ✅ Successfully connecting to blast.fun API
- **Data Processing**: ✅ Processing 20 tokens with full market data
- **Bot Logic**: ✅ All components working correctly
- **Scheduling**: ✅ Automated posting every 6 hours
- **Formatting**: ✅ Rich message formatting with emojis and progress bars

## 🚧 Setup Required

The bot is ready to work but needs **Telegram channel access**. Follow these steps:

### 1. Add Bot to Your Channel

1. Open your Telegram channel
2. Go to **Channel Settings** > **Administrators**
3. Click **Add Administrator**
4. Search for your bot username (get it from @BotFather)
5. Add the bot with these permissions:
   - ✅ Post Messages
   - ✅ Edit Messages
   - ❌ Delete Messages (optional)

### 2. Get Correct Channel ID

The bot is currently trying to access channel ID: `1002838480121`

If this isn't working, try these alternatives:

**Option A: Use Channel Username**
- If your channel is public, use format: `@yourchannel`
- Update the `TELEGRAM_CHANNEL_ID` secret to: `@yourchannel`

**Option B: Get Numeric Channel ID**
1. Forward a message from your channel to @userinfobot
2. It will show the channel ID (usually starts with -100)
3. Use that exact number in `TELEGRAM_CHANNEL_ID`

### 3. Test the Setup

Once you've added the bot as admin:
1. The bot will automatically retry sending messages
2. Check your channel for the trending tokens update
3. Updates will appear every 6 hours automatically

## 📊 What the Bot Posts

The bot posts the **top 5 trending tokens** with:

- 💰 Current price
- 📊 Market cap  
- 🔄 24h trading volume
- 📈 24h price change
- 🔗 Bonding curve progress (toward $420K graduation)
- 👥 Holder count
- 💎 Liquidity information
- 👤 Creator information (if available)

## ⚙️ Configuration

Current settings (customizable via environment variables):

- **Update Interval**: 6 hours
- **Tokens Displayed**: Top 5
- **API Source**: blast.fun trending data
- **Message Format**: HTML with emojis

## 🔧 Technical Details

- **Language**: Python 3.11
- **API Client**: aiohttp with retry logic
- **Telegram Library**: python-telegram-bot
- **Scheduler**: APScheduler for automated posting
- **Error Handling**: Comprehensive retry mechanisms
- **Data Processing**: Real-time blast.fun API integration

## 📝 Sample Output

```
📊 Top Trending Tokens on Blast.fun
📅 2025-08-20 17:40 UTC

1. TokenName (SYMBOL)
📍 0x1234...5678
💰 $0.000123
📊 Market Cap: $45.2K
📈 24h Change: +15.67%
🔄 24h Trades: 156
👥 Holders: 89
💎 Liquidity: $12.5K
🔗 Bonding Curve: [████░░░░░░] 40.5%
🚀 Strong momentum

────────────────────────────────
ℹ️ Data from blast.fun
📈 Updates every 6h
```

## 🚀 Ready to Deploy

The bot is fully functional and will start posting immediately once channel access is configured!