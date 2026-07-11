# 🤖 KAI Chatbot

KAI Chatbot is an AI-powered chatbot web application built with Flask,SQLite,HTML,CSS,JavaScript, and the Google Gemini API. It provides a clean, modern interface for chatting with an AI assistant while saving conversation history.

## Features

Chat with Google Gemini AI
Create multiple conversations
View previous chat history
Search conversations
Pin and unpin conversations
Delete conversations
Store chats in SQLite database
Fast and responsive interface
Clean white and purple UI

## Technologies Used

### Frontend
HTML5
CSS3
JavaScript
Font Awesome

### Backend
Python
Flask

### Database
SQLite

### AI Integration
Google Gemini 2.5 Flash API

## Project Structure

KAI-Chatbot/
│
├── app.py
├── database.py
├── gemini_api.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env
│
├── database/
│   └── chat.db
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
└── templates/
    └── index.html

## Installation

### 1. Clone the repository

bash
git clone https://github.com/YOUR_USERNAME/KAI-Chatbot.git


### 2. Navigate to the project folder

bash
cd KAI-Chatbot


### 3. Create a virtual environment

Windows

bash
python -m venv venv

### 4. Activate the virtual environment

bash
venv\Scripts\activate

### 5. Install required packages

bash
pip install -r requirements.txt

### 6. Create a `.env` file

env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY

### 7. Run the application

bash
python app.py

### 8. Open in your browser

http://127.0.0.1:5000

## Future Improvements

Dark Mode
File Upload Support
Voice Chat
AI Image Generation
Export Chat to PDF
User Authentication
Cloud Database Support
Rename Conversations

## 👩‍💻 Author

**Kasturi Nelapati**

## Acknowledgements

Flask
Google Gemini API
SQLite
Font Awesome