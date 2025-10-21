# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class HotelGuestFeedback(models.Model):
    _name = 'hotel.guest.feedback'
    _description = 'Guest Feedback & Review'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'feedback_date desc, id desc'

    name = fields.Char('Feedback Reference', required=True, readonly=True, copy=False, default='New')

    # Guest Information
    guest_id = fields.Many2one('hotel.guest', string='Guest', required=True, tracking=True)
    partner_id = fields.Many2one('res.partner', related='guest_id.partner_id', store=True)
    email = fields.Char('Email', related='guest_id.email')

    # Booking Reference
    booking_id = fields.Many2one('hotel.booking', string='Booking', tracking=True)
    room_id = fields.Many2one('hotel.room', related='booking_id.room_id', store=True)
    check_out_date = fields.Date('Check-out Date', related='booking_id.check_out_date', store=True)

    # Feedback Details
    feedback_date = fields.Datetime('Feedback Date', required=True, default=fields.Datetime.now, readonly=True)
    feedback_type = fields.Selection([
        ('review', 'Guest Review'),
        ('complaint', 'Complaint'),
        ('suggestion', 'Suggestion'),
        ('compliment', 'Compliment'),
    ], string='Type', required=True, default='review', tracking=True)

    # Overall Rating (1-5 stars)
    overall_rating = fields.Selection([
        ('1', '1 Star - Poor'),
        ('2', '2 Stars - Fair'),
        ('3', '3 Stars - Good'),
        ('4', '4 Stars - Very Good'),
        ('5', '5 Stars - Excellent'),
    ], string='Overall Rating', tracking=True)

    # Detailed Ratings
    cleanliness_rating = fields.Selection([
        ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'),
    ], string='Cleanliness')

    staff_rating = fields.Selection([
        ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'),
    ], string='Staff Service')

    comfort_rating = fields.Selection([
        ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'),
    ], string='Comfort')

    facilities_rating = fields.Selection([
        ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'),
    ], string='Facilities')

    value_rating = fields.Selection([
        ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'),
    ], string='Value for Money')

    location_rating = fields.Selection([
        ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'),
    ], string='Location')

    food_rating = fields.Selection([
        ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'),
    ], string='Food & Beverage')

    average_rating = fields.Float('Average Rating', compute='_compute_average_rating', store=True)

    # Feedback Content
    title = fields.Char('Title', translate=True)
    comment = fields.Text('Comments', translate=True)
    liked_most = fields.Text('What did you like most?')
    improvement_suggestions = fields.Text('What could be improved?')

    # Would recommend?
    would_recommend = fields.Boolean('Would Recommend')
    would_return = fields.Boolean('Would Return')

    # Status & Response
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('reviewed', 'Reviewed'),
        ('responded', 'Responded'),
        ('resolved', 'Resolved'),
    ], string='Status', default='draft', required=True, tracking=True)

    # Management Response
    response_date = fields.Datetime('Response Date')
    response_by_id = fields.Many2one('res.users', string='Responded By')
    response_text = fields.Text('Management Response')

    # Follow-up Actions
    requires_followup = fields.Boolean('Requires Follow-up', tracking=True)
    assigned_to_id = fields.Many2one('hr.employee', string='Assigned To', tracking=True)
    followup_notes = fields.Text('Follow-up Notes')

    # Publication
    publish_online = fields.Boolean('Publish on Website')
    published_date = fields.Date('Published Date')

    # Tags & Categories
    tag_ids = fields.Many2many('hotel.feedback.tag', string='Tags')

    # Source
    source = fields.Selection([
        ('direct', 'Direct (At Hotel)'),
        ('email', 'Email'),
        ('website', 'Website'),
        ('tripadvisor', 'TripAdvisor'),
        ('booking_com', 'Booking.com'),
        ('google', 'Google Reviews'),
        ('other', 'Other'),
    ], string='Source', default='direct')

    # Priority (for complaints)
    priority = fields.Selection([
        ('0', 'Low'),
        ('1', 'Normal'),
        ('2', 'High'),
        ('3', 'Urgent'),
    ], string='Priority', default='1')

    notes = fields.Text('Internal Notes')
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('cleanliness_rating', 'staff_rating', 'comfort_rating', 'facilities_rating',
                 'value_rating', 'location_rating', 'food_rating')
    def _compute_average_rating(self):
        for feedback in self:
            ratings = [
                int(feedback.cleanliness_rating) if feedback.cleanliness_rating else 0,
                int(feedback.staff_rating) if feedback.staff_rating else 0,
                int(feedback.comfort_rating) if feedback.comfort_rating else 0,
                int(feedback.facilities_rating) if feedback.facilities_rating else 0,
                int(feedback.value_rating) if feedback.value_rating else 0,
                int(feedback.location_rating) if feedback.location_rating else 0,
                int(feedback.food_rating) if feedback.food_rating else 0,
            ]
            valid_ratings = [r for r in ratings if r > 0]
            feedback.average_rating = sum(valid_ratings) / len(valid_ratings) if valid_ratings else 0.0

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('hotel.guest.feedback') or 'New'
        return super().create(vals)

    def action_submit(self):
        self.write({'state': 'submitted'})

    def action_review(self):
        self.write({'state': 'reviewed'})

    def action_respond(self):
        return {
            'name': _('Respond to Feedback'),
            'type': 'ir.actions.act_window',
            'res_model': 'hotel.feedback.response.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_feedback_id': self.id}
        }

    def action_resolve(self):
        self.write({'state': 'resolved'})


class HotelFeedbackTag(models.Model):
    _name = 'hotel.feedback.tag'
    _description = 'Feedback Tag/Category'

    name = fields.Char('Tag Name', required=True, translate=True)
    color = fields.Integer('Color')
    active = fields.Boolean('Active', default=True)


class HotelGuestSurvey(models.Model):
    _name = 'hotel.guest.survey'
    _description = 'Guest Satisfaction Survey'
    _order = 'survey_date desc'

    name = fields.Char('Survey Reference', required=True, readonly=True, copy=False, default='New')

    # Guest Information
    guest_id = fields.Many2one('hotel.guest', string='Guest', required=True)
    booking_id = fields.Many2one('hotel.booking', string='Booking')

    survey_date = fields.Date('Survey Date', required=True, default=fields.Date.today)
    survey_type = fields.Selection([
        ('check_out', 'Check-out Survey'),
        ('mid_stay', 'Mid-stay Survey'),
        ('post_stay', 'Post-stay Survey'),
        ('event', 'Event Survey'),
        ('restaurant', 'Restaurant Survey'),
        ('spa', 'Spa Survey'),
    ], string='Survey Type', required=True)

    # NPS Score (Net Promoter Score)
    nps_score = fields.Selection([
        ('0', '0'), ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'),
        ('5', '5'), ('6', '6'), ('7', '7'), ('8', '8'), ('9', '9'), ('10', '10'),
    ], string='How likely are you to recommend us? (0-10)')

    nps_category = fields.Selection([
        ('detractor', 'Detractor (0-6)'),
        ('passive', 'Passive (7-8)'),
        ('promoter', 'Promoter (9-10)'),
    ], string='NPS Category', compute='_compute_nps_category', store=True)

    # Satisfaction Questions (Yes/No)
    expectations_met = fields.Boolean('Were your expectations met?')
    issue_resolved = fields.Boolean('Were all issues resolved promptly?')
    would_return = fields.Boolean('Would you stay with us again?')

    # Open-ended Feedback
    best_experience = fields.Text('What was the best part of your experience?')
    worst_experience = fields.Text('What disappointed you?')
    suggestions = fields.Text('How can we improve?')

    state = fields.Selection([
        ('draft', 'Draft'),
        ('completed', 'Completed'),
    ], string='Status', default='draft', required=True)

    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('nps_score')
    def _compute_nps_category(self):
        for survey in self:
            if survey.nps_score:
                score = int(survey.nps_score)
                if score <= 6:
                    survey.nps_category = 'detractor'
                elif score <= 8:
                    survey.nps_category = 'passive'
                else:
                    survey.nps_category = 'promoter'
            else:
                survey.nps_category = False

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('hotel.guest.survey') or 'New'
        return super().create(vals)


class HotelIncident(models.Model):
    _name = 'hotel.incident'
    _description = 'Hotel Incident Report'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'incident_date desc, priority desc'

    name = fields.Char('Incident Number', required=True, readonly=True, copy=False, default='New')

    # Incident Details
    incident_date = fields.Datetime('Incident Date/Time', required=True, default=fields.Datetime.now, tracking=True)
    incident_type = fields.Selection([
        ('safety', 'Safety Issue'),
        ('security', 'Security Incident'),
        ('medical', 'Medical Emergency'),
        ('damage', 'Property Damage'),
        ('theft', 'Theft'),
        ('complaint', 'Guest Complaint'),
        ('accident', 'Accident'),
        ('fire', 'Fire'),
        ('natural', 'Natural Disaster'),
        ('other', 'Other'),
    ], string='Incident Type', required=True, tracking=True)

    severity = fields.Selection([
        ('minor', 'Minor'),
        ('moderate', 'Moderate'),
        ('serious', 'Serious'),
        ('critical', 'Critical'),
    ], string='Severity', required=True, default='minor', tracking=True)

    priority = fields.Selection([
        ('0', 'Low'),
        ('1', 'Normal'),
        ('2', 'High'),
        ('3', 'Urgent'),
    ], string='Priority', default='1', tracking=True)

    # Location
    location = fields.Char('Location', required=True)
    room_id = fields.Many2one('hotel.room', string='Room')
    venue_id = fields.Many2one('hotel.event.venue', string='Event Venue')
    restaurant_id = fields.Many2one('hotel.restaurant', string='Restaurant')

    # People Involved
    guest_id = fields.Many2one('hotel.guest', string='Guest Involved')
    staff_id = fields.Many2one('hr.employee', string='Staff Involved')
    witness_ids = fields.Many2many('hr.employee', string='Witnesses')

    # Description
    description = fields.Text('Incident Description', required=True)
    cause = fields.Text('Cause/Root Cause')
    injuries = fields.Text('Injuries/Damages')

    # Response
    action_taken = fields.Text('Immediate Action Taken', required=True)
    preventive_measures = fields.Text('Preventive Measures')

    # Status
    state = fields.Selection([
        ('reported', 'Reported'),
        ('investigating', 'Under Investigation'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ], string='Status', default='reported', required=True, tracking=True)

    # Reporting
    reported_by_id = fields.Many2one('res.users', string='Reported By', default=lambda self: self.env.user, readonly=True)
    investigated_by_id = fields.Many2one('hr.employee', string='Investigated By')

    # Authorities
    police_notified = fields.Boolean('Police Notified')
    insurance_claim = fields.Boolean('Insurance Claim Filed')
    insurance_reference = fields.Char('Insurance Claim Reference')

    # Attachments
    photo_ids = fields.Many2many('ir.attachment', string='Photos/Documents')

    resolution_date = fields.Date('Resolution Date')
    notes = fields.Text('Additional Notes')
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('hotel.incident') or 'New'
        return super().create(vals)

    def action_investigate(self):
        self.write({'state': 'investigating'})

    def action_resolve(self):
        self.write({
            'state': 'resolved',
            'resolution_date': fields.Date.today()
        })

    def action_close(self):
        self.write({'state': 'closed'})
