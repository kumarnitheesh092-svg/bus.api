BUS = {
    'bus_no': 'TN01-1234',
    'source': 'Chennai',
    'destination': 'Bangalore',
    'departure': '2026-12-20T22:30:00',
    'seats': 4,
    'fare': 650,
}


def add_bus(client, **changes):
    response = client.post('/api/v1/buses', json={**BUS, **changes})
    assert response.status_code == 201
    return response.json()


def book(client, bus_id, name='Asha', seat=1):
    return client.post(
        '/api/v1/bookings', json={'bus_id': bus_id, 'passenger_name': name, 'seat_no': seat}
    )


def test_health(client):
    assert client.get('/health').json() == {'status': 'ok'}


def test_add_and_search_buses(client):
    add_bus(client)
    add_bus(client, bus_no='TN02-5678', destination='Madurai')
    all_buses = client.get('/api/v1/buses').json()
    assert len(all_buses) == 2
    found = client.get('/api/v1/buses', params={'source': 'Chennai', 'destination': 'Madurai'}).json()
    assert [b['bus_no'] for b in found] == ['TN02-5678']


def test_duplicate_bus_number(client):
    add_bus(client)
    response = client.post('/api/v1/buses', json=BUS)
    assert response.status_code == 409


def test_book_a_seat(client):
    bus = add_bus(client)
    response = book(client, bus['id'], 'Asha', 2)
    assert response.status_code == 201
    assert response.json()['fare'] == 650
    seats = client.get(f"/api/v1/buses/{bus['id']}/seats").json()
    assert seats['booked'] == [2]
    assert seats['available'] == [1, 3, 4]


def test_seat_cannot_be_booked_twice(client):
    bus = add_bus(client)
    assert book(client, bus['id'], 'Asha', 1).status_code == 201
    assert book(client, bus['id'], 'Bala', 1).status_code == 409


def test_bad_bookings(client):
    bus = add_bus(client)
    assert book(client, 999).status_code == 404
    assert book(client, bus['id'], seat=5).status_code == 400
    assert book(client, bus['id'], seat=0).status_code == 422


def test_cancel_frees_the_seat(client):
    bus = add_bus(client)
    ticket = book(client, bus['id'], 'Asha', 3).json()
    assert client.delete(f"/api/v1/bookings/{ticket['id']}").status_code == 204
    assert client.get(f"/api/v1/bookings/{ticket['id']}").status_code == 404
    assert book(client, bus['id'], 'Bala', 3).status_code == 201


def test_find_bookings_by_passenger(client):
    bus = add_bus(client)
    book(client, bus['id'], 'Asha', 1)
    book(client, bus['id'], 'Asha', 2)
    book(client, bus['id'], 'Bala', 3)
    mine = client.get('/api/v1/bookings', params={'passenger': 'Asha'}).json()
    assert len(mine) == 2
