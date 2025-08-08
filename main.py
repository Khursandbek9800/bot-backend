import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
from fastapi.middleware.cors import CORSMiddleware

from firebase_admin import credentials, firestore, initialize_app, auth
from oauth2client.service_account import ServiceAccountCredentials
import gspread
from fastapi import FastAPI, Request
import firebase_admin
import uvicorn
from threading import Thread

# === Configuration ===
class Config:
    BOT_TOKEN = os.getenv("BOT_TOKEN", "7755578014:AAGC07F-G_xmF-vXP3VZz-8SRO1CRFXZDoA")
    WEBAPP_URL = os.getenv("WEBAPP_URL", "https://uzkaif.loca.lt/")
    FIREBASE_CREDENTIALS = os.getenv("FIREBASE_CREDENTIALS_PATH", "uzBotUsers.json")
    SHEETS_CREDENTIALS = os.getenv("SHEETS_CREDENTIALS_PATH", "uzkaif-users-credentials.json")
    SHEET_NAME = os.getenv("SHEET_NAME", "uzkaifusers")
    LOG_LEVEL = logging.INFO

# === Logging Setup ===
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=Config.LOG_LEVEL
)
logger = logging.getLogger(__name__)

# === Firebase Initialization ===
def init_firebase():
    try:
        if not os.path.exists(Config.FIREBASE_CREDENTIALS):
            raise FileNotFoundError(f"Firebase credentials file not found at {Config.FIREBASE_CREDENTIALS}")
        cred = credentials.Certificate(Config.FIREBASE_CREDENTIALS)
        initialize_app(cred)
        logger.info("✅ Firebase initialized successfully")
        return firestore.client()
    except Exception as e:
        logger.error(f"❌ Firebase initialization failed: {e}")
        return None

db = init_firebase()

# ✅ === Firebase Custom Token Generator ===
def create_firebase_token(telegram_id):
    try:
        uid = str(telegram_id)
        token = auth.create_custom_token(uid)

        return token.decode("utf-8")
    except Exception as e:
        logger.error(f"❌ Failed to create Firebase token: {e}")
        return None

# === Google Sheets ===
def append_to_google_sheet(user_data):
    try:
        scope = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive'
        ]

        if not os.path.exists(Config.SHEETS_CREDENTIALS):
            logger.error(f"❌ Google Sheets credentials file not found at {Config.SHEETS_CREDENTIALS}")
            return False

        creds = ServiceAccountCredentials.from_json_keyfile_name(
            Config.SHEETS_CREDENTIALS,
            scope
        )

        from datetime import datetime
        current_time = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')

        client = gspread.authorize(creds)
        spreadsheet = client.open(Config.SHEET_NAME)
        sheet = spreadsheet.sheet1
        try:
            records = sheet.get_all_records()
        except:
            records = []

        user_exists = False
        telegram_id = str(user_data.get("telegramId", ""))

        for i, record in enumerate(records, start=2):
            if str(record.get('TelegramID', '')) == telegram_id:
                sheet.update_cell(i, 4, current_time)
                logger.info(f"✅ Updated last active time for user {telegram_id} to {current_time}")
                user_exists = True
                break

        if not user_exists:
            row_data = [
                telegram_id,
                user_data.get("firstName", ""),
                user_data.get("username", ""),
                current_time
            ]
            sheet.append_row(row_data)
            logger.info(f"✅ Added new user to Google Sheets: {telegram_id}")

        return True
    except Exception as e:
        logger.error(f"❌ Unexpected error in append_to_google_sheet: {str(e)}", exc_info=True)
        return False

# === Firestore User Repository ===
class UserRepository:
    @staticmethod
    def save_user(user_data: dict):
        if not db:
            logger.warning("⚠️ Firestore not initialized - skipping user save")
            return False
        try:
            required_fields = ["telegramId", "firstName"]
            if not all(field in user_data for field in required_fields):
                raise ValueError("Missing required user fields")

            user_ref = db.collection("users").document(str(user_data["telegramId"]))
            user_data.update({
                "lastUpdated": firestore.SERVER_TIMESTAMP,
                "isActive": True,
                "role": "user"
            })
            user_ref.set(user_data, merge=True)
            logger.info(f"👤 User saved/updated: {user_data['telegramId']}")
            return True
        except Exception as e:
            logger.error(f"❌ Error saving user {user_data.get('telegramId', 'unknown')}: {e}")
            return False

# ✅ === Async background task after /start
async def post_start_tasks(user_data):
    try:
        UserRepository.save_user(user_data)
        append_to_google_sheet(user_data)
    except Exception as e:
        logger.error(f"❌ Error in post_start_tasks: {e}")

# ✅ === /start Handler (Instant Boshlash)
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    logger.info(f"🚀 /start command from {user.id} ({user.username})")

    user_data = {
        "telegramId": user.id,
        "username": user.username or "",
        "firstName": user.first_name or "",
        "lastName": user.last_name or "",
        "languageCode": user.language_code or "uz",
        "firstSeen": firestore.SERVER_TIMESTAMP
    }

    # 1️⃣ Show Boshlash IMMEDIATELY with fallback token
    token = create_firebase_token(user.id)
    web_url = f"{Config.WEBAPP_URL}?token={token}" if token else Config.WEBAPP_URL

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(
            text="🚀 Boshlash",
            web_app=WebAppInfo(url=web_url)
        )]
    ])

    await update.message.reply_text(
        text="👋 Massaj topish platformasiga xush kelibsiz!\n\n"
             "Xizmatlardan foydalanish uchun quyidagi tugmani bosing 👇",
        reply_markup=keyboard
    )

    # 2️⃣ Run Firebase + Sheets in background
    context.application.create_task(post_start_tasks(user_data))

# === WebApp Data Handler ===
async def handle_web_app_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        web_app_data = update.message.web_app_data
        logger.info(f"📦 Received WebApp data: {web_app_data.data}")
        await update.message.reply_text("✅ Ma'lumot qabul qilindi! Rahmat!")
    except Exception as e:
        logger.error(f"❌ Error processing WebApp data: {e}")
        await update.message.reply_text("❌ Xatolik yuz berdi. Iltimos, qayta urinib ko'ring.")

# === Error Handler ===
async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.error(f"⚠️ Update {update} caused error: {context.error}")
    if hasattr(update, "effective_message") and update.effective_message:
        await update.effective_message.reply_text("❌ Xatolik yuz berdi. Keyinroq urinib ko'ring.")

# === Bot Startup Hook ===
async def on_startup(app):
    logger.info("🤖 Bot is initialized and ready")



# === FastAPI App for Firebase Auth Token ===
fastapi_app = FastAPI()

# ✅ Add CORS middleware before routes
fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://uzkaif.loca.lt",
        "http://localhost:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)



@fastapi_app.post("/api/firebase-token")
async def get_token(request: Request):
    data = await request.json()
    user_id = str(data.get("user_id"))
    username = data.get("username", "Unknown")

    try:
        user = auth.get_user(user_id)
    except:
        user = auth.create_user(uid=user_id, display_name=username)

    token = auth.create_custom_token(user_id)
    return {"token": token.decode() if isinstance(token, bytes) else token}

# === Run FastAPI and Telegram Bot Simultaneously ===
def run_fastapi():
    uvicorn.run(fastapi_app, host="0.0.0.0", port=5050)

def run_telegram_bot():
    try:
        application = ApplicationBuilder() \
            .token(Config.BOT_TOKEN) \
            .post_init(on_startup) \
            .build()

        application.add_handler(CommandHandler("start", start))
        application.add_handler(MessageHandler(filters.StatusUpdate.WEB_APP_DATA, handle_web_app_data))
        application.add_error_handler(error_handler)

        logger.info("🚀 Bot is running in polling mode...")
        application.run_polling(drop_pending_updates=True)
    except Exception as e:
        logger.critical(f"❌ Failed to start bot: {e}")

if __name__ == "__main__":
    Thread(target=run_fastapi).start()
    run_telegram_bot()
