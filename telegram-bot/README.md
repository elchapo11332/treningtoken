
# Telegram Bot + TokenTracker (Koyeb ready)

Ky ZIP përmban projektin tënd ekzistues **TokenTracker** dhe një nën-folder **telegram-bot** gati për deploy në Koyeb.

## Çfarë bën boti
- Dërgo një **foto me caption** te boti → e poston automatikisht në `TARGET_CHAT_ID` (kanal/grup).
- `/post <tekst>` → postim vetëm me tekst.
- `/whoami` → tregon ID-në tënde për ta vendosur si `ALLOWED_USER_ID` (opsionale).

## Environment Variables (Koyeb)
- `BOT_TOKEN` → token i botit nga BotFather.
- `TARGET_CHAT_ID` → ku do postojë (p.sh. kanal: `-100xxxxxxxxxx`).
- `ALLOWED_USER_ID` → (opsionale) lejo vetëm ID-në tënde për të postuar.

## Deploy në Koyeb
1. Krijo një *New App* dhe zgjidh repo ose upload këtë ZIP.
2. **Subdirectory**: vendos `telegram-bot` (sepse aplikacioni që starton është aty).
3. Run command: `npm start` (auto nga `package.json`).
4. Vendos env vars sipas mësipër.
5. Deploy ✅

## Përdorim
- Hap chat me botin → dërgo `/start`.
- Dërgo **foto + caption** → boti e poston në `TARGET_CHAT_ID`.
- Ose `/post Teksti jot` për tekst të pastër.

> Shënim: Nëse do default foto statike, vendose dhe thirre me `sendPhoto` në një komandë tjetër.
