from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database import Base


class Bus(Base):
    __tablename__ = 'buses'

    id = Column(Integer, primary_key=True)
    bus_no = Column(String(20), unique=True, nullable=False)
    source = Column(String(50), nullable=False)
    destination = Column(String(50), nullable=False)
    departure = Column(DateTime, nullable=False)
    seats = Column(Integer, nullable=False)
    fare = Column(Integer, nullable=False)
    bookings = relationship('Booking', back_populates='bus', cascade='all, delete-orphan')


class Booking(Base):
    __tablename__ = 'bookings'
    __table_args__ = (UniqueConstraint('bus_id', 'seat_no', name='one_booking_per_seat'),)

    id = Column(Integer, primary_key=True)
    bus_id = Column(Integer, ForeignKey('buses.id'), nullable=False)
    passenger_name = Column(String(100), nullable=False)
    seat_no = Column(Integer, nullable=False)
    fare = Column(Integer, nullable=False)
    bus = relationship('Bus', back_populates='bookings')
