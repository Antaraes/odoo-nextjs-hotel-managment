# -*- coding: utf-8 -*-
import logging
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import timedelta

_logger = logging.getLogger(__name__)


class HotelBooking(models.Model):
    _name = 'hotel.booking'
    _description = 'Hotel Booking/Reservation'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'check_in_date desc, id desc'

    name = fields.Char('Booking Reference', required=True, readonly=True, copy=False, default='New')

    # Guest Information
    guest_id = fields.Many2one('hotel.guest', string='Guest', required=True, tracking=True)
    partner_id = fields.Many2one('res.partner', string='Partner', related='guest_id.partner_id', store=True)
    email = fields.Char('Email', related='guest_id.email')
    phone = fields.Char('Phone', related='guest_id.phone')

    # Room & Dates
    room_id = fields.Many2one('hotel.room', string='Room', required=True, tracking=True)
    room_type_id = fields.Many2one('hotel.room.type', string='Room Type', related='room_id.room_type_id', store=True)

    check_in_date = fields.Date('Check-in Date', required=True, tracking=True)
    check_out_date = fields.Date('Check-out Date', required=True, tracking=True)
    nights = fields.Integer('Nights', compute='_compute_nights', store=True)

    actual_check_in = fields.Datetime('Actual Check-in')
    actual_check_out = fields.Datetime('Actual Check-out')

    # Occupancy
    adults = fields.Integer('Adults', required=True, default=1)
    children = fields.Integer('Children', default=0)
    extra_beds = fields.Integer('Extra Beds', default=0)

    # Pricing
    room_rate = fields.Float('Room Rate/Night', required=True)
    extra_bed_charge = fields.Float('Extra Bed Charge')
    total_room_charge = fields.Float('Total Room Charge', compute='_compute_charges', store=True)
    service_charge = fields.Float('Service Charge', compute='_compute_charges', store=True)
    tax_amount = fields.Float('Tax Amount', compute='_compute_charges', store=True)
    total_amount = fields.Monetary('Total Amount', compute='_compute_charges', store=True, currency_field='currency_id')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    # State
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('checked_in', 'Checked In'),
        ('checked_out', 'Checked Out'),
        ('cancelled', 'Cancelled')
    ], string='Status', default='draft', required=True, tracking=True)

    # Payment
    payment_status = fields.Selection([
        ('pending', 'Pending'),
        ('partial', 'Partially Paid'),
        ('paid', 'Paid'),
        ('refunded', 'Refunded')
    ], string='Payment Status', default='pending', tracking=True)

    # Folio & Invoice
    folio_id = fields.Many2one('hotel.folio', string='Folio', ondelete='cascade')
    invoice_id = fields.Many2one('account.move', string='Invoice', readonly=True, copy=False)

    # Additional
    special_requests = fields.Text('Special Requests')
    notes = fields.Text('Internal Notes')

    # Company
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('check_in_date', 'check_out_date')
    def _compute_nights(self):
        for booking in self:
            if booking.check_in_date and booking.check_out_date:
                delta = booking.check_out_date - booking.check_in_date
                booking.nights = max(delta.days, 1)
            else:
                booking.nights = 0

    @api.depends('nights', 'room_rate', 'extra_bed_charge', 'extra_beds')
    def _compute_charges(self):
        for booking in self:
            booking.total_room_charge = booking.nights * booking.room_rate
            booking.service_charge = (booking.total_room_charge + (booking.extra_beds * booking.extra_bed_charge * booking.nights)) * 0.10
            booking.tax_amount = (booking.total_room_charge + booking.service_charge) * 0.13
            booking.total_amount = booking.total_room_charge + (booking.extra_beds * booking.extra_bed_charge * booking.nights) + booking.service_charge + booking.tax_amount

    @api.onchange('room_id')
    def _onchange_room_id(self):
        if self.room_id:
            self.room_rate = self.room_id.room_type_id.list_price
            self.extra_bed_charge = self.room_id.room_type_id.extra_bed_price

    @api.constrains('check_in_date', 'check_out_date')
    def _check_dates(self):
        for booking in self:
            if booking.check_in_date and booking.check_out_date:
                if booking.check_out_date <= booking.check_in_date:
                    raise ValidationError(_('Check-out date must be after check-in date!'))

    @api.constrains('room_id', 'check_in_date', 'check_out_date')
    def _check_room_availability(self):
        for booking in self:
            if booking.state not in ['cancelled'] and booking.room_id and booking.check_in_date and booking.check_out_date:
                overlapping = self.search([
                    ('id', '!=', booking.id),
                    ('room_id', '=', booking.room_id.id),
                    ('state', 'not in', ['cancelled', 'checked_out']),
                    ('check_in_date', '<', booking.check_out_date),
                    ('check_out_date', '>', booking.check_in_date)
                ])
                if overlapping:
                    # Better error message with date details
                    conflict_details = '\n'.join([
                        f"  - {b.name}: {b.check_in_date} to {b.check_out_date} (state: {b.state})"
                        for b in overlapping
                    ])
                    raise ValidationError(_(
                        'Room %s is not available for the selected dates!\n'
                        'Your booking: %s to %s\n'
                        'Conflicting bookings:\n%s'
                    ) % (booking.room_id.name, booking.check_in_date, booking.check_out_date, conflict_details))

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to set booking sequence"""
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('hotel.booking') or 'New'
        return super().create(vals_list)

    def action_confirm(self):
        for booking in self:
            if booking.state == 'draft':
                booking.write({
                    'state': 'confirmed',
                    'payment_status': 'pending'
                })
                booking.room_id.write({'status': 'reserved'})

    def action_check_in(self):
        for booking in self:
            if booking.state == 'confirmed':
                booking.write({
                    'state': 'checked_in',
                    'actual_check_in': fields.Datetime.now()
                })
                booking.room_id.write({'status': 'occupied'})
                # Create folio if not exists
                if not booking.folio_id:
                    folio = self.env['hotel.folio'].create({
                        'guest_id': booking.guest_id.id,
                        'room_id': booking.room_id.id,
                        'check_in_date': booking.check_in_date,
                        'check_out_date': booking.check_out_date,
                    })
                    booking.folio_id = folio.id

    def action_check_out(self):
        for booking in self:
            if booking.state == 'checked_in':
                booking.write({
                    'state': 'checked_out',
                    'actual_check_out': fields.Datetime.now()
                })
                booking.room_id.write({'status': 'cleaning', 'cleaning_status': 'dirty'})

                # Create housekeeping cleaning task
                self.env['hotel.housekeeping'].create({
                    'room_id': booking.room_id.id,
                    'task_type': 'cleaning',
                    'priority': '2',  # High priority for checkout cleaning
                    'scheduled_date': fields.Date.today(),
                    'description': f'Checkout cleaning for booking {booking.name}',
                })

                # Generate invoice (with error handling)
                if not booking.invoice_id and booking.folio_id:
                    try:
                        invoice = booking.folio_id.action_create_invoice()
                        if invoice and booking.folio_id.invoice_id:
                            booking.write({'invoice_id': booking.folio_id.invoice_id.id})
                    except Exception as e:
                        # Log the error but don't fail the checkout
                        _logger.error(f"Failed to create invoice for booking {booking.name}: {str(e)}")
                        # Continue with checkout even if invoice creation fails

    def action_cancel(self):
        for booking in self:
            if booking.state not in ['checked_in', 'checked_out']:
                booking.write({'state': 'cancelled'})
                if booking.room_id.status == 'reserved':
                    booking.room_id.write({'status': 'available'})

    def action_create_invoice(self):
        """Create invoice from booking"""
        for booking in self:
            if booking.invoice_id:
                raise UserError(_('Invoice already exists for this booking!'))

            invoice_lines = [(0, 0, {
                'product_id': booking.room_type_id.product_id.id,
                'name': f"{booking.room_type_id.name} - {booking.room_id.name} ({booking.check_in_date} to {booking.check_out_date})",
                'quantity': booking.nights,
                'price_unit': booking.room_rate,
            })]

            if booking.extra_beds > 0:
                invoice_lines.append((0, 0, {
                    'name': f"Extra Bed x {booking.extra_beds}",
                    'quantity': booking.nights * booking.extra_beds,
                    'price_unit': booking.extra_bed_charge,
                }))

            invoice = self.env['account.move'].create({
                'move_type': 'out_invoice',
                'partner_id': booking.partner_id.id,
                'invoice_date': fields.Date.today(),
                'invoice_line_ids': invoice_lines,
            })

            booking.invoice_id = invoice.id
            booking.payment_status = 'pending'

        return True

    # ==================== JSON-RPC API METHODS ====================

    @api.model
    def api_create_booking(self, vals):
        """
        Create a new booking from frontend
        Call from Next.js:
            odooCall('hotel.booking', 'api_create_booking', [{
                guest_id: 1,
                room_id: 5,
                check_in_date: '2025-01-20',
                check_out_date: '2025-01-25',
                adults: 2,
                room_rate: 150.00
            }])
        """
        # Handle if vals is passed as a list (from JSON-RPC)
        if isinstance(vals, list):
            if len(vals) == 0:
                raise ValidationError(_('No data provided for booking'))
            vals = vals[0]

        # Set room rate from room type if not provided
        if 'room_rate' not in vals and vals.get('room_id'):
            room = self.env['hotel.room'].browse(vals['room_id'])
            vals['room_rate'] = room.room_type_id.list_price
            vals['extra_bed_charge'] = room.room_type_id.extra_bed_price

        booking = self.create(vals)

        # Auto-confirm if requested
        if vals.get('auto_confirm'):
            booking.action_confirm()

        return {
            'id': booking.id,
            'name': booking.name,
            'check_in_date': str(booking.check_in_date),
            'check_out_date': str(booking.check_out_date),
            'total_amount': booking.total_amount,
            'state': booking.state,
        }

    @api.model
    def api_check_availability(self, room_id, check_in_date, check_out_date):
        """
        Check if a room is available for given dates
        Call from Next.js:
            odooCall('hotel.booking', 'api_check_availability', [room_id, '2025-01-20', '2025-01-25'])
        """
        conflicting = self.search([
            ('room_id', '=', room_id),
            ('state', 'not in', ['cancelled', 'checked_out']),
            ('check_in_date', '<', check_out_date),
            ('check_out_date', '>', check_in_date)
        ])

        if conflicting:
            return {
                'available': False,
                'message': 'Room is not available for the selected dates',
                'conflicting_bookings': [{
                    'id': b.id,
                    'name': b.name,
                    'check_in_date': str(b.check_in_date),
                    'check_out_date': str(b.check_out_date),
                    'state': b.state,
                    'guest_name': b.guest_id.name,
                } for b in conflicting]
            }

        return {
            'available': True,
            'message': 'Room is available for the selected dates'
        }

    @api.model
    def api_get_room_bookings(self, room_id, include_past=False):
        """
        Get all bookings for a specific room
        Call from Next.js:
            odooCall('hotel.booking', 'api_get_room_bookings', [room_id])
        """
        domain = [('room_id', '=', room_id)]

        if not include_past:
            domain.append(('check_out_date', '>=', fields.Date.today()))

        bookings = self.search(domain, order='check_in_date')

        return [{
            'id': b.id,
            'name': b.name,
            'guest_name': b.guest_id.name,
            'check_in_date': str(b.check_in_date),
            'check_out_date': str(b.check_out_date),
            'state': b.state,
            'total_amount': b.total_amount,
        } for b in bookings]

    @api.model
    def api_get_booking_details(self, booking_id):
        """
        Get detailed booking information
        Call from Next.js:
            odooCall('hotel.booking', 'api_get_booking_details', [booking_id])
        """
        booking = self.browse(booking_id)
        if not booking.exists():
            return {'error': 'Booking not found'}

        return {
            'id': booking.id,
            'name': booking.name,
            'guest': {
                'id': booking.guest_id.id,
                'name': booking.guest_id.name,
                'email': booking.email,
                'phone': booking.phone,
            },
            'room': {
                'id': booking.room_id.id,
                'name': booking.room_id.name,
                'room_number': booking.room_id.room_number,
                'room_type': booking.room_type_id.name,
            },
            'check_in_date': str(booking.check_in_date),
            'check_out_date': str(booking.check_out_date),
            'nights': booking.nights,
            'adults': booking.adults,
            'children': booking.children,
            'room_rate': booking.room_rate,
            'total_amount': booking.total_amount,
            'state': booking.state,
            'payment_status': booking.payment_status,
            'special_requests': booking.special_requests,
        }

    @api.model
    def api_get_guest_bookings(self, guest_id, state=None):
        """
        Get all bookings for a guest
        Call from Next.js:
            odooCall('hotel.booking', 'api_get_guest_bookings', [guest_id], {state: 'confirmed'})
        """
        domain = [('guest_id', '=', guest_id)]
        if state:
            domain.append(('state', '=', state))

        bookings = self.search(domain, order='check_in_date desc')

        return [{
            'id': b.id,
            'name': b.name,
            'room': b.room_id.room_number,
            'check_in_date': str(b.check_in_date),
            'check_out_date': str(b.check_out_date),
            'nights': b.nights,
            'total_amount': b.total_amount,
            'state': b.state,
        } for b in bookings]

    def api_confirm_booking(self):
        """
        Confirm booking
        Call from Next.js:
            odooCall('hotel.booking', 'api_confirm_booking', [[booking_id]])
        """
        self.ensure_one()
        self.action_confirm()
        return {'success': True, 'state': self.state}

    def api_cancel_booking(self):
        """
        Cancel booking
        Call from Next.js:
            odooCall('hotel.booking', 'api_cancel_booking', [[booking_id]])
        """
        self.ensure_one()
        self.action_cancel()
        return {'success': True, 'state': self.state}
