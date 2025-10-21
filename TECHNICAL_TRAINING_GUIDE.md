# Hotel Management System - Technical Training Guide
## Complete Demo Data & Step-by-Step Tutorial

This guide provides complete demo data and step-by-step instructions for training on the hotel management system.

---

## 📋 Table of Contents
1. [System Setup](#system-setup)
2. [Creating Room Types](#step-1-creating-room-types)
3. [Creating Rooms](#step-2-creating-rooms)
4. [Adding Guests](#step-3-adding-guests)
5. [Creating Bookings](#step-4-creating-bookings)
6. [Managing Housekeeping](#step-5-managing-housekeeping)
7. [Viewing Reports](#step-6-viewing-reports)
8. [Managing Invoices](#step-7-managing-invoices)
9. [HR Management](#step-8-hr-management)

---

## System Setup

### Prerequisites
1. **Start Odoo Backend**
   ```bash
   cd hotel_management_odoo
   python3 odoo-bin -c odoo.conf
   ```

2. **Start Next.js Frontend**
   ```bash
   cd hotel-management-frontend
   npm run dev
   ```

3. **Access the Application**
   - Frontend: http://localhost:3000
   - Odoo Backend: http://localhost:8069

---

## Step 1: Creating Room Types

**Purpose**: Define different categories of rooms with pricing and capacity.

### Room Type 1: Standard Room
Navigate to: **Room Types** → **New Room Type**

```
Room Type Name: Standard Room
Room Type Code: STD
Capacity: 2
Base Price: 99.00
Extra Bed Price: 25.00
Description:
Our comfortable standard room features a queen-size bed, private bathroom,
flat-screen TV, and free Wi-Fi. Perfect for couples or solo travelers.
```

**Click**: Save/Create Room Type

---

### Room Type 2: Deluxe Suite
Navigate to: **Room Types** → **New Room Type**

```
Room Type Name: Deluxe Suite
Room Type Code: DLX
Capacity: 4
Base Price: 199.00
Extra Bed Price: 40.00
Description:
Spacious deluxe suite with king-size bed, separate living area, mini-bar,
coffee maker, and stunning ocean views. Includes complimentary breakfast.
```

**Click**: Create Room Type

---

### Room Type 3: Family Room
Navigate to: **Room Types** → **New Room Type**

```
Room Type Name: Family Room
Room Type Code: FAM
Capacity: 5
Base Price: 149.00
Extra Bed Price: 30.00
Description:
Large family room with two queen beds, spacious bathroom, and sitting area.
Ideal for families with children. Connecting rooms available.
```

**Click**: Create Room Type

---

### Room Type 4: Executive Suite
Navigate to: **Room Types** → **New Room Type**

```
Room Type Name: Executive Suite
Room Type Code: EXE
Capacity: 3
Base Price: 299.00
Extra Bed Price: 50.00
Description:
Premium executive suite with king bed, executive workspace, premium minibar,
Nespresso machine, and panoramic city views. Access to executive lounge.
```

**Click**: Create Room Type

---

### Room Type 5: Presidential Suite
Navigate to: **Room Types** → **New Room Type**

```
Room Type Name: Presidential Suite
Room Type Code: PRE
Capacity: 6
Base Price: 599.00
Extra Bed Price: 75.00
Description:
Our most luxurious accommodation. Master bedroom with king bed, two additional
bedrooms, full kitchen, dining room, living room, and private terrace.
Butler service included.
```

**Click**: Create Room Type

---

## Step 2: Creating Rooms

**Purpose**: Add individual room inventory to the hotel.

### Floor 1 - Standard Rooms

#### Room 101
Navigate to: **Rooms** → **New Room**

```
Room Name: Standard Room 101
Room Number: 101
Floor: 1
Room Type: Standard Room
Maximum Capacity: 2
Description: Garden view standard room near lobby
```

**Click**: Create Room

---

#### Room 102
```
Room Name: Standard Room 102
Room Number: 102
Floor: 1
Room Type: Standard Room
Maximum Capacity: 2
Description: Garden view standard room
```

---

#### Room 103
```
Room Name: Standard Room 103
Room Number: 103
Floor: 1
Room Type: Standard Room
Maximum Capacity: 2
Description: Pool view standard room
```

---

#### Room 104
```
Room Name: Standard Room 104
Room Number: 104
Floor: 1
Room Type: Standard Room
Maximum Capacity: 2
Description: Pool view standard room
```

---

### Floor 2 - Deluxe Suites

#### Room 201
```
Room Name: Deluxe Suite 201
Room Number: 201
Floor: 2
Room Type: Deluxe Suite
Maximum Capacity: 4
Description: Ocean view deluxe suite with balcony
```

---

#### Room 202
```
Room Name: Deluxe Suite 202
Room Number: 202
Floor: 2
Room Type: Deluxe Suite
Maximum Capacity: 4
Description: Ocean view deluxe suite with balcony
```

---

#### Room 203
```
Room Name: Deluxe Suite 203
Room Number: 203
Floor: 2
Room Type: Deluxe Suite
Maximum Capacity: 4
Description: City view deluxe suite
```

---

### Floor 3 - Family Rooms

#### Room 301
```
Room Name: Family Room 301
Room Number: 301
Floor: 3
Room Type: Family Room
Maximum Capacity: 5
Description: Large family room with connecting door to 302
```

---

#### Room 302
```
Room Name: Family Room 302
Room Number: 302
Floor: 3
Room Type: Family Room
Maximum Capacity: 5
Description: Large family room with connecting door to 301
```

---

#### Room 303
```
Room Name: Family Room 303
Room Number: 303
Floor: 3
Room Type: Family Room
Maximum Capacity: 5
Description: Corner family room with extra space
```

---

### Floor 4 - Executive Suites

#### Room 401
```
Room Name: Executive Suite 401
Room Number: 401
Floor: 4
Room Type: Executive Suite
Maximum Capacity: 3
Description: Executive suite with private workspace and city views
```

---

#### Room 402
```
Room Name: Executive Suite 402
Room Number: 402
Floor: 4
Room Type: Executive Suite
Maximum Capacity: 3
Description: Executive suite with conference room access
```

---

### Floor 5 - Presidential Suite

#### Room 501
```
Room Name: Presidential Suite 501
Room Number: 501
Floor: 5
Room Type: Presidential Suite
Maximum Capacity: 6
Description: Top floor presidential suite with panoramic views and private terrace
```

---

## Step 3: Adding Guests

**Purpose**: Register guest profiles in the system.

### Guest 1: Business Traveler
Navigate to: **Guests** → **New Guest**

```
Name: John Anderson
Email: john.anderson@techcorp.com
Phone: +1-555-0101
Mobile: +1-555-0102
ID Type: Passport
ID Number: US123456789
Nationality: United States
Date of Birth: 1985-03-15
Gender: Male
Street: 123 Business Ave
City: New York
Country: United States
```

**Click**: Create Guest

---

### Guest 2: VIP Customer
```
Name: Sarah Mitchell
Email: sarah.mitchell@luxury.com
Phone: +1-555-0201
Mobile: +1-555-0202
ID Type: Passport
ID Number: UK987654321
Nationality: United Kingdom
Date of Birth: 1978-07-22
Gender: Female
Street: 45 Mayfair Road
City: London
Country: United Kingdom
VIP: ✓ (Check this box)
```

---

### Guest 3: Family Vacation
```
Name: Michael Chen
Email: michael.chen@email.com
Phone: +1-555-0301
Mobile: +1-555-0302
ID Type: Driver License
ID Number: CA-DL-9876543
Nationality: Canada
Date of Birth: 1990-11-08
Gender: Male
Street: 789 Maple Street
City: Toronto
Country: Canada
```

---

### Guest 4: Couple's Retreat
```
Name: Emily Rodriguez
Email: emily.rodriguez@gmail.com
Phone: +1-555-0401
Mobile: +1-555-0402
ID Type: Passport
ID Number: ES456789123
Nationality: Spain
Date of Birth: 1988-04-12
Gender: Female
Street: Calle Principal 23
City: Madrid
Country: Spain
```

---

### Guest 5: Corporate Group Leader
```
Name: David Kim
Email: david.kim@finance.com
Phone: +1-555-0501
Mobile: +1-555-0502
ID Type: Passport
ID Number: KR789123456
Nationality: South Korea
Date of Birth: 1982-09-30
Gender: Male
Street: 567 Gangnam-gu
City: Seoul
Country: South Korea
```

---

### Guest 6: Honeymoon Couple
```
Name: Jessica Thompson
Email: jessica.thompson@wedding.com
Phone: +1-555-0601
Mobile: +1-555-0602
ID Type: Passport
ID Number: AU321654987
Nationality: Australia
Date of Birth: 1992-06-18
Gender: Female
Street: 234 Beach Road
City: Sydney
Country: Australia
```

---

### Guest 7: Solo Traveler
```
Name: Robert Wagner
Email: robert.wagner@explorer.com
Phone: +1-555-0701
Mobile: +1-555-0702
ID Type: Passport
ID Number: DE654987321
Nationality: Germany
Date of Birth: 1975-12-05
Gender: Male
Street: Hauptstrasse 89
City: Berlin
Country: Germany
```

---

### Guest 8: Extended Stay
```
Name: Lisa Nakamura
Email: lisa.nakamura@company.jp
Phone: +1-555-0801
Mobile: +1-555-0802
ID Type: Passport
ID Number: JP147258369
Nationality: Japan
Date of Birth: 1986-02-14
Gender: Female
Street: 12-34 Shibuya
City: Tokyo
Country: Japan
```

---

## Step 4: Creating Bookings

**Purpose**: Create reservations for guests.

### Booking 1: Business Stay (Current)
Navigate to: **Bookings** → **New Booking**

```
Guest: John Anderson
Room: Standard Room 101 (or select from available)
Check-in Date: [Today's date]
Check-out Date: [Today + 3 days]
Adults: 1
Children: 0
Extra Beds: 0
Special Requests: Late check-in at 11 PM, quiet room preferred, need daily newspaper
Auto Confirm: ✓ (Check this)
```

**Click**: Create Booking

**After creation**: Click "Check-in" button to check the guest in

---

### Booking 2: VIP Suite (Future)
```
Guest: Sarah Mitchell
Room: Presidential Suite 501
Check-in Date: [Today + 7 days]
Check-out Date: [Today + 14 days]
Adults: 2
Children: 0
Extra Beds: 0
Special Requests: Champagne and flowers on arrival, hypoallergenic pillows,
extra towels, concierge service for restaurant reservations
Auto Confirm: ✓
```

---

### Booking 3: Family Vacation (Current)
```
Guest: Michael Chen
Room: Family Room 301
Check-in Date: [Today's date]
Check-out Date: [Today + 5 days]
Adults: 2
Children: 2
Extra Beds: 1
Special Requests: Baby cot needed, high chair for dining,
child-friendly amenities, connecting room if available
Auto Confirm: ✓
```

**After creation**: Click "Check-in"

---

### Booking 4: Romantic Getaway (Future)
```
Guest: Emily Rodriguez
Room: Deluxe Suite 201
Check-in Date: [Today + 2 days]
Check-out Date: [Today + 5 days]
Adults: 2
Children: 0
Extra Beds: 0
Special Requests: Roses and chocolate on arrival, spa package,
candlelight dinner reservation, room with ocean view
Auto Confirm: ✓
```

---

### Booking 5: Business Conference (Future)
```
Guest: David Kim
Room: Executive Suite 401
Check-in Date: [Today + 4 days]
Check-out Date: [Today + 7 days]
Adults: 1
Children: 0
Extra Beds: 0
Special Requests: Early check-in at 10 AM, business center access,
ironing service, wake-up call at 6 AM daily
Auto Confirm: ✓
```

---

### Booking 6: Honeymoon (Current - Checked In)
```
Guest: Jessica Thompson
Room: Deluxe Suite 202
Check-in Date: [Today - 1 day]
Check-out Date: [Today + 6 days]
Adults: 2
Children: 0
Extra Beds: 0
Special Requests: Honeymoon package, champagne, fruit basket,
rose petals, late checkout requested
Auto Confirm: ✓
```

**After creation**: Click "Check-in"

---

### Booking 7: Quick Stay (Pending)
```
Guest: Robert Wagner
Room: Standard Room 102
Check-in Date: [Today + 1 day]
Check-out Date: [Today + 2 days]
Adults: 1
Children: 0
Extra Beds: 0
Special Requests: Express check-in/out, parking space, gym access
Auto Confirm: ✗ (Leave unchecked for pending status)
```

---

### Booking 8: Extended Business Stay (Future)
```
Guest: Lisa Nakamura
Room: Executive Suite 402
Check-in Date: [Today + 10 days]
Check-out Date: [Today + 30 days]
Adults: 1
Children: 0
Extra Beds: 0
Special Requests: Weekly housekeeping only, workspace setup,
stable Wi-Fi, laundry service twice weekly
Auto Confirm: ✓
```

---

## Step 5: Managing Housekeeping

**Note**: Housekeeping tasks are typically created automatically by the system,
but here's how to view and manage them.

Navigate to: **Housekeeping** → **All Tasks**

### Expected Housekeeping Tasks:

1. **Daily Cleaning for Occupied Rooms**
   - Room 101 (John Anderson) - Should show "In Progress" or "Todo"
   - Room 301 (Michael Chen) - Should show "In Progress" or "Todo"
   - Room 202 (Jessica Thompson) - Should show "In Progress" or "Todo"

2. **Checkout Cleaning**
   - Any rooms with checkout today should have cleaning tasks

3. **Task Filtering**
   - Use filters to view: All / Todo / In Progress / Done / Cancelled
   - Filter by priority: Low / Medium / High / Urgent

---

## Step 6: Viewing Reports

### Occupancy Report
Navigate to: **Reports** → **Occupancy Report**

#### Monthly Report
```
Start Date: [First day of current month]
End Date: [Last day of current month]
```

**Click**: Generate Report

**Expected Results**:
- Total Rooms: 13
- Occupied Rooms: 3-5 (depending on bookings)
- Occupancy Rate: 23-38%
- Total Bookings: 8
- Total Revenue: $1,500-$3,000

---

#### Weekly Report
```
Start Date: [Today]
End Date: [Today + 7 days]
```

**Click**: Generate Report

This shows upcoming week's occupancy and expected revenue.

---

#### Custom Period Report
```
Start Date: [Today]
End Date: [Today + 30 days]
```

This helps forecast next month's occupancy and revenue.

---

## Step 7: Managing Invoices

Navigate to: **Accounting** → **Invoices**

### Invoice Filters:
- **All Invoices**: View complete list
- **Draft**: Invoices not yet finalized
- **Posted**: Confirmed invoices

### Expected Invoices:
The system should automatically create invoices for:
1. John Anderson's booking (Room 101) - ~$297
2. Michael Chen's booking (Room 301) - ~$745 + extra bed
3. Jessica Thompson's booking (Room 202) - ~$1,393

### Invoice Details Include:
- Customer name
- Invoice date
- Due date
- Total amount
- Amount due
- Payment status

---

## Step 8: HR Management

Navigate to: **HR** → **Employees**

### Expected Employee Data:
If your Odoo HR module has employees, you'll see:
- Employee names
- Job titles
- Departments (Housekeeping, Front Desk, Management, etc.)
- Contact information
- Employee type (Employee, Contractor, etc.)

### Search Functionality:
Try searching for:
- Department: "Housekeeping"
- Job title: "Manager"
- Employee name

---

## 🎯 Training Exercises

### Exercise 1: Complete Booking Flow
1. Create a new guest profile
2. Search for available rooms for specific dates
3. Create a booking
4. Confirm the booking
5. Check-in the guest
6. Generate invoice
7. Check-out the guest

### Exercise 2: Room Management
1. Create a new room type
2. Add 3 rooms of that type
3. Search for available rooms
4. Create a booking for one room
5. Verify room status changed to occupied

### Exercise 3: Reporting
1. Generate occupancy report for current month
2. Note the occupancy rate
3. Create 2 more bookings
4. Generate report again
5. Compare occupancy rates

### Exercise 4: Housekeeping Workflow
1. View all housekeeping tasks
2. Filter by room
3. Filter by status
4. Check task priority levels
5. Understand task types (cleaning, inspection, maintenance)

---

## 📊 Sample Data Summary

After completing all steps, you should have:

- ✅ **5 Room Types**: Standard, Deluxe, Family, Executive, Presidential
- ✅ **13 Rooms**: Across 5 floors (101-104, 201-203, 301-303, 401-402, 501)
- ✅ **8 Guests**: From different countries with various profiles
- ✅ **8 Bookings**: Mix of current, future, and pending reservations
- ✅ **3 Active Check-ins**: Currently occupied rooms
- ✅ **Multiple Invoices**: Generated for bookings
- ✅ **Housekeeping Tasks**: Auto-generated for occupied rooms

---

## 🔧 Troubleshooting

### No rooms showing as available?
- Check that rooms exist in the database (Odoo)
- Verify room status is not "maintenance"
- Ensure date range doesn't conflict with existing bookings

### Cannot create booking?
- Ensure guest profile exists
- Check room availability for selected dates
- Verify Odoo backend is running

### Reports showing zero data?
- Ensure bookings are confirmed
- Check date range matches booking dates
- Verify Odoo connection is active

### Invoices not appearing?
- Invoices are created in Odoo accounting module
- Check if accounting module is installed in Odoo
- Verify invoice creation API endpoint is working

---

## 📝 Additional Notes

### Best Practices:
1. Always create room types before creating rooms
2. Create guest profiles before bookings
3. Use auto-confirm for immediate bookings
4. Leave pending for bookings that need approval
5. Generate reports regularly to track performance

### Testing Tips:
1. Use realistic dates (avoid past dates for new bookings)
2. Vary guest demographics for realistic data
3. Create mix of short and long stays
4. Include special requests to test handling
5. Test different room types and capacities

---

## 🚀 Next Steps

After completing this training:

1. **Explore Advanced Features**:
   - Room type amenities management
   - Department management in HR
   - Payment tracking in accounting
   - Custom report date ranges

2. **Real-World Scenarios**:
   - Handle overbooking situations
   - Process group bookings
   - Manage VIP guest preferences
   - Track revenue by room type

3. **System Administration**:
   - User access management
   - Backup procedures
   - Performance monitoring
   - Integration testing

---

## 📞 Support

For technical issues or questions:
- Check Odoo backend logs
- Review Next.js console for errors
- Verify API endpoints are responding
- Check database connections

---

**Last Updated**: 2025-10-18
**Version**: 1.0
**Author**: Hotel Management System Team
