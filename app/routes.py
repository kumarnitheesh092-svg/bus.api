from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix='/api/v1')


def get_bus_or_404(db: Session, bus_id: int):
    bus = db.get(models.Bus, bus_id)
    if bus is None:
        raise HTTPException(status_code=404, detail='Bus not found')
    return bus


def get_booking_or_404(db: Session, booking_id: int):
    booking = db.get(models.Booking, booking_id)
    if booking is None:
        raise HTTPException(status_code=404, detail='Booking not found')
    return booking


# ---------- buses ----------
@router.post('/buses', response_model=schemas.BusOut, status_code=201, tags=['buses'])
def add_bus(data: schemas.BusIn, db: Session = Depends(get_db)):
    bus = models.Bus(**data.model_dump())
    db.add(bus)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail='Bus number already exists')
    db.refresh(bus)
    return bus


@router.get('/buses', response_model=list[schemas.BusOut], tags=['buses'])
def search_buses(source: str | None = None, destination: str | None = None, db: Session = Depends(get_db)):
    query = select(models.Bus).order_by(models.Bus.departure)
    if source:
        query = query.where(models.Bus.source == source)
    if destination:
        query = query.where(models.Bus.destination == destination)
    return db.scalars(query).all()


@router.get('/buses/{bus_id}', response_model=schemas.BusOut, tags=['buses'])
def get_bus(bus_id: int, db: Session = Depends(get_db)):
    return get_bus_or_404(db, bus_id)


@router.get('/buses/{bus_id}/seats', response_model=schemas.Seats, tags=['buses'])
def bus_seats(bus_id: int, db: Session = Depends(get_db)):
    bus = get_bus_or_404(db, bus_id)
    booked = sorted(
        db.scalars(select(models.Booking.seat_no).where(models.Booking.bus_id == bus_id)).all()
    )
    available = [n for n in range(1, bus.seats + 1) if n not in booked]
    return schemas.Seats(bus_id=bus.id, total_seats=bus.seats, booked=booked, available=available)


# ---------- bookings ----------
@router.post('/bookings', response_model=schemas.BookingOut, status_code=201, tags=['bookings'])
def book_ticket(data: schemas.BookingIn, db: Session = Depends(get_db)):
    bus = get_bus_or_404(db, data.bus_id)
    if data.seat_no > bus.seats:
        raise HTTPException(status_code=400, detail=f'This bus has only {bus.seats} seats')
    booking = models.Booking(**data.model_dump(), fare=bus.fare)
    db.add(booking)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail='Seat already booked')
    db.refresh(booking)
    return booking


@router.get('/bookings', response_model=list[schemas.BookingOut], tags=['bookings'])
def list_bookings(passenger: str | None = None, db: Session = Depends(get_db)):
    query = select(models.Booking).order_by(models.Booking.id)
    if passenger:
        query = query.where(models.Booking.passenger_name == passenger)
    return db.scalars(query).all()


@router.get('/bookings/{booking_id}', response_model=schemas.BookingOut, tags=['bookings'])
def get_booking(booking_id: int, db: Session = Depends(get_db)):
    return get_booking_or_404(db, booking_id)


@router.delete('/bookings/{booking_id}', status_code=204, tags=['bookings'])
def cancel_ticket(booking_id: int, db: Session = Depends(get_db)):
    booking = get_booking_or_404(db, booking_id)
    db.delete(booking)
    db.commit()
    return Response(status_code=204)
