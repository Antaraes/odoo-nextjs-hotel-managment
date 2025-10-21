# -*- coding: utf-8 -*-
from odoo import models, fields


class HotelService(models.Model):
    _name = 'hotel.service'
    _description = 'Hotel Service Catalog'
    _order = 'sequence, name'

    name = fields.Char('Service Name', required=True, translate=True)
    sequence = fields.Integer('Sequence', default=10)
    product_id = fields.Many2one('product.product', string='Product', required=True, domain=[('type', '=', 'service')])
    category = fields.Selection([
        ('restaurant', 'Restaurant'),
        ('room_service', 'Room Service'),
        ('laundry', 'Laundry'),
        ('spa', 'Spa'),
        ('minibar', 'Minibar'),
        ('other', 'Other')
    ], string='Category', default='other')
    description = fields.Text('Description', translate=True)
    active = fields.Boolean('Active', default=True)
    price = fields.Float('Price', related='product_id.list_price')
