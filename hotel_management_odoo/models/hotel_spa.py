# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class HotelSpa(models.Model):
    _name = 'hotel.spa'
    _description = 'Hotel Spa & Wellness Center'

    name = fields.Char('Spa Name', required=True)
    description = fields.Text('Description')

    # Operating Hours
    opening_time = fields.Float('Opening Time', default=8.0)
    closing_time = fields.Float('Closing Time', default=21.0)

    # Facilities
    facility_ids = fields.Many2many('hotel.spa.facility', string='Facilities')

    # Manager
    manager_id = fields.Many2one('hr.employee', string='Spa Manager')

    # Contact
    phone = fields.Char('Phone')
    email = fields.Char('Email')

    # Image
    image_1920 = fields.Image('Image', max_width=1920, max_height=1920)

    # Relations
    treatment_ids = fields.One2many('hotel.spa.treatment', 'spa_id', string='Treatments')
    therapist_ids = fields.Many2many('hr.employee', string='Therapists', domain="[('job_id.name', 'ilike', 'therapist')]")

    active = fields.Boolean('Active', default=True)


class HotelSpaFacility(models.Model):
    _name = 'hotel.spa.facility'
    _description = 'Spa Facility'

    name = fields.Char('Facility Name', required=True)
    facility_type = fields.Selection([
        ('sauna', 'Sauna'),
        ('steam_room', 'Steam Room'),
        ('jacuzzi', 'Jacuzzi'),
        ('pool', 'Pool'),
        ('gym', 'Fitness Center'),
        ('yoga', 'Yoga Studio'),
        ('meditation', 'Meditation Room'),
        ('massage_room', 'Massage Room'),
        ('treatment_room', 'Treatment Room'),
    ], string='Type', required=True)

    capacity = fields.Integer('Capacity')
    description = fields.Text('Description')
    active = fields.Boolean('Active', default=True)


class HotelSpaTreatment(models.Model):
    _name = 'hotel.spa.treatment'
    _description = 'Spa Treatment Service'
    _order = 'category, sequence, name'

    name = fields.Char('Treatment Name', required=True, translate=True)
    sequence = fields.Integer('Sequence', default=10)
    spa_id = fields.Many2one('hotel.spa', string='Spa', required=True)
    product_id = fields.Many2one('product.product', string='Product', required=True, ondelete='restrict')

    category = fields.Selection([
        ('massage', 'Massage'),
        ('facial', 'Facial Treatment'),
        ('body_treatment', 'Body Treatment'),
        ('beauty', 'Beauty Services'),
        ('aromatherapy', 'Aromatherapy'),
        ('hydrotherapy', 'Hydrotherapy'),
        ('wellness', 'Wellness Program'),
        ('package', 'Package Deal'),
    ], string='Category', required=True)

    description = fields.Text('Description', translate=True)
    benefits = fields.Text('Benefits')
    procedure = fields.Text('Procedure')

    # Duration
    duration = fields.Integer('Duration (minutes)', required=True, default=60)

    # Pricing
    price = fields.Float('Price', related='product_id.list_price', store=True)
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    # Requirements
    requires_therapist = fields.Boolean('Requires Therapist', default=True)
    max_participants = fields.Integer('Max Participants', default=1)

    # Special care
    contraindications = fields.Text('Contraindications')
    recommended_for = fields.Text('Recommended For')

    # Image
    image_128 = fields.Image('Image', max_width=128, max_height=128)

    # Popular
    popular = fields.Boolean('Popular Treatment')
    signature = fields.Boolean('Signature Treatment')

    active = fields.Boolean('Available', default=True)


class HotelSpaBooking(models.Model):
    _name = 'hotel.spa.booking'
    _description = 'Spa Booking/Appointment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'appointment_date desc, appointment_time desc'

    name = fields.Char('Booking Number', required=True, readonly=True, copy=False, default='New')

    # Guest Information
    guest_id = fields.Many2one('hotel.guest', string='Guest', required=True, tracking=True)
    partner_id = fields.Many2one('res.partner', related='guest_id.partner_id', store=True)
    room_id = fields.Many2one('hotel.room', string='Room')

    # Treatment Details
    spa_id = fields.Many2one('hotel.spa', string='Spa', required=True)
    treatment_id = fields.Many2one('hotel.spa.treatment', string='Treatment', required=True, tracking=True)
    treatment_duration = fields.Integer('Duration (minutes)', related='treatment_id.duration', store=True)

    # Appointment Date/Time
    appointment_date = fields.Date('Date', required=True, default=fields.Date.today, tracking=True)
    appointment_time = fields.Float('Time', required=True, tracking=True)
    end_time = fields.Float('End Time', compute='_compute_end_time', store=True)

    # Therapist
    therapist_id = fields.Many2one('hr.employee', string='Therapist', tracking=True)

    # Status
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('no_show', 'No Show'),
    ], string='Status', default='draft', required=True, tracking=True)

    # Pricing
    price = fields.Float('Price', related='treatment_id.price', store=True)
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    # Billing
    invoice_id = fields.Many2one('account.move', string='Invoice', readonly=True)
    folio_id = fields.Many2one('hotel.folio', string='Folio')

    # Notes
    special_requests = fields.Text('Special Requests')
    health_notes = fields.Text('Health Notes/Concerns')
    therapist_notes = fields.Text('Therapist Notes')
    notes = fields.Text('Internal Notes')

    # Company
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('appointment_time', 'treatment_duration')
    def _compute_end_time(self):
        for booking in self:
            if booking.appointment_time and booking.treatment_duration:
                booking.end_time = booking.appointment_time + (booking.treatment_duration / 60.0)
            else:
                booking.end_time = booking.appointment_time

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('hotel.spa.booking') or 'New'
        return super().create(vals)

    @api.constrains('therapist_id', 'appointment_date', 'appointment_time', 'end_time')
    def _check_therapist_availability(self):
        for booking in self:
            if booking.therapist_id and booking.state not in ['cancelled', 'completed']:
                overlapping = self.search([
                    ('id', '!=', booking.id),
                    ('therapist_id', '=', booking.therapist_id.id),
                    ('appointment_date', '=', booking.appointment_date),
                    ('state', 'not in', ['cancelled', 'no_show']),
                    '|',
                    '&', ('appointment_time', '<=', booking.appointment_time), ('end_time', '>', booking.appointment_time),
                    '&', ('appointment_time', '<', booking.end_time), ('end_time', '>=', booking.end_time),
                ])
                if overlapping:
                    raise ValidationError(_(
                        'Therapist %s is not available at the selected time!\n'
                        'Conflicting appointment: %s'
                    ) % (booking.therapist_id.name, overlapping[0].name))

    def action_confirm(self):
        self.write({'state': 'confirmed'})

    def action_start(self):
        self.write({'state': 'in_progress'})

    def action_complete(self):
        self.write({'state': 'completed'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_no_show(self):
        self.write({'state': 'no_show'})
