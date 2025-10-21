# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class HotelHousekeeping(models.Model):
    _name = 'hotel.housekeeping'
    _description = 'Hotel Housekeeping Tasks'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'priority desc, scheduled_date, id'

    name = fields.Char('Task Reference', required=True, readonly=True, copy=False, default='New')
    room_id = fields.Many2one('hotel.room', string='Room', required=True, tracking=True)

    task_type = fields.Selection([
        ('cleaning', 'Room Cleaning'),
        ('inspection', 'Room Inspection'),
        ('maintenance', 'Maintenance'),
        ('turndown', 'Turndown Service'),
        ('deep_clean', 'Deep Cleaning')
    ], string='Task Type', required=True, default='cleaning', tracking=True)

    scheduled_date = fields.Date('Scheduled Date', default=fields.Date.today, required=True)
    scheduled_time = fields.Float('Scheduled Time', help='Time in hours (e.g., 14.5 for 2:30 PM)')

    assigned_to = fields.Many2one('hr.employee', string='Assigned To', tracking=True)

    priority = fields.Selection([
        ('0', 'Low'),
        ('1', 'Normal'),
        ('2', 'High'),
        ('3', 'Urgent')
    ], string='Priority', default='1')

    state = fields.Selection([
        ('todo', 'To Do'),
        ('in_progress', 'In Progress'),
        ('done', 'Done'),
        ('cancelled', 'Cancelled')
    ], string='Status', default='todo', required=True, tracking=True)

    start_time = fields.Datetime('Start Time')
    end_time = fields.Datetime('End Time')
    duration = fields.Float('Duration (Hours)', compute='_compute_duration', store=True)

    notes = fields.Text('Notes')
    description = fields.Text('Description')

    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('start_time', 'end_time')
    def _compute_duration(self):
        for task in self:
            if task.start_time and task.end_time:
                delta = task.end_time - task.start_time
                task.duration = delta.total_seconds() / 3600.0  # Convert to hours
            else:
                task.duration = 0.0

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to set housekeeping task sequence"""
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('hotel.housekeeping') or 'New'
        return super().create(vals_list)

    def action_start(self):
        """Start the housekeeping task"""
        for task in self:
            task.write({
                'state': 'in_progress',
                'start_time': fields.Datetime.now()
            })
            if task.room_id:
                task.room_id.write({'status': 'cleaning'})

    def action_done(self):
        """Mark task as done"""
        for task in self:
            task.write({
                'state': 'done',
                'end_time': fields.Datetime.now()
            })
            if task.room_id and task.task_type == 'cleaning':
                task.room_id.write({
                    'status': 'available',
                    'cleaning_status': 'clean'
                })
            elif task.room_id and task.task_type == 'inspection':
                task.room_id.write({'cleaning_status': 'inspected'})

    def action_cancel(self):
        """Cancel the task"""
        self.write({'state': 'cancelled'})

    @api.model
    def auto_create_daily_tasks(self):
        """Cron job to auto-create cleaning tasks for dirty rooms"""
        dirty_rooms = self.env['hotel.room'].search([
            ('cleaning_status', '=', 'dirty'),
            ('status', 'in', ['available', 'cleaning'])
        ])

        for room in dirty_rooms:
            # Check if task already exists for today
            existing = self.search([
                ('room_id', '=', room.id),
                ('scheduled_date', '=', fields.Date.today()),
                ('task_type', '=', 'cleaning'),
                ('state', 'not in', ['cancelled', 'done'])
            ])

            if not existing:
                self.create({
                    'room_id': room.id,
                    'task_type': 'cleaning',
                    'priority': '2',  # High priority for dirty rooms
                })

    # ==================== JSON-RPC API METHODS ====================

    @api.model
    def api_get_tasks(self, filters=None):
        """
        Get housekeeping tasks with optional filters
        Call from Next.js:
            odooCall('hotel.housekeeping', 'api_get_tasks', [], {
                state: 'todo',
                task_type: 'cleaning',
                scheduled_date: '2025-10-20'
            })
        """
        domain = []

        if filters:
            if filters.get('state'):
                domain.append(('state', '=', filters['state']))
            if filters.get('task_type'):
                domain.append(('task_type', '=', filters['task_type']))
            if filters.get('scheduled_date'):
                domain.append(('scheduled_date', '=', filters['scheduled_date']))
            if filters.get('room_id'):
                domain.append(('room_id', '=', filters['room_id']))
            if filters.get('assigned_to'):
                domain.append(('assigned_to', '=', filters['assigned_to']))

        tasks = self.search(domain, limit=filters.get('limit', 100) if filters else 100)

        return [{
            'id': task.id,
            'name': task.name,
            'room': {
                'id': task.room_id.id,
                'name': task.room_id.name,
                'room_number': task.room_id.room_number,
                'floor': task.room_id.floor,
                'status': task.room_id.status,
                'cleaning_status': task.room_id.cleaning_status,
            },
            'task_type': task.task_type,
            'state': task.state,
            'priority': task.priority,
            'scheduled_date': str(task.scheduled_date) if task.scheduled_date else None,
            'scheduled_time': task.scheduled_time,
            'assigned_to': {
                'id': task.assigned_to.id,
                'name': task.assigned_to.name,
            } if task.assigned_to else None,
            'start_time': task.start_time.isoformat() if task.start_time else None,
            'end_time': task.end_time.isoformat() if task.end_time else None,
            'duration': task.duration,
            'description': task.description,
            'notes': task.notes,
        } for task in tasks]

    @api.model
    def api_get_tasks_by_date(self, date=None):
        """
        Get all tasks for a specific date (defaults to today)
        Call from Next.js:
            odooCall('hotel.housekeeping', 'api_get_tasks_by_date', ['2025-10-20'])
        """
        if not date:
            date = fields.Date.today()

        return self.api_get_tasks({'scheduled_date': date})

    @api.model
    def api_get_tasks_by_room(self, room_id):
        """
        Get all tasks for a specific room
        Call from Next.js:
            odooCall('hotel.housekeeping', 'api_get_tasks_by_room', [5])
        """
        return self.api_get_tasks({'room_id': room_id})

    @api.model
    def api_start_task(self, task_id):
        """
        Start a housekeeping task
        Call from Next.js:
            odooCall('hotel.housekeeping', 'api_start_task', [123])
        """
        task = self.browse(task_id)
        if not task.exists():
            return {'success': False, 'error': 'Task not found'}

        task.action_start()

        return {
            'success': True,
            'task': {
                'id': task.id,
                'name': task.name,
                'state': task.state,
                'start_time': task.start_time.isoformat() if task.start_time else None,
                'room_status': task.room_id.status,
            }
        }

    @api.model
    def api_complete_task(self, task_id, notes=None):
        """
        Complete a housekeeping task
        Call from Next.js:
            odooCall('hotel.housekeeping', 'api_complete_task', [123], {
                notes: 'Room cleaned and inspected'
            })
        """
        task = self.browse(task_id)
        if not task.exists():
            return {'success': False, 'error': 'Task not found'}

        if notes:
            task.write({'notes': notes})

        task.action_done()

        return {
            'success': True,
            'task': {
                'id': task.id,
                'name': task.name,
                'state': task.state,
                'end_time': task.end_time.isoformat() if task.end_time else None,
                'duration': task.duration,
                'room_status': task.room_id.status,
                'room_cleaning_status': task.room_id.cleaning_status,
            }
        }

    @api.model
    def api_assign_task(self, task_id, employee_id):
        """
        Assign a task to an employee
        Call from Next.js:
            odooCall('hotel.housekeeping', 'api_assign_task', [123, 456])
        """
        task = self.browse(task_id)
        if not task.exists():
            return {'success': False, 'error': 'Task not found'}

        employee = self.env['hr.employee'].browse(employee_id)
        if not employee.exists():
            return {'success': False, 'error': 'Employee not found'}

        task.write({'assigned_to': employee_id})

        return {
            'success': True,
            'task': {
                'id': task.id,
                'name': task.name,
                'assigned_to': {
                    'id': employee.id,
                    'name': employee.name,
                }
            }
        }

    @api.model
    def api_get_pending_checkouts(self):
        """
        Get rooms with checkout today that need cleaning
        Call from Next.js:
            odooCall('hotel.housekeeping', 'api_get_pending_checkouts', [])
        """
        today = fields.Date.today()

        # Find bookings checking out today
        checkouts = self.env['hotel.booking'].search([
            ('check_out_date', '=', today),
            ('state', '=', 'checked_in')
        ])

        return [{
            'booking_id': booking.id,
            'booking_name': booking.name,
            'guest_name': booking.guest_id.name,
            'room': {
                'id': booking.room_id.id,
                'name': booking.room_id.name,
                'room_number': booking.room_id.room_number,
                'floor': booking.room_id.floor,
            },
            'check_out_date': str(booking.check_out_date),
        } for booking in checkouts]
