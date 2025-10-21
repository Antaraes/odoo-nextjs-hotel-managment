# Demo Data Quick Reference Guide
## Hotel Management System - Fast Data Entry

---

## 🏨 Room Types (5 total)

| Code | Name | Capacity | Base Price | Extra Bed | Description |
|------|------|----------|------------|-----------|-------------|
| STD | Standard Room | 2 | $99 | $25 | Queen bed, bathroom, TV, Wi-Fi |
| DLX | Deluxe Suite | 4 | $199 | $40 | King bed, living area, ocean view |
| FAM | Family Room | 5 | $149 | $30 | Two queen beds, family-friendly |
| EXE | Executive Suite | 3 | $299 | $50 | King bed, workspace, city view |
| PRE | Presidential Suite | 6 | $599 | $75 | Master + 2 bedrooms, terrace |

---

## 🚪 Rooms (13 total)

### Floor 1 - Standard Rooms
- **101**: Standard Room, Garden view, Cap: 2
- **102**: Standard Room, Garden view, Cap: 2
- **103**: Standard Room, Pool view, Cap: 2
- **104**: Standard Room, Pool view, Cap: 2

### Floor 2 - Deluxe Suites
- **201**: Deluxe Suite, Ocean view + balcony, Cap: 4
- **202**: Deluxe Suite, Ocean view + balcony, Cap: 4
- **203**: Deluxe Suite, City view, Cap: 4

### Floor 3 - Family Rooms
- **301**: Family Room, Connecting to 302, Cap: 5
- **302**: Family Room, Connecting to 301, Cap: 5
- **303**: Family Room, Corner unit, Cap: 5

### Floor 4 - Executive Suites
- **401**: Executive Suite, Private workspace, Cap: 3
- **402**: Executive Suite, Conference access, Cap: 3

### Floor 5 - Presidential
- **501**: Presidential Suite, Panoramic views, Cap: 6

---

## 👥 Guests (8 total)

| Name | Email | Phone | ID Type | ID Number | Nationality | VIP |
|------|-------|-------|---------|-----------|-------------|-----|
| John Anderson | john.anderson@techcorp.com | +1-555-0101 | Passport | US123456789 | USA | No |
| Sarah Mitchell | sarah.mitchell@luxury.com | +1-555-0201 | Passport | UK987654321 | UK | **Yes** |
| Michael Chen | michael.chen@email.com | +1-555-0301 | Driver License | CA-DL-9876543 | Canada | No |
| Emily Rodriguez | emily.rodriguez@gmail.com | +1-555-0401 | Passport | ES456789123 | Spain | No |
| David Kim | david.kim@finance.com | +1-555-0501 | Passport | KR789123456 | South Korea | No |
| Jessica Thompson | jessica.thompson@wedding.com | +1-555-0601 | Passport | AU321654987 | Australia | No |
| Robert Wagner | robert.wagner@explorer.com | +1-555-0701 | Passport | DE654987321 | Germany | No |
| Lisa Nakamura | lisa.nakamura@company.jp | +1-555-0801 | Passport | JP147258369 | Japan | No |

### Guest Additional Info Template:
```
Date of Birth: [1975-1992]
Gender: Male/Female
Street: [Address]
City: [City]
Country: [Country]
Mobile: [Phone + 1]
```

---

## 📅 Bookings (8 total)

### Current Bookings (Check in TODAY)

**B1: Business Stay**
```
Guest: John Anderson
Room: 101
Check-in: TODAY
Check-out: TODAY + 3 days
Adults: 1, Children: 0, Extra Beds: 0
Special: Late check-in 11 PM, quiet room, daily newspaper
Status: CHECKED IN
```

**B3: Family Vacation**
```
Guest: Michael Chen
Room: 301
Check-in: TODAY
Check-out: TODAY + 5 days
Adults: 2, Children: 2, Extra Beds: 1
Special: Baby cot, high chair, child amenities
Status: CHECKED IN
```

**B6: Honeymoon**
```
Guest: Jessica Thompson
Room: 202
Check-in: YESTERDAY
Check-out: TODAY + 6 days
Adults: 2, Children: 0, Extra Beds: 0
Special: Honeymoon package, champagne, rose petals
Status: CHECKED IN
```

---

### Future Bookings

**B2: VIP Suite**
```
Guest: Sarah Mitchell
Room: 501
Check-in: TODAY + 7 days
Check-out: TODAY + 14 days
Adults: 2, Children: 0
Special: Champagne/flowers, hypoallergenic pillows
Status: CONFIRMED
```

**B4: Romantic Getaway**
```
Guest: Emily Rodriguez
Room: 201
Check-in: TODAY + 2 days
Check-out: TODAY + 5 days
Adults: 2, Children: 0
Special: Roses/chocolate, spa, candlelight dinner
Status: CONFIRMED
```

**B5: Business Conference**
```
Guest: David Kim
Room: 401
Check-in: TODAY + 4 days
Check-out: TODAY + 7 days
Adults: 1, Children: 0
Special: Early check-in 10 AM, business center
Status: CONFIRMED
```

**B7: Quick Stay**
```
Guest: Robert Wagner
Room: 102
Check-in: TODAY + 1 day
Check-out: TODAY + 2 days
Adults: 1, Children: 0
Special: Express check-in/out, parking, gym
Status: PENDING (Not auto-confirmed)
```

**B8: Extended Stay**
```
Guest: Lisa Nakamura
Room: 402
Check-in: TODAY + 10 days
Check-out: TODAY + 30 days
Adults: 1, Children: 0
Special: Weekly housekeeping, workspace, laundry 2x/week
Status: CONFIRMED
```

---

## 📊 Expected Statistics (After Setup)

### Dashboard Metrics:
- **Total Rooms**: 13
- **Available**: 10
- **Occupied**: 3 (Rooms 101, 202, 301)
- **Occupancy Rate**: ~23%
- **Current Guests**: 5 (1 + 2 + 2)
- **Pending Bookings**: 1 (Robert Wagner)
- **Today's Check-ins**: 2
- **Today's Check-outs**: 0

### Revenue Forecast:
- **Current Bookings Value**: ~$2,435
  - John (101): $99 × 3 = $297
  - Michael (301): $149 × 5 + $30 = $775
  - Jessica (202): $199 × 7 = $1,393

---

## 🎯 Quick Test Scenarios

### Scenario 1: Walk-in Guest (5 min)
1. Create guest: "Tom Wilson" / tom@email.com / +1-555-9999
2. Check room availability for TODAY to TODAY+2
3. Book available Standard Room
4. Confirm booking
5. Check-in immediately

### Scenario 2: Group Booking (10 min)
1. Create 3 guest profiles (conference attendees)
2. Book 3 rooms on same floor
3. Same check-in/check-out dates
4. Add special requests: "Conference group - rooms on same floor"

### Scenario 3: Room Type Comparison (3 min)
1. Navigate to Room Types
2. Compare pricing: Standard vs Deluxe vs Executive
3. Check availability count for each type
4. Note amenities differences

### Scenario 4: Generate Reports (5 min)
1. Go to Reports
2. Set date range: THIS MONTH
3. Generate Occupancy Report
4. Note: Total rooms, occupied, rate, revenue
5. Export or screenshot results

---

## 🔑 API Testing with Demo Data

### Test Room Availability API
```bash
curl -X POST http://localhost:8069/api/hotel/rooms/available \
  -H "Content-Type: application/json" \
  -d '{
    "check_in_date": "2025-10-20",
    "check_out_date": "2025-10-25"
  }'
```

### Test Dashboard Stats API
```bash
curl http://localhost:8069/api/hotel/dashboard/stats
```

### Test Get Bookings API
```bash
curl http://localhost:8069/api/hotel/bookings
```

### Test Get Guests API
```bash
curl http://localhost:8069/api/hotel/guests
```

---

## 📋 Data Entry Checklist

- [ ] 5 Room Types Created
- [ ] 13 Rooms Created (4 + 3 + 3 + 2 + 1)
- [ ] 8 Guest Profiles Created
- [ ] 8 Bookings Created
- [ ] 3 Guests Checked In
- [ ] Dashboard Shows Correct Stats
- [ ] Reports Generate Successfully
- [ ] Invoices Created for Current Bookings
- [ ] Housekeeping Tasks Visible

---

## 🚨 Common Issues & Fixes

**Issue**: "Room not available"
- **Fix**: Check room status in Odoo, verify dates don't overlap

**Issue**: "Guest not found"
- **Fix**: Create guest profile first, get guest ID

**Issue**: "Cannot create booking"
- **Fix**: Ensure Odoo backend is running, check API connection

**Issue**: "No data in reports"
- **Fix**: Confirm bookings are created, check date ranges

**Issue**: "Invoices not showing"
- **Fix**: Verify Odoo accounting module installed, check invoice API

---

## 💡 Pro Tips

1. **Use Browser DevTools**: Check Network tab for API calls
2. **Check Odoo Logs**: Monitor backend for errors
3. **Test Incrementally**: Add one item, test, then continue
4. **Use Realistic Dates**: Avoid past dates for new bookings
5. **Screenshot Success**: Document working features
6. **Note IDs**: Keep track of created record IDs
7. **Test Filters**: Try different filters on each page
8. **Verify Stats**: After each booking, check dashboard updates

---

## 📱 Mobile Testing

After desktop setup, test on mobile:
- Responsive sidebar
- Touch-friendly forms
- Readable tables
- Working navigation
- Proper date pickers

---

## 🎓 Training Completion

After entering all demo data, trainees should be able to:
- ✅ Create and manage room types
- ✅ Add rooms to inventory
- ✅ Register guest profiles
- ✅ Create and manage bookings
- ✅ Check guests in/out
- ✅ View housekeeping tasks
- ✅ Generate occupancy reports
- ✅ Navigate the sidebar menu
- ✅ Use filters and search
- ✅ Understand booking lifecycle

---

**Data Entry Time Estimate**: 30-45 minutes for complete setup
**Recommended Practice**: 2-3 complete data entry sessions

---

*This quick reference should be used alongside the full Technical Training Guide for complete understanding.*
