# Autonomous Task Automation Agent

A full-stack task automation agent that accepts a plain-language goal, breaks it into discrete subtasks, and executes each step sequentially. Built with a Python/FastAPI backend and a React.js frontend that streams live progress back to the user.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110-green)
![React](https://img.shields.io/badge/React-18-61dafb)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

---

## Features

- Submit any plain-language goal (e.g. *"Research the top 3 electric vehicle companies and summarize their strengths"*)
- Agent breaks the goal into ordered subtasks automatically
- Each subtask executes and streams results live to the frontend via Server-Sent Events (SSE)
- Tool-calling architecture: agent can perform web summarization, step reasoning, and output formatting
- Robust error handling and fallback logic — failed steps are retried once before the agent moves on
- Clean task history view showing every step and its output

---

## Tech Stack

| Layer     | Technology                        |
|-----------|-----------------------------------|
| Backend   | Python 3.10+, FastAPI, Uvicorn    |
| AI        | Anthropic Claude API (tool-use)   |
| Frontend  | React 18, Vite                    |
| Streaming | Server-Sent Events (SSE)          |
| Styling   | Plain CSS                         |

---

## Project Structure

```
autonomous-task-agent/
├── backend/
│   ├── main.py          # FastAPI app, SSE endpoint, agent orchestration
│   ├── agent.py         # Core agent loop, tool definitions, task planner
│   ├── tools.py         # Tool implementations (summarize, search, format)
│   ├── models.py        # Pydantic request/response models
│   └── requirements.txt
├── frontend/
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── main.jsx
│   │   └── components/
│   │       ├── GoalInput.jsx
│   │       ├── TaskStream.jsx
│   │       └── StepCard.jsx
│   ├── package.json
│   └── vite.config.js
└── README.md
```

---

## Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- An [Anthropic API key](https://console.anthropic.com/)

### 1. Clone the repo

```bash
git clone https://github.com/aabdulai116/autonomous-task-agent.git
cd autonomous-task-agent
```

### 2. Set up the backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file inside `backend/`:

```
ANTHROPIC_API_KEY=your_api_key_here
```

Start the server:

```bash
uvicorn main:app --reload --port 8000
```

### 3. Set up the frontend

```bash
cd ../frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

---

## How It Works

1. User submits a goal via the React frontend
2. FastAPI receives the goal and calls Claude with a **planning prompt** to decompose it into ordered subtasks
3. Each subtask is executed in a loop — Claude selects and calls a tool, the result is captured
4. Each completed step is streamed back to the frontend via SSE in real time
5. The frontend renders each step as it arrives, showing the task name and output

---

## Example Goals to Try

- `"Explain the pros and cons of React vs Vue for a beginner project"`
- `"Break down how a REST API works into 5 steps a beginner could follow"`
- `"Compare Python and JavaScript for backend development"`
- `"Create a study plan for learning SQL in 2 weeks"`

---

## Error Handling

- If a subtask fails, the agent retries it once with a simplified prompt
- If retry also fails, it logs the failure and continues to the next step
- The frontend displays failed steps in red with the error message

---

## License

MIT
