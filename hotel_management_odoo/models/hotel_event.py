# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class HotelEventVenue(models.Model):
    _name = 'hotel.event.venue'
    _description = 'Event Venue / Conference Room'
    _order = 'sequence, name'

    name = fields.Char('Venue Name', required=True)
    code = fields.Char('Code', required=True)
    sequence = fields.Integer('Sequence', default=10)

    venue_type = fields.Selection([
        ('ballroom', 'Ballroom'),
        ('conference', 'Conference Room'),
        ('meeting', 'Meeting Room'),
        ('boardroom', 'Boardroom'),
        ('banquet', 'Banquet Hall'),
        ('outdoor', 'Outdoor Venue'),
        ('terrace', 'Terrace'),
        ('auditorium', 'Auditorium'),
    ], string='Type', required=True)

    # Capacity
    capacity_theater = fields.Integer('Theater Style Capacity')
    capacity_classroom = fields.Integer('Classroom Style Capacity')
    capacity_banquet = fields.Integer('Banquet Style Capacity')
    capacity_cocktail = fields.Integer('Cocktail Style Capacity')
    capacity_boardroom = fields.Integer('Boardroom Style Capacity')
    capacity_u_shape = fields.Integer('U-Shape Capacity')

    # Dimensions
    area_sqm = fields.Float('Area (sq.m)')
    ceiling_height = fields.Float('Ceiling Height (m)')
    dimensions = fields.Char('Dimensions (L x W x H)')

    # Features & Equipment
    features = fields.Text('Features')
    has_av_equipment = fields.Boolean('A/V Equipment Available', default=True)
    has_projector = fields.Boolean('Projector', default=True)
    has_screen = fields.Boolean('Screen', default=True)
    has_sound_system = fields.Boolean('Sound System', default=True)
    has_microphones = fields.Boolean('Microphones', default=True)
    has_wifi = fields.Boolean('Wi-Fi', default=True)
    has_video_conferencing = fields.Boolean('Video Conferencing', default=False)
    has_stage = fields.Boolean('Stage', default=False)
    has_dance_floor = fields.Boolean('Dance Floor', default=False)
    has_natural_light = fields.Boolean('Natural Light', default=True)

    # Catering
    catering_available = fields.Boolean('Catering Available', default=True)
    bar_available = fields.Boolean('Bar Available', default=True)

    # Pricing
    hourly_rate = fields.Float('Hourly Rate')
    half_day_rate = fields.Float('Half Day Rate')
    full_day_rate = fields.Float('Full Day Rate')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    # Availability
    status = fields.Selection([
        ('available', 'Available'),
        ('occupied', 'Occupied'),
        ('maintenance', 'Maintenance'),
    ], string='Status', default='available', tracking=True)

    # Images
    image_1920 = fields.Image('Main Image', max_width=1920, max_height=1920)

    # Layout Options
    layout_ids = fields.Many2many('hotel.event.layout', string='Available Layouts')

    # Manager
    manager_id = fields.Many2one('hr.employee', string='Venue Manager')

    description = fields.Text('Description')
    notes = fields.Text('Internal Notes')
    active = fields.Boolean('Active', default=True)


class HotelEventLayout(models.Model):
    _name = 'hotel.event.layout'
    _description = 'Event Layout/Setup Style'

    name = fields.Char('Layout Name', required=True)
    code = fields.Char('Code')
    description = fields.Text('Description')
    image_128 = fields.Image('Layout Diagram', max_width=128, max_height=128)
    active = fields.Boolean('Active', default=True)


class HotelEventBooking(models.Model):
    _name = 'hotel.event.booking'
    _description = 'Event/Conference Booking'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'event_date desc, start_time desc'

    name = fields.Char('Event Booking Number', required=True, readonly=True, copy=False, default='New')

    # Client Information
    client_id = fields.Many2one('res.partner', string='Client/Company', required=True, tracking=True)
    contact_person = fields.Char('Contact Person')
    email = fields.Char('Email', required=True)
    phone = fields.Char('Phone', required=True)

    # Event Details
    event_name = fields.Char('Event Name', required=True, tracking=True)
    event_type = fields.Selection([
        ('conference', 'Conference'),
        ('meeting', 'Meeting'),
        ('seminar', 'Seminar'),
        ('workshop', 'Workshop'),
        ('wedding', 'Wedding'),
        ('reception', 'Reception'),
        ('birthday', 'Birthday Party'),
        ('anniversary', 'Anniversary'),
        ('corporate', 'Corporate Event'),
        ('exhibition', 'Exhibition'),
        ('banquet', 'Banquet'),
        ('cocktail', 'Cocktail Party'),
        ('other', 'Other'),
    ], string='Event Type', required=True, tracking=True)

    # Venue & Setup
    venue_id = fields.Many2one('hotel.event.venue', string='Venue', required=True, tracking=True)
    layout_id = fields.Many2one('hotel.event.layout', string='Setup Layout')

    # Date & Time
    event_date = fields.Date('Event Date', required=True, tracking=True)
    start_time = fields.Float('Start Time', required=True, tracking=True)
    end_time = fields.Float('End Time', required=True, tracking=True)
    duration = fields.Float('Duration (hours)', compute='_compute_duration', store=True)

    # Setup & Breakdown Time
    setup_time = fields.Float('Setup Time (hours)', default=2.0)
    breakdown_time = fields.Float('Breakdown Time (hours)', default=1.0)

    # Attendance
    expected_attendees = fields.Integer('Expected Attendees', required=True)
    actual_attendees = fields.Integer('Actual Attendees')

    # Services Required
    require_catering = fields.Boolean('Catering Required')
    catering_type = fields.Selection([
        ('coffee_break', 'Coffee Break'),
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('dinner', 'Dinner'),
        ('buffet', 'Buffet'),
        ('cocktail', 'Cocktail Reception'),
        ('custom', 'Custom Menu'),
    ], string='Catering Type')

    require_av_equipment = fields.Boolean('A/V Equipment Required', default=True)
    av_requirements = fields.Text('A/V Requirements')

    require_accommodation = fields.Boolean('Guest Accommodation Required')
    rooms_required = fields.Integer('Rooms Required')

    require_transportation = fields.Boolean('Transportation Required')
    transportation_details = fields.Text('Transportation Details')

    require_decoration = fields.Boolean('Decoration Required')
    decoration_details = fields.Text('Decoration Details')

    # Pricing
    venue_charge = fields.Monetary('Venue Charge', currency_field='currency_id')
    catering_charge = fields.Monetary('Catering Charge', currency_field='currency_id')
    av_charge = fields.Monetary('A/V Equipment Charge', currency_field='currency_id')
    decoration_charge = fields.Monetary('Decoration Charge', currency_field='currency_id')
    additional_charge = fields.Monetary('Additional Charges', currency_field='currency_id')
    subtotal = fields.Monetary('Subtotal', compute='_compute_charges', store=True, currency_field='currency_id')
    service_charge = fields.Monetary('Service Charge (10%)', compute='_compute_charges', store=True, currency_field='currency_id')
    tax_amount = fields.Monetary('Tax', compute='_compute_charges', store=True, currency_field='currency_id')
    total_amount = fields.Monetary('Total Amount', compute='_compute_charges', store=True, currency_field='currency_id')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    # Payment
    deposit_amount = fields.Monetary('Deposit Amount', currency_field='currency_id')
    deposit_paid = fields.Boolean('Deposit Paid', tracking=True)
    deposit_date = fields.Date('Deposit Date')

    # Status
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True, tracking=True)

    # Invoice
    invoice_id = fields.Many2one('account.move', string='Invoice', readonly=True)

    # Event Coordinator
    coordinator_id = fields.Many2one('hr.employee', string='Event Coordinator', tracking=True)

    # Notes
    special_requirements = fields.Text('Special Requirements')
    event_agenda = fields.Text('Event Agenda')
    notes = fields.Text('Internal Notes')

    # Company
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('start_time', 'end_time')
    def _compute_duration(self):
        for booking in self:
            if booking.start_time and booking.end_time:
                booking.duration = booking.end_time - booking.start_time
            else:
                booking.duration = 0.0

    @api.depends('venue_charge', 'catering_charge', 'av_charge', 'decoration_charge', 'additional_charge')
    def _compute_charges(self):
        for booking in self:
            booking.subtotal = (
                booking.venue_charge +
                booking.catering_charge +
                booking.av_charge +
                booking.decoration_charge +
                booking.additional_charge
            )
            booking.service_charge = booking.subtotal * 0.10
            booking.tax_amount = (booking.subtotal + booking.service_charge) * 0.13
            booking.total_amount = booking.subtotal + booking.service_charge + booking.tax_amount

    @api.constrains('start_time', 'end_time')
    def _check_times(self):
        for booking in self:
            if booking.end_time <= booking.start_time:
                raise ValidationError(_('End time must be after start time!'))

    @api.constrains('venue_id', 'event_date', 'start_time', 'end_time', 'setup_time', 'breakdown_time')
    def _check_venue_availability(self):
        for booking in self:
            if booking.state not in ['cancelled'] and booking.venue_id:
                # Include setup and breakdown time in conflict check
                actual_start = booking.start_time - booking.setup_time
                actual_end = booking.end_time + booking.breakdown_time

                overlapping = self.search([
                    ('id', '!=', booking.id),
                    ('venue_id', '=', booking.venue_id.id),
                    ('event_date', '=', booking.event_date),
                    ('state', 'not in', ['cancelled']),
                ])

                for other in overlapping:
                    other_start = other.start_time - other.setup_time
                    other_end = other.end_time + other.breakdown_time

                    if not (actual_end <= other_start or actual_start >= other_end):
                        raise ValidationError(_(
                            'Venue %s is not available for the selected time (including setup/breakdown)!\n'
                            'Conflicting booking: %s'
                        ) % (booking.venue_id.name, other.name))

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('hotel.event.booking') or 'New'
        return super().create(vals)

    def action_confirm(self):
        self.write({'state': 'confirmed'})
        self.venue_id.write({'status': 'occupied'})

    def action_start(self):
        self.write({'state': 'in_progress'})

    def action_complete(self):
        self.write({'state': 'completed'})
        if self.venue_id.status == 'occupied':
            self.venue_id.write({'status': 'available'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})
        if self.venue_id.status == 'occupied':
            self.venue_id.write({'status': 'available'})


class HotelEventCateringPackage(models.Model):
    _name = 'hotel.event.catering.package'
    _description = 'Event Catering Package'

    name = fields.Char('Package Name', required=True, translate=True)
    package_type = fields.Selection([
        ('coffee_break', 'Coffee Break'),
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('dinner', 'Dinner'),
        ('buffet', 'Buffet'),
        ('cocktail', 'Cocktail'),
    ], string='Type', required=True)

    description = fields.Text('Description', translate=True)
    menu_details = fields.Text('Menu Details', translate=True)

    price_per_person = fields.Float('Price per Person', required=True)
    min_persons = fields.Integer('Minimum Persons', default=10)
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    includes_beverages = fields.Boolean('Includes Beverages', default=True)
    includes_dessert = fields.Boolean('Includes Dessert')
    vegetarian_option = fields.Boolean('Vegetarian Option Available', default=True)

    image_128 = fields.Image('Image', max_width=128, max_height=128)
    active = fields.Boolean('Active', default=True)
