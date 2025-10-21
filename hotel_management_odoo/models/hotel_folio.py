# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class HotelFolio(models.Model):
    _name = 'hotel.folio'
    _description = 'Hotel Folio - Guest Bill'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    name = fields.Char('Folio Number', required=True, readonly=True, copy=False, default='New')

    # Guest & Room
    guest_id = fields.Many2one('hotel.guest', string='Guest', required=True, tracking=True)
    partner_id = fields.Many2one('res.partner', string='Partner', related='guest_id.partner_id', store=True)
    room_id = fields.Many2one('hotel.room', string='Room', required=True)

    # Dates
    check_in_date = fields.Date('Check-in Date', required=True)
    check_out_date = fields.Date('Check-out Date', required=True)
    duration = fields.Integer('Duration (Days)', compute='_compute_duration', store=True)

    # Services & Charges
    service_line_ids = fields.One2many('hotel.service.line', 'folio_id', string='Services')

    # Amounts
    room_charges = fields.Float('Room Charges', compute='_compute_amounts', store=True)
    service_charges = fields.Float('Service Charges', compute='_compute_amounts', store=True)
    total_amount = fields.Monetary('Total Amount', compute='_compute_amounts', store=True, currency_field='currency_id')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    # Invoice
    invoice_id = fields.Many2one('account.move', string='Invoice', readonly=True)
    invoice_status = fields.Selection([
        ('not_invoiced', 'Not Invoiced'),
        ('invoiced', 'Invoiced'),
        ('paid', 'Paid')
    ], string='Invoice Status', default='not_invoiced', tracking=True)

    # State
    state = fields.Selection([
        ('open', 'Open'),
        ('closed', 'Closed'),
        ('cancelled', 'Cancelled')
    ], string='Status', default='open', tracking=True)

    notes = fields.Text('Notes')
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('check_in_date', 'check_out_date')
    def _compute_duration(self):
        for folio in self:
            if folio.check_in_date and folio.check_out_date:
                delta = folio.check_out_date - folio.check_in_date
                folio.duration = max(delta.days, 1)
            else:
                folio.duration = 0

    @api.depends('service_line_ids', 'service_line_ids.subtotal')
    def _compute_amounts(self):
        for folio in self:
            # Get room charges from booking
            booking = self.env['hotel.booking'].search([('folio_id', '=', folio.id)], limit=1)
            folio.room_charges = booking.total_room_charge if booking else 0.0

            # Calculate service charges
            folio.service_charges = sum(folio.service_line_ids.mapped('subtotal'))

            # Total
            folio.total_amount = folio.room_charges + folio.service_charges

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to set folio sequence"""
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('hotel.folio') or 'New'
        return super().create(vals_list)

    def action_close_folio(self):
        """Close the folio and create invoice"""
        for folio in self:
            folio.write({'state': 'closed'})
            if not folio.invoice_id:
                folio.action_create_invoice()

    def action_create_invoice(self):
        """Create invoice from folio"""
        invoice = None
        for folio in self:
            if folio.invoice_id:
                return folio.invoice_id

            invoice_lines = []

            # Add room charges
            booking = self.env['hotel.booking'].search([('folio_id', '=', folio.id)], limit=1)
            if booking:
                invoice_lines.append((0, 0, {
                    'product_id': booking.room_type_id.product_id.id,
                    'name': f"{booking.room_type_id.name} - Room {folio.room_id.room_number}",
                    'quantity': booking.nights,
                    'price_unit': booking.room_rate,
                }))

            # Add service charges
            for service_line in folio.service_line_ids:
                invoice_lines.append((0, 0, {
                    'product_id': service_line.product_id.id,
                    'name': service_line.description or service_line.product_id.name,
                    'quantity': service_line.quantity,
                    'price_unit': service_line.unit_price,
                }))

            # Create invoice
            invoice = self.env['account.move'].create({
                'move_type': 'out_invoice',
                'partner_id': folio.partner_id.id,
                'invoice_date': fields.Date.today(),
                'invoice_line_ids': invoice_lines,
            })

            folio.write({
                'invoice_id': invoice.id,
                'invoice_status': 'invoiced'
            })

        return invoice


class HotelServiceLine(models.Model):
    _name = 'hotel.service.line'
    _description = 'Hotel Service Line (Restaurant, Minibar, etc.)'

    folio_id = fields.Many2one('hotel.folio', string='Folio', required=True, ondelete='cascade')
    product_id = fields.Many2one('product.product', string='Service/Product', required=True)
    description = fields.Text('Description')
    quantity = fields.Float('Quantity', default=1.0, required=True)
    unit_price = fields.Float('Unit Price', required=True)
    subtotal = fields.Float('Subtotal', compute='_compute_subtotal', store=True)
    service_date = fields.Datetime('Service Date', default=fields.Datetime.now)

    @api.depends('quantity', 'unit_price')
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = line.quantity * line.unit_price

    @api.onchange('product_id')
    def _onchange_product_id(self):
        if self.product_id:
            self.unit_price = self.product_id.list_price
            self.description = self.product_id.name


# ==================== JSON-RPC API METHODS for HotelFolio ====================

# Add these methods to the HotelFolio class above
# Extending the HotelFolio model with API methods

HotelFolio.api_get_folio = lambda self, folio_id: self._api_get_folio(folio_id)
HotelFolio.api_get_invoice_details = lambda self, folio_id: self._api_get_invoice_details(folio_id)

@api.model
def _api_get_folio(self, folio_id):
    """
    Get folio details with invoice information
    Call from Next.js:
        odooCall('hotel.folio', 'api_get_folio', [123])
    """
    folio = self.browse(folio_id)
    if not folio.exists():
        return {'success': False, 'error': 'Folio not found'}

    return {
        'id': folio.id,
        'name': folio.name,
        'guest': {
            'id': folio.guest_id.id,
            'name': folio.guest_id.name,
            'email': folio.guest_id.email,
        },
        'room': {
            'id': folio.room_id.id,
            'name': folio.room_id.name,
            'room_number': folio.room_id.room_number,
        },
        'check_in_date': str(folio.check_in_date),
        'check_out_date': str(folio.check_out_date),
        'duration': folio.duration,
        'room_charges': folio.room_charges,
        'service_charges': folio.service_charges,
        'total_amount': folio.total_amount,
        'state': folio.state,
        'invoice_status': folio.invoice_status,
        'invoice': {
            'id': folio.invoice_id.id,
            'name': folio.invoice_id.name,
            'state': folio.invoice_id.state,
            'amount_total': folio.invoice_id.amount_total,
            'payment_state': folio.invoice_id.payment_state,
        } if folio.invoice_id else None,
        'service_lines': [{
            'id': line.id,
            'product_name': line.product_id.name,
            'description': line.description,
            'quantity': line.quantity,
            'unit_price': line.unit_price,
            'subtotal': line.subtotal,
            'service_date': line.service_date.isoformat() if line.service_date else None,
        } for line in folio.service_line_ids],
    }

@api.model
def _api_get_invoice_details(self, folio_id):
    """
    Get invoice details for a folio
    Call from Next.js:
        odooCall('hotel.folio', 'api_get_invoice_details', [123])
    """
    folio = self.browse(folio_id)
    if not folio.exists():
        return {'success': False, 'error': 'Folio not found'}

    if not folio.invoice_id:
        return {'success': False, 'error': 'No invoice found for this folio'}

    invoice = folio.invoice_id

    return {
        'id': invoice.id,
        'name': invoice.name,
        'invoice_date': str(invoice.invoice_date) if invoice.invoice_date else None,
        'partner_name': invoice.partner_id.name,
        'state': invoice.state,
        'payment_state': invoice.payment_state,
        'amount_untaxed': invoice.amount_untaxed,
        'amount_tax': invoice.amount_tax,
        'amount_total': invoice.amount_total,
        'amount_residual': invoice.amount_residual,
        'invoice_lines': [{
            'product_name': line.product_id.name if line.product_id else '',
            'name': line.name,
            'quantity': line.quantity,
            'price_unit': line.price_unit,
            'price_subtotal': line.price_subtotal,
        } for line in invoice.invoice_line_ids],
    }

HotelFolio._api_get_folio = _api_get_folio
HotelFolio._api_get_invoice_details = _api_get_invoice_details
