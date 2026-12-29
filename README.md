# Nursery Map

An interactive map for finding and tracking plants in a nursery. Search for a plant to see which grow areas it's in, or select an area to see what's in each row.

<!-- Screenshot: save it as docs/map.png, then replace this comment with:
![Nursery map showing the areas that contain azaleas](docs/map.png)
-->

## Why I built it

I work part-time in data entry at a plant nursery. The same plant can be spread across several grow areas, and each row can hold several different plants. I built this to make it quick to see what is where.

All data in this project is made up. It contains no real nursery stock or business information.

## Features

- Clickable map of 20 grow areas
- Plant search that highlights matching areas and shows the quantity in each
- Row-by-row stock for each area, with the date it was last updated
- Layout that works on phones as well as computers
- API for moving stock between rows, with a history of every move
- Admin screens for managing areas, rows, plants and stock

## Built with

| Part | Technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Map | SVG |
| Backend | Python, Django, Django REST Framework |
| Database | SQLite |

## How the data is organised

```
Area → Row → Stock ← Plant
```

- An area has many rows.
- A stock record is the quantity of one plant in one row, so a row can hold many plants and a plant can be in many rows.
- Each stock move is saved with the plant, both rows, the quantity, the time and who moved it.

Moves are all-or-nothing: if any part fails, no stock changes. A move can't take more than the row holds.

## API

| Method | Address | Purpose |
|---|---|---|
| GET | `/api/areas/` | List areas with their map shapes and totals |
| GET | `/api/areas/<id>/` | Show one area's rows and stock |
| GET | `/api/plants/?search=azalea` | Find plants and their locations |
| POST | `/api/stock/move/` | Move stock between rows (login required) |

## Run it on your computer

You need Python 3.12 or newer, Node.js LTS and Git. These commands are for Windows PowerShell.

### 1. Backend

```powershell
git clone https://github.com/JacobGimpel05/nursery-map.git
cd nursery-map\backend
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env
```

Generate a secret key, then paste it into `.env` in place of `replace-me`:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Create the database, add the demo data and start the server:

```powershell
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

### 2. Frontend

In a second terminal, from the `nursery-map` folder:

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 for the map, or http://127.0.0.1:8000/admin for the admin screens.

## Tests

From `backend`, with the virtual environment active:

```powershell
python manage.py test
```

The tests cover the data rules, area totals, plant search, login checks and stock moves.

## Planned

- Staff login and stock moves from the map
- Automated tests on every push with GitHub Actions
- PostgreSQL and a live demo

## Author

Jacob Gimpel, [github.com/JacobGimpel05](https://github.com/JacobGimpel05)
