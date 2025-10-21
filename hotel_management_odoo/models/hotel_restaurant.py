# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class HotelRestaurant(models.Model):
    _name = 'hotel.restaurant'
    _description = 'Hotel Restaurant'
    _order = 'sequence, name'

    name = fields.Char('Restaurant Name', required=True)
    code = fields.Char('Code', required=True)
    sequence = fields.Integer('Sequence', default=10)

    restaurant_type = fields.Selection([
        ('fine_dining', 'Fine Dining'),
        ('casual', 'Casual Dining'),
        ('cafe', 'Café'),
        ('bar', 'Bar & Lounge'),
        ('room_service', 'Room Service'),
        ('buffet', 'Buffet'),
    ], string='Type', required=True, default='casual')

    cuisine_type = fields.Selection([
        ('international', 'International'),
        ('asian', 'Asian'),
        ('european', 'European'),
        ('mediterranean', 'Mediterranean'),
        ('italian', 'Italian'),
        ('french', 'French'),
        ('chinese', 'Chinese'),
        ('japanese', 'Japanese'),
        ('indian', 'Indian'),
        ('fusion', 'Fusion'),
    ], string='Cuisine Type')

    capacity = fields.Integer('Seating Capacity', required=True)
    description = fields.Text('Description')

    # Operating Hours
    opening_time = fields.Float('Opening Time', default=7.0)  # 7:00 AM
    closing_time = fields.Float('Closing Time', default=23.0)  # 11:00 PM

    # Days of operation
    monday = fields.Boolean('Monday', default=True)
    tuesday = fields.Boolean('Tuesday', default=True)
    wednesday = fields.Boolean('Wednesday', default=True)
    thursday = fields.Boolean('Thursday', default=True)
    friday = fields.Boolean('Friday', default=True)
    saturday = fields.Boolean('Saturday', default=True)
    sunday = fields.Boolean('Sunday', default=True)

    # Manager
    manager_id = fields.Many2one('hr.employee', string='Restaurant Manager')

    # Contact
    phone = fields.Char('Phone')
    email = fields.Char('Email')

    # Status
    active = fields.Boolean('Active', default=True)

    # Image
    image_1920 = fields.Image('Image', max_width=1920, max_height=1920)

    # Relations
    table_ids = fields.One2many('hotel.restaurant.table', 'restaurant_id', string='Tables')
    menu_ids = fields.One2many('hotel.restaurant.menu', 'restaurant_id', string='Menu Items')

    # Computed
    table_count = fields.Integer('Total Tables', compute='_compute_table_count')
    available_tables = fields.Integer('Available Tables', compute='_compute_available_tables')

    @api.depends('table_ids')
    def _compute_table_count(self):
        for restaurant in self:
            restaurant.table_count = len(restaurant.table_ids)

    @api.depends('table_ids.status')
    def _compute_available_tables(self):
        for restaurant in self:
            restaurant.available_tables = len(restaurant.table_ids.filtered(lambda t: t.status == 'available'))


class HotelRestaurantTable(models.Model):
    _name = 'hotel.restaurant.table'
    _description = 'Restaurant Table'
    _order = 'restaurant_id, table_number'

    name = fields.Char('Table Name', required=True, compute='_compute_name', store=True)
    table_number = fields.Char('Table Number', required=True)
    restaurant_id = fields.Many2one('hotel.restaurant', string='Restaurant', required=True, ondelete='cascade')

    capacity = fields.Integer('Capacity', required=True, default=4)
    location = fields.Selection([
        ('indoor', 'Indoor'),
        ('outdoor', 'Outdoor'),
        ('terrace', 'Terrace'),
        ('private', 'Private Room'),
        ('vip', 'VIP Section'),
    ], string='Location', default='indoor')

    status = fields.Selection([
        ('available', 'Available'),
        ('occupied', 'Occupied'),
        ('reserved', 'Reserved'),
        ('maintenance', 'Maintenance'),
    ], string='Status', default='available', tracking=True)

    features = fields.Text('Special Features')
    active = fields.Boolean('Active', default=True)

    @api.depends('restaurant_id', 'table_number')
    def _compute_name(self):
        for table in self:
            if table.restaurant_id and table.table_number:
                table.name = f"{table.restaurant_id.code}-{table.table_number}"
            else:
                table.name = table.table_number or 'New'


class HotelRestaurantMenu(models.Model):
    _name = 'hotel.restaurant.menu'
    _description = 'Restaurant Menu Item'
    _order = 'restaurant_id, category, sequence, name'

    name = fields.Char('Item Name', required=True, translate=True)
    sequence = fields.Integer('Sequence', default=10)
    restaurant_id = fields.Many2one('hotel.restaurant', string='Restaurant', required=True)
    product_id = fields.Many2one('product.product', string='Product', required=True, ondelete='restrict')

    category = fields.Selection([
        ('appetizer', 'Appetizer'),
        ('soup', 'Soup'),
        ('salad', 'Salad'),
        ('main_course', 'Main Course'),
        ('dessert', 'Dessert'),
        ('beverage', 'Beverage'),
        ('wine', 'Wine'),
        ('cocktail', 'Cocktail'),
        ('special', 'Chef\'s Special'),
    ], string='Category', required=True)

    description = fields.Text('Description', translate=True)
    ingredients = fields.Text('Ingredients')

    # Dietary Information
    vegetarian = fields.Boolean('Vegetarian')
    vegan = fields.Boolean('Vegan')
    gluten_free = fields.Boolean('Gluten Free')
    dairy_free = fields.Boolean('Dairy Free')
    spicy_level = fields.Selection([
        ('0', 'Not Spicy'),
        ('1', 'Mild'),
        ('2', 'Medium'),
        ('3', 'Hot'),
        ('4', 'Extra Hot'),
    ], string='Spicy Level', default='0')

    # Pricing
    price = fields.Float('Price', related='product_id.list_price', store=True)
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    # Availability
    available = fields.Boolean('Available', default=True)
    available_for_room_service = fields.Boolean('Available for Room Service', default=True)
    preparation_time = fields.Integer('Preparation Time (minutes)', default=15)

    # Image
    image_128 = fields.Image('Image', max_width=128, max_height=128)

    # Chef
    chef_recommended = fields.Boolean('Chef Recommended')
    popular = fields.Boolean('Popular Item')

    active = fields.Boolean('Active', default=True)


class HotelRestaurantReservation(models.Model):
    _name = 'hotel.restaurant.reservation'
    _description = 'Restaurant Reservation'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'reservation_date desc, reservation_time desc'

    name = fields.Char('Reservation Number', required=True, readonly=True, copy=False, default='New')

    # Guest Information
    guest_id = fields.Many2one('hotel.guest', string='Guest')
    partner_id = fields.Many2one('res.partner', string='Customer', required=True)
    guest_name = fields.Char('Guest Name', compute='_compute_guest_name', store=True)
    phone = fields.Char('Phone', required=True)
    email = fields.Char('Email')

    # Reservation Details
    restaurant_id = fields.Many2one('hotel.restaurant', string='Restaurant', required=True, tracking=True)
    table_id = fields.Many2one('hotel.restaurant.table', string='Preferred Table', domain="[('restaurant_id', '=', restaurant_id)]")
    reservation_date = fields.Date('Date', required=True, default=fields.Date.today, tracking=True)
    reservation_time = fields.Float('Time', required=True, tracking=True)
    number_of_guests = fields.Integer('Number of Guests', required=True, default=2)

    # Special Requests
    occasion = fields.Selection([
        ('birthday', 'Birthday'),
        ('anniversary', 'Anniversary'),
        ('business', 'Business Dinner'),
        ('romantic', 'Romantic Dinner'),
        ('celebration', 'Celebration'),
        ('other', 'Other'),
    ], string='Occasion')

    special_requests = fields.Text('Special Requests')
    dietary_restrictions = fields.Text('Dietary Restrictions')

    # Status
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('seated', 'Seated'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('no_show', 'No Show'),
    ], string='Status', default='draft', required=True, tracking=True)

    # Billing
    order_id = fields.Many2one('hotel.restaurant.order', string='Order')

    # Notes
    notes = fields.Text('Internal Notes')

    # Company
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('guest_id', 'partner_id')
    def _compute_guest_name(self):
        for reservation in self:
            if reservation.guest_id:
                reservation.guest_name = reservation.guest_id.name
            elif reservation.partner_id:
                reservation.guest_name = reservation.partner_id.name
            else:
                reservation.guest_name = ''

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('hotel.restaurant.reservation') or 'New'
        return super().create(vals)

    def action_confirm(self):
        self.write({'state': 'confirmed'})
        if self.table_id:
            self.table_id.write({'status': 'reserved'})

    def action_seat(self):
        self.write({'state': 'seated'})
        if self.table_id:
            self.table_id.write({'status': 'occupied'})

    def action_complete(self):
        self.write({'state': 'completed'})
        if self.table_id:
            self.table_id.write({'status': 'available'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})
        if self.table_id and self.table_id.status == 'reserved':
            self.table_id.write({'status': 'available'})

    def action_no_show(self):
        self.write({'state': 'no_show'})
        if self.table_id:
            self.table_id.write({'status': 'available'})


class HotelRestaurantOrder(models.Model):
    _name = 'hotel.restaurant.order'
    _description = 'Restaurant Order / Room Service'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'order_date desc, id desc'

    name = fields.Char('Order Number', required=True, readonly=True, copy=False, default='New')

    order_type = fields.Selection([
        ('dine_in', 'Dine In'),
        ('room_service', 'Room Service'),
        ('takeaway', 'Takeaway'),
    ], string='Order Type', required=True, default='dine_in', tracking=True)

    # Customer Information
    guest_id = fields.Many2one('hotel.guest', string='Guest')
    partner_id = fields.Many2one('res.partner', string='Customer')
    room_id = fields.Many2one('hotel.room', string='Room', domain="[('status', '=', 'occupied')]")

    # Restaurant Details (for dine-in)
    restaurant_id = fields.Many2one('hotel.restaurant', string='Restaurant')
    table_id = fields.Many2one('hotel.restaurant.table', string='Table')
    reservation_id = fields.Many2one('hotel.restaurant.reservation', string='Reservation')

    # Order Details
    order_date = fields.Datetime('Order Date', required=True, default=fields.Datetime.now, tracking=True)
    order_line_ids = fields.One2many('hotel.restaurant.order.line', 'order_id', string='Order Lines')

    # Waiter/Server
    waiter_id = fields.Many2one('hr.employee', string='Waiter/Server')

    # Status
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('preparing', 'Preparing'),
        ('ready', 'Ready'),
        ('delivered', 'Delivered'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True, tracking=True)

    # Timing
    estimated_time = fields.Integer('Estimated Time (minutes)', compute='_compute_estimated_time')
    delivery_time = fields.Datetime('Delivery Time')

    # Billing
    subtotal = fields.Monetary('Subtotal', compute='_compute_amounts', store=True, currency_field='currency_id')
    service_charge = fields.Monetary('Service Charge (10%)', compute='_compute_amounts', store=True, currency_field='currency_id')
    tax_amount = fields.Monetary('Tax', compute='_compute_amounts', store=True, currency_field='currency_id')
    total_amount = fields.Monetary('Total', compute='_compute_amounts', store=True, currency_field='currency_id')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    # Invoice
    invoice_id = fields.Many2one('account.move', string='Invoice', readonly=True)
    folio_id = fields.Many2one('hotel.folio', string='Folio')

    # Notes
    special_instructions = fields.Text('Special Instructions')
    notes = fields.Text('Internal Notes')

    # Company
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('order_line_ids.menu_item_id.preparation_time')
    def _compute_estimated_time(self):
        for order in self:
            if order.order_line_ids:
                order.estimated_time = max(order.order_line_ids.mapped('menu_item_id.preparation_time') or [15])
            else:
                order.estimated_time = 0

    @api.depends('order_line_ids.subtotal')
    def _compute_amounts(self):
        for order in self:
            order.subtotal = sum(order.order_line_ids.mapped('subtotal'))
            order.service_charge = order.subtotal * 0.10
            order.tax_amount = (order.subtotal + order.service_charge) * 0.13
            order.total_amount = order.subtotal + order.service_charge + order.tax_amount

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('hotel.restaurant.order') or 'New'
        return super().create(vals)

    def action_confirm(self):
        self.write({'state': 'confirmed'})

    def action_prepare(self):
        self.write({'state': 'preparing'})

    def action_ready(self):
        self.write({'state': 'ready'})

    def action_deliver(self):
        self.write({
            'state': 'delivered',
            'delivery_time': fields.Datetime.now()
        })

    def action_complete(self):
        self.write({'state': 'completed'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})


class HotelRestaurantOrderLine(models.Model):
    _name = 'hotel.restaurant.order.line'
    _description = 'Restaurant Order Line'
    _order = 'order_id, sequence'

    order_id = fields.Many2one('hotel.restaurant.order', string='Order', required=True, ondelete='cascade')
    sequence = fields.Integer('Sequence', default=10)

    menu_item_id = fields.Many2one('hotel.restaurant.menu', string='Menu Item', required=True)
    product_id = fields.Many2one('product.product', related='menu_item_id.product_id', store=True)

    name = fields.Char('Description', related='menu_item_id.name')
    quantity = fields.Integer('Quantity', required=True, default=1)
    unit_price = fields.Float('Unit Price', related='menu_item_id.price', store=True)
    subtotal = fields.Monetary('Subtotal', compute='_compute_subtotal', store=True, currency_field='currency_id')
    currency_id = fields.Many2one('res.currency', related='order_id.currency_id')

    special_instructions = fields.Char('Special Instructions')

    @api.depends('quantity', 'unit_price')
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = line.quantity * line.unit_price
