# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from dateutil.relativedelta import relativedelta


class HotelLoyaltyProgram(models.Model):
    _name = 'hotel.loyalty.program'
    _description = 'Hotel Loyalty Program'

    name = fields.Char('Program Name', required=True, translate=True)
    code = fields.Char('Program Code', required=True)
    description = fields.Text('Description', translate=True)

    # Program Settings
    points_per_dollar = fields.Float('Points per Dollar Spent', default=10, required=True)
    welcome_points = fields.Integer('Welcome Bonus Points', default=500)

    # Tier Settings
    tier_ids = fields.One2many('hotel.loyalty.tier', 'program_id', string='Membership Tiers')

    # Redemption Rules
    min_redemption_points = fields.Integer('Minimum Redemption Points', default=1000)
    points_to_dollar_ratio = fields.Float('Points to Dollar Ratio', default=0.01, help="1 point = $0.01")

    # Validity
    points_validity_months = fields.Integer('Points Validity (months)', default=24,
                                            help="Points expire after this many months if no activity")

    active = fields.Boolean('Active', default=True)
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)


class HotelLoyaltyTier(models.Model):
    _name = 'hotel.loyalty.tier'
    _description = 'Loyalty Program Tier'
    _order = 'sequence, points_required'

    name = fields.Char('Tier Name', required=True, translate=True)
    code = fields.Char('Code', required=True)
    sequence = fields.Integer('Sequence', default=10)

    program_id = fields.Many2one('hotel.loyalty.program', string='Loyalty Program', required=True, ondelete='cascade')

    # Requirements
    points_required = fields.Integer('Points Required', required=True)
    nights_required = fields.Integer('Nights Required')

    # Benefits
    discount_percentage = fields.Float('Room Discount (%)', default=0)
    points_multiplier = fields.Float('Points Multiplier', default=1.0, help="Earn points at this rate (1.0 = normal, 1.5 = 50% bonus)")
    upgrade_priority = fields.Integer('Room Upgrade Priority', default=0, help="Higher number = higher priority")

    # Perks
    free_wifi = fields.Boolean('Free Wi-Fi', default=True)
    free_breakfast = fields.Boolean('Free Breakfast')
    late_checkout = fields.Boolean('Late Check-out')
    late_checkout_time = fields.Float('Late Check-out Time', default=14.0)
    early_checkin = fields.Boolean('Early Check-in')
    free_room_upgrade = fields.Boolean('Complimentary Room Upgrade')
    free_parking = fields.Boolean('Free Parking')
    airport_transfer = fields.Boolean('Airport Transfer')
    spa_discount = fields.Float('Spa Discount (%)', default=0)
    restaurant_discount = fields.Float('Restaurant Discount (%)', default=0)

    description = fields.Text('Benefits Description', translate=True)
    color = fields.Integer('Color')
    active = fields.Boolean('Active', default=True)


class HotelLoyaltyMembership(models.Model):
    _name = 'hotel.loyalty.membership'
    _description = 'Hotel Loyalty Membership'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'member_since desc'

    name = fields.Char('Membership Number', required=True, readonly=True, copy=False, default='New')

    # Member Information
    guest_id = fields.Many2one('hotel.guest', string='Guest', required=True, ondelete='cascade', tracking=True)
    partner_id = fields.Many2one('res.partner', related='guest_id.partner_id', store=True)

    # Program & Tier
    program_id = fields.Many2one('hotel.loyalty.program', string='Loyalty Program', required=True, tracking=True)
    current_tier_id = fields.Many2one('hotel.loyalty.tier', string='Current Tier', tracking=True)

    # Points
    total_points_earned = fields.Integer('Total Points Earned', default=0, readonly=True)
    points_redeemed = fields.Integer('Points Redeemed', default=0, readonly=True)
    current_points = fields.Integer('Current Points', compute='_compute_current_points', store=True)
    points_expiring_soon = fields.Integer('Points Expiring Soon', compute='_compute_expiring_points')

    # Statistics
    total_nights = fields.Integer('Total Nights Stayed', default=0, readonly=True)
    total_bookings = fields.Integer('Total Bookings', default=0, readonly=True)
    total_spent = fields.Monetary('Lifetime Spending', default=0, readonly=True, currency_field='currency_id')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    # Membership Status
    state = fields.Selection([
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('suspended', 'Suspended'),
        ('expired', 'Expired'),
    ], string='Status', default='active', required=True, tracking=True)

    # Dates
    member_since = fields.Date('Member Since', default=fields.Date.today, readonly=True, tracking=True)
    last_activity_date = fields.Date('Last Activity Date')
    expiry_date = fields.Date('Expiry Date')

    # Transactions
    transaction_ids = fields.One2many('hotel.loyalty.transaction', 'membership_id', string='Transactions')

    # Notes
    notes = fields.Text('Notes')

    # Company
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('total_points_earned', 'points_redeemed')
    def _compute_current_points(self):
        for membership in self:
            membership.current_points = membership.total_points_earned - membership.points_redeemed

    def _compute_expiring_points(self):
        expiry_threshold = fields.Date.today() + relativedelta(months=3)
        for membership in self:
            if membership.program_id.points_validity_months:
                expiring_transactions = membership.transaction_ids.filtered(
                    lambda t: t.transaction_type == 'earn' and
                             t.expiry_date and
                             t.expiry_date <= expiry_threshold and
                             t.points_remaining > 0
                )
                membership.points_expiring_soon = sum(expiring_transactions.mapped('points_remaining'))
            else:
                membership.points_expiring_soon = 0

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('hotel.loyalty.membership') or 'New'

        # Add welcome bonus points
        membership = super().create(vals)
        if membership.program_id.welcome_points > 0:
            membership._add_points(
                membership.program_id.welcome_points,
                'Welcome bonus',
                'welcome_bonus'
            )

        return membership

    def _add_points(self, points, description, transaction_type='earn', reference=None):
        """Add points to membership"""
        self.ensure_one()

        expiry_date = None
        if self.program_id.points_validity_months:
            expiry_date = fields.Date.today() + relativedelta(months=self.program_id.points_validity_months)

        transaction = self.env['hotel.loyalty.transaction'].create({
            'membership_id': self.id,
            'points': points,
            'points_remaining': points if transaction_type == 'earn' else 0,
            'transaction_type': transaction_type,
            'description': description,
            'reference': reference,
            'expiry_date': expiry_date,
        })

        if transaction_type == 'earn':
            self.total_points_earned += points
        elif transaction_type == 'redeem':
            self.points_redeemed += points

        self.last_activity_date = fields.Date.today()
        self._update_tier()

        return transaction

    def _redeem_points(self, points, description, reference=None):
        """Redeem points from membership"""
        self.ensure_one()

        if points > self.current_points:
            raise ValidationError(_('Insufficient points! You have %s points available.') % self.current_points)

        if points < self.program_id.min_redemption_points:
            raise ValidationError(_('Minimum redemption is %s points.') % self.program_id.min_redemption_points)

        # Use FIFO method - redeem oldest points first
        remaining_to_redeem = points
        earn_transactions = self.transaction_ids.filtered(
            lambda t: t.transaction_type == 'earn' and t.points_remaining > 0
        ).sorted('transaction_date')

        for transaction in earn_transactions:
            if remaining_to_redeem <= 0:
                break

            redeem_amount = min(transaction.points_remaining, remaining_to_redeem)
            transaction.points_remaining -= redeem_amount
            remaining_to_redeem -= redeem_amount

        # Create redemption transaction
        return self._add_points(points, description, 'redeem', reference)

    def _update_tier(self):
        """Update membership tier based on points and nights"""
        self.ensure_one()

        eligible_tiers = self.program_id.tier_ids.filtered(
            lambda t: t.points_required <= self.total_points_earned and
                     (not t.nights_required or t.nights_required <= self.total_nights)
        ).sorted('points_required', reverse=True)

        if eligible_tiers:
            new_tier = eligible_tiers[0]
            if new_tier != self.current_tier_id:
                self.current_tier_id = new_tier
                self.message_post(
                    body=_('Congratulations! You have been upgraded to %s tier!') % new_tier.name,
                    subject=_('Tier Upgrade')
                )

    def action_add_points_manually(self):
        """Manual points adjustment"""
        return {
            'name': _('Add Points'),
            'type': 'ir.actions.act_window',
            'res_model': 'hotel.loyalty.add.points.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_membership_id': self.id}
        }


class HotelLoyaltyTransaction(models.Model):
    _name = 'hotel.loyalty.transaction'
    _description = 'Loyalty Points Transaction'
    _order = 'transaction_date desc, id desc'

    membership_id = fields.Many2one('hotel.loyalty.membership', string='Membership', required=True, ondelete='cascade')
    guest_id = fields.Many2one('hotel.guest', related='membership_id.guest_id', store=True)

    transaction_date = fields.Datetime('Date', required=True, default=fields.Datetime.now, readonly=True)
    transaction_type = fields.Selection([
        ('earn', 'Earn Points'),
        ('redeem', 'Redeem Points'),
        ('expire', 'Expired Points'),
        ('adjustment', 'Manual Adjustment'),
        ('bonus', 'Bonus Points'),
        ('welcome_bonus', 'Welcome Bonus'),
    ], string='Type', required=True, readonly=True)

    points = fields.Integer('Points', required=True, readonly=True)
    points_remaining = fields.Integer('Points Remaining', readonly=True,
                                      help="For earned points, tracks how many haven't been redeemed yet")

    description = fields.Text('Description', required=True, readonly=True)
    reference = fields.Char('Reference', readonly=True, help="Related booking, invoice, etc.")

    # Expiry
    expiry_date = fields.Date('Expiry Date', readonly=True)
    expired = fields.Boolean('Expired', default=False)

    # Related Records
    booking_id = fields.Many2one('hotel.booking', string='Booking', readonly=True)
    invoice_id = fields.Many2one('account.move', string='Invoice', readonly=True)

    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)


class HotelLoyaltyReward(models.Model):
    _name = 'hotel.loyalty.reward'
    _description = 'Loyalty Reward Catalog'
    _order = 'points_required'

    name = fields.Char('Reward Name', required=True, translate=True)
    description = fields.Text('Description', translate=True)

    reward_type = fields.Selection([
        ('discount', 'Room Discount'),
        ('free_night', 'Free Night'),
        ('upgrade', 'Room Upgrade'),
        ('voucher', 'Service Voucher'),
        ('gift', 'Gift'),
        ('experience', 'Experience'),
    ], string='Type', required=True)

    points_required = fields.Integer('Points Required', required=True)

    # Discount specific
    discount_type = fields.Selection([
        ('percentage', 'Percentage'),
        ('fixed', 'Fixed Amount'),
    ], string='Discount Type')
    discount_value = fields.Float('Discount Value')

    # Voucher specific
    voucher_value = fields.Monetary('Voucher Value', currency_field='currency_id')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    # Validity
    validity_days = fields.Integer('Validity (days)', default=90, help="Days after redemption")

    # Stock
    limited_quantity = fields.Boolean('Limited Quantity')
    quantity_available = fields.Integer('Quantity Available')

    image_128 = fields.Image('Image', max_width=128, max_height=128)
    active = fields.Boolean('Active', default=True)
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)
