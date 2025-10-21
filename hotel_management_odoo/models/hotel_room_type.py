# -*- coding: utf-8 -*-
from odoo import models, fields, api


class HotelRoomType(models.Model):
    _name = 'hotel.room.type'
    _description = 'Hotel Room Type'
    _order = 'sequence, name'

    name = fields.Char('Room Type', required=True, translate=True)
    sequence = fields.Integer('Sequence', default=10)
    code = fields.Char('Code', required=True)
    capacity = fields.Integer('Capacity', required=True, default=2)
    description = fields.Text('Description', translate=True)
    list_price = fields.Float('List Price', required=True, default=0.0)
    extra_bed_price = fields.Float('Extra Bed Price', default=0.0)
    active = fields.Boolean('Active', default=True)

    # Product link for invoicing
    product_id = fields.Many2one(
        'product.product',
        string='Product',
        required=True,
        domain=[('type', '=', 'service')],
        help='Product used for invoicing this room type'
    )

    # Room counts
    room_count = fields.Integer('Total Rooms', compute='_compute_room_count')
    available_room_count = fields.Integer('Available Rooms', compute='_compute_room_count')

    amenity_ids = fields.Many2many(
        'hotel.amenities',
        'room_type_amenities_rel',
        'room_type_id',
        'amenity_id',
        string='Amenities'
    )

    image_1920 = fields.Image('Image', max_width=1920, max_height=1920)

    @api.depends('name')
    def _compute_room_count(self):
        for record in self:
            rooms = self.env['hotel.room'].search([('room_type_id', '=', record.id)])
            record.room_count = len(rooms)
            record.available_room_count = len(rooms.filtered(lambda r: r.status == 'available'))

    _sql_constraints = [
        ('code_unique', 'unique(code)', 'Room type code must be unique!'),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to auto-create product if not provided"""
        for vals in vals_list:
            if 'product_id' not in vals:
                # Get or create hotel services category
                category = self.env['product.category'].search([('name', '=', 'Hotel Services')], limit=1)
                if not category:
                    category = self.env['product.category'].create({
                        'name': 'Hotel Services',
                    })

                # Auto-create product for this room type
                product = self.env['product.product'].create({
                    'name': vals.get('name', 'Room'),
                    'type': 'service',
                    'list_price': vals.get('list_price', 0.0),
                    'categ_id': category.id,
                    'sale_ok': True,
                    'purchase_ok': False,
                })
                vals['product_id'] = product.id

        return super().create(vals_list)

    def write(self, vals):
        """Update product when room type is updated"""
        res = super().write(vals)

        # Sync name and price to product
        if 'name' in vals or 'list_price' in vals:
            for record in self:
                product_vals = {}
                if 'name' in vals:
                    product_vals['name'] = vals['name']
                if 'list_price' in vals:
                    product_vals['list_price'] = vals['list_price']

                if product_vals and record.product_id:
                    record.product_id.write(product_vals)

        return res

    # ==================== JSON-RPC API METHODS ====================

    @api.model
    def api_get_room_types(self):
        """
        Get all room types
        Call from Next.js:
            odooCall('hotel.room.type', 'api_get_room_types', [])
        """
        room_types = self.search([('active', '=', True)])

        return [{
            'id': rt.id,
            'name': rt.name,
            'code': rt.code,
            'capacity': rt.capacity,
            'list_price': rt.list_price,
            'extra_bed_price': rt.extra_bed_price,
            'description': rt.description,
            'room_count': rt.room_count,
            'available_room_count': rt.available_room_count,
            'amenities': [{'id': a.id, 'name': a.name} for a in rt.amenity_ids],
        } for rt in room_types]
