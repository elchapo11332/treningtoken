const TelegramBot = require("node-telegram-bot-api");
const express = require("express");

// ENV: BOT_TOKEN, TARGET_CHAT_ID, ALLOWED_USER_ID (optional)
const token = process.env.BOT_TOKEN;
if (!token) {
  console.error("Missing BOT_TOKEN env variable");
  process.exit(1);
}

const TARGET_CHAT_ID = process.env.TARGET_CHAT_ID; // e.g. -1001234567890 for channels
const ALLOWED_USER_ID = process.env.ALLOWED_USER_ID ? Number(process.env.ALLOWED_USER_ID) : null;

const bot = new TelegramBot(token, { polling: true });

// Simple ACL: only allow messages from ALLOWED_USER_ID if set
function isAllowed(msg) {
  if (!ALLOWED_USER_ID) return true;
  const fromId = msg.from?.id;
  return fromId === ALLOWED_USER_ID;
}

bot.onText(/\/start/, (msg) => {
  if (!isAllowed(msg)) return;
  const text = [
    "✅ Bot online!",
    "",
    "Komanda:",
    "• Dërgo një foto me caption → boti e poston te TARGET_CHAT_ID",
    "• /post <tekst> → postim vetëm me tekst",
    "• /whoami → tregon ID-në tënde (për ALLOWED_USER_ID)",
  ].join("\n");
  bot.sendMessage(msg.chat.id, text);
});

bot.onText(/\/whoami/, (msg) => {
  if (!isAllowed(msg)) return;
  bot.sendMessage(msg.chat.id, `👤 ID: ${msg.from?.id}\n💬 Chat ID: ${msg.chat.id}`);
});

bot.onText(/^\/post\s+([\s\S]+)/, async (msg, match) => {
  if (!isAllowed(msg)) return;
  const caption = match[1].trim();
  if (!TARGET_CHAT_ID) return bot.sendMessage(msg.chat.id, "❗️TARGET_CHAT_ID mungon në env.");
  try {
    await bot.sendMessage(TARGET_CHAT_ID, caption, { disable_web_page_preview: true });
    await bot.sendMessage(msg.chat.id, "✅ Postuar si tekst.");
  } catch (e) {
    await bot.sendMessage(msg.chat.id, "❌ S'deshta dot të postoj: " + e.message);
  }
});

bot.on("photo", async (msg) => {
  if (!isAllowed(msg)) return;
  if (!TARGET_CHAT_ID) return bot.sendMessage(msg.chat.id, "❗️TARGET_CHAT_ID mungon në env.");
  try {
    const photos = msg.photo || [];
    const best = photos[photos.length - 1]; // highest resolution
    const fileId = best.file_id;
    const caption = msg.caption || "";
    await bot.sendPhoto(TARGET_CHAT_ID, fileId, { caption });
    await bot.sendMessage(msg.chat.id, "✅ Foto u postua.");
  } catch (e) {
    await bot.sendMessage(msg.chat.id, "❌ Gabim gjatë postimit: " + e.message);
  }
});

// Keep-alive web server (Koyeb expects a listening port)
const app = express();
app.get("/", (_, res) => res.send("Telegram bot running ✅"));
const port = process.env.PORT || 3000;
app.listen(port, () => console.log("Server listening on", port));
