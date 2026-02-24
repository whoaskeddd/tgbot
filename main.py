import os
import logging
from datetime import datetime, time
from pathlib import Path

from dotenv import load_dotenv
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler, JobQueue

from database import init_db, add_user, get_user, get_all_users, delete_user
from weather import WeatherAPI

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
API_KEY = os.getenv("OPENWEATHERMAP_API_KEY", "")
MORNING_HOUR = int(os.getenv("MORNING_HOUR", 7))
EVENING_HOUR = int(os.getenv("EVENING_HOUR", 18))

weather_api = WeatherAPI(API_KEY)

CITY = 0


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to Weather Bot! 🌤️\n\n"
        "I can send you daily weather updates.\n"
        "Use /setcity to set your city\n"
        "Use /mycity to see your current city\n"
        "Use /delete to remove your subscription"
    )


async def set_city_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Please enter your city name:")
    return CITY


async def set_city_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    city = update.message.text.strip()
    
    weather = weather_api.get_current_weather(city)
    if weather:
        user_id = update.effective_user.id
        username = update.effective_user.username or f"User_{user_id}"
        add_user(user_id, username, city)
        
        await update.message.reply_text(
            f"City set to {weather['city']}, {weather['country']}!\n"
            f"You'll receive weather updates daily."
        )
    else:
        await update.message.reply_text(
            "City not found. Please try again with /setcity"
        )
    return ConversationHandler.END


async def set_city_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("City selection cancelled.")
    return ConversationHandler.END


async def my_city_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = get_user(user_id)
    
    if user:
        await update.message.reply_text(f"Your current city: {user['city']}")
    else:
        await update.message.reply_text("You haven't set a city yet. Use /setcity to set one.")


async def delete_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    delete_user(user_id)
    await update.message.reply_text("Your subscription has been deleted. Use /setcity to start again.")


async def weather_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = get_user(user_id)
    
    if user:
        city = user["city"]
        weather_msg = weather_api.format_weather_message(city, is_today=True)
        await update.message.reply_text(weather_msg)
    else:
        await update.message.reply_text("Please set your city first with /setcity")


async def send_morning_weather(context: ContextTypes.DEFAULT_TYPE):
    app = context.application
    users = get_all_users()
    for user in users:
        try:
            weather_msg = weather_api.format_weather_message(user["city"], is_today=True)
            await app.bot.send_message(chat_id=user["user_id"], text=weather_msg)
        except Exception as e:
            logger.error(f"Failed to send morning weather to {user['user_id']}: {e}")


async def send_evening_weather(context: ContextTypes.DEFAULT_TYPE):
    app = context.application
    users = get_all_users()
    for user in users:
        try:
            weather_msg = weather_api.format_weather_message(user["city"], is_today=False)
            await app.bot.send_message(chat_id=user["user_id"], text=weather_msg)
        except Exception as e:
            logger.error(f"Failed to send evening weather to {user['user_id']}: {e}")


def main():
    init_db()
    
    application = Application.builder().token(TOKEN).build()
    
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("setcity", set_city_start)],
        states={
            CITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, set_city_received)]
        },
        fallbacks=[CommandHandler("cancel", set_city_cancel)]
    )
    
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(conv_handler)
    application.add_handler(CommandHandler("mycity", my_city_command))
    application.add_handler(CommandHandler("delete", delete_command))
    application.add_handler(CommandHandler("weather", weather_command))
    
    job_queue = application.job_queue
    
    job_queue.run_daily(send_morning_weather, time=time(MORNING_HOUR, 0))
    job_queue.run_daily(send_evening_weather, time=time(EVENING_HOUR, 0))
    
    logger.info("Bot started. Press Ctrl+C to stop.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
