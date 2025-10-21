# -*- coding: utf-8 -*-
from odoo import models, fields, api


class HotelGuest(models.Model):
    _name = 'hotel.guest'
    _description = 'Hotel Guest'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    name = fields.Char('Guest Name', required=True, tracking=True)
    partner_id = fields.Many2one('res.partner', string='Partner', ondelete='restrict')

    email = fields.Char('Email', tracking=True)
    phone = fields.Char('Phone', tracking=True)
    mobile = fields.Char('Mobile', tracking=True)

    # Identification
    id_type = fields.Selection([
        ('passport', 'Passport'),
        ('drivers_license', 'Driver\'s License'),
        ('national_id', 'National ID'),
        ('other', 'Other')
    ], string='ID Type')
    id_number = fields.Char('ID Number', tracking=True)
    nationality = fields.Many2one('res.country', string='Nationality')

    # Address
    street = fields.Char('Street')
    street2 = fields.Char('Street2')
    city = fields.Char('City')
    state_id = fields.Many2one('res.country.state', string='State')
    zip = fields.Char('ZIP')
    country_id = fields.Many2one('res.country', string='Country')

    # Additional Info
    date_of_birth = fields.Date('Date of Birth')
    gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other')
    ], string='Gender')

    vip = fields.Boolean('VIP Guest', default=False)
    blacklisted = fields.Boolean('Blacklisted', default=False, tracking=True)
    notes = fields.Text('Notes')

    # Statistics
    booking_count = fields.Integer('Total Bookings', compute='_compute_booking_stats')
    total_spent = fields.Monetary('Total Spent', compute='_compute_booking_stats', currency_field='currency_id')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    image_1920 = fields.Image('Photo', max_width=1920, max_height=1920)

    active = fields.Boolean('Active', default=True)

    @api.depends('partner_id')
    def _compute_booking_stats(self):
        for guest in self:
            bookings = self.env['hotel.booking'].search([('guest_id', '=', guest.id)])
            guest.booking_count = len(bookings)
            guest.total_spent = sum(bookings.mapped('total_amount'))

    @api.onchange('partner_id')
    def _onchange_partner_id(self):
        if self.partner_id:
            self.name = self.partner_id.name
            self.email = self.partner_id.email
            self.phone = self.partner_id.phone
            self.mobile = self.partner_id.mobile
            self.street = self.partner_id.street
            self.street2 = self.partner_id.street2
            self.city = self.partner_id.city
            self.state_id = self.partner_id.state_id
            self.zip = self.partner_id.zip
            self.country_id = self.partner_id.country_id

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to auto-create partner"""
        guests = super().create(vals_list)
        for guest in guests:
            # Auto-create partner if not exists
            if not guest.partner_id:
                partner_vals = {
                    'name': guest.name,
                    'email': guest.email,
                    'phone': guest.phone,
                    'street': guest.street,
                    'city': guest.city,
                    'customer_rank': 1,
                }

                # Add mobile only if field exists in partner
                if 'mobile' in self.env['res.partner']._fields:
                    partner_vals['mobile'] = guest.mobile

                if guest.country_id:
                    partner_vals['country_id'] = guest.country_id.id

                partner = self.env['res.partner'].create(partner_vals)
                guest.partner_id = partner.id
        return guests

    # ==================== JSON-RPC API METHODS ====================

    @api.model
    def api_create_guest(self, vals):
        """
        Create a new guest from frontend
        Call from Next.js:
            odooCall('hotel.guest', 'api_create_guest', [{
                name: 'John Doe',
                email: 'john@example.com',
                phone: '+1234567890'
            }])
        """
        guest = self.create(vals)
        return {
            'id': guest.id,
            'name': guest.name,
            'email': guest.email,
            'phone': guest.phone,
            'partner_id': guest.partner_id.id,
        }

    @api.model
    def api_search_guest(self, search_term):
        """
        Search guests by name, email or phone
        Call from Next.js:
            odooCall('hotel.guest', 'api_search_guest', ['john'])
        """
        domain = [
            '|', '|',
            ('name', 'ilike', search_term),
            ('email', 'ilike', search_term),
            ('phone', 'ilike', search_term)
        ]
        guests = self.search(domain, limit=10)

        return [{
            'id': g.id,
            'name': g.name,
            'email': g.email,
            'phone': g.phone,
            'booking_count': g.booking_count,
        } for g in guests]
