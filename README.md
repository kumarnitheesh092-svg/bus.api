# Bus Ticket Reservation API

A small FastAPI + MySQL project to add buses, check free seats, book and cancel tickets.

## Run on your machine (no MySQL needed, uses a small SQLite file)

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    uvicorn app.main:app --reload

Open /docs to try every endpoint in the browser.

## Run with Docker (API + MySQL)

    docker compose up -d --build
    docker compose ps

## Test

    pytest

## Endpoints

| Method | Endpoint | What it does |
|--------|----------|--------------|
| POST | /api/v1/buses | Add a bus |
| GET | /api/v1/buses?source=Chennai&destination=Madurai | Search buses (both filters optional) |
| GET | /api/v1/buses/{id} | Get one bus |
| GET | /api/v1/buses/{id}/seats | Booked and available seat numbers |
| POST | /api/v1/bookings | Book a seat (409 if taken) |
| GET | /api/v1/bookings?passenger=Asha | List bookings, or one passenger's |
| GET | /api/v1/bookings/{id} | Get one ticket |
| DELETE | /api/v1/bookings/{id} | Cancel a ticket (frees the seat) |
| GET | /health | Is the app running |

## Branches

| Branch | Purpose |
|--------|---------|
| main | Base of the project |
| dev | Developers join and check features |
| sandbox | Testing before going live |
| prod | Final live version |

Work is done in feature/<name> branches and merged through pull requests.
Tested on Ubuntu Linux.