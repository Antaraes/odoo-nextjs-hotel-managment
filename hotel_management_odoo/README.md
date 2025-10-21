# Hotel Management System - Odoo 19 Backend

Complete hotel management solution with REST API for Next.js frontend integration.

## Features

### Core Modules

- ✅ Room Management (rooms, room types, amenities)
- ✅ Booking & Reservations (check-in/check-out, date validation)
- ✅ Guest Management (profiles, contact info, statistics)
- ✅ Folio Management (grouping services under one bill)
- ✅ Housekeeping (cleaning tasks, room inspection)
- ✅ Billing & Invoicing (integrated with Odoo Accounting)
- ✅ REST API endpoints for frontend integration

### Integrated Odoo Modules

- `base` & `contacts` - Guest profiles and partners
- `account` - Invoicing and payments
- `sale` - Sales orders
- `product` - Room types as products
- `hr` - Staff management (housekeeping, front desk)
- `maintenance` - Room maintenance requests

## Installation

### Step 1: Add Module to Odoo Addons Path

Create or edit your Odoo configuration file:

```bash
# Create odoo.conf in your odoo19c directory
nano /Users/minbhonethant/Documents/odoo_technortal_dev/src/odoo19c/odoo.conf
```

Add the following configuration:

```ini
[options]
addons_path = /Users/minbhonethant/Documents/odoo_technortal_dev/src/odoo19c/addons,/Users/minbhonethant/Documents/odoo_technortal_dev/hotel_management_odoo

db_host = localhost
db_port = 5432
db_user = odoo
db_password = password
xmlrpc_port = 8069
```

### Step 2: Start Odoo Server

```bash
cd /Users/minbhonethant/Documents/odoo_technortal_dev/src/odoo19c
./odoo-bin -c odoo.conf
```

Or with database specification:

```bash
./odoo-bin -c odoo.conf -d hotel_db --db-filter=hotel_db
```

### Step 3: Install the Module

1. Login to Odoo (http://localhost:8069)
   - **Email:** admin@example.com
   - **Password:** admin
2. Go to **Apps** menu
3. Remove **Apps** filter
4. Search for **"Hotel Management System"**
5. Click **Install**

### Step 4: Enable CORS for API Access

Add CORS configuration to `odoo.conf`:

```ini
[options]
# ... previous settings ...

# Enable CORS for Next.js frontend
proxy_mode = True
```

Or install and configure `odoo-cors` module for development.

## API Endpoints

Base URL: `http://localhost:8069/api/hotel`

### Rooms

- `GET /rooms` - Get all rooms (with filters: status, room_type_id, floor)
- `GET /rooms/<id>` - Get room details
- `POST /rooms/available` - Get available rooms for date range

### Room Types

- `GET /room-types` - Get all room types

### Bookings

- `GET /bookings` - Get all bookings (with filters: state, guest_id, room_id)
- `GET /bookings/<id>` - Get booking details
- `POST /bookings` - Create new booking
- `POST /bookings/<id>/confirm` - Confirm booking
- `POST /bookings/<id>/checkin` - Check-in guest
- `POST /bookings/<id>/checkout` - Check-out guest
- `POST /bookings/<id>/cancel` - Cancel booking

### Guests

- `GET /guests` - Get all guests
- `POST /guests` - Create new guest

### Housekeeping

- `GET /housekeeping` - Get housekeeping tasks (with filters: state, room_id, assigned_to)

### Dashboard

- `GET /dashboard/stats` - Get dashboard statistics

## Example API Requests

### Get Available Rooms

```bash
curl -X POST http://localhost:8069/api/hotel/rooms/available \
  -H "Content-Type: application/json" \
  -d '{
    "check_in_date": "2025-01-20",
    "check_out_date": "2025-01-25",
    "room_type_id": 1
  }'
```

### Create Booking

```bash
curl -X POST http://localhost:8069/api/hotel/bookings \
  -H "Content-Type: application/json" \
  -d '{
    "guest_id": 1,
    "room_id": 5,
    "check_in_date": "2025-01-20",
    "check_out_date": "2025-01-25",
    "adults": 2,
    "children": 0,
    "room_rate": 150.00,
    "auto_confirm": true
  }'
```

### Get Dashboard Stats

```bash
curl http://localhost:8069/api/hotel/dashboard/stats
```

## Database Models

### hotel.room.type

Room categories (Standard, Deluxe, Suite, etc.)

### hotel.room

Individual rooms with status tracking

### hotel.guest

Guest profiles and contact information

### hotel.booking

Reservations with check-in/out management

### hotel.folio

Guest bills combining room and service charges

### hotel.housekeeping

Cleaning and maintenance tasks

### hotel.amenities

Room amenities (WiFi, TV, AC, etc.)

## Security Groups

- **Hotel User** - Basic access
- **Hotel Receptionist** - Check-in/out, bookings
- **Hotel Manager** - Full access
- **Housekeeping Staff** - Task management

## Next Steps

1. Install required Odoo modules (account, hr, etc.)
2. Configure company settings
3. Set up room types and rooms
4. Connect Next.js frontend
5. Start managing your hotel!

## Support

For issues or questions, contact your development team.
