
# Twiggy Genie – System Architecture

## 1. Project Overview

Twiggy Genie is an AI-powered food ordering application that allows users to discover restaurants, explore menus, manage shopping carts, and preview food orders through a conversational AI interface.

The application combines Artificial Intelligence (AI), REST APIs, and the Model Context Protocol (MCP) to provide a conversational food-ordering experience.

The project consists of three main components:

1. **Twiggy Genie Frontend:** A React-based web application that provides the user interface.
2. **Twiggy Commerce API:** A FastAPI backend that manages users, restaurants, menus, carts, and orders.
3. **Twiggy MCP Server:** An MCP server that exposes food-ordering operations as tools for AI assistants.

Google Gemini AI is integrated to understand natural-language requests and coordinate food-ordering operations.

---

## 2. System Architecture

The application follows a modular architecture in which the frontend, AI integration, MCP server, backend APIs, and database work together.

### High-Level Architecture Diagram

```text
                    USER
                      |
                      v
              REACT FRONTEND
                 (Vite)
                      |
                      v
              FASTAPI BACKEND
                      |
                      v
                 CHAT API
                      |
                      v
                 GEMINI AI
                      |
                      v
                MCP SERVER
                      |
              +-------+-------+
              |               |
              v               v
         MCP TOOLS       COMMERCE API
                              |
                              v
                          SQLITE DB
```

### Component Interaction

- The user interacts with the application through the React frontend.
- The frontend communicates with the FastAPI backend.
- The chat functionality uses Gemini AI to understand user requests.
- MCP tools provide access to food-ordering operations.
- The Commerce API handles business logic and database operations.
- SQLite stores the application's data.

---

## 3. Main Application Components

### 3.1 Frontend – Twiggy Genie Web Application

**Technologies:** React, Vite, JavaScript, CSS.

**Project Location:** `frontend/`

The frontend provides the user interface through which users interact with the AI food-ordering assistant.

Main responsibilities:

- User signup and login.
- Conversational AI chat interface.
- Sending food-ordering requests.
- Displaying AI-generated responses.
- Displaying MCP tool calls and their results.
- Showing restaurant and menu information.
- Displaying cart details.
- Showing order previews.

Important files:

| File | Description |
|---|---|
| `src/App.jsx` | Main React application component |
| `src/App.css` | Application-specific styling |
| `src/index.css` | Global CSS styling |
| `src/api.js` | Backend API communication |
| `src/main.jsx` | Frontend entry point |
| `package.json` | Frontend dependencies and scripts |
| `vite.config.js` | Vite configuration |

### 3.2 Backend – Twiggy Commerce API

**Technologies:** Python, FastAPI, SQLAlchemy, SQLite.

**Project Location:** `backend/`

The Commerce API handles the core business operations of the food-ordering application.

Main responsibilities:

- User registration and authentication.
- User profile management.
- Restaurant discovery.
- Menu retrieval.
- Shopping cart management.
- Order preview and placement.
- Order tracking and cancellation.
- Dietary preference and allergen validation.

Important backend files:

| File | Description |
|---|---|
| `app/main.py` | FastAPI application entry point |
| `app/config.py` | Application configuration |
| `app/database.py` | Database connection and configuration |
| `app/models.py` | Database models |
| `app/schemas.py` | Request and response schemas |
| `app/security.py` | Authentication and security functionality |
| `app/dependencies.py` | Shared application dependencies |
| `app/seed.py` | Database seeding |
| `app/mcp_server.py` | MCP server implementation |

### 3.3 API Routers

**Location:** `backend/app/routers/`

The backend uses separate router modules to organize API functionality.

| Router | Responsibility |
|---|---|
| `auth.py` | User authentication |
| `users.py` | User-related operations |
| `restaurants.py` | Restaurant-related operations |
| `menu.py` | Menu-related operations |
| `cart.py` | Shopping cart operations |
| `orders.py` | Order-related operations |
| `chat.py` | AI chat integration |
| `eval.py` | Evaluation-related API operations |

### 3.4 AI Integration – Google Gemini

Google Gemini AI is integrated into the application's chat functionality.

Main responsibilities:

- Understanding natural-language user requests.
- Identifying the required food-ordering operation.
- Coordinating the available tools.
- Processing tool results.
- Generating conversational responses for users.

The AI integration allows users to interact with the application using ordinary language instead of manually navigating every operation.

### 3.5 MCP Server – Model Context Protocol

**Location:** `backend/app/mcp_server.py`

The MCP server exposes food-ordering functionality through the Model Context Protocol.

It provides eight tools:

| Tool | Description |
|---|---|
| `search_restaurants` | Searches for restaurants based on user requirements. |
| `get_menu` | Retrieves the menu of a selected restaurant. |
| `add_to_cart` | Adds selected dishes to the shopping cart. |
| `view_cart` | Displays the current cart details. |
| `preview_order` | Generates an order preview before confirmation. |
| `place_order` | Places an order after valid user confirmation. |
| `track_order` | Retrieves the status of an existing order. |
| `cancel_order` | Cancels an existing order. |

The MCP endpoint is:

`/mcp`

The server uses authenticated requests to access the food-ordering functionality.

---

## 4. Database and Dataset

### Database

**Database:** SQLite  
**ORM:** SQLAlchemy

SQLite is used to store application data during development.

The backend uses SQLAlchemy for database interaction and data management.

### Dataset

The project includes the following data:

- 120 restaurants.
- 3,000 dishes.
- 40 user intents.
- 6 supported cities.

The dataset files are maintained in the `twiggy_genie_v1/` directory.

Important dataset files:

| File | Description |
|---|---|
| `restaurants.csv` | Restaurant dataset |
| `restaurants.json` | Restaurant information in JSON format |
| `dishes.csv` | Dish dataset |
| `dishes.json` | Dish information in JSON format |
| `intents.json` | User intent data |

---

## 5. Food Ordering Workflow

The application supports a conversational food-ordering workflow.

### Step-by-Step Workflow

1. The user signs up or logs into the application.
2. The user sends a food-related request through the chat interface.
3. Gemini AI understands the user's request.
4. The `search_restaurants` tool searches for matching restaurants.
5. The `get_menu` tool retrieves the selected restaurant's menu.
6. The user selects dishes to add to the cart.
7. The `add_to_cart` tool adds the selected dishes.
8. The `view_cart` tool displays the cart summary.
9. The `preview_order` tool generates an order preview.
10. A confirmation ID is generated for the previewed order.
11. The user must explicitly confirm before placing the order.
12. The `place_order` tool places the confirmed order.
13. The user can track or cancel the order using the corresponding tools.

### Order Confirmation

The application uses a confirmation-based order placement process.

- An order preview is generated before order placement.
- A valid confirmation ID is required to place an order.
- The confirmation ID has an expiry time.
- The confirmation ID can only be used once.
- The order is placed only after explicit user confirmation.

---

## 6. Authentication and Security

The application includes security mechanisms to protect user accounts and food-ordering operations.

Security features include:

- JWT-based user authentication.
- Protected backend operations.
- Authenticated MCP requests.
- Environment variables for sensitive configuration.
- Dietary preference validation.
- Allergen validation.
- Order confirmation ID validation.
- Expiry and one-time-use validation for order confirmations.

Sensitive information such as API keys, passwords, database credentials, and secret keys must be kept in environment variables and must not be committed to the public GitHub repository.

---

## 7. Technology Stack

| Category | Technology |
|---|---|
| Frontend | React |
| Frontend Build Tool | Vite |
| Programming Languages | Python, JavaScript |
| Backend Framework | FastAPI |
| AI Integration | Google Gemini |
| AI Tool Integration | Model Context Protocol (MCP) |
| Database | SQLite |
| ORM | SQLAlchemy |
| Authentication | JWT |
| Data Formats | CSV, JSON |
| API Testing | Swagger UI |

---

## 8. Project Directory Structure

```text
Twiggy_Genie/
│
├── backend/
│   │
│   ├── app/
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── cart.py
│   │   │   ├── chat.py
│   │   │   ├── eval.py
│   │   │   ├── menu.py
│   │   │   ├── orders.py
│   │   │   ├── restaurants.py
│   │   │   └── users.py
│   │   │
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── dependencies.py
│   │   ├── main.py
│   │   ├── mcp_server.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── security.py
│   │   └── seed.py
│   │
│   ├── .env
│   ├── .env.example
│   ├── eval.py
│   ├── evaluation_report.json
│   ├── requirements.txt
│   ├── test_gemini.py
│   └── twiggy_genie.db
│
├── frontend/
│   │
│   ├── public/
│   │   ├── favicon.svg
│   │   └── icons.svg
│   │
│   ├── src/
│   │   ├── assets/
│   │   ├── api.js
│   │   ├── App.css
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   ├── .gitignore
│   ├── eslint.config.js
│   ├── index.html
│   ├── package-lock.json
│   ├── package.json
│   ├── README.md
│   └── vite.config.js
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
│
├── .gitignore
├── ARCHITECTURE.md
└── README.md
```

**Note:** The `tests/` directory is currently empty. The `__init__.py` files inside the backend application and routers directories are also empty package initialization files.

Generated and environment-specific directories such as `.venv/` and `node_modules/` are not included in the documented project structure.

---

## 9. Design Principles

Twiggy Genie follows a modular architecture with clear separation of responsibilities.

The main design principles are:

- **Modularity:** Frontend, backend, AI integration, and MCP functionality are organized into separate components.
- **Separation of Concerns:** User interface, business logic, and data management are handled independently.
- **Tool-Based Integration:** MCP provides structured access to food-ordering operations.
- **Security:** Authentication and order confirmation validation help protect user operations.
- **Extensibility:** The modular structure makes it easier to extend the application with additional functionality.

---

## 10. Conclusion

Twiggy Genie combines conversational AI with food-commerce functionality to provide an interactive food-ordering experience.

By integrating React, FastAPI, Google Gemini AI, SQLite, and the Model Context Protocol, the application allows users to discover restaurants, explore menus, manage carts, and preview orders through natural-language interactions.

The architecture separates AI interaction from core commerce operations, making the application easier to maintain and extend.
