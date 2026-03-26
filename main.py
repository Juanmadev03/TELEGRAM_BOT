#####LIBRERIAS
from telegram import Update,ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes,filters,MessageHandler
from openpyxl import Workbook
from datetime import datetime
###INICIALIZADOR DEL BOT
TOKEN = ""  #<-----"PON AQUI EL TOKEN DEL BOT"

app = ApplicationBuilder().token(TOKEN).build()



# Base de datos simple en memoria
users = {}
notes = {}
meetings = {}
clientes = {}

# Seleccionar Idiomas
TEXT = {
    "es": {
        "lang": "Selecciona idioma / Select language",
        "menu": "Comandos:\n/nota\n/ver_notas\n/reunion\n/ver_reuniones\n/cliente",
        "nota": "Escribe la nota",
        "reunion": "Escribe: fecha - descripcion",
        "cliente": "Escribe: cliente - producto"
    },
    "en": {
        "lang": "Select language / Selecciona idioma",
        "menu": "Commands:\n/note\n/view_notes\n/meeting\n/view_meetings\n/client",
        "nota": "Write the note",
        "reunion": "Write: date - description",
        "cliente": "Write: client - product"
    }
}

# START
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [["Español", "English"]]
    await update.message.reply_text(
        "Selecciona idioma / Select language",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )

# IDIOMA
async def idioma(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text

    if text == "Español":
        users[user_id] = "es"
    elif text == "English":
        users[user_id] = "en"
    else:
        return

    lang = users[user_id]
    await update.message.reply_text(TEXT[lang]["menu"])

# NOTAS
async def nota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.id
    lang = users.get(user, "es")

    await update.message.reply_text(TEXT[lang]["nota"])
    context.user_data["modo"] = "nota"

async def ver_notas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.id
    user_notes = notes.get(user, [])

    if not user_notes:
        await update.message.reply_text("No hay notas")
        return

    await update.message.reply_text("\n".join(user_notes))

# REUNIONES
async def reunion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.id
    lang = users.get(user, "es")

    await update.message.reply_text(TEXT[lang]["reunion"])
    context.user_data["modo"] = "reunion"

async def ver_reuniones(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.id
    data = meetings.get(user, [])

    if not data:
        await update.message.reply_text("No hay reuniones")
        return

    await update.message.reply_text("\n".join(data))

# CLIENTES
async def cliente(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.id
    lang = users.get(user, "es")

    await update.message.reply_text(TEXT[lang]["cliente"])
    context.user_data["modo"] = "cliente"

# EXCEL
async def exportar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.id

    wb = Workbook()

    # HOJA NOTAS
    ws1 = wb.active
    ws1.title = "Notas"
    ws1.append(["Notas"])

    for n in notes.get(user, []):
        ws1.append([n])

    # HOJA REUNIONES
    ws2 = wb.create_sheet("Reuniones")
    ws2.append(["Reuniones"])

    for r in meetings.get(user, []):
        ws2.append([r])

    # HOJA CLIENTES
    ws3 = wb.create_sheet("Clientes")
    ws3.append(["Cliente - Producto"])

    for c in clientes.get(user, []):
        ws3.append([c])

    # guardar archivo
    filename = f"agenda_{user}.xlsx"
    wb.save(filename)

    # enviar archivo
    await update.message.reply_document(document=open(filename, "rb"))
# MANEJADOR GENERAL
async def texto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.id
    text = update.message.text
    modo = context.user_data.get("modo")

    if modo == "nota":
        notes.setdefault(user, []).append(text)
        await update.message.reply_text("Nota guardada")

    elif modo == "reunion":
        meetings.setdefault(user, []).append(text)
        await update.message.reply_text("Reunión guardada")

    elif modo == "cliente":
        clientes.setdefault(user, []).append(text)
        await update.message.reply_text("Cliente guardado")

# Comando
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("nota", nota))
app.add_handler(CommandHandler("ver_notas", ver_notas))
app.add_handler(CommandHandler("reunion", reunion))
app.add_handler(CommandHandler("ver_reuniones", ver_reuniones))
app.add_handler(CommandHandler("cliente", cliente))
app.add_handler(CommandHandler("exportar", exportar))

app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, idioma))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, texto))

app.run_polling()