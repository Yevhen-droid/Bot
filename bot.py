import os
import json
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")

# ====== НАЛАШТУВАННЯ ======
FOUNDERS = {5146505782, 1630189279}  # ← встав свій Telegram ID

staff = {}        # user_id: rank
muted = set()
records = []
last_messages = []

RANK_NAMES = {
    5: "Засновник",
    4: "Старший адмін",
    3: "Молодший адмін",
    2: "Старший модератор",
    1: "Молодший модератор"
}

def get_rank(user_id):
    if user_id in FOUNDERS:
        return 5
    return staff.get(user_id, 0)

# ====== START ======
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Бот запущено 🚀\n/help")

# ====== HELP ======
async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Команди:\n/start\n/help\n/hack")

# ====== MENU ======
async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    rank = get_rank(update.effective_user.id)

    commands = {
        "/addadmin": 4,
        "/deladmin": 4,
        "/moder": 4,
        "/staff": 1,
        "/record": 2,
        "/records": 2,
        "/mut": 2,
        "/unmute": 2,
        "/otvet": 1,
        "/last": 3,
        "/sendfile": 3,
        "/remind": 3,
        "/hack": 3
    }

    text = "👑 Панель адміністрації:\n\n"
    for cmd, need in commands.items():
        if rank >= need:
            text += f"{cmd} ✅\n"
        else:
            text += f"{cmd} 🔒\n"

    await update.message.reply_text(text)

# ====== HACK ======
async def hack(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if get_rank(update.effective_user.id) < 3:
        await update.message.reply_text("🔒 Недостатній ранг")
        return
    await update.message.reply_text("💻 Доступ дозволено")

# ====== ADD ADMIN ======
async def addadmin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if get_rank(update.effective_user.id) < 4:
        return
    user_id = int(context.args[0])
    staff[user_id] = 1
    await update.message.reply_text("Додано молодшого модератора ✅")

# ====== DELETE ADMIN ======
async def deladmin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if get_rank(update.effective_user.id) < 4:
        return
    user_id = int(context.args[0])
    if staff.get(user_id) == 1:
        del staff[user_id]
        await update.message.reply_text("Видалено ❌")
    else:
        await update.message.reply_text("Можна видаляти лише ранг 1")

# ====== MODER ======
async def moder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if get_rank(update.effective_user.id) < 4:
        return
    action = context.args[0]
    user_id = int(context.args[1])

    if user_id not in staff:
        return

    if action == "+" and staff[user_id] < 4:
        staff[user_id] += 1
    elif action == "-" and staff[user_id] > 1:
        staff[user_id] -= 1

    await update.message.reply_text("Ранг оновлено")

# ====== STAFF LIST ======
async def staff_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "👑 Адміністрація:\n\n"

    for f in FOUNDERS:
        text += f"{f} — {RANK_NAMES[5]}\n"

    for uid, r in staff.items():
        text += f"{uid} — {RANK_NAMES[r]}\n"

    await update.message.reply_text(text)

# ====== RECORD ======
async def record(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if get_rank(update.effective_user.id) < 2:
        return
    text = " ".join(context.args)
    records.append(text)
    await update.message.reply_text("Запис збережено")

async def records_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if get_rank(update.effective_user.id) < 2:
        return
    await update.message.reply_text("\n".join(records))

# ====== MUTE ======
async def mut(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if get_rank(update.effective_user.id) < 2:
        return
    user_id = int(context.args[0])
    muted.add(user_id)
    await update.message.reply_text("Замучено")

async def unmute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if get_rank(update.effective_user.id) < 2:
        return
    user_id = int(context.args[0])
    muted.discard(user_id)
    await update.message.reply_text("Розмучено")

# ====== LAST ======
async def last(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if get_rank(update.effective_user.id) < 3:
        return
    await update.message.reply_text("\n".join(last_messages[-5:]))

# ====== OTvet ======
async def otvet(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if get_rank(update.effective_user.id) < 1:
        return
    user_id = int(context.args[0])
    text = " ".join(context.args[1:])
    await context.bot.send_message(user_id, text)

# ====== REMIND ======
async def remind(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if get_rank(update.effective_user.id) < 3:
        return
    user_id = int(context.args[0])
    text = " ".join(context.args[1:])
    await context.bot.send_message(user_id, f"⏰ Нагадування:\n{text}")

# ====== SEND FILE ======
async def sendfile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if get_rank(update.effective_user.id) < 3:
        return
    user_id = int(context.args[0])
    await context.bot.send_document(user_id, document=open("file.txt", "rb"))

# ====== MESSAGE LOGGER ======
async def log_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message:
        last_messages.append(update.message.text)

# ====== RUN ======
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_cmd))
app.add_handler(CommandHandler("menu", menu))
app.add_handler(CommandHandler("hack", hack))
app.add_handler(CommandHandler("addadmin", addadmin))
app.add_handler(CommandHandler("deladmin", deladmin))
app.add_handler(CommandHandler("moder", moder))
app.add_handler(CommandHandler("staff", staff_list))
app.add_handler(CommandHandler("record", record))
app.add_handler(CommandHandler("records", records_list))
app.add_handler(CommandHandler("mut", mut))
app.add_handler(CommandHandler("unmute", unmute))
app.add_handler(CommandHandler("last", last))
app.add_handler(CommandHandler("otvet", otvet))
app.add_handler(CommandHandler("remind", remind))
app.add_handler(CommandHandler("sendfile", sendfile))

app.run_polling()