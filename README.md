
# Twiggy Genie 🍽️

**AI-Powered Food Ordering Platform using Gemini AI, FastAPI and MCP**

Twiggy Genie allows users to order food through natural language conversations with an AI assistant. Users can search restaurants, explore menus, manage their cart, preview orders, place orders with confirmation, and track or cancel orders.

## 🚀 Features

- User registration and login
- Restaurant search by city and cuisine
- Restaurant menu browsing
- Add dishes to cart and view cart
- Order preview and confirmation
- Place, track and cancel orders
- AI-powered conversational food ordering
- MCP integration for AI tool calling
- Dietary preference and allergen validation
- Restaurant availability checks
- Visible AI tool calls and results in the chat interface

## 🖥️ Application Screenshots

### 1. Sign In

![Twiggy Genie Sign In](docs/screenshots/signin.png)

### 2. Dashboard

![Twiggy Genie Dashboard](docs/screenshots/dashboard.png)

### 3. AI Food Ordering Conversation

The following screenshots demonstrate restaurant discovery, menu browsing, cart management, and order preview through conversational AI.

![AI Ordering Demo - Restaurant Search](docs/screenshots/ai-ordering-demo1.png)

![AI Ordering Demo - Menu and Cart](docs/screenshots/ai-ordering-demo2.png)

![AI Ordering Demo - Order Preview](docs/screenshots/ai-ordering-demo3.png)

## 🛠️ Tech Stack

**Frontend**
- React
- Vite
- JavaScript
- CSS

**Backend**
- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic

**AI and Integration**
- Google Gemini AI
- Model Context Protocol (MCP)
- Python MCP SDK

## 📁 Project Structure

```text
Twiggy_Genie/
│
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   │   ├── auth.py
│   │   │   ├── cart.py
│   │   │   ├── chat.py
│   │   │   ├── eval.py
│   │   │   ├── menu.py
│   │   │   ├── orders.py
│   │   │   ├── restaurants.py
│   │   │   └── users.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── dependencies.py
│   │   ├── main.py
│   │   ├── mcp_server.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── security.py
│   │   └── seed.py
│   ├── .env.example
│   ├── eval.py
│   ├── evaluation_report.json
│   ├── requirements.txt
│   └── test_gemini.py
│
├── frontend/
│   ├── public/
│   └── src/
│       ├── api.js
│       ├── App.css
│       ├── App.jsx
│       ├── index.css
│       └── main.jsx
│
├── twiggy_genie_v1/
│   ├── dishes.csv
│   ├── dishes.json
│   ├── intents.json
│   ├── restaurants.csv
│   ├── restaurants.json
│   └── README.md
│
├── docs/
│   └── screenshots/
│       ├── signin.png
│       ├── dashboard.png
│       ├── ai-ordering-demo1.png
│       ├── ai-ordering-demo2.png
│       └── ai-ordering-demo3.png
│
├── tests/
├── .gitignore
├── ARCHITECTURE.md
└── README.md
```

## ⚙️ Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/Anshika31Kumari/Twiggy-Genie.git
cd Twiggy-Genie
```

### 2. Backend Setup

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment:

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file using `.env.example` and add your own Gemini API key and a secure SECRET_KEY.

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

Backend URL: `http://127.0.0.1:8000`

API Documentation: `http://127.0.0.1:8000/docs`

### 3. MCP Server Setup

Open another terminal:

```bash
cd backend
.venv\Scripts\Activate.ps1
python -m app.mcp_server
```

MCP endpoint:

`http://127.0.0.1:8001/mcp`

### 4. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL: `http://localhost:5173`

## 🔧 MCP Tools

Twiggy Genie provides the following eight MCP tools:

1. `search_restaurants`
2. `get_menu`
3. `add_to_cart`
4. `view_cart`
5. `preview_order`
6. `place_order`
7. `track_order`
8. `cancel_order`

Order placement requires explicit user confirmation and a valid, unexpired, one-time order preview confirmation ID.

## 🛡️ Security

- Password-based authentication
- JWT authentication
- Dietary preference and allergen checks
- Confirmation before placing orders
- Environment variables for sensitive configuration
- `.env` files excluded from Git

## 📊 Evaluation

The project includes an evaluation script and an evaluation report.

The current automated evaluation report covers 25 API smoke-test cases. It should not be interpreted as 25 complete end-to-end AI ordering scenarios.

## 📚 Documentation

- [System Architecture](ARCHITECTURE.md)
- [Dataset Documentation](twiggy_genie_v1/README.md)

## 👩‍💻 Author

**Anshika Kumari**

B.Tech – Computer Science and Engineering (AIML)

## 📌 Project

Twiggy Genie – AI-powered food ordering platform.
