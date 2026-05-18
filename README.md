<h1 align="center">
  🏡 AI Real Estate Analyzer
</h1>

<p align="center">
  <strong>A production-ready platform for scraping, analyzing, and visualizing real estate listings with AI-powered insights.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Next.js-000000?style=for-the-badge&logo=nextdotjs&logoColor=white" alt="Next.js" />
  <img src="https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Celery-37814A?style=for-the-badge&logo=celery&logoColor=white" alt="Celery" />
  <img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker" />
</p>

## ✨ Features

- **🤖 AI Investment Scoring:** Advanced algorithm calculating a 0-100 score based on market benchmarks, location desirability, and property characteristics.
- **📈 Price Anomaly Detection:** Identifies statistically significant outliers (z-scores) to find underpriced deals and overpriced listings.
- **🛡️ Scam Detection:** Rule-based AI evaluates listings for suspicious patterns (too-good-to-be-true prices, keyword triggers, missing media).
- **🕷️ Automated Scraping:** Asynchronous, rate-limited scraping of real estate portals using Playwright and BeautifulSoup. Includes rotating user agents and retry handling.
- **🔍 Semantic Search:** Built-in TF-IDF embeddings enable intelligent search queries (e.g., "quiet apartment near metro").
- **📊 Analytics Dashboard:** Next.js frontend with Recharts and Leaflet heatmaps visualizing market trends, price distributions, and city comparisons.

## 🏗️ Architecture & Tech Stack

- **Backend:** Python, FastAPI, PostgreSQL, SQLAlchemy (async), Redis, Celery (background tasks & scheduling), Playwright
- **Frontend:** Next.js 14, React, Tailwind CSS, Recharts, React Leaflet
- **Infrastructure:** Docker, Docker Compose

The application is built with a microservices-oriented architecture. The **PostgreSQL** database acts as the primary datastore, while **Redis** serves as both a caching layer and a message broker for **Celery** background tasks (scraping and data processing). The **FastAPI** backend provides a robust REST API for the **Next.js** frontend.

## 🚀 Quick Start (Docker)

The application is fully containerized and can be started with a single command. By default, it runs in **Demo Mode**, using a localized seed dataset to simulate scraping and demonstrate all features without hitting live portals.

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd ai-real-estate-analyzer
   ```

2. **Set up environment variables:**
   ```bash
   cp .env.example .env
   ```

3. **Start the platform:**
   ```bash
   docker-compose up -d --build
   ```

4. **Access the services:**
   - **Frontend Dashboard:** [http://localhost:3000](http://localhost:3000)
   - **Backend API Docs (Swagger):** [http://localhost:8000/docs](http://localhost:8000/docs)

*Note: The initial startup might take a few minutes as it builds the Docker images, installs dependencies, and seeds the database with demo data.*

## ⚙️ Configuration (Live Scraping Mode)

To enable live scraping from real estate portals, edit the `.env` file and set:
```env
DEMO_MODE=false
```
*Note: Live scraping requires reliable proxies and careful rate-limit tuning to avoid being blocked by target portals.*

## 🧪 Testing

To run the backend test suite locally (requires `pytest`):
```bash
cd backend
pip install -r requirements.txt
pytest
```
