# -*- coding: utf-8 -*-
import logging
from odoo import models, fields, api, _
from datetime import datetime, timedelta
from collections import defaultdict

_logger = logging.getLogger(__name__)


class HotelReports(models.AbstractModel):
    _name = 'hotel.reports'
    _description = 'Hotel Reports Generator'

    # ==================== REVENUE REPORTS ====================

    @api.model
    def get_revenue_report(self, date_from=None, date_to=None, group_by='day'):
        """
        Generate comprehensive revenue report

        Args:
            date_from: Start date (default: 30 days ago)
            date_to: End date (default: today)
            group_by: 'day', 'week', 'month', 'year'

        Returns:
            dict with revenue data, breakdowns, and trends
        """
        if not date_from:
            date_from = (fields.Date.today() - timedelta(days=30))
        if not date_to:
            date_to = fields.Date.today()

        # Convert strings to date objects if needed
        if isinstance(date_from, str):
            date_from = fields.Date.from_string(date_from)
        if isinstance(date_to, str):
            date_to = fields.Date.from_string(date_to)

        # Get all invoices in date range
        invoices = self.env['account.move'].search([
            ('move_type', '=', 'out_invoice'),
            ('invoice_date', '>=', date_from),
            ('invoice_date', '<=', date_to),
        ])

        # Get all bookings in date range
        bookings = self.env['hotel.booking'].search([
            ('check_in_date', '>=', date_from),
            ('check_out_date', '<=', date_to),
            ('state', 'not in', ['cancelled']),
        ])

        # Calculate revenue metrics
        total_revenue = sum(inv.amount_total for inv in invoices)
        paid_revenue = sum(inv.amount_total for inv in invoices.filtered(lambda i: i.payment_state == 'paid'))
        pending_revenue = sum(inv.amount_total for inv in invoices.filtered(lambda i: i.payment_state in ['not_paid', 'partial']))

        # Room revenue breakdown
        room_revenue = sum(b.total_amount for b in bookings.filtered(lambda b: b.state == 'checked_out'))

        # Service revenue (from folios)
        service_revenue = 0
        folios = self.env['hotel.folio'].search([
            ('check_in_date', '>=', date_from),
            ('check_out_date', '<=', date_to),
        ])
        for folio in folios:
            service_revenue += folio.service_charges

        # Revenue by payment status
        payment_breakdown = {
            'paid': paid_revenue,
            'pending': pending_revenue,
            'total': total_revenue,
        }

        # Revenue by source
        revenue_by_source = {
            'rooms': room_revenue,
            'services': service_revenue,
            'total': room_revenue + service_revenue,
        }

        # Daily/Weekly/Monthly trends
        revenue_timeline = self._calculate_revenue_timeline(invoices, group_by, date_from, date_to)

        # Average metrics
        total_nights = sum(b.nights for b in bookings)
        avg_daily_rate = room_revenue / total_nights if total_nights > 0 else 0
        avg_booking_value = room_revenue / len(bookings) if bookings else 0

        # Top revenue generating room types
        room_type_revenue = defaultdict(float)
        for booking in bookings:
            if booking.room_type_id:
                room_type_revenue[booking.room_type_id.name] += booking.total_amount

        top_room_types = [
            {'name': name, 'revenue': revenue}
            for name, revenue in sorted(room_type_revenue.items(), key=lambda x: x[1], reverse=True)[:5]
        ]

        return {
            'date_from': str(date_from),
            'date_to': str(date_to),
            'summary': {
                'total_revenue': total_revenue,
                'paid_revenue': paid_revenue,
                'pending_revenue': pending_revenue,
                'room_revenue': room_revenue,
                'service_revenue': service_revenue,
            },
            'payment_breakdown': payment_breakdown,
            'revenue_by_source': revenue_by_source,
            'timeline': revenue_timeline,
            'metrics': {
                'total_bookings': len(bookings),
                'total_nights': total_nights,
                'avg_daily_rate': avg_daily_rate,
                'avg_booking_value': avg_booking_value,
            },
            'top_room_types': top_room_types,
        }

    def _calculate_revenue_timeline(self, invoices, group_by, date_from, date_to):
        """Calculate revenue timeline grouped by day/week/month"""
        timeline = []
        revenue_by_date = defaultdict(float)

        for invoice in invoices:
            if invoice.invoice_date:
                if group_by == 'day':
                    key = str(invoice.invoice_date)
                elif group_by == 'week':
                    # Get week start date
                    week_start = invoice.invoice_date - timedelta(days=invoice.invoice_date.weekday())
                    key = str(week_start)
                elif group_by == 'month':
                    key = invoice.invoice_date.strftime('%Y-%m')
                else:  # year
                    key = str(invoice.invoice_date.year)

                revenue_by_date[key] += invoice.amount_total

        # Sort and format
        for date_key in sorted(revenue_by_date.keys()):
            timeline.append({
                'date': date_key,
                'revenue': revenue_by_date[date_key],
            })

        return timeline

    # ==================== GUEST ANALYTICS ====================

    @api.model
    def get_guest_analytics(self, date_from=None, date_to=None):
        """
        Generate comprehensive guest analytics report

        Returns:
            dict with guest statistics, behaviors, and insights
        """
        if not date_from:
            date_from = (fields.Date.today() - timedelta(days=90))
        if not date_to:
            date_to = fields.Date.today()

        # Convert strings to date objects if needed
        if isinstance(date_from, str):
            date_from = fields.Date.from_string(date_from)
        if isinstance(date_to, str):
            date_to = fields.Date.from_string(date_to)

        # Get all guests
        all_guests = self.env['hotel.guest'].search([])

        # Get bookings in date range
        bookings = self.env['hotel.booking'].search([
            ('check_in_date', '>=', date_from),
            ('check_out_date', '<=', date_to),
        ])

        # Guest metrics
        total_guests = len(all_guests)
        new_guests = self.env['hotel.guest'].search_count([
            ('create_date', '>=', date_from),
            ('create_date', '<=', date_to),
        ])

        # Returning guests (guests with more than 1 booking)
        returning_guests = 0
        for guest in all_guests:
            guest_bookings = self.env['hotel.booking'].search_count([('guest_id', '=', guest.id)])
            if guest_bookings > 1:
                returning_guests += 1

        # Guest demographics
        guest_by_country = defaultdict(int)
        for guest in all_guests:
            country = guest.country_id.name if guest.country_id else 'Unknown'
            guest_by_country[country] += 1

        top_countries = [
            {'country': country, 'count': count}
            for country, count in sorted(guest_by_country.items(), key=lambda x: x[1], reverse=True)[:10]
        ]

        # Booking patterns
        bookings_by_guest = defaultdict(int)
        revenue_by_guest = defaultdict(float)

        for booking in bookings:
            if booking.guest_id:
                bookings_by_guest[booking.guest_id.id] += 1
                revenue_by_guest[booking.guest_id.id] += booking.total_amount

        # Top guests by revenue
        top_guests_by_revenue = []
        for guest_id, revenue in sorted(revenue_by_guest.items(), key=lambda x: x[1], reverse=True)[:10]:
            guest = self.env['hotel.guest'].browse(guest_id)
            top_guests_by_revenue.append({
                'id': guest.id,
                'name': guest.name,
                'email': guest.email,
                'total_revenue': revenue,
                'booking_count': bookings_by_guest[guest_id],
            })

        # Top guests by frequency
        top_guests_by_frequency = []
        for guest_id, count in sorted(bookings_by_guest.items(), key=lambda x: x[1], reverse=True)[:10]:
            guest = self.env['hotel.guest'].browse(guest_id)
            top_guests_by_frequency.append({
                'id': guest.id,
                'name': guest.name,
                'email': guest.email,
                'booking_count': count,
                'total_revenue': revenue_by_guest[guest_id],
            })

        # VIP guests
        vip_guests = self.env['hotel.guest'].search_count([('vip', '=', True)])

        # Average stay duration
        total_nights = sum(b.nights for b in bookings)
        avg_stay_duration = total_nights / len(bookings) if bookings else 0

        # Guest satisfaction (from feedback if available)
        feedbacks = self.env['hotel.guest.feedback'].search([
            ('create_date', '>=', date_from),
            ('create_date', '<=', date_to),
        ])

        avg_rating = sum(f.rating for f in feedbacks) / len(feedbacks) if feedbacks else 0
        total_feedback = len(feedbacks)

        # Booking lead time (days between booking creation and check-in)
        lead_times = []
        for booking in bookings:
            if booking.create_date and booking.check_in_date:
                create_date = booking.create_date.date()
                delta = (booking.check_in_date - create_date).days
                lead_times.append(delta)

        avg_lead_time = sum(lead_times) / len(lead_times) if lead_times else 0

        return {
            'date_from': str(date_from),
            'date_to': str(date_to),
            'summary': {
                'total_guests': total_guests,
                'new_guests': new_guests,
                'returning_guests': returning_guests,
                'vip_guests': vip_guests,
                'retention_rate': (returning_guests / total_guests * 100) if total_guests > 0 else 0,
            },
            'demographics': {
                'by_country': top_countries,
            },
            'top_guests': {
                'by_revenue': top_guests_by_revenue,
                'by_frequency': top_guests_by_frequency,
            },
            'behavior': {
                'avg_stay_duration': avg_stay_duration,
                'avg_lead_time': avg_lead_time,
                'total_bookings': len(bookings),
            },
            'satisfaction': {
                'avg_rating': avg_rating,
                'total_feedback': total_feedback,
            },
        }

    # ==================== OCCUPANCY REPORT ====================

    @api.model
    def get_occupancy_report(self, date_from=None, date_to=None):
        """Generate occupancy report"""
        if not date_from:
            date_from = fields.Date.today()
        if not date_to:
            date_to = date_from + timedelta(days=30)

        # Convert strings to date objects if needed
        if isinstance(date_from, str):
            date_from = fields.Date.from_string(date_from)
        if isinstance(date_to, str):
            date_to = fields.Date.from_string(date_to)

        total_rooms = self.env['hotel.room'].search_count([])

        # Calculate occupancy for each day
        occupancy_data = []
        current_date = date_from

        while current_date <= date_to:
            occupied_rooms = self.env['hotel.booking'].search_count([
                ('check_in_date', '<=', current_date),
                ('check_out_date', '>', current_date),
                ('state', 'in', ['confirmed', 'checked_in']),
            ])

            occupancy_rate = (occupied_rooms / total_rooms * 100) if total_rooms > 0 else 0

            occupancy_data.append({
                'date': str(current_date),
                'occupied_rooms': occupied_rooms,
                'total_rooms': total_rooms,
                'occupancy_rate': occupancy_rate,
            })

            current_date += timedelta(days=1)

        # Calculate average occupancy
        avg_occupancy = sum(d['occupancy_rate'] for d in occupancy_data) / len(occupancy_data) if occupancy_data else 0

        return {
            'date_from': str(date_from),
            'date_to': str(date_to),
            'total_rooms': total_rooms,
            'avg_occupancy_rate': avg_occupancy,
            'daily_occupancy': occupancy_data,
        }
