import telebot
from telebot import types
from docx import Document
from docx.shared import Inches
import os
from datetime import datetime

TOKEN = "8567540278:AAEeBw0uybwizl4TjqmbG9qURYLpyLE4Tnk"
bot = telebot.TeleBot(TOKEN)

user_data = {}

@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id, "Bugungi sanani kiriting (masalan 15.02.2026)")
    user_data[message.chat.id] = {"date": "", "homes": []}

@bot.message_handler(commands=['finish'])
def finish(message):
    chat_id = message.chat.id
    
    if chat_id not in user_data:
        return
    
    data = user_data[chat_id]
    document = Document()
    document.add_heading(f"Tekshiruv hisoboti - {data['date']}", level=1)

    for home in data["homes"]:
        document.add_paragraph(f"Ism Familiya: {home['name']}")
        document.add_picture(home["photo"], width=Inches(3))
        document.add_paragraph("Holati: Tekshirildi")
        document.add_paragraph("----------------------------------")

    file_name = f"hisobot_{chat_id}.docx"
    document.save(file_name)

    with open(file_name, "rb") as f:
        bot.send_document(chat_id, f)

    os.remove(file_name)
    user_data.pop(chat_id)

@bot.message_handler(content_types=['text'])
def get_name(message):
    chat_id = message.chat.id
    
    if chat_id not in user_data:
        return
    
    if user_data[chat_id]["date"] == "":
        user_data[chat_id]["date"] = message.text
        bot.send_message(chat_id, "Endi har bir uy uchun Ism Familiya yuboring.")
    else:
        user_data[chat_id]["current_name"] = message.text
        bot.send_message(chat_id, "Rasmni yuboring.")

@bot.message_handler(content_types=['photo'])
def get_photo(message):
    chat_id = message.chat.id
    
    file_info = bot.get_file(message.photo[-1].file_id)
    downloaded_file = bot.download_file(file_info.file_path)

    file_name = f"{chat_id}_{datetime.now().timestamp()}.jpg"
    
    with open(file_name, 'wb') as new_file:
        new_file.write(downloaded_file)

    user_data[chat_id]["homes"].append({
        "name": user_data[chat_id]["current_name"],
        "photo": file_name
    })

    bot.send_message(chat_id, "Saqlandi ✅ Yana ism yuboring yoki /finish bosing.")

bot.infinity_polling()
