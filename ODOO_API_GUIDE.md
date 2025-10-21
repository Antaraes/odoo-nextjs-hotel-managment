# Odoo Hotel Management API Guide for Next.js Frontend

## Overview
This guide shows you how to access Odoo hotel management system from Next.js using **Odoo's built-in RPC system** - no custom REST controllers needed!

---

## 🎯 Recommended Approach: Odoo JSON-RPC

Odoo provides built-in JSON-RPC endpoints that work out of the box. This is the **cleanest and most maintainable** approach.

### Base Endpoints:
- **Authentication**: `http://localhost:8069/web/session/authenticate`
- **Call Methods**: `http://localhost:8069/web/dataset/call_kw`
- **Search/Read**: `http://localhost:8069/web/dataset/search_read`

---

## 📋 Three Ways to Access Odoo from Next.js

### **Method 1: Direct JSON-RPC Calls (Best for Simple Apps)**

```javascript
// lib/odoo-rpc.ts
const ODOO_URL = 'http://localhost:8069';
const DB_NAME = 'your_database';

// 1. Authenticate
export async function odooLogin(username: string, password: string) {
  const response = await fetch(`${ODOO_URL}/web/session/authenticate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      jsonrpc: '2.0',
      params: {
        db: DB_NAME,
        login: username,
        password: password,
      },
    }),
    credentials: 'include', // Important for session cookies
  });

  const data = await response.json();
  return data.result;
}

// 2. Search and Read Records
export async function odooSearchRead(
  model: string,
  domain: any[] = [],
  fields: string[] = [],
  limit: number = 80
) {
  const response = await fetch(`${ODOO_URL}/web/dataset/search_read`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify({
      jsonrpc: '2.0',
      params: {
        model: model,
        domain: domain,
        fields: fields,
        limit: limit,
      },
    }),
  });

  const data = await response.json();
  return data.result.records;
}

// 3. Call Model Methods
export async function odooCall(
  model: string,
  method: string,
  args: any[] = [],
  kwargs: any = {}
) {
  const response = await fetch(`${ODOO_URL}/web/dataset/call_kw/${model}/${method}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify({
      jsonrpc: '2.0',
      params: {
        model: model,
        method: method,
        args: args,
        kwargs: kwargs,
      },
    }),
  });

  const data = await response.json();
  return data.result;
}

// 4. Create Record
export async function odooCreate(model: string, values: any) {
  return odooCall(model, 'create', [values]);
}

// 5. Update Record
export async function odooWrite(model: string, id: number, values: any) {
  return odooCall(model, 'write', [[id], values]);
}
```

### **Usage Examples in Next.js:**

```typescript
// app/api/rooms/route.ts
import { odooSearchRead } from '@/lib/odoo-rpc';

export async function GET(request: Request) {
  try {
    const rooms = await odooSearchRead(
      'hotel.room',
      [], // domain (empty = all records)
      ['id', 'name', 'room_number', 'status', 'floor', 'room_type_id'], // fields
      100 // limit
    );

    return Response.json({ success: true, data: rooms });
  } catch (error) {
    return Response.json({ success: false, error: error.message }, { status: 500 });
  }
}

// Get available rooms
export async function POST(request: Request) {
  const { check_in, check_out } = await request.json();

  const availableRooms = await odooSearchRead(
    'hotel.room',
    [['status', '=', 'available']], // Odoo domain syntax
    ['id', 'name', 'room_number', 'room_type_id']
  );

  return Response.json({ success: true, data: availableRooms });
}
```

```typescript
// app/api/bookings/route.ts
import { odooCreate, odooCall } from '@/lib/odoo-rpc';

// Create booking
export async function POST(request: Request) {
  const data = await request.json();

  const bookingId = await odooCreate('hotel.booking', {
    guest_id: data.guest_id,
    room_id: data.room_id,
    check_in_date: data.check_in_date,
    check_out_date: data.check_out_date,
    adults: data.adults,
    room_rate: data.room_rate,
  });

  // Confirm booking (call custom method)
  await odooCall('hotel.booking', 'action_confirm', [[bookingId]]);

  return Response.json({ success: true, booking_id: bookingId });
}
```

---

### **Method 2: Using odoo-xmlrpc Library (For Node.js Backend)**

```bash
npm install odoo-xmlrpc
```

```javascript
// lib/odoo-client.ts
import Odoo from 'odoo-xmlrpc';

const odoo = new Odoo({
  url: 'http://localhost',
  port: 8069,
  db: 'your_database',
  username: 'admin',
  password: 'admin',
});

export async function connectOdoo() {
  return new Promise((resolve, reject) => {
    odoo.connect((err) => {
      if (err) reject(err);
      else resolve(odoo);
    });
  });
}

export async function getRooms() {
  await connectOdoo();

  return new Promise((resolve, reject) => {
    odoo.execute_kw('hotel.room', 'search_read', [[]], (err, rooms) => {
      if (err) reject(err);
      else resolve(rooms);
    });
  });
}
```

---

### **Method 3: Custom REST API (Only for Public/Specific Endpoints)**

Create minimal REST endpoints only when you need **public access** or **specific business logic**.

```python
# controllers/hotel_public_api.py
from odoo import http
from odoo.http import request
import json

class HotelPublicAPI(http.Controller):

    @http.route('/api/public/rooms/available', type='json', auth='public', methods=['POST'], csrf=False, cors='*')
    def check_availability(self, check_in, check_out, **kwargs):
        """Public endpoint to check room availability"""
        try:
            # Use Odoo ORM
            available_rooms = request.env['hotel.room'].sudo().search([
                ('status', '=', 'available')
            ])

            # Call model method
            available_rooms = available_rooms.check_availability(check_in, check_out)

            return {
                'success': True,
                'data': [
                    {
                        'id': room.id,
                        'name': room.name,
                        'room_type': room.room_type_id.name,
                        'price': room.room_type_id.list_price,
                    }
                    for room in available_rooms
                ]
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
```

---

## 🏗️ Proper Model Structure (Following SOLID)

Instead of putting all logic in controllers, add methods to models:

```python
# models/hotel_room.py
class HotelRoom(models.Model):
    _name = 'hotel.room'

    # ... fields ...

    @api.model
    def get_available_rooms(self, check_in, check_out, room_type_id=None):
        """
        Public API method to get available rooms
        Can be called via JSON-RPC from frontend
        """
        domain = [('status', '=', 'available')]

        if room_type_id:
            domain.append(('room_type_id', '=', room_type_id))

        rooms = self.search(domain)

        # Check booking conflicts
        available = rooms.filtered(
            lambda r: not self.env['hotel.booking'].search([
                ('room_id', '=', r.id),
                ('state', 'in', ['confirmed', 'checked_in']),
                ('check_in_date', '<', check_out),
                ('check_out_date', '>', check_in),
            ])
        )

        return [{
            'id': room.id,
            'name': room.name,
            'room_number': room.room_number,
            'room_type': room.room_type_id.name,
            'price': room.room_type_id.list_price,
            'amenities': [a.name for a in room.all_amenity_ids],
        } for room in available]

    @api.model
    def create_booking_with_room(self, vals):
        """Business logic method"""
        # Validation
        if not self._check_room_available(vals['room_id'], vals['check_in_date'], vals['check_out_date']):
            raise ValidationError("Room not available")

        # Create booking
        booking = self.env['hotel.booking'].create(vals)

        # Auto-confirm if conditions met
        if vals.get('auto_confirm'):
            booking.action_confirm()

        return booking.id
```

---

## 📂 Recommended Folder Structure

```
hotel_nextjs_odoo/
├── hotel_management_odoo/          # Odoo Module
│   ├── models/
│   │   ├── __init__.py
│   │   ├── hotel_room.py          # Single Responsibility
│   │   ├── hotel_booking.py
│   │   ├── hotel_restaurant.py
│   │   ├── hotel_spa.py
│   │   └── ...
│   ├── controllers/
│   │   ├── __init__.py
│   │   └── hotel_public_api.py    # Minimal public endpoints only
│   ├── security/
│   │   ├── ir.model.access.csv
│   │   └── hotel_security.xml
│   ├── data/
│   │   └── sequences.xml
│   └── __manifest__.py
│
└── hotel-frontend-nextjs/          # Next.js Frontend
    ├── lib/
    │   ├── odoo-rpc.ts            # RPC client
    │   └── api/
    │       ├── rooms.ts           # Room API calls
    │       ├── bookings.ts        # Booking API calls
    │       ├── restaurant.ts      # Restaurant API calls
    │       └── spa.ts             # Spa API calls
    ├── app/
    │   ├── api/                   # Next.js API routes (optional middleware)
    │   │   ├── rooms/route.ts
    │   │   └── bookings/route.ts
    │   └── (dashboard)/
    │       ├── rooms/page.tsx
    │       └── bookings/page.tsx
    └── types/
        └── hotel.ts               # TypeScript types
```

---

## 🔐 Security Configuration

```xml
<!-- security/ir.model.access.csv -->
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_hotel_room_public,hotel.room public,model_hotel_room,base.group_public,1,0,0,0
access_hotel_booking_user,hotel.booking user,model_hotel_booking,base.group_user,1,1,1,0
access_hotel_restaurant_public,hotel.restaurant public,model_hotel_restaurant,base.group_public,1,0,0,0
```

---

## 🎯 Complete Example: Next.js to Odoo

### **Frontend (Next.js):**

```typescript
// lib/api/rooms.ts
import { odooSearchRead, odooCall } from '@/lib/odoo-rpc';

export async function getAvailableRooms(checkIn: string, checkOut: string) {
  // Call custom model method
  return await odooCall(
    'hotel.room',
    'get_available_rooms',
    [checkIn, checkOut]
  );
}

export async function getAllRooms() {
  // Simple search_read
  return await odooSearchRead(
    'hotel.room',
    [],
    ['id', 'name', 'room_number', 'status', 'room_type_id']
  );
}
```

```typescript
// app/rooms/page.tsx
'use client';
import { useEffect, useState } from 'react';
import { getAllRooms } from '@/lib/api/rooms';

export default function RoomsPage() {
  const [rooms, setRooms] = useState([]);

  useEffect(() => {
    async function loadRooms() {
      const data = await getAllRooms();
      setRooms(data);
    }
    loadRooms();
  }, []);

  return (
    <div>
      {rooms.map(room => (
        <div key={room.id}>{room.name} - {room.status}</div>
      ))}
    </div>
  );
}
```

---

## ✅ Best Practices

1. **Use Odoo's built-in RPC** - Don't create custom REST endpoints unless necessary
2. **Put business logic in models** - Controllers should be thin
3. **Use Odoo domains** - Leverage Odoo's powerful search syntax
4. **Model methods for complex operations** - Keep controllers simple
5. **Proper security** - Use access rights, not manual checks
6. **Single Responsibility** - One model per file

---

## 🚀 Quick Start Commands

```bash
# Frontend (Next.js)
npm install

# Backend (Odoo) - No extra work needed!
# Just ensure your models have public API methods
```

---

## 📚 Common Operations

### Search with Filters:
```javascript
// Get occupied rooms on floor 3
const rooms = await odooSearchRead(
  'hotel.room',
  [['status', '=', 'occupied'], ['floor', '=', 3]],
  ['id', 'name', 'room_number']
);
```

### Create Record:
```javascript
const bookingId = await odooCreate('hotel.booking', {
  guest_id: 1,
  room_id: 5,
  check_in_date: '2025-01-20',
  check_out_date: '2025-01-25',
});
```

### Call Action:
```javascript
await odooCall('hotel.booking', 'action_confirm', [[bookingId]]);
```

---

This approach is **clean**, **maintainable**, and follows **SOLID principles**! 🎉
