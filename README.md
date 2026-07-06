# 🤝 Personalized Networking Assistant

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-FF4B4B?logo=streamlit&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-22%20passing-brightgreen)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

An AI-powered assistant that helps you prepare for professional networking events by generating **personalized conversation starters** based on your bio, interests, and the event description — with **Wikipedia-based fact checking**.

---

## 📌 Features

- 🔍 Analyze networking event descriptions using DistilBERT zero-shot classification
- 🧠 Extract top event themes automatically
- 💬 Generate personalized conversation starters using GPT-2
- 📚 Verify topics/claims using the Wikipedia API
- 📝 Save conversation history to JSON
- 👍👎 Collect and store user feedback (like/dislike) on generated starters
- 🧪 Fully unit-tested with PyTest (22 passing tests)
- 📖 Interactive API documentation via Swagger UI

---

## 🏗️ Project Architecture

```
User
  ↓
Streamlit Frontend
  ↓
FastAPI Backend
  ↓
Services Layer
 ├── Event Analyzer (DistilBERT)
 ├── Topic Generator (GPT-2)
 ├── Fact Checker (Wikipedia API)
 ├── History Logger
 └── Feedback Logger
  ↓
JSON Storage
```

---

## 📂 Project Structure

```
networking-assistant/
│
├── app/
│   ├── main.py
│   ├── models/
│   │   └── schemas.py
│   ├── routers/
│   │   └── conversation.py
│   └── services/
│       ├── event_analyzer.py
│       ├── topic_generator.py
│       ├── fact_checker.py
│       ├── history_logger.py
│       └── feedback_logger.py
│
├── frontend/
│   └── streamlit_app.py
│
├── tests/
│   ├── test_event_analyzer.py
│   ├── test_topic_generator.py
│   ├── test_fact_checker.py
│   └── test_routes.py
│
├── images/              # screenshots used in this README
├── history.json
├── feedback.json
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚙️ Technologies Used

| Technology | Purpose |
|---|---|
| FastAPI | Backend API |
| Streamlit | Frontend UI |
| Transformers (DistilBERT, GPT-2) | NLP theme detection & text generation |
| Wikipedia REST API | Fact verification |
| Pydantic | Data validation |
| PyTest | Unit testing |
| Git & GitHub | Version control |

---

## 🚀 Installation

**1. Clone the repository**
```bash
git clone https://github.com/Sricharan@2005/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME
```

**2. Create a virtual environment** (Python 3.11 recommended)
```bash
python -m venv venv
```

Activate it:
```bash
# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

---

## ▶️ Running the App

**Start the backend:**
```bash
python -m uvicorn app.main:app --reload
```
- API: http://127.0.0.1:8000
- Swagger docs: http://127.0.0.1:8000/docs

**Start the frontend** (in a separate terminal):
```bash
streamlit run frontend/streamlit_app.py
```
- UI: http://localhost:8501

---

## 🧪 Running Tests

```bash
python -m pytest tests/ -v
```

Expected output:
```
======================== 22 passed in ~11s ========================
```

---

## 📷 Application Screenshots

> Add your own screenshots to an `images/` folder in the repo, then update the paths below.

### 🏠 Streamlit Home Page
![Home Page](images/home.png)

### 📖 Swagger API Docs
![Swagger UI](images/swagger.png)

### 🔎 Fact Checker in Action
![Fact Checker](images/fact_checker.png)

---

## 🌟 Future Enhancements

- Swap GPT-2 for a larger instruction-tuned model for higher-quality starters
- PDF export of generated conversation starters
- Database integration (e.g. SQLite/PostgreSQL) instead of JSON storage
- User authentication for multi-user support

---

## 👨‍💻 Author

**Your Name**
GitHub: [@YOUR_USERNAME](https://github.com/YOUR_USERNAME)

---

## 📜 License

This project is licensed under the [MIT License](LICENSE) — free to use, modify, and distribute for educational and personal purposes.
