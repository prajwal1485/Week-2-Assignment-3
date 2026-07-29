# Task API

A small CRUD API for a to-do list built with Python and FastAPI, now backed by SQLite so task data survives server restarts.

## Why SQLite was chosen

SQLite is a lightweight database stored in a single file, which makes it a great fit for small local projects. It requires no separate database server and is easy to start with while keeping the API behavior unchanged.

## Database file

The app creates a local SQLite database file named `tasks.db` in the project folder. On first run it will:

- create the `tasks` table if it does not exist
- insert three example tasks only if the table is empty

## How to run it

```bash
# 1. Clone the repo
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>

# 2. Create a virtual environment and install dependencies
python -m venv .venv
.venv\Scripts\activate        # On macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

# 3. Run the server
uvicorn main:app --reload --port 8000
```

The API is available at `http://localhost:8000` and the Swagger docs at `http://localhost:8000/docs`.

## Endpoints

| CRUD operation | Method | Endpoint | Meaning |
|----------------|--------|----------|---------|
| Read | GET | `/tasks` | List tasks (supports `?done=` and `?search=`) |
| Read | GET | `/tasks/{id}` | Get one task |
| Create | POST | `/tasks` | Create a task |
| Update | PUT | `/tasks/{id}` | Update a task |
| Delete | DELETE | `/tasks/{id}` | Delete a task |
| — | GET | `/stats` | Task totals |
| — | POST | `/reset` | Reset to the seed tasks |

## Example SQL query

```sql
SELECT * FROM tasks;
```

## Database viewer screenshot

Open the generated `tasks.db` file with a SQLite viewer such as DB Browser for SQLite to inspect the `tasks` table directly.

## Validation rules

- `POST /tasks` and `PUT /tasks/{id}` reject a missing or empty title with `400 Bad Request`.
- `PUT /tasks/{id}` rejects a body with neither `title` nor `done` with `400 Bad Request`.
- Unknown task IDs on `GET`, `PUT`, or `DELETE` return `404 Not Found`.

## Tech stack

- Python 3.10+
- FastAPI
- Uvicorn
- SQLite (built into Python)
