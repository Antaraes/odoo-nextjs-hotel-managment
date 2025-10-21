# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class HotelConciergeService(models.Model):
    _name = 'hotel.concierge.service'
    _description = 'Concierge Service Type'
    _order = 'category, sequence, name'

    name = fields.Char('Service Name', required=True, translate=True)
    code = fields.Char('Code')
    sequence = fields.Integer('Sequence', default=10)

    category = fields.Selection([
        ('transportation', 'Transportation'),
        ('tour', 'Tours & Excursions'),
        ('ticket', 'Tickets & Reservations'),
        ('shopping', 'Shopping Assistance'),
        ('business', 'Business Services'),
        ('medical', 'Medical Assistance'),
        ('childcare', 'Childcare'),
        ('pet', 'Pet Services'),
        ('laundry', 'Laundry & Dry Cleaning'),
        ('courier', 'Courier Services'),
        ('other', 'Other Services'),
    ], string='Category', required=True)

    description = fields.Text('Description', translate=True)
    product_id = fields.Many2one('product.product', string='Product', ondelete='restrict')

    # Pricing
    has_fixed_price = fields.Boolean('Has Fixed Price', default=True)
    price = fields.Float('Base Price')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    # Availability
    requires_advance_booking = fields.Boolean('Requires Advance Booking', default=False)
    advance_hours = fields.Integer('Advance Hours Required', default=24)

    # External
    is_external = fields.Boolean('External Service Provider')
    vendor_id = fields.Many2one('res.partner', string='Service Provider', domain=[('supplier_rank', '>', 0)])

    image_128 = fields.Image('Image', max_width=128, max_height=128)
    active = fields.Boolean('Active', default=True)


class HotelConciergeRequest(models.Model):
    _name = 'hotel.concierge.request'
    _description = 'Concierge Service Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'request_date desc, priority desc, id desc'

    name = fields.Char('Request Number', required=True, readonly=True, copy=False, default='New')

    # Guest Information
    guest_id = fields.Many2one('hotel.guest', string='Guest', required=True, tracking=True)
    partner_id = fields.Many2one('res.partner', related='guest_id.partner_id', store=True)
    room_id = fields.Many2one('hotel.room', string='Room', required=True)

    # Service Request
    service_id = fields.Many2one('hotel.concierge.service', string='Service', required=True, tracking=True)
    service_category = fields.Selection(related='service_id.category', store=True)

    # Request Details
    request_date = fields.Datetime('Request Date', required=True, default=fields.Datetime.now, tracking=True)
    required_date = fields.Date('Required Date')
    required_time = fields.Float('Required Time')

    description = fields.Text('Request Description', required=True)

    # Priority
    priority = fields.Selection([
        ('0', 'Low'),
        ('1', 'Normal'),
        ('2', 'High'),
        ('3', 'Urgent'),
    ], string='Priority', default='1', tracking=True)

    # Assignment
    concierge_id = fields.Many2one('hr.employee', string='Assigned Concierge', tracking=True,
                                    domain="[('job_id.name', 'ilike', 'concierge')]")

    # Status
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True, tracking=True)

    # Completion
    completion_date = fields.Datetime('Completion Date')
    completion_notes = fields.Text('Completion Notes')

    # Pricing
    estimated_cost = fields.Monetary('Estimated Cost', currency_field='currency_id')
    actual_cost = fields.Monetary('Actual Cost', currency_field='currency_id')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    # Billing
    charge_to_room = fields.Boolean('Charge to Room', default=True)
    invoice_id = fields.Many2one('account.move', string='Invoice', readonly=True)
    folio_id = fields.Many2one('hotel.folio', string='Folio')

    # Notes
    special_instructions = fields.Text('Special Instructions')
    internal_notes = fields.Text('Internal Notes')

    # Company
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('hotel.concierge.request') or 'New'
        return super().create(vals)

    def action_submit(self):
        self.write({'state': 'submitted'})

    def action_start(self):
        self.write({'state': 'in_progress'})

    def action_complete(self):
        self.write({
            'state': 'completed',
            'completion_date': fields.Datetime.now()
        })

    def action_cancel(self):
        self.write({'state': 'cancelled'})


class HotelTransportation(models.Model):
    _name = 'hotel.transportation'
    _description = 'Hotel Transportation Service'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'pickup_date desc, pickup_time desc'

    name = fields.Char('Booking Number', required=True, readonly=True, copy=False, default='New')

    # Guest Information
    guest_id = fields.Many2one('hotel.guest', string='Guest', required=True, tracking=True)
    room_id = fields.Many2one('hotel.room', string='Room')
    number_of_passengers = fields.Integer('Number of Passengers', default=1, required=True)

    # Transportation Type
    transport_type = fields.Selection([
        ('airport_pickup', 'Airport Pickup'),
        ('airport_dropoff', 'Airport Drop-off'),
        ('city_tour', 'City Tour'),
        ('point_to_point', 'Point to Point'),
        ('hourly', 'Hourly Rental'),
        ('other', 'Other'),
    ], string='Type', required=True, tracking=True)

    # Vehicle Type
    vehicle_type = fields.Selection([
        ('sedan', 'Sedan'),
        ('luxury_sedan', 'Luxury Sedan'),
        ('suv', 'SUV'),
        ('van', 'Van'),
        ('minibus', 'Mini Bus'),
        ('limousine', 'Limousine'),
    ], string='Vehicle Type', required=True)

    # Pickup Details
    pickup_date = fields.Date('Pickup Date', required=True, tracking=True)
    pickup_time = fields.Float('Pickup Time', required=True, tracking=True)
    pickup_location = fields.Char('Pickup Location', required=True)

    # Drop-off Details
    dropoff_location = fields.Char('Drop-off Location', required=True)
    return_trip = fields.Boolean('Return Trip Required')
    return_date = fields.Date('Return Date')
    return_time = fields.Float('Return Time')

    # Flight Information (for airport transfers)
    flight_number = fields.Char('Flight Number')
    airline = fields.Char('Airline')

    # Driver Assignment
    driver_id = fields.Many2one('hr.employee', string='Driver', tracking=True,
                                 domain="[('job_id.name', 'ilike', 'driver')]")
    vehicle_number = fields.Char('Vehicle Number')
    vehicle_type_display = fields.Char('Vehicle Type')

    # Status
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True, tracking=True)

    # Pricing
    price = fields.Monetary('Price', required=True, currency_field='currency_id')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    # Billing
    invoice_id = fields.Many2one('account.move', string='Invoice', readonly=True)
    folio_id = fields.Many2one('hotel.folio', string='Folio')

    # Notes
    special_requests = fields.Text('Special Requests')
    driver_notes = fields.Text('Driver Notes')
    notes = fields.Text('Internal Notes')

    # Company
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('hotel.transportation') or 'New'
        return super().create(vals)

    def action_confirm(self):
        self.write({'state': 'confirmed'})

    def action_start(self):
        self.write({'state': 'in_progress'})

    def action_complete(self):
        self.write({'state': 'completed'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})
