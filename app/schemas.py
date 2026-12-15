import datetime as dt

from pydantic import BaseModel, ConfigDict, Field


class BusIn(BaseModel):
    bus_no: str = Field(min_length=1, max_length=20)
    source: str = Field(min_length=1, max_length=50)
    destination: str = Field(min_length=1, max_length=50)
    departure: dt.datetime
    seats: int = Field(ge=1, le=60)
    fare: int = Field(gt=0)


class BusOut(BusIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class Seats(BaseModel):
    bus_id: int
    total_seats: int
    booked: list[int]
    available: list[int]


class BookingIn(BaseModel):
    bus_id: int
    passenger_name: str = Field(min_length=1, max_length=100)
    seat_no: int = Field(ge=1)


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    bus_id: int
    passenger_name: str
    seat_no: int
    fare: int
