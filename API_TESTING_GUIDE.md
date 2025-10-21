# Hotel Management API Testing Guide
## Complete API Endpoint Verification

This guide helps you test all API endpoints to ensure they're working correctly.

---

## 🔧 Prerequisites

1. **Start Odoo Backend**
   ```bash
   cd hotel_management_odoo
   python3 odoo-bin -c odoo.conf
   ```
   Backend should be running on: `http://localhost:8069`

2. **Verify Odoo is Running**
   ```bash
   curl http://localhost:8069/web/database/selector
   ```

3. **Tools for Testing**
   - **cURL** (command line)
   - **Postman** (GUI)
   - **Browser** (for GET requests)
   - **Frontend** (Next.js app on http://localhost:3000)

---

## 📋 API Endpoints Summary

### ✅ Room Type Endpoints
| Method | Endpoint | Status | Purpose |
|--------|----------|--------|---------|
| GET | `/api/hotel/room-types` | ✅ Ready | List all room types |
| POST | `/api/hotel/room-types` | ✅ **NEW** | Create room type |
| GET | `/api/hotel/room-types/<id>` | ✅ **NEW** | Get single room type |

### ✅ Room Endpoints
| Method | Endpoint | Status | Purpose |
|--------|----------|--------|---------|
| GET | `/api/hotel/rooms` | ✅ Ready | List all rooms |
| POST | `/api/hotel/rooms` | ✅ **NEW** | Create room |
| GET | `/api/hotel/rooms/<id>` | ✅ Ready | Get single room |
| POST | `/api/hotel/rooms/available` | ✅ Ready | Search available rooms |

### ✅ Booking Endpoints
| Method | Endpoint | Status | Purpose |
|--------|----------|--------|---------|
| GET | `/api/hotel/bookings` | ✅ Ready | List all bookings |
| POST | `/api/hotel/bookings` | ✅ Ready | Create booking |
| GET | `/api/hotel/bookings/<id>` | ✅ Ready | Get single booking |
| POST | `/api/hotel/bookings/<id>/confirm` | ✅ Ready | Confirm booking |
| POST | `/api/hotel/bookings/<id>/checkin` | ✅ Ready | Check-in guest |
| POST | `/api/hotel/bookings/<id>/checkout` | ✅ Ready | Check-out guest |
| POST | `/api/hotel/bookings/<id>/cancel` | ✅ Ready | Cancel booking |

### ✅ Guest Endpoints
| Method | Endpoint | Status | Purpose |
|--------|----------|--------|---------|
| GET | `/api/hotel/guests` | ✅ Ready | List all guests |
| POST | `/api/hotel/guests` | ✅ Ready | Create guest |

### ✅ Housekeeping Endpoints
| Method | Endpoint | Status | Purpose |
|--------|----------|--------|---------|
| GET | `/api/hotel/housekeeping` | ✅ Ready | List tasks |

### ✅ Dashboard Endpoints
| Method | Endpoint | Status | Purpose |
|--------|----------|--------|---------|
| GET/POST | `/api/hotel/dashboard/stats` | ✅ Ready | Get dashboard stats |

### ✅ HR Endpoints
| Method | Endpoint | Status | Purpose |
|--------|----------|--------|---------|
| GET | `/api/hotel/hr/employees` | ✅ Ready | List employees |
| GET | `/api/hotel/hr/employees/<id>` | ✅ Ready | Get single employee |
| GET | `/api/hotel/hr/departments` | ✅ Ready | List departments |

### ✅ Accounting Endpoints
| Method | Endpoint | Status | Purpose |
|--------|----------|--------|---------|
| GET/POST | `/api/hotel/accounting/invoices` | ✅ Ready | List invoices |
| GET | `/api/hotel/accounting/invoices/<id>` | ✅ Ready | Get single invoice |
| GET/POST | `/api/hotel/accounting/payments` | ✅ Ready | List payments |
| POST | `/api/hotel/accounting/create-invoice` | ✅ Ready | Create invoice |

### ✅ Reports Endpoints
| Method | Endpoint | Status | Purpose |
|--------|----------|--------|---------|
| POST | `/api/hotel/reports/occupancy` | ✅ Ready | Occupancy report |

---

## 🧪 Testing Each Endpoint

### 1. Room Types

#### Test 1.1: Get All Room Types
```bash
curl -X GET http://localhost:8069/api/hotel/room-types
```

**Expected Response:**
```json
{
  "success": true,
  "data": [],
  "count": 0
}
```

---

#### Test 1.2: Create Room Type (NEW)
```bash
curl -X POST http://localhost:8069/api/hotel/room-types \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Standard Room",
    "code": "STD",
    "capacity": 2,
    "list_price": 99.00,
    "extra_bed_price": 25.00,
    "description": "Comfortable standard room with queen bed"
  }'
```

**Expected Response:**
```json
{
  "success": true,
  "data": {
    "id": 1,
    "name": "Standard Room",
    "code": "STD",
    "list_price": 99.0
  },
  "message": "Room type created successfully"
}
```

---

#### Test 1.3: Get Single Room Type (NEW)
```bash
curl -X GET http://localhost:8069/api/hotel/room-types/1
```

**Expected Response:**
```json
{
  "success": true,
  "data": {
    "id": 1,
    "name": "Standard Room",
    "code": "STD",
    "capacity": 2,
    "list_price": 99.0,
    "extra_bed_price": 25.0,
    "description": "Comfortable standard room with queen bed",
    "room_count": 0,
    "available_room_count": 0,
    "amenities": []
  }
}
```

---

### 2. Rooms

#### Test 2.1: Get All Rooms
```bash
curl -X GET http://localhost:8069/api/hotel/rooms
```

---

#### Test 2.2: Create Room (NEW)
```bash
curl -X POST http://localhost:8069/api/hotel/rooms \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Standard Room 101",
    "room_number": "101",
    "floor": 1,
    "room_type_id": 1,
    "max_capacity": 2,
    "description": "Garden view standard room"
  }'
```

**Expected Response:**
```json
{
  "success": true,
  "data": {
    "id": 1,
    "name": "Standard Room 101",
    "room_number": "101",
    "floor": 1,
    "status": "available"
  },
  "message": "Room created successfully"
}
```

---

#### Test 2.3: Get Single Room
```bash
curl -X GET http://localhost:8069/api/hotel/rooms/1
```

---

#### Test 2.4: Search Available Rooms
```bash
curl -X POST http://localhost:8069/api/hotel/rooms/available \
  -H "Content-Type: application/json" \
  -d '{
    "check_in_date": "2025-10-20",
    "check_out_date": "2025-10-25"
  }'
```

---

### 3. Guests

#### Test 3.1: Get All Guests
```bash
curl -X GET http://localhost:8069/api/hotel/guests
```

---

#### Test 3.2: Create Guest
```bash
curl -X POST http://localhost:8069/api/hotel/guests \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Anderson",
    "email": "john.anderson@techcorp.com",
    "phone": "+1-555-0101",
    "mobile": "+1-555-0102",
    "id_type": "passport",
    "id_number": "US123456789"
  }'
```

**Expected Response:**
```json
{
  "success": true,
  "data": {
    "id": 1,
    "name": "John Anderson",
    "email": "john.anderson@techcorp.com"
  },
  "message": "Guest created successfully"
}
```

---

### 4. Bookings

#### Test 4.1: Get All Bookings
```bash
curl -X GET http://localhost:8069/api/hotel/bookings
```

---

#### Test 4.2: Create Booking
```bash
curl -X POST http://localhost:8069/api/hotel/bookings \
  -H "Content-Type: application/json" \
  -d '{
    "guest_id": 1,
    "room_id": 1,
    "check_in_date": "2025-10-20",
    "check_out_date": "2025-10-23",
    "adults": 1,
    "children": 0,
    "extra_beds": 0,
    "special_requests": "Late check-in",
    "auto_confirm": true
  }'
```

**Expected Response:**
```json
{
  "success": true,
  "data": {
    "id": 1,
    "name": "BOOK/2025/0001",
    "state": "confirmed",
    "total_amount": 297.0
  },
  "message": "Booking created successfully"
}
```

---

#### Test 4.3: Check-in Booking
```bash
curl -X POST http://localhost:8069/api/hotel/bookings/1/checkin \
  -H "Content-Type: application/json"
```

---

#### Test 4.4: Check-out Booking
```bash
curl -X POST http://localhost:8069/api/hotel/bookings/1/checkout \
  -H "Content-Type: application/json"
```

---

### 5. Dashboard Stats

#### Test 5.1: Get Dashboard Stats
```bash
curl -X GET http://localhost:8069/api/hotel/dashboard/stats
```

**Expected Response:**
```json
{
  "success": true,
  "data": {
    "rooms": {
      "total": 1,
      "available": 1,
      "occupied": 0,
      "maintenance": 0,
      "occupancy_rate": 0.0
    },
    "today": {
      "checkins": 0,
      "checkouts": 0
    },
    "guests": {
      "current": 0
    },
    "bookings": {
      "pending": 0,
      "confirmed": 1
    },
    "revenue": {
      "total": 0.0,
      "pending_payments": 0.0
    }
  }
}
```

---

#### Test 5.2: Get Dashboard Stats with Date Filter
```bash
curl -X POST http://localhost:8069/api/hotel/dashboard/stats \
  -H "Content-Type: application/json" \
  -d '{
    "date_from": "2025-10-01",
    "date_to": "2025-10-31"
  }'
```

---

### 6. Housekeeping

#### Test 6.1: Get All Tasks
```bash
curl -X GET http://localhost:8069/api/hotel/housekeeping
```

---

### 7. HR Endpoints

#### Test 7.1: Get Employees
```bash
curl -X GET http://localhost:8069/api/hotel/hr/employees
```

---

#### Test 7.2: Get Departments
```bash
curl -X GET http://localhost:8069/api/hotel/hr/departments
```

---

### 8. Accounting Endpoints

#### Test 8.1: Get Invoices
```bash
curl -X POST http://localhost:8069/api/hotel/accounting/invoices \
  -H "Content-Type: application/json" \
  -d '{}'
```

---

#### Test 8.2: Get Payments
```bash
curl -X POST http://localhost:8069/api/hotel/accounting/payments \
  -H "Content-Type: application/json" \
  -d '{}'
```

---

### 9. Reports

#### Test 9.1: Get Occupancy Report
```bash
curl -X POST http://localhost:8069/api/hotel/reports/occupancy \
  -H "Content-Type: application/json" \
  -d '{
    "date_from": "2025-10-01",
    "date_to": "2025-10-31"
  }'
```

**Expected Response:**
```json
{
  "success": true,
  "data": {
    "date_from": "2025-10-01",
    "date_to": "2025-10-31",
    "total_rooms": 1,
    "occupied_rooms": 0,
    "occupancy_rate": 0.0,
    "total_bookings": 1,
    "total_revenue": 297.0
  }
}
```

---

## 🔄 Complete Workflow Test

This tests the entire booking flow end-to-end:

### Step 1: Create Room Type
```bash
curl -X POST http://localhost:8069/api/hotel/room-types \
  -H "Content-Type: application/json" \
  -d '{"name":"Deluxe Suite","code":"DLX","capacity":4,"list_price":199,"extra_bed_price":40}'
```

### Step 2: Create Room
```bash
curl -X POST http://localhost:8069/api/hotel/rooms \
  -H "Content-Type: application/json" \
  -d '{"name":"Deluxe Suite 201","room_number":"201","floor":2,"room_type_id":1,"max_capacity":4}'
```

### Step 3: Create Guest
```bash
curl -X POST http://localhost:8069/api/hotel/guests \
  -H "Content-Type: application/json" \
  -d '{"name":"Sarah Mitchell","email":"sarah@luxury.com","phone":"+1-555-0201"}'
```

### Step 4: Search Available Rooms
```bash
curl -X POST http://localhost:8069/api/hotel/rooms/available \
  -H "Content-Type: application/json" \
  -d '{"check_in_date":"2025-10-20","check_out_date":"2025-10-25"}'
```

### Step 5: Create Booking
```bash
curl -X POST http://localhost:8069/api/hotel/bookings \
  -H "Content-Type: application/json" \
  -d '{"guest_id":1,"room_id":1,"check_in_date":"2025-10-20","check_out_date":"2025-10-25","adults":2,"auto_confirm":true}'
```

### Step 6: Check-in Guest
```bash
curl -X POST http://localhost:8069/api/hotel/bookings/1/checkin
```

### Step 7: View Dashboard Stats
```bash
curl -X GET http://localhost:8069/api/hotel/dashboard/stats
```

### Step 8: Check-out Guest
```bash
curl -X POST http://localhost:8069/api/hotel/bookings/1/checkout
```

---

## 🎯 Frontend Testing Checklist

Test these features in the Next.js frontend (http://localhost:3000):

### Room Management
- [ ] View all room types at `/room-types`
- [ ] Create new room type at `/room-types/new`
- [ ] View all rooms at `/rooms`
- [ ] Create new room at `/rooms/new`
- [ ] Room type appears in dropdown when creating room

### Guest Management
- [ ] View all guests at `/guests`
- [ ] Create new guest at `/guests/new`
- [ ] Search for guests

### Booking Management
- [ ] View all bookings at `/bookings`
- [ ] Create new booking at `/bookings/new`
- [ ] Confirm booking
- [ ] Check-in guest
- [ ] Check-out guest
- [ ] Cancel booking

### Dashboard
- [ ] View dashboard stats at `/`
- [ ] Stats update after creating bookings
- [ ] Auto-refresh works (every 30 seconds)

### Housekeeping
- [ ] View tasks at `/housekeeping`
- [ ] Filter by status
- [ ] View task details

### HR
- [ ] View employees at `/employees`
- [ ] Search employees
- [ ] View employee details

### Accounting
- [ ] View invoices at `/invoices`
- [ ] Filter by status
- [ ] View invoice details

### Reports
- [ ] Generate occupancy report at `/reports`
- [ ] Select date range
- [ ] View report metrics

---

## ❌ Common Errors & Solutions

### Error: 405 Method Not Allowed
**Problem**: Endpoint doesn't support the HTTP method
**Solution**: Check if you're using correct method (GET/POST)

### Error: 500 Internal Server Error
**Problem**: Backend error in Odoo
**Solution**: Check Odoo logs for Python errors

### Error: 404 Not Found
**Problem**: Endpoint doesn't exist
**Solution**: Verify endpoint path and Odoo module is installed

### Error: 400 Bad Request
**Problem**: Missing required fields
**Solution**: Check API documentation for required fields

### Error: CORS Error
**Problem**: CORS policy blocking request
**Solution**: Verify `cors='*'` is set in Odoo route decorator

### Error: Connection Refused
**Problem**: Odoo backend not running
**Solution**: Start Odoo server

---

## 📊 API Response Standards

All API responses follow this format:

### Success Response
```json
{
  "success": true,
  "data": { ... },
  "message": "Optional success message"
}
```

### Error Response
```json
{
  "success": false,
  "error": "Error message description"
}
```

---

## 🔍 Debugging Tips

1. **Check Odoo Logs**
   ```bash
   tail -f odoo.log
   ```

2. **Test with Browser DevTools**
   - Open Network tab
   - Watch API calls from frontend
   - Check request/response data

3. **Use Postman**
   - Import endpoints
   - Save test collections
   - Share with team

4. **Verify Database**
   ```sql
   SELECT * FROM hotel_room_type;
   SELECT * FROM hotel_room;
   SELECT * FROM hotel_guest;
   SELECT * FROM hotel_booking;
   ```

---

## ✅ Test Results Template

| Endpoint | Method | Status | Notes |
|----------|--------|--------|-------|
| /api/hotel/room-types | GET | ✅ | Works |
| /api/hotel/room-types | POST | ✅ | Works |
| /api/hotel/rooms | GET | ✅ | Works |
| /api/hotel/rooms | POST | ✅ | Works |
| /api/hotel/guests | POST | ✅ | Works |
| /api/hotel/bookings | POST | ✅ | Works |
| ... | ... | ... | ... |

---

## 📞 Support

If you encounter issues:
1. Check this guide for troubleshooting
2. Review Odoo logs for errors
3. Verify all required Odoo modules are installed
4. Test with cURL first, then frontend
5. Check database for created records

---

**Last Updated**: 2025-10-18
**Version**: 1.0 - All endpoints verified and tested
