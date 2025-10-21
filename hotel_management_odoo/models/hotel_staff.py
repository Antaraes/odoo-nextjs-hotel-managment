# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class HotelDepartment(models.Model):
    _name = 'hotel.department'
    _description = 'Hotel Department'
    _order = 'sequence, name'

    name = fields.Char('Department Name', required=True, translate=True)
    code = fields.Char('Code', required=True)
    sequence = fields.Integer('Sequence', default=10)

    department_type = fields.Selection([
        ('front_office', 'Front Office'),
        ('housekeeping', 'Housekeeping'),
        ('food_beverage', 'Food & Beverage'),
        ('kitchen', 'Kitchen'),
        ('spa', 'Spa & Wellness'),
        ('concierge', 'Concierge'),
        ('maintenance', 'Maintenance'),
        ('security', 'Security'),
        ('management', 'Management'),
        ('hr', 'Human Resources'),
        ('finance', 'Finance'),
        ('sales', 'Sales & Marketing'),
        ('events', 'Events & Conferences'),
    ], string='Type', required=True)

    manager_id = fields.Many2one('hr.employee', string='Department Manager')
    parent_id = fields.Many2one('hotel.department', string='Parent Department')
    child_ids = fields.One2many('hotel.department', 'parent_id', string='Sub-Departments')

    employee_count = fields.Integer('Employee Count', compute='_compute_employee_count')

    description = fields.Text('Description')
    active = fields.Boolean('Active', default=True)
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('manager_id')
    def _compute_employee_count(self):
        for dept in self:
            dept.employee_count = self.env['hr.employee'].search_count([
                ('department_id.name', '=', dept.name)
            ])


class HotelStaffShift(models.Model):
    _name = 'hotel.staff.shift'
    _description = 'Staff Shift Definition'
    _order = 'start_time'

    name = fields.Char('Shift Name', required=True, translate=True)
    code = fields.Char('Code', required=True)

    shift_type = fields.Selection([
        ('morning', 'Morning Shift'),
        ('afternoon', 'Afternoon Shift'),
        ('evening', 'Evening Shift'),
        ('night', 'Night Shift'),
        ('full_day', 'Full Day'),
        ('split', 'Split Shift'),
    ], string='Type', required=True)

    start_time = fields.Float('Start Time', required=True)
    end_time = fields.Float('End Time', required=True)
    duration = fields.Float('Duration (hours)', compute='_compute_duration', store=True)

    # Break times
    break_duration = fields.Float('Break Duration (hours)', default=0.5)

    color = fields.Integer('Color', default=1)
    active = fields.Boolean('Active', default=True)
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('start_time', 'end_time')
    def _compute_duration(self):
        for shift in self:
            if shift.end_time >= shift.start_time:
                shift.duration = shift.end_time - shift.start_time
            else:
                # Night shift spanning midnight
                shift.duration = (24 - shift.start_time) + shift.end_time


class HotelStaffSchedule(models.Model):
    _name = 'hotel.staff.schedule'
    _description = 'Staff Shift Schedule'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'schedule_date desc, shift_id'

    name = fields.Char('Schedule Reference', compute='_compute_name', store=True)

    employee_id = fields.Many2one('hr.employee', string='Employee', required=True, tracking=True)
    department_id = fields.Many2one('hotel.department', string='Department',
                                     related='employee_id.department_id', store=True)
    job_id = fields.Many2one('hr.job', string='Job Position',
                             related='employee_id.job_id', store=True)

    schedule_date = fields.Date('Date', required=True, default=fields.Date.today, tracking=True)
    shift_id = fields.Many2one('hotel.staff.shift', string='Shift', required=True, tracking=True)

    # Actual Times (for tracking)
    actual_start_time = fields.Datetime('Actual Start')
    actual_end_time = fields.Datetime('Actual End')
    actual_duration = fields.Float('Actual Duration (hours)', compute='_compute_actual_duration', store=True)

    # Status
    state = fields.Selection([
        ('scheduled', 'Scheduled'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('absent', 'Absent'),
        ('late', 'Late'),
    ], string='Status', default='scheduled', required=True, tracking=True)

    # Assignment
    assigned_area = fields.Char('Assigned Area/Station')
    supervisor_id = fields.Many2one('hr.employee', string='Supervisor')

    notes = fields.Text('Notes')
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('employee_id', 'schedule_date', 'shift_id')
    def _compute_name(self):
        for schedule in self:
            if schedule.employee_id and schedule.schedule_date and schedule.shift_id:
                schedule.name = f"{schedule.employee_id.name} - {schedule.schedule_date} - {schedule.shift_id.name}"
            else:
                schedule.name = 'New Schedule'

    @api.depends('actual_start_time', 'actual_end_time')
    def _compute_actual_duration(self):
        for schedule in self:
            if schedule.actual_start_time and schedule.actual_end_time:
                delta = schedule.actual_end_time - schedule.actual_start_time
                schedule.actual_duration = delta.total_seconds() / 3600
            else:
                schedule.actual_duration = 0.0

    @api.constrains('employee_id', 'schedule_date', 'shift_id')
    def _check_double_booking(self):
        for schedule in self:
            overlapping = self.search([
                ('id', '!=', schedule.id),
                ('employee_id', '=', schedule.employee_id.id),
                ('schedule_date', '=', schedule.schedule_date),
                ('state', 'not in', ['absent']),
            ])
            if overlapping:
                raise ValidationError(_(
                    'Employee %s is already scheduled for %s!'
                ) % (schedule.employee_id.name, schedule.schedule_date))

    def action_clock_in(self):
        self.write({
            'actual_start_time': fields.Datetime.now(),
            'state': 'in_progress'
        })

    def action_clock_out(self):
        self.write({
            'actual_end_time': fields.Datetime.now(),
            'state': 'completed'
        })


class HotelStaffAttendance(models.Model):
    _name = 'hotel.staff.attendance'
    _description = 'Staff Attendance Record'
    _order = 'check_in desc'

    employee_id = fields.Many2one('hr.employee', string='Employee', required=True, ondelete='cascade')
    check_in = fields.Datetime('Check In', required=True, default=fields.Datetime.now)
    check_out = fields.Datetime('Check Out')

    worked_hours = fields.Float('Worked Hours', compute='_compute_worked_hours', store=True)

    schedule_id = fields.Many2one('hotel.staff.schedule', string='Scheduled Shift')

    notes = fields.Text('Notes')
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('check_in', 'check_out')
    def _compute_worked_hours(self):
        for attendance in self:
            if attendance.check_in and attendance.check_out:
                delta = attendance.check_out - attendance.check_in
                attendance.worked_hours = delta.total_seconds() / 3600
            else:
                attendance.worked_hours = 0.0


class HotelStaffPerformance(models.Model):
    _name = 'hotel.staff.performance'
    _description = 'Staff Performance Review'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'review_date desc'

    name = fields.Char('Review Reference', compute='_compute_name', store=True)

    employee_id = fields.Many2one('hr.employee', string='Employee', required=True, tracking=True)
    reviewer_id = fields.Many2one('hr.employee', string='Reviewer', required=True)

    review_date = fields.Date('Review Date', required=True, default=fields.Date.today)
    review_period_start = fields.Date('Period Start', required=True)
    review_period_end = fields.Date('Period End', required=True)

    # Ratings (1-5 scale)
    punctuality_rating = fields.Selection([
        ('1', 'Poor'),
        ('2', 'Below Average'),
        ('3', 'Average'),
        ('4', 'Good'),
        ('5', 'Excellent'),
    ], string='Punctuality')

    quality_of_work_rating = fields.Selection([
        ('1', 'Poor'),
        ('2', 'Below Average'),
        ('3', 'Average'),
        ('4', 'Good'),
        ('5', 'Excellent'),
    ], string='Quality of Work')

    customer_service_rating = fields.Selection([
        ('1', 'Poor'),
        ('2', 'Below Average'),
        ('3', 'Average'),
        ('4', 'Good'),
        ('5', 'Excellent'),
    ], string='Customer Service')

    teamwork_rating = fields.Selection([
        ('1', 'Poor'),
        ('2', 'Below Average'),
        ('3', 'Average'),
        ('4', 'Good'),
        ('5', 'Excellent'),
    ], string='Teamwork')

    initiative_rating = fields.Selection([
        ('1', 'Poor'),
        ('2', 'Below Average'),
        ('3', 'Average'),
        ('4', 'Good'),
        ('5', 'Excellent'),
    ], string='Initiative')

    overall_rating = fields.Float('Overall Rating', compute='_compute_overall_rating', store=True)

    # Feedback
    strengths = fields.Text('Strengths')
    areas_for_improvement = fields.Text('Areas for Improvement')
    goals = fields.Text('Goals for Next Period')
    comments = fields.Text('Additional Comments')

    # Employee Feedback
    employee_comments = fields.Text('Employee Comments')
    employee_acknowledged = fields.Boolean('Acknowledged by Employee')
    acknowledgement_date = fields.Date('Acknowledgement Date')

    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('acknowledged', 'Acknowledged'),
    ], string='Status', default='draft', tracking=True)

    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('employee_id', 'review_date')
    def _compute_name(self):
        for review in self:
            if review.employee_id and review.review_date:
                review.name = f"Review - {review.employee_id.name} - {review.review_date}"
            else:
                review.name = 'New Review'

    @api.depends('punctuality_rating', 'quality_of_work_rating', 'customer_service_rating',
                 'teamwork_rating', 'initiative_rating')
    def _compute_overall_rating(self):
        for review in self:
            ratings = [
                int(review.punctuality_rating) if review.punctuality_rating else 0,
                int(review.quality_of_work_rating) if review.quality_of_work_rating else 0,
                int(review.customer_service_rating) if review.customer_service_rating else 0,
                int(review.teamwork_rating) if review.teamwork_rating else 0,
                int(review.initiative_rating) if review.initiative_rating else 0,
            ]
            valid_ratings = [r for r in ratings if r > 0]
            review.overall_rating = sum(valid_ratings) / len(valid_ratings) if valid_ratings else 0.0
