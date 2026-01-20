# 🤖 Surround Sound GTM - Autonomous Sales Agent
### An Autonomous AI Sales Agent that turns "Cold Outreach" into "Warm Conversations."

> An AI-powered Revenue Operating System (RevOS) that automates the entire outbound sales lifecycle: from finding leads to closing deals.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Flask](https://img.shields.io/badge/Flask-2.0-green)
![OpenAI](https://img.shields.io/badge/AI-Gemini%20%7C%20Perplexity-orange)

## 💡 The Concept
Traditional sales tools act like snipers—sending one email to one person. **Surround Sound GTM** acts like a buying committee map. It identifies multiple stakeholders at a target company (e.g., Founder, CTO, VP Sales) and engages them simultaneously with hyper-personalized messaging.

It is not just a script; it is a **multi-agent system**:
1.  **🕵️ The Scout (Perplexity):** Finds companies and triggers (funding news, hiring).
2.  **🔍 The Detective (Hunter):** Finds verified contact info for the "Buying Committee."
3.  **✍️ The Writer (Gemini):** Drafts emails using **Style Transfer** to mimic the user's voice.

## 🚀 Key Features

### 1. Multi-Source Intelligence
* **Keyword Search:** "Find me SaaS startups in Austin raised Series A."
* **Weak Signal Analysis:** Analyzes viral LinkedIn posts to find engaged leads (Commenters/Likers).

### 2. "Brain Training" (Style Transfer)
* Upload your best-performing emails (CSV).
* The agent analyzes your tone, structure, and pacing.
* **Result:** All future AI drafts sound like *you*, not a robot.

### 3. Integrated RevOS (CRM + Analytics)
* **Kanban Board:** Drag-and-drop interface (New → Drafted → Sent → Won).
* **Intent Tracking:** Simulates GA4 signals (e.g., "Lead visited Pricing Page") to auto-close high-intent deals.
* **Analytics:** Real-time dashboard for pipeline velocity and conversion rates.

## 🛠️ Tech Stack
* **Backend:** Python, Flask, SQLAlchemy (SQLite)
* **Frontend:** Tailwind CSS, Jinja2, Quill.js (Rich Text Editor)
* **AI Models:** Google Gemini Pro (Writing), Perplexity Sonar (Research)
* **APIs:** Hunter.io (Enrichment), Scrape.do (LinkedIn - optional)

## ⚡ Quick Start

### 1. Clone the Repository
```bash
git clone [https://github.com/yourusername/surround-sound-gtm.git](https://github.com/yourusername/surround-sound-gtm.git)
cd surround-sound-gtm