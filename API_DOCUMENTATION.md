# Hotel Management REST API Documentation

## Base URL
```
http://localhost:8069/api/hotel
```

## Overview
This API provides complete integration between your Next.js frontend and Odoo backend, including:
- Hotel Management (Rooms, Bookings, Guests, Housekeeping)
- **HR Module Integration** (Employees, Departments)
- **Accounting Module Integration** (Invoices, Payments)
- **Dashboard & Reports**

All endpoints support **CORS** and are accessible with `auth='public'`.

---

## 🏨 HOTEL MANAGEMENT ENDPOINTS

### Rooms

#### GET /api/hotel/rooms
Get all rooms with optional filters

**Query Parameters:**
- `status` - Filter by status (available, occupied, maintenance, cleaning, reserved)
- `room_type_id` - Filter by room type ID
- `floor` - Filter by floor number

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "name": "Room 101",
      "room_number": "101",
      "floor": 1,
      "status": "available",
      "cleaning_status": "clean",
      "room_type": {
        "id": 1,
        "name": "Deluxe Suite",
        "capacity": 2,
        "price": 150.00
      },
      "amenities": [
        {"id": 1, "name": "WiFi", "icon": "fa-wifi"}
      ],
      "current_guest": null
    }
  ],
  "count": 1
}
```

#### GET /api/hotel/rooms/{room_id}
Get single room details

#### POST /api/hotel/rooms/available
Get available rooms for date range

**Request Body:**
```json
{
  "check_in_date": "2025-10-20",
  "check_out_date": "2025-10-25",
  "room_type_id": 1  // optional
}
```

---

### Bookings

#### GET /api/hotel/bookings
Get all bookings

**Query Parameters:**
- `state` - Filter by state (draft, confirmed, checked_in, checked_out, cancelled)
- `guest_id` - Filter by guest ID
- `room_id` - Filter by room ID

#### GET /api/hotel/bookings/{booking_id}
Get single booking details

#### POST /api/hotel/bookings
Create new booking

**Request Body:**
```json
{
  "guest_id": 1,
  "room_id": 1,
  "check_in_date": "2025-10-20",
  "check_out_date": "2025-10-25",
  "adults": 2,
  "children": 0,
  "extra_beds": 0,
  "room_rate": 150.00,
  "special_requests": "Late check-in",
  "auto_confirm": true  // optional
}
```

#### POST /api/hotel/bookings/{booking_id}/confirm
Confirm a booking

#### POST /api/hotel/bookings/{booking_id}/checkin
Check-in a guest

#### POST /api/hotel/bookings/{booking_id}/checkout
Check-out a guest

#### POST /api/hotel/bookings/{booking_id}/cancel
Cancel a booking

---

### Guests

#### GET /api/hotel/guests
Get all guests

#### POST /api/hotel/guests
Create new guest

**Request Body:**
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "phone": "+1234567890",
  "mobile": "+1234567890",
  "id_type": "passport",
  "id_number": "AB123456",
  "nationality_id": 1,
  "date_of_birth": "1990-01-01",
  "gender": "male",
  "street": "123 Main St",
  "city": "New York",
  "country_id": 1
}
```

---

### Housekeeping

#### GET /api/hotel/housekeeping
Get housekeeping tasks

**Query Parameters:**
- `state` - Filter by state (todo, in_progress, done, cancelled)
- `room_id` - Filter by room ID
- `assigned_to` - Filter by employee ID

---

## 📊 DASHBOARD & STATS ENDPOINTS

### GET/POST /api/hotel/dashboard/stats
**⚡ NOW SUPPORTS BOTH GET AND POST!**

Get dashboard statistics with optional date filters

**GET Request:**
```
GET /api/hotel/dashboard/stats?date_from=2025-10-01&date_to=2025-10-31
```

**POST Request (Recommended for Next.js):**
```json
{
  "date_from": "2025-10-01",
  "date_to": "2025-10-31"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "rooms": {
      "total": 50,
      "available": 30,
      "occupied": 15,
      "maintenance": 5,
      "occupancy_rate": 30.0
    },
    "today": {
      "checkins": 5,
      "checkouts": 3
    },
    "guests": {
      "current": 15
    },
    "bookings": {
      "pending": 10,
      "confirmed": 20
    },
    "revenue": {
      "total": 45000.00,
      "pending_payments": 5000.00,
      "date_from": "2025-10-01",
      "date_to": "2025-10-31"
    }
  }
}
```

---

## 👥 HR MODULE INTEGRATION

### GET /api/hotel/hr/employees
Get all hotel employees

**Query Parameters:**
- `department` - Filter by department name (e.g., "Housekeeping")
- `job_position` - Filter by job title (e.g., "Receptionist")

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "name": "Jane Smith",
      "job_title": "Receptionist",
      "department": "Front Desk",
      "work_email": "jane@hotel.com",
      "work_phone": "+1234567890",
      "mobile_phone": "+1234567890",
      "employee_type": "employee"
    }
  ],
  "count": 1
}
```

### GET /api/hotel/hr/employees/{employee_id}
Get single employee details

### GET /api/hotel/hr/departments
Get all departments

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "name": "Housekeeping",
      "manager": "John Manager",
      "employee_count": 15
    }
  ],
  "count": 1
}
```

---

## 💰 ACCOUNTING MODULE INTEGRATION

### GET/POST /api/hotel/accounting/invoices
Get invoices with filters

**POST Request (Recommended):**
```json
{
  "state": "posted",
  "payment_state": "not_paid",
  "partner_id": 1,
  "date_from": "2025-10-01",
  "date_to": "2025-10-31"
}
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "name": "INV/2025/0001",
      "partner": {
        "id": 1,
        "name": "John Doe"
      },
      "invoice_date": "2025-10-18",
      "due_date": "2025-11-18",
      "amount_total": 1500.00,
      "amount_residual": 1500.00,
      "state": "posted",
      "payment_state": "not_paid"
    }
  ],
  "count": 1
}
```

### GET /api/hotel/accounting/invoices/{invoice_id}
Get single invoice with line items

### GET/POST /api/hotel/accounting/payments
Get payment records

**POST Request:**
```json
{
  "state": "posted",
  "partner_id": 1,
  "date_from": "2025-10-01",
  "date_to": "2025-10-31"
}
```

### POST /api/hotel/accounting/create-invoice
Create invoice for a booking

**Request Body:**
```json
{
  "booking_id": 1
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "id": 1,
    "name": "INV/2025/0001",
    "amount_total": 1500.00
  },
  "message": "Invoice created successfully"
}
```

---

## 📈 REPORTS ENDPOINTS

### POST /api/hotel/reports/occupancy
Get occupancy report for date range

**Request Body:**
```json
{
  "date_from": "2025-10-01",
  "date_to": "2025-10-31"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "date_from": "2025-10-01",
    "date_to": "2025-10-31",
    "total_rooms": 50,
    "occupied_rooms": 35,
    "occupancy_rate": 70.0,
    "total_bookings": 40,
    "total_revenue": 45000.00
  }
}
```

---

## 🚀 NEXT.JS INTEGRATION EXAMPLES

### Dashboard Component
```typescript
// app/dashboard/page.tsx
import { useEffect, useState } from 'react';

export default function Dashboard() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    // Using POST method (recommended)
    fetch('http://localhost:8069/api/hotel/dashboard/stats', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        date_from: '2025-10-01',
        date_to: '2025-10-31'
      })
    })
    .then(res => res.json())
    .then(data => setStats(data.data));
  }, []);

  return (
    <div>
      <h1>Hotel Dashboard</h1>
      {stats && (
        <>
          <div>Total Rooms: {stats.rooms.total}</div>
          <div>Occupied: {stats.rooms.occupied}</div>
          <div>Occupancy Rate: {stats.rooms.occupancy_rate}%</div>
          <div>Total Revenue: ${stats.revenue.total}</div>
        </>
      )}
    </div>
  );
}
```

### Employees List Component
```typescript
// app/employees/page.tsx
import { useEffect, useState } from 'react';

export default function Employees() {
  const [employees, setEmployees] = useState([]);

  useEffect(() => {
    fetch('http://localhost:8069/api/hotel/hr/employees?department=Housekeeping')
      .then(res => res.json())
      .then(data => setEmployees(data.data));
  }, []);

  return (
    <div>
      <h1>Employees</h1>
      <ul>
        {employees.map(emp => (
          <li key={emp.id}>
            {emp.name} - {emp.job_title} ({emp.department})
          </li>
        ))}
      </ul>
    </div>
  );
}
```

### Invoices with Filters
```typescript
// app/invoices/page.tsx
import { useState } from 'react';

export default function Invoices() {
  const [invoices, setInvoices] = useState([]);

  const fetchInvoices = async () => {
    const response = await fetch('http://localhost:8069/api/hotel/accounting/invoices', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        payment_state: 'not_paid',
        date_from: '2025-10-01',
        date_to: '2025-10-31'
      })
    });
    const data = await response.json();
    setInvoices(data.data);
  };

  return (
    <div>
      <h1>Pending Invoices</h1>
      <button onClick={fetchInvoices}>Load Invoices</button>
      <table>
        <thead>
          <tr>
            <th>Invoice #</th>
            <th>Customer</th>
            <th>Amount</th>
            <th>Due Date</th>
          </tr>
        </thead>
        <tbody>
          {invoices.map(inv => (
            <tr key={inv.id}>
              <td>{inv.name}</td>
              <td>{inv.partner.name}</td>
              <td>${inv.amount_total}</td>
              <td>{inv.due_date}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
```

---

## 🔧 STARTING THE SERVER

1. **Make sure PostgreSQL is running**
2. **Start Odoo:**
   ```bash
   cd /Users/minbhonethant/Documents/odoo_technortal_dev/hotel_nextjs_odoo
   ./start_odoo.sh
   ```

3. **Or start manually:**
   ```bash
   cd /Users/minbhonethant/Documents/odoo_technortal_dev/src/odoo19c
   python3 odoo-bin -c /Users/minbhonethant/Documents/odoo_technortal_dev/hotel_nextjs_odoo/hotel_management_odoo/odoo.conf
   ```

---

## ✅ TESTING THE API

### Test Dashboard Stats
```bash
# GET request
curl http://localhost:8069/api/hotel/dashboard/stats

# POST request with date filter
curl -X POST http://localhost:8069/api/hotel/dashboard/stats \
  -H "Content-Type: application/json" \
  -d '{"date_from": "2025-10-01", "date_to": "2025-10-31"}'
```

### Test HR Employees
```bash
curl http://localhost:8069/api/hotel/hr/employees
```

### Test Accounting Invoices
```bash
curl -X POST http://localhost:8069/api/hotel/accounting/invoices \
  -H "Content-Type: application/json" \
  -d '{"payment_state": "not_paid"}'
```

---

## 📝 KEY IMPROVEMENTS

✅ **Dashboard endpoint now supports POST** - Better for Next.js integration
✅ **HR Module Integration** - Access employees and departments
✅ **Accounting Module Integration** - View invoices and payments
✅ **Revenue tracking** - Real-time revenue calculations
✅ **Date filtering** - Filter stats, invoices, and payments by date range
✅ **Occupancy reports** - Detailed occupancy analytics
✅ **Invoice creation** - Create invoices directly from bookings

---

## 🎯 MODULE DEPENDENCIES

The API now integrates with:
- ✅ `base` - Core Odoo
- ✅ `contacts` - Customer management
- ✅ `account` - Invoicing and payments
- ✅ `sale` - Sales orders
- ✅ `product` - Product catalog
- ✅ `hr` - Employee management
- ✅ `maintenance` - Maintenance requests

All modules are declared in `__manifest__.py` and are fully accessible via the REST API!
