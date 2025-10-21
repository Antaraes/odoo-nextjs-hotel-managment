# -*- coding: utf-8 -*-
from odoo import models, fields


class HotelAmenities(models.Model):
    _name = 'hotel.amenities'
    _description = 'Hotel Room Amenities'
    _order = 'sequence, name'

    name = fields.Char('Amenity Name', required=True, translate=True)
    sequence = fields.Integer('Sequence', default=10)
    code = fields.Char('Code')
    description = fields.Text('Description', translate=True)
    icon = fields.Char('Icon Class', help='CSS icon class (e.g., fa-wifi, fa-tv)')
    active = fields.Boolean('Active', default=True)

    _sql_constraints = [
        ('code_unique', 'unique(code)', 'Amenity code must be unique!'),
    ]
