# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class HotelInventoryCategory(models.Model):
    _name = 'hotel.inventory.category'
    _description = 'Inventory Category'
    _order = 'sequence, name'

    name = fields.Char('Category Name', required=True, translate=True)
    code = fields.Char('Code', required=True)
    sequence = fields.Integer('Sequence', default=10)

    parent_id = fields.Many2one('hotel.inventory.category', string='Parent Category')
    child_ids = fields.One2many('hotel.inventory.category', 'parent_id', string='Sub-Categories')

    description = fields.Text('Description')
    active = fields.Boolean('Active', default=True)


class HotelInventoryItem(models.Model):
    _name = 'hotel.inventory.item'
    _description = 'Hotel Inventory Item'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    name = fields.Char('Item Name', required=True, translate=True)
    code = fields.Char('Item Code', required=True)

    category_id = fields.Many2one('hotel.inventory.category', string='Category', required=True)

    item_type = fields.Selection([
        ('linen', 'Linen & Bedding'),
        ('amenity', 'Guest Amenity'),
        ('furniture', 'Furniture'),
        ('equipment', 'Equipment'),
        ('kitchenware', 'Kitchenware'),
        ('cleaning', 'Cleaning Supplies'),
        ('toiletries', 'Toiletries'),
        ('beverage', 'Beverages'),
        ('food', 'Food Items'),
        ('stationery', 'Stationery'),
        ('other', 'Other'),
    ], string='Type', required=True)

    # Product link (for items that are also sold/used in billing)
    product_id = fields.Many2one('product.product', string='Related Product')

    # Stock Information
    current_stock = fields.Float('Current Stock', default=0, tracking=True)
    min_stock_level = fields.Float('Minimum Stock Level', required=True, default=10)
    max_stock_level = fields.Float('Maximum Stock Level', required=True, default=100)
    reorder_point = fields.Float('Reorder Point', required=True, default=20)
    reorder_quantity = fields.Float('Reorder Quantity', default=50)

    unit_of_measure = fields.Selection([
        ('unit', 'Unit(s)'),
        ('kg', 'Kilogram'),
        ('liter', 'Liter'),
        ('meter', 'Meter'),
        ('box', 'Box'),
        ('pack', 'Pack'),
        ('set', 'Set'),
    ], string='Unit of Measure', required=True, default='unit')

    # Pricing
    unit_cost = fields.Float('Unit Cost')
    total_value = fields.Float('Total Value', compute='_compute_total_value', store=True)
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    # Status
    stock_status = fields.Selection([
        ('in_stock', 'In Stock'),
        ('low_stock', 'Low Stock'),
        ('out_of_stock', 'Out of Stock'),
        ('reorder', 'Reorder Required'),
    ], string='Stock Status', compute='_compute_stock_status', store=True)

    # Storage
    storage_location = fields.Char('Storage Location')
    warehouse_location = fields.Char('Warehouse Location')

    # Supplier
    supplier_id = fields.Many2one('res.partner', string='Preferred Supplier', domain=[('supplier_rank', '>', 0)])

    # Tracking
    track_by_serial = fields.Boolean('Track by Serial Number')
    track_expiry = fields.Boolean('Track Expiry Date')

    description = fields.Text('Description')
    notes = fields.Text('Internal Notes')
    active = fields.Boolean('Active', default=True)
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('current_stock', 'unit_cost')
    def _compute_total_value(self):
        for item in self:
            item.total_value = item.current_stock * item.unit_cost

    @api.depends('current_stock', 'min_stock_level', 'reorder_point')
    def _compute_stock_status(self):
        for item in self:
            if item.current_stock <= 0:
                item.stock_status = 'out_of_stock'
            elif item.current_stock <= item.reorder_point:
                item.stock_status = 'reorder'
            elif item.current_stock <= item.min_stock_level:
                item.stock_status = 'low_stock'
            else:
                item.stock_status = 'in_stock'


class HotelInventoryMovement(models.Model):
    _name = 'hotel.inventory.movement'
    _description = 'Inventory Movement/Transaction'
    _order = 'movement_date desc, id desc'

    name = fields.Char('Reference', required=True, readonly=True, copy=False, default='New')

    item_id = fields.Many2one('hotel.inventory.item', string='Item', required=True, ondelete='restrict')
    movement_date = fields.Datetime('Date', required=True, default=fields.Datetime.now, readonly=True)

    movement_type = fields.Selection([
        ('in', 'Stock In'),
        ('out', 'Stock Out'),
        ('adjustment', 'Adjustment'),
        ('transfer', 'Transfer'),
        ('damaged', 'Damaged/Lost'),
        ('return', 'Return'),
    ], string='Movement Type', required=True)

    quantity = fields.Float('Quantity', required=True)
    unit_cost = fields.Float('Unit Cost')

    # Source/Destination
    source_location = fields.Char('Source Location')
    destination_location = fields.Char('Destination Location')

    # Department usage
    department_id = fields.Many2one('hotel.department', string='Department')
    room_id = fields.Many2one('hotel.room', string='Room')

    # References
    reference_type = fields.Selection([
        ('purchase', 'Purchase Order'),
        ('housekeeping', 'Housekeeping Request'),
        ('maintenance', 'Maintenance'),
        ('guest_request', 'Guest Request'),
        ('manual', 'Manual Adjustment'),
        ('other', 'Other'),
    ], string='Reference Type')

    reference = fields.Char('Reference Document')

    # User
    user_id = fields.Many2one('res.users', string='User', default=lambda self: self.env.user, readonly=True)

    notes = fields.Text('Notes')
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('hotel.inventory.movement') or 'New'

        # Update item stock
        movement = super().create(vals)
        item = movement.item_id

        if movement.movement_type == 'in':
            item.current_stock += movement.quantity
        elif movement.movement_type in ['out', 'damaged']:
            item.current_stock -= movement.quantity
        elif movement.movement_type == 'adjustment':
            # For adjustments, quantity can be positive or negative
            item.current_stock += movement.quantity

        return movement


class HotelAsset(models.Model):
    _name = 'hotel.asset'
    _description = 'Hotel Fixed Asset'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    name = fields.Char('Asset Name', required=True)
    code = fields.Char('Asset Code', required=True)

    asset_type = fields.Selection([
        ('furniture', 'Furniture'),
        ('equipment', 'Equipment'),
        ('electronics', 'Electronics'),
        ('appliance', 'Appliance'),
        ('vehicle', 'Vehicle'),
        ('fixture', 'Fixture'),
        ('artwork', 'Artwork/Decoration'),
        ('other', 'Other'),
    ], string='Type', required=True)

    category_id = fields.Many2one('hotel.inventory.category', string='Category')

    # Location
    location_type = fields.Selection([
        ('room', 'Guest Room'),
        ('restaurant', 'Restaurant'),
        ('spa', 'Spa'),
        ('event_venue', 'Event Venue'),
        ('common_area', 'Common Area'),
        ('back_office', 'Back Office'),
        ('storage', 'Storage'),
        ('other', 'Other'),
    ], string='Location Type')

    room_id = fields.Many2one('hotel.room', string='Room')
    restaurant_id = fields.Many2one('hotel.restaurant', string='Restaurant')
    venue_id = fields.Many2one('hotel.event.venue', string='Event Venue')
    location_details = fields.Char('Location Details')

    # Asset Details
    brand = fields.Char('Brand/Manufacturer')
    model = fields.Char('Model')
    serial_number = fields.Char('Serial Number')
    barcode = fields.Char('Barcode/Tag')

    # Purchase Information
    purchase_date = fields.Date('Purchase Date')
    purchase_price = fields.Monetary('Purchase Price', currency_field='currency_id')
    supplier_id = fields.Many2one('res.partner', string='Supplier', domain=[('supplier_rank', '>', 0)])
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    # Warranty
    warranty_start_date = fields.Date('Warranty Start')
    warranty_end_date = fields.Date('Warranty End')
    warranty_info = fields.Text('Warranty Information')

    # Maintenance
    last_maintenance_date = fields.Date('Last Maintenance')
    next_maintenance_date = fields.Date('Next Maintenance')
    maintenance_interval_days = fields.Integer('Maintenance Interval (days)', default=90)

    # Status
    status = fields.Selection([
        ('active', 'Active/In Use'),
        ('maintenance', 'Under Maintenance'),
        ('retired', 'Retired'),
        ('damaged', 'Damaged'),
        ('lost', 'Lost/Stolen'),
    ], string='Status', default='active', required=True, tracking=True)

    # Condition
    condition = fields.Selection([
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('fair', 'Fair'),
        ('poor', 'Poor'),
    ], string='Condition', default='good')

    # Depreciation
    depreciation_method = fields.Selection([
        ('linear', 'Linear'),
        ('declining', 'Declining Balance'),
    ], string='Depreciation Method')
    useful_life_years = fields.Integer('Useful Life (years)')
    current_value = fields.Monetary('Current Value', currency_field='currency_id')

    # Maintenance History
    maintenance_ids = fields.One2many('hotel.asset.maintenance', 'asset_id', string='Maintenance History')
    maintenance_count = fields.Integer('Maintenance Count', compute='_compute_maintenance_count')

    description = fields.Text('Description')
    notes = fields.Text('Internal Notes')
    image_1920 = fields.Image('Image', max_width=1920, max_height=1920)

    active = fields.Boolean('Active', default=True)
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('maintenance_ids')
    def _compute_maintenance_count(self):
        for asset in self:
            asset.maintenance_count = len(asset.maintenance_ids)


class HotelAssetMaintenance(models.Model):
    _name = 'hotel.asset.maintenance'
    _description = 'Asset Maintenance Record'
    _order = 'maintenance_date desc'

    name = fields.Char('Reference', required=True, readonly=True, copy=False, default='New')

    asset_id = fields.Many2one('hotel.asset', string='Asset', required=True, ondelete='cascade')
    maintenance_date = fields.Date('Maintenance Date', required=True, default=fields.Date.today)

    maintenance_type = fields.Selection([
        ('preventive', 'Preventive Maintenance'),
        ('repair', 'Repair'),
        ('inspection', 'Inspection'),
        ('cleaning', 'Deep Cleaning'),
        ('calibration', 'Calibration'),
        ('replacement', 'Part Replacement'),
    ], string='Type', required=True)

    description = fields.Text('Description', required=True)
    work_performed = fields.Text('Work Performed')

    # Technician
    technician_id = fields.Many2one('hr.employee', string='Technician')
    vendor_id = fields.Many2one('res.partner', string='External Vendor', domain=[('supplier_rank', '>', 0)])

    # Cost
    cost = fields.Monetary('Cost', currency_field='currency_id')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    # Status
    state = fields.Selection([
        ('scheduled', 'Scheduled'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='scheduled', required=True)

    completion_date = fields.Date('Completion Date')
    notes = fields.Text('Notes')

    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('hotel.asset.maintenance') or 'New'
        return super().create(vals)
