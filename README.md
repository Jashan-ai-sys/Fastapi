# 🩺 VitalSync - Advanced Patient Analytics

VitalSync is a production-ready Patient Management System built with **FastAPI**. It features a decoupled **Modular Monolith** architecture, a modern **Glassmorphism** frontend, and is completely **Dockerized** for seamless deployment.

---

## 🌟 Key Features
- **Decoupled Architecture:** Clean separation of concerns with a RESTful JSON API and a Vanilla JS/CSS frontend.
- **Robust Database:** SQLAlchemy ORM integration (supports SQLite locally and PostgreSQL/Supabase for production).
- **Advanced API:** Full CRUD operations with filtering, sorting, and pagination.
- **Computed Analytics:** BMI and health verdicts automatically calculated on the fly.
- **Premium UI:** Dark-mode glassmorphism interface with real-time stats and animations.
- **Containerized:** Multi-stage Dockerfile ensures it runs anywhere identically.

---

## 🛠️ Tech Stack
- **Backend:** Python, FastAPI, SQLAlchemy, Pydantic, Uvicorn
- **Frontend:** HTML5, CSS3 (Vanilla), JavaScript (ES6+), FontAwesome
- **Database:** SQLite (default) / PostgreSQL (production)
- **Deployment:** Docker & Docker Hub

---

## 🚀 How to Run (Local Development)

1. **Install Dependencies:**
   Make sure you are in a virtual environment, then install the required packages.
   ```bash
   pip install -r requirements.txt
   ```

2. **Setup Database (Optional):**
   By default, it uses SQLite (`patients.db`). You can seed the database with test data:
   ```bash
   python seed.py
   ```

3. **Start the Server:**
   ```bash
   uvicorn app.main:app --reload
   ```

4. **View the Dashboard:**
   Open your browser and navigate to: [http://127.0.0.1:8000/ui/](http://127.0.0.1:8000/ui/)

---

## 🐳 How to Run (Docker)

To run the application entirely isolated inside a Docker container:

1. **Build the Image:**
   ```bash
   docker build -t fastapiapp/app .
   ```

2. **Run the Container:**
   ```bash
   docker run -p 8000:8000 fastapiapp/app
   ```
   *Dashboard available at `http://localhost:8000/ui/`*

---

## 🔌 API Endpoints Reference

The backend exposes a highly documented OpenAPI spec automatically. You can view the full Swagger Interface by visiting `http://localhost:8000/docs`.

### Patients API (`/patients`)

| Method | Endpoint | Description | Query Parameters / Body |
|--------|----------|-------------|--------------------------|
| **POST** | `/patients/` | Create a new patient | **Body:** `id`, `name`, `city`, `age`, `gender`, `height`, `weight` |
| **GET** | `/patients/` | Get all patients (with filters/sorts) | `gender`, `city`, `age_min`, `age_max`, `verdict`, `sort_by`, `order`, `page`, `size` |
| **GET** | `/patients/{patient_id}` | Retrieve a specific patient | - |
| **PATCH**| `/patients/{patient_id}` | Partially update a patient | **Body:** Any subset of patient fields |
| **DELETE**|`/patients/{patient_id}` | Delete a patient | - |

*(Note: API responses automatically inject computed fields: `bmi` and `verdict`)*

---

## ☁️ Production Configuration (Supabase PostgreSQL)

To switch the database from local SQLite to Cloud PostgreSQL (such as Supabase):
1. Create a `.env` file in the root directory.
2. Add your PostgreSQL Connection URL, making sure connection pooling is active.
   ```env
   DATABASE_URL="postgresql://postgres:password123@aws-0-eu-central-1.pooler.supabase.com:6543/postgres"
   ```
3. Restart the server. SQLAlchemy will automatically create your tables in the cloud!
