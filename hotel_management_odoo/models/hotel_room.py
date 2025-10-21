# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class HotelRoom(models.Model):
    _name = 'hotel.room'
    _description = 'Hotel Room'
    _order = 'floor, room_number'

    name = fields.Char('Room Name', required=True)
    room_number = fields.Char('Room Number', required=True)
    floor = fields.Integer('Floor', default=1)
    room_type_id = fields.Many2one('hotel.room.type', string='Room Type', required=True, ondelete='restrict')

    status = fields.Selection([
        ('available', 'Available'),
        ('occupied', 'Occupied'),
        ('maintenance', 'Under Maintenance'),
        ('cleaning', 'Cleaning'),
        ('reserved', 'Reserved')
    ], string='Status', default='available', required=True, tracking=True)

    cleaning_status = fields.Selection([
        ('clean', 'Clean'),
        ('dirty', 'Dirty'),
        ('inspected', 'Inspected')
    ], string='Cleaning Status', default='clean', tracking=True)

    max_capacity = fields.Integer('Maximum Capacity', related='room_type_id.capacity', store=True)
    description = fields.Text('Description')
    notes = fields.Text('Internal Notes')
    active = fields.Boolean('Active', default=True)

    # Current occupancy
    current_booking_id = fields.Many2one('hotel.booking', string='Current Booking', compute='_compute_current_booking', store=True)
    current_guest_id = fields.Many2one('hotel.guest', string='Current Guest', related='current_booking_id.guest_id', store=True)

    # Images
    image_1920 = fields.Image('Room Image', max_width=1920, max_height=1920)

    # Amenities (inherited from room type + additional)
    amenity_ids = fields.Many2many(
        'hotel.amenities',
        'room_amenities_rel',
        'room_id',
        'amenity_id',
        string='Additional Amenities'
    )

    all_amenity_ids = fields.Many2many(
        'hotel.amenities',
        string='All Amenities',
        compute='_compute_all_amenities'
    )

    @api.depends('room_type_id.amenity_ids', 'amenity_ids')
    def _compute_all_amenities(self):
        for room in self:
            room.all_amenity_ids = room.room_type_id.amenity_ids | room.amenity_ids

    @api.depends('status')
    def _compute_current_booking(self):
        today = fields.Date.today()
        for room in self:
            booking = self.env['hotel.booking'].search([
                ('room_id', '=', room.id),
                ('state', 'in', ['confirmed', 'checked_in']),
                ('check_in_date', '<=', today),
                ('check_out_date', '>=', today)
            ], limit=1)
            room.current_booking_id = booking.id if booking else False

    def action_set_available(self):
        self.write({'status': 'available', 'cleaning_status': 'clean'})

    def action_set_maintenance(self):
        self.write({'status': 'maintenance'})

    def action_set_cleaning(self):
        self.write({'status': 'cleaning', 'cleaning_status': 'dirty'})

    @api.constrains('room_number')
    def _check_room_number_unique(self):
        for room in self:
            if self.search_count([('room_number', '=', room.room_number), ('id', '!=', room.id)]) > 0:
                raise ValidationError(_('Room number must be unique!'))

    _sql_constraints = [
        ('room_number_unique', 'unique(room_number)', 'Room number must be unique!'),
    ]

    # ==================== JSON-RPC API METHODS ====================
    # These methods can be called directly from Next.js frontend using Odoo JSON-RPC

    @api.model
    def api_get_available_rooms(self, check_in=None, check_out=None, room_type_id=None, floor=None):
        """
        Get available rooms with optional filters
        Call from Next.js:
            odooCall('hotel.room', 'api_get_available_rooms', [], {
                check_in: '2025-01-20',
                check_out: '2025-01-25',
                room_type_id: 1,
                floor: 3
            })
        """
        domain = [('status', '=', 'available')]

        if room_type_id:
            domain.append(('room_type_id', '=', room_type_id))
        if floor:
            domain.append(('floor', '=', floor))

        rooms = self.search(domain)

        # Check for booking conflicts if dates provided
        if check_in and check_out:
            available_rooms = []
            for room in rooms:
                conflicting_bookings = self.env['hotel.booking'].search([
                    ('room_id', '=', room.id),
                    ('state', 'in', ['confirmed', 'checked_in']),
                    ('check_in_date', '<', check_out),
                    ('check_out_date', '>', check_in),
                ])
                if not conflicting_bookings:
                    available_rooms.append(room)
            rooms = self.browse([r.id for r in available_rooms])

        # Return formatted data
        return [{
            'id': room.id,
            'name': room.name,
            'room_number': room.room_number,
            'floor': room.floor,
            'status': room.status,
            'room_type': {
                'id': room.room_type_id.id,
                'name': room.room_type_id.name,
                'capacity': room.room_type_id.capacity,
                'price': room.room_type_id.list_price,
            },
            'amenities': [{'id': a.id, 'name': a.name} for a in room.all_amenity_ids],
        } for room in rooms]

    @api.model
    def api_get_room_details(self, room_id):
        """
        Get detailed room information
        Call from Next.js:
            odooCall('hotel.room', 'api_get_room_details', [room_id])
        """
        room = self.browse(room_id)
        if not room.exists():
            return {'error': 'Room not found'}

        return {
            'id': room.id,
            'name': room.name,
            'room_number': room.room_number,
            'floor': room.floor,
            'status': room.status,
            'cleaning_status': room.cleaning_status,
            'description': room.description,
            'room_type': {
                'id': room.room_type_id.id,
                'name': room.room_type_id.name,
                'code': room.room_type_id.code,
                'capacity': room.room_type_id.capacity,
                'list_price': room.room_type_id.list_price,
                'extra_bed_price': room.room_type_id.extra_bed_price,
                'description': room.room_type_id.description,
            },
            'amenities': [
                {'id': a.id, 'name': a.name, 'icon': a.icon}
                for a in room.all_amenity_ids
            ],
            'current_booking': {
                'id': room.current_booking_id.id,
                'guest': room.current_booking_id.guest_id.name,
                'check_in': str(room.current_booking_id.check_in_date),
                'check_out': str(room.current_booking_id.check_out_date),
            } if room.current_booking_id else None,
        }

    @api.model
    def api_get_rooms_by_status(self, status):
        """
        Get rooms by status
        Call from Next.js:
            odooCall('hotel.room', 'api_get_rooms_by_status', ['available'])
        """
        rooms = self.search([('status', '=', status)])

        return [{
            'id': room.id,
            'name': room.name,
            'room_number': room.room_number,
            'floor': room.floor,
            'room_type': room.room_type_id.name,
        } for room in rooms]
