# -*- coding: utf-8 -*-
import json
import logging
from datetime import datetime, date
from odoo import http, fields
from odoo.http import request, Response

_logger = logging.getLogger(__name__)


def json_response(data, status=200):
    """Helper function to return JSON response"""
    return Response(
        json.dumps(data, default=str),
        content_type='application/json',
        status=status
    )


class HotelAPIController(http.Controller):
    """REST API for Hotel Management - Next.js Frontend Integration"""

    # ==================== ROOM ENDPOINTS ====================

    @http.route('/api/hotel/rooms', type='http', auth='public', methods=['GET'], csrf=False, cors='*')
    def get_rooms(self, **kwargs):
        """Get all rooms with filters"""
        try:
            domain = []

            if kwargs.get('status'):
                domain.append(('status', '=', kwargs.get('status')))
            if kwargs.get('room_type_id'):
                domain.append(('room_type_id', '=', int(kwargs.get('room_type_id'))))
            if kwargs.get('floor'):
                domain.append(('floor', '=', int(kwargs.get('floor'))))

            rooms = request.env['hotel.room'].sudo().search(domain)

            data = []
            for room in rooms:
                data.append({
                    'id': room.id,
                    'name': room.name,
                    'room_number': room.room_number,
                    'floor': room.floor,
                    'status': room.status,
                    'cleaning_status': room.cleaning_status,
                    'room_type': {
                        'id': room.room_type_id.id,
                        'name': room.room_type_id.name,
                        'capacity': room.room_type_id.capacity,
                        'price': room.room_type_id.list_price,
                    },
                    'amenities': [{'id': a.id, 'name': a.name, 'icon': a.icon} for a in room.all_amenity_ids],
                    'current_guest': room.current_guest_id.name if room.current_guest_id else None,
                })

            return json_response({'success': True, 'data': data, 'count': len(data)})

        except Exception as e:
            _logger.error(f"Error in get_rooms: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/rooms/<int:room_id>', type='http', auth='public', methods=['GET'], csrf=False, cors='*')
    def get_room(self, room_id, **kwargs):
        """Get single room details"""
        try:
            room = request.env['hotel.room'].sudo().browse(room_id)
            if not room.exists():
                return json_response({'success': False, 'error': 'Room not found'}, status=404)

            data = {
                'id': room.id,
                'name': room.name,
                'room_number': room.room_number,
                'floor': room.floor,
                'status': room.status,
                'cleaning_status': room.cleaning_status,
                'max_capacity': room.max_capacity,
                'description': room.description,
                'room_type': {
                    'id': room.room_type_id.id,
                    'name': room.room_type_id.name,
                    'code': room.room_type_id.code,
                    'capacity': room.room_type_id.capacity,
                    'list_price': room.room_type_id.list_price,
                    'extra_bed_price': room.room_type_id.extra_bed_price,
                    'description': room.room_type_id.description,
                },
                'amenities': [{'id': a.id, 'name': a.name, 'icon': a.icon, 'description': a.description} for a in room.all_amenity_ids],
                'current_booking': {
                    'id': room.current_booking_id.id,
                    'guest_name': room.current_booking_id.guest_id.name,
                    'check_in': str(room.current_booking_id.check_in_date),
                    'check_out': str(room.current_booking_id.check_out_date),
                } if room.current_booking_id else None,
            }

            return json_response({'success': True, 'data': data})

        except Exception as e:
            _logger.error(f"Error in get_room: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/rooms', type='http', auth='public', methods=['POST', 'OPTIONS'], csrf=False, cors='*')
    def create_room(self, **kwargs):
        """Create new room"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            data = json.loads(request.httprequest.data.decode('utf-8') if isinstance(request.httprequest.data, bytes) else request.httprequest.data)

            # Validate required fields
            if not data.get('name'):
                return json_response({'success': False, 'error': 'Room name is required'}, status=400)
            if not data.get('room_number'):
                return json_response({'success': False, 'error': 'Room number is required'}, status=400)
            if not data.get('room_type_id'):
                return json_response({'success': False, 'error': 'Room type is required'}, status=400)

            # Create room
            room_vals = {
                'name': data['name'],
                'room_number': data['room_number'],
                'floor': data.get('floor', 1),
                'room_type_id': data['room_type_id'],
                'max_capacity': data.get('max_capacity', 2),
                'description': data.get('description', ''),
            }

            room = request.env['hotel.room'].sudo().create(room_vals)

            return json_response({
                'success': True,
                'data': {
                    'id': room.id,
                    'name': room.name,
                    'room_number': room.room_number,
                    'floor': room.floor,
                    'status': room.status,
                },
                'message': 'Room created successfully'
            })

        except Exception as e:
            _logger.error(f"Error in create_room: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/rooms/available', type='http', auth='public', methods=['POST', 'OPTIONS'], csrf=False, cors='*')
    def get_available_rooms(self, **kwargs):
        """Get available rooms for date range"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            data = json.loads(request.httprequest.data.decode('utf-8') if isinstance(request.httprequest.data, bytes) else request.httprequest.data)
            check_in = data.get('check_in_date')
            check_out = data.get('check_out_date')
            room_type_id = data.get('room_type_id')

            if not check_in or not check_out:
                return json_response({'success': False, 'error': 'Missing check_in_date or check_out_date'}, status=400)

            # Get all rooms
            domain = [('active', '=', True)]
            if room_type_id:
                domain.append(('room_type_id', '=', room_type_id))

            all_rooms = request.env['hotel.room'].sudo().search(domain)

            # Find booked rooms for this period
            booked_rooms = request.env['hotel.booking'].sudo().search([
                ('state', 'not in', ['cancelled', 'checked_out']),
                ('check_in_date', '<', check_out),
                ('check_out_date', '>', check_in)
            ]).mapped('room_id')

            # Available rooms = all rooms - booked rooms
            available_rooms = all_rooms - booked_rooms

            data = []
            for room in available_rooms:
                data.append({
                    'id': room.id,
                    'name': room.name,
                    'room_number': room.room_number,
                    'floor': room.floor,
                    'room_type': {
                        'id': room.room_type_id.id,
                        'name': room.room_type_id.name,
                        'capacity': room.room_type_id.capacity,
                        'price': room.room_type_id.list_price,
                        'extra_bed_price': room.room_type_id.extra_bed_price,
                    },
                    'amenities': [{'id': a.id, 'name': a.name, 'icon': a.icon} for a in room.all_amenity_ids],
                })

            return json_response({'success': True, 'data': data, 'count': len(data)})

        except Exception as e:
            _logger.error(f"Error in get_available_rooms: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    # ==================== ROOM TYPE ENDPOINTS ====================

    @http.route('/api/hotel/room-types', type='http', auth='public', methods=['GET'], csrf=False, cors='*')
    def get_room_types(self, **kwargs):
        """Get all room types"""
        try:
            room_types = request.env['hotel.room.type'].sudo().search([('active', '=', True)])

            data = []
            for rt in room_types:
                data.append({
                    'id': rt.id,
                    'name': rt.name,
                    'code': rt.code,
                    'capacity': rt.capacity,
                    'list_price': rt.list_price,
                    'extra_bed_price': rt.extra_bed_price,
                    'description': rt.description,
                    'room_count': rt.room_count,
                    'available_room_count': rt.available_room_count,
                    'amenities': [{'id': a.id, 'name': a.name, 'icon': a.icon} for a in rt.amenity_ids],
                })

            return json_response({'success': True, 'data': data, 'count': len(data)})

        except Exception as e:
            _logger.error(f"Error in get_room_types: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/room-types', type='http', auth='public', methods=['POST', 'OPTIONS'], csrf=False, cors='*')
    def create_room_type(self, **kwargs):
        """Create new room type"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            data = json.loads(request.httprequest.data.decode('utf-8') if isinstance(request.httprequest.data, bytes) else request.httprequest.data)

            # Validate required fields
            if not data.get('name'):
                return json_response({'success': False, 'error': 'Room type name is required'}, status=400)
            if not data.get('code'):
                return json_response({'success': False, 'error': 'Room type code is required'}, status=400)

            # Create room type
            room_type_vals = {
                'name': data['name'],
                'code': data['code'],
                'capacity': data.get('capacity', 2),
                'list_price': data.get('list_price', 0),
                'extra_bed_price': data.get('extra_bed_price', 0),
                'description': data.get('description', ''),
            }

            room_type = request.env['hotel.room.type'].sudo().create(room_type_vals)

            return json_response({
                'success': True,
                'data': {
                    'id': room_type.id,
                    'name': room_type.name,
                    'code': room_type.code,
                    'list_price': room_type.list_price,
                },
                'message': 'Room type created successfully'
            })

        except Exception as e:
            _logger.error(f"Error in create_room_type: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/room-types/<int:room_type_id>', type='http', auth='public', methods=['GET'], csrf=False, cors='*')
    def get_room_type(self, room_type_id, **kwargs):
        """Get single room type details"""
        try:
            room_type = request.env['hotel.room.type'].sudo().browse(room_type_id)
            if not room_type.exists():
                return json_response({'success': False, 'error': 'Room type not found'}, status=404)

            data = {
                'id': room_type.id,
                'name': room_type.name,
                'code': room_type.code,
                'capacity': room_type.capacity,
                'list_price': room_type.list_price,
                'extra_bed_price': room_type.extra_bed_price,
                'description': room_type.description,
                'room_count': room_type.room_count,
                'available_room_count': room_type.available_room_count,
                'amenities': [{'id': a.id, 'name': a.name, 'icon': a.icon, 'description': a.description} for a in room_type.amenity_ids],
            }

            return json_response({'success': True, 'data': data})

        except Exception as e:
            _logger.error(f"Error in get_room_type: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    # ==================== BOOKING ENDPOINTS ====================

    @http.route('/api/hotel/bookings', type='http', auth='public', methods=['GET'], csrf=False, cors='*')
    def get_bookings(self, **kwargs):
        """Get all bookings with filters"""
        try:
            domain = []

            if kwargs.get('state'):
                domain.append(('state', '=', kwargs.get('state')))
            if kwargs.get('guest_id'):
                domain.append(('guest_id=', '=', int(kwargs.get('guest_id'))))
            if kwargs.get('room_id'):
                domain.append(('room_id', '=', int(kwargs.get('room_id'))))

            bookings = request.env['hotel.booking'].sudo().search(domain, limit=100, order='check_in_date desc')

            data = []
            for booking in bookings:
                data.append({
                    'id': booking.id,
                    'name': booking.name,
                    'guest': {
                        'id': booking.guest_id.id,
                        'name': booking.guest_id.name,
                        'email': booking.guest_id.email,
                        'phone': booking.guest_id.phone,
                    },
                    'room': {
                        'id': booking.room_id.id,
                        'name': booking.room_id.name,
                        'room_number': booking.room_id.room_number,
                    },
                    'check_in_date': str(booking.check_in_date),
                    'check_out_date': str(booking.check_out_date),
                    'nights': booking.nights,
                    'adults': booking.adults,
                    'children': booking.children,
                    'total_amount': booking.total_amount,
                    'state': booking.state,
                    'payment_status': booking.payment_status,
                })

            return json_response({'success': True, 'data': data, 'count': len(data)})

        except Exception as e:
            _logger.error(f"Error in get_bookings: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/bookings/<int:booking_id>', type='http', auth='public', methods=['GET'], csrf=False, cors='*')
    def get_booking(self, booking_id, **kwargs):
        """Get single booking details"""
        try:
            booking = request.env['hotel.booking'].sudo().browse(booking_id)
            if not booking.exists():
                return json_response({'success': False, 'error': 'Booking not found'}, status=404)

            data = {
                'id': booking.id,
                'name': booking.name,
                'guest': {
                    'id': booking.guest_id.id,
                    'name': booking.guest_id.name,
                    'email': booking.guest_id.email,
                    'phone': booking.guest_id.phone,
                    'mobile': booking.guest_id.mobile,
                },
                'room': {
                    'id': booking.room_id.id,
                    'name': booking.room_id.name,
                    'room_number': booking.room_id.room_number,
                    'room_type': booking.room_type_id.name,
                },
                'check_in_date': str(booking.check_in_date),
                'check_out_date': str(booking.check_out_date),
                'nights': booking.nights,
                'adults': booking.adults,
                'children': booking.children,
                'extra_beds': booking.extra_beds,
                'room_rate': booking.room_rate,
                'total_amount': booking.total_amount,
                'state': booking.state,
                'payment_status': booking.payment_status,
                'special_requests': booking.special_requests,
                'actual_check_in': str(booking.actual_check_in) if booking.actual_check_in else None,
                'actual_check_out': str(booking.actual_check_out) if booking.actual_check_out else None,
            }

            return json_response({'success': True, 'data': data})

        except Exception as e:
            _logger.error(f"Error in get_booking: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/bookings', type='http', auth='public', methods=['POST', 'OPTIONS'], csrf=False, cors='*')
    def create_booking(self, **kwargs):
        """Create new booking"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            # Parse JSON data
            raw_data = request.httprequest.data
            if isinstance(raw_data, bytes):
                raw_data = raw_data.decode('utf-8')

            data = json.loads(raw_data)

            # Log received data for debugging
            _logger.info(f"Received booking data: {data}, type: {type(data)}")

            # If data is a list, take the first element
            if isinstance(data, list):
                if len(data) == 0:
                    return json_response({'success': False, 'error': 'Empty data received'}, status=400)
                data = data[0]

            # Validate required fields
            required_fields = ['guest_id', 'room_id', 'check_in_date', 'check_out_date', 'adults']
            for field in required_fields:
                if field not in data:
                    return json_response({'success': False, 'error': f'Missing required field: {field}'}, status=400)

            # Create booking
            booking_vals = {
                'guest_id': data['guest_id'],
                'room_id': data['room_id'],
                'check_in_date': data['check_in_date'],
                'check_out_date': data['check_out_date'],
                'adults': data.get('adults', 1),
                'children': data.get('children', 0),
                'extra_beds': data.get('extra_beds', 0),
                'room_rate': data.get('room_rate', 0),
                'special_requests': data.get('special_requests', ''),
            }

            booking = request.env['hotel.booking'].sudo().create(booking_vals)

            # Auto-confirm if requested
            if data.get('auto_confirm'):
                booking.action_confirm()

            return json_response({
                'success': True,
                'data': {
                    'id': booking.id,
                    'name': booking.name,
                    'state': booking.state,
                    'total_amount': booking.total_amount,
                },
                'message': 'Booking created successfully'
            })

        except Exception as e:
            import traceback
            _logger.error(f"Error in create_booking: {str(e)}")
            _logger.error(f"Full traceback: {traceback.format_exc()}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/bookings/<int:booking_id>/confirm', type='http', auth='public', methods=['POST', 'OPTIONS'], csrf=False, cors='*')
    def confirm_booking(self, booking_id, **kwargs):
        """Confirm booking"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            booking = request.env['hotel.booking'].sudo().browse(booking_id)
            if not booking.exists():
                return json_response({'success': False, 'error': 'Booking not found'}, status=404)

            booking.action_confirm()
            return json_response({'success': True, 'message': 'Booking confirmed', 'data': {'state': booking.state}})

        except Exception as e:
            _logger.error(f"Error in confirm_booking: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/bookings/<int:booking_id>/checkin', type='http', auth='public', methods=['POST', 'OPTIONS'], csrf=False, cors='*')
    def checkin_booking(self, booking_id, **kwargs):
        """Check-in booking"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            booking = request.env['hotel.booking'].sudo().browse(booking_id)
            if not booking.exists():
                return json_response({'success': False, 'error': 'Booking not found'}, status=404)

            booking.action_check_in()
            return json_response({'success': True, 'message': 'Guest checked in', 'data': {'state': booking.state}})

        except Exception as e:
            _logger.error(f"Error in checkin_booking: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/bookings/<int:booking_id>/checkout', type='http', auth='public', methods=['POST', 'OPTIONS'], csrf=False, cors='*')
    def checkout_booking(self, booking_id, **kwargs):
        """Check-out booking"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            booking = request.env['hotel.booking'].sudo().browse(booking_id)
            if not booking.exists():
                return json_response({'success': False, 'error': 'Booking not found'}, status=404)

            booking.action_check_out()
            return json_response({'success': True, 'message': 'Guest checked out', 'data': {'state': booking.state}})

        except Exception as e:
            _logger.error(f"Error in checkout_booking: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/bookings/<int:booking_id>/cancel', type='http', auth='public', methods=['POST', 'OPTIONS'], csrf=False, cors='*')
    def cancel_booking(self, booking_id, **kwargs):
        """Cancel booking"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            booking = request.env['hotel.booking'].sudo().browse(booking_id)
            if not booking.exists():
                return json_response({'success': False, 'error': 'Booking not found'}, status=404)

            booking.action_cancel()
            return json_response({'success': True, 'message': 'Booking cancelled', 'data': {'state': booking.state}})

        except Exception as e:
            _logger.error(f"Error in cancel_booking: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    # ==================== GUEST ENDPOINTS ====================

    @http.route('/api/hotel/guests', type='http', auth='public', methods=['GET'], csrf=False, cors='*')
    def get_guests(self, **kwargs):
        """Get all guests"""
        try:
            guests = request.env['hotel.guest'].sudo().search([], limit=100, order='name')

            data = []
            for guest in guests:
                data.append({
                    'id': guest.id,
                    'name': guest.name,
                    'email': guest.email,
                    'phone': guest.phone,
                    'mobile': guest.mobile,
                    'nationality': guest.nationality.name if guest.nationality else None,
                    'vip': guest.vip,
                    'booking_count': guest.booking_count,
                    'total_spent': guest.total_spent,
                })

            return json_response({'success': True, 'data': data, 'count': len(data)})

        except Exception as e:
            _logger.error(f"Error in get_guests: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/guests', type='http', auth='public', methods=['POST', 'OPTIONS'], csrf=False, cors='*')
    def create_guest(self, **kwargs):
        """Create new guest"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            data = json.loads(request.httprequest.data.decode('utf-8') if isinstance(request.httprequest.data, bytes) else request.httprequest.data)

            if not data.get('name'):
                return json_response({'success': False, 'error': 'Guest name is required'}, status=400)

            guest_vals = {
                'name': data['name'],
                'email': data.get('email'),
                'phone': data.get('phone'),
                'mobile': data.get('mobile'),
                'id_type': data.get('id_type'),
                'id_number': data.get('id_number'),
                'nationality': data.get('nationality_id'),
                'date_of_birth': data.get('date_of_birth'),
                'gender': data.get('gender'),
                'street': data.get('street'),
                'city': data.get('city'),
                'country_id': data.get('country_id'),
            }

            guest = request.env['hotel.guest'].sudo().create(guest_vals)

            return json_response({
                'success': True,
                'data': {
                    'id': guest.id,
                    'name': guest.name,
                    'email': guest.email,
                },
                'message': 'Guest created successfully'
            })

        except Exception as e:
            _logger.error(f"Error in create_guest: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    # ==================== HOUSEKEEPING ENDPOINTS ====================

    @http.route('/api/hotel/housekeeping', type='http', auth='public', methods=['GET'], csrf=False, cors='*')
    def get_housekeeping_tasks(self, **kwargs):
        """Get housekeeping tasks"""
        try:
            domain = []

            if kwargs.get('state'):
                domain.append(('state', '=', kwargs.get('state')))
            if kwargs.get('room_id'):
                domain.append(('room_id', '=', int(kwargs.get('room_id'))))
            if kwargs.get('assigned_to'):
                domain.append(('assigned_to', '=', int(kwargs.get('assigned_to'))))

            tasks = request.env['hotel.housekeeping'].sudo().search(domain, limit=100, order='priority desc, scheduled_date')

            data = []
            for task in tasks:
                data.append({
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
                    'scheduled_date': str(task.scheduled_date),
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
                })

            return json_response({'success': True, 'data': data, 'count': len(data)})

        except Exception as e:
            _logger.error(f"Error in get_housekeeping_tasks: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/housekeeping/<int:task_id>/start', type='http', auth='public', methods=['POST', 'OPTIONS'], csrf=False, cors='*')
    def start_housekeeping_task(self, task_id, **kwargs):
        """Start a housekeeping task"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            task = request.env['hotel.housekeeping'].sudo().browse(task_id)
            if not task.exists():
                return json_response({'success': False, 'error': 'Task not found'}, status=404)

            task.action_start()

            return json_response({
                'success': True,
                'task': {
                    'id': task.id,
                    'name': task.name,
                    'state': task.state,
                    'start_time': task.start_time.isoformat() if task.start_time else None,
                    'room_status': task.room_id.status,
                }
            })

        except Exception as e:
            _logger.error(f"Error in start_housekeeping_task: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/housekeeping/<int:task_id>/complete', type='http', auth='public', methods=['POST', 'OPTIONS'], csrf=False, cors='*')
    def complete_housekeeping_task(self, task_id, **kwargs):
        """Complete a housekeeping task"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            task = request.env['hotel.housekeeping'].sudo().browse(task_id)
            if not task.exists():
                return json_response({'success': False, 'error': 'Task not found'}, status=404)

            # Get notes from request body if provided
            raw_data = request.httprequest.data
            if raw_data:
                if isinstance(raw_data, bytes):
                    raw_data = raw_data.decode('utf-8')
                data = json.loads(raw_data) if raw_data else {}
                notes = data.get('notes')
                if notes:
                    task.write({'notes': notes})

            task.action_done()

            return json_response({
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
            })

        except Exception as e:
            _logger.error(f"Error in complete_housekeeping_task: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/housekeeping/create-for-cleaning-rooms', type='http', auth='public', methods=['POST', 'OPTIONS'], csrf=False, cors='*')
    def create_tasks_for_cleaning_rooms(self, **kwargs):
        """Create housekeeping tasks for rooms that are in 'cleaning' status but have no tasks"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            # Find rooms in cleaning status
            cleaning_rooms = request.env['hotel.room'].sudo().search([
                ('status', '=', 'cleaning')
            ])

            created_tasks = []
            for room in cleaning_rooms:
                # Check if task already exists
                existing_task = request.env['hotel.housekeeping'].sudo().search([
                    ('room_id', '=', room.id),
                    ('state', 'in', ['todo', 'in_progress'])
                ], limit=1)

                if not existing_task:
                    # Create task
                    task = request.env['hotel.housekeeping'].sudo().create({
                        'room_id': room.id,
                        'task_type': 'cleaning',
                        'priority': '2',  # High priority
                        'scheduled_date': fields.Date.today(),
                        'description': 'Auto-generated task for room in cleaning status',
                    })
                    created_tasks.append({
                        'id': task.id,
                        'name': task.name,
                        'room': room.name,
                    })

            return json_response({
                'success': True,
                'message': f'Created {len(created_tasks)} housekeeping tasks',
                'tasks': created_tasks,
            })

        except Exception as e:
            _logger.error(f"Error in create_tasks_for_cleaning_rooms: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    # ==================== DASHBOARD/STATS ENDPOINTS ====================

    @http.route('/api/hotel/dashboard/stats', type='http', auth='public', methods=['GET', 'POST', 'OPTIONS'], csrf=False, cors='*')
    def get_dashboard_stats(self, **kwargs):
        """Get dashboard statistics - Supports both GET and POST"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            # Parse date filters from POST body or GET params
            date_from = None
            date_to = None

            if request.httprequest.method == 'POST' and request.httprequest.data:
                data = json.loads(request.httprequest.data.decode('utf-8') if isinstance(request.httprequest.data, bytes) else request.httprequest.data)
                date_from = data.get('date_from')
                date_to = data.get('date_to')
            else:
                date_from = kwargs.get('date_from')
                date_to = kwargs.get('date_to')

            Room = request.env['hotel.room'].sudo()
            Booking = request.env['hotel.booking'].sudo()
            Invoice = request.env['account.move'].sudo()

            total_rooms = Room.search_count([])
            available_rooms = Room.search_count([('status', '=', 'available')])
            occupied_rooms = Room.search_count([('status', '=', 'occupied')])
            maintenance_rooms = Room.search_count([('status', '=', 'maintenance')])

            today = date.today()
            today_checkins = Booking.search_count([
                ('check_in_date', '=', today),
                ('state', 'in', ['confirmed', 'checked_in'])
            ])
            today_checkouts = Booking.search_count([
                ('check_out_date', '=', today),
                ('state', '=', 'checked_in')
            ])

            current_guests = Booking.search_count([('state', '=', 'checked_in')])

            pending_bookings = Booking.search_count([('state', '=', 'draft')])
            confirmed_bookings = Booking.search_count([('state', '=', 'confirmed')])

            # Revenue calculation with date filter
            invoice_domain = [('move_type', '=', 'out_invoice'), ('state', '=', 'posted')]
            if date_from:
                invoice_domain.append(('invoice_date', '>=', date_from))
            if date_to:
                invoice_domain.append(('invoice_date', '<=', date_to))

            invoices = Invoice.search(invoice_domain)
            total_revenue = sum(invoices.mapped('amount_total'))
            pending_payments = sum(invoices.filtered(lambda inv: inv.payment_state in ['not_paid', 'partial']).mapped('amount_residual'))

            stats = {
                'rooms': {
                    'total': total_rooms,
                    'available': available_rooms,
                    'occupied': occupied_rooms,
                    'maintenance': maintenance_rooms,
                    'occupancy_rate': round((occupied_rooms / total_rooms * 100), 2) if total_rooms > 0 else 0,
                },
                'today': {
                    'checkins': today_checkins,
                    'checkouts': today_checkouts,
                },
                'guests': {
                    'current': current_guests,
                },
                'bookings': {
                    'pending': pending_bookings,
                    'confirmed': confirmed_bookings,
                },
                'revenue': {
                    'total': total_revenue,
                    'pending_payments': pending_payments,
                    'date_from': date_from,
                    'date_to': date_to,
                }
            }

            return json_response({'success': True, 'data': stats})

        except Exception as e:
            _logger.error(f"Error in get_dashboard_stats: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    # ==================== HR INTEGRATION ENDPOINTS ====================

    @http.route('/api/hotel/hr/employees', type='http', auth='public', methods=['GET'], csrf=False, cors='*')
    def get_employees(self, **kwargs):
        """Get hotel employees from HR module"""
        try:
            domain = [('active', '=', True)]

            if kwargs.get('department'):
                domain.append(('department_id.name', 'ilike', kwargs.get('department')))
            if kwargs.get('job_position'):
                domain.append(('job_id.name', 'ilike', kwargs.get('job_position')))

            employees = request.env['hr.employee'].sudo().search(domain, limit=100)

            data = []
            for emp in employees:
                data.append({
                    'id': emp.id,
                    'name': emp.name,
                    'job_title': emp.job_id.name if emp.job_id else None,
                    'department': emp.department_id.name if emp.department_id else None,
                    'work_email': emp.work_email,
                    'work_phone': emp.work_phone,
                    'mobile_phone': emp.mobile_phone,
                    'employee_type': emp.employee_type,
                })

            return json_response({'success': True, 'data': data, 'count': len(data)})

        except Exception as e:
            _logger.error(f"Error in get_employees: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/hr/employees/<int:employee_id>', type='http', auth='public', methods=['GET'], csrf=False, cors='*')
    def get_employee(self, employee_id, **kwargs):
        """Get single employee details"""
        try:
            employee = request.env['hr.employee'].sudo().browse(employee_id)
            if not employee.exists():
                return json_response({'success': False, 'error': 'Employee not found'}, status=404)

            data = {
                'id': employee.id,
                'name': employee.name,
                'job_title': employee.job_id.name if employee.job_id else None,
                'department': employee.department_id.name if employee.department_id else None,
                'work_email': employee.work_email,
                'work_phone': employee.work_phone,
                'mobile_phone': employee.mobile_phone,
                'employee_type': employee.employee_type,
                'company': employee.company_id.name if employee.company_id else None,
                'work_location': employee.work_location_id.name if employee.work_location_id else None,
            }

            return json_response({'success': True, 'data': data})

        except Exception as e:
            _logger.error(f"Error in get_employee: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/hr/departments', type='http', auth='public', methods=['GET'], csrf=False, cors='*')
    def get_departments(self, **kwargs):
        """Get all departments"""
        try:
            departments = request.env['hr.department'].sudo().search([])

            data = []
            for dept in departments:
                data.append({
                    'id': dept.id,
                    'name': dept.name,
                    'manager': dept.manager_id.name if dept.manager_id else None,
                    'employee_count': len(dept.member_ids),
                })

            return json_response({'success': True, 'data': data, 'count': len(data)})

        except Exception as e:
            _logger.error(f"Error in get_departments: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    # ==================== ACCOUNTING INTEGRATION ENDPOINTS ====================

    @http.route('/api/hotel/accounting/invoices', type='http', auth='public', methods=['GET', 'POST', 'OPTIONS'], csrf=False, cors='*')
    def get_invoices(self, **kwargs):
        """Get invoices with optional filters - Supports GET and POST"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            # Parse filters from POST body or GET params
            filters = {}
            if request.httprequest.method == 'POST' and request.httprequest.data:
                filters = json.loads(request.httprequest.data.decode('utf-8') if isinstance(request.httprequest.data, bytes) else request.httprequest.data)
            else:
                filters = kwargs

            domain = [('move_type', '=', 'out_invoice')]

            if filters.get('state'):
                domain.append(('state', '=', filters.get('state')))
            if filters.get('payment_state'):
                domain.append(('payment_state', '=', filters.get('payment_state')))
            if filters.get('partner_id'):
                domain.append(('partner_id', '=', int(filters.get('partner_id'))))
            if filters.get('date_from'):
                domain.append(('invoice_date', '>=', filters.get('date_from')))
            if filters.get('date_to'):
                domain.append(('invoice_date', '<=', filters.get('date_to')))

            invoices = request.env['account.move'].sudo().search(domain, limit=100, order='invoice_date desc')

            data = []
            for invoice in invoices:
                data.append({
                    'id': invoice.id,
                    'name': invoice.name,
                    'partner': {
                        'id': invoice.partner_id.id,
                        'name': invoice.partner_id.name,
                    },
                    'invoice_date': str(invoice.invoice_date) if invoice.invoice_date else None,
                    'due_date': str(invoice.invoice_date_due) if invoice.invoice_date_due else None,
                    'amount_total': invoice.amount_total,
                    'amount_residual': invoice.amount_residual,
                    'state': invoice.state,
                    'payment_state': invoice.payment_state,
                })

            return json_response({'success': True, 'data': data, 'count': len(data)})

        except Exception as e:
            _logger.error(f"Error in get_invoices: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/accounting/invoices/<int:invoice_id>', type='http', auth='public', methods=['GET'], csrf=False, cors='*')
    def get_invoice(self, invoice_id, **kwargs):
        """Get single invoice details"""
        try:
            invoice = request.env['account.move'].sudo().browse(invoice_id)
            if not invoice.exists():
                return json_response({'success': False, 'error': 'Invoice not found'}, status=404)

            data = {
                'id': invoice.id,
                'name': invoice.name,
                'partner': {
                    'id': invoice.partner_id.id,
                    'name': invoice.partner_id.name,
                    'email': invoice.partner_id.email,
                    'phone': invoice.partner_id.phone,
                },
                'invoice_date': str(invoice.invoice_date) if invoice.invoice_date else None,
                'due_date': str(invoice.invoice_date_due) if invoice.invoice_date_due else None,
                'amount_untaxed': invoice.amount_untaxed,
                'amount_tax': invoice.amount_tax,
                'amount_total': invoice.amount_total,
                'amount_residual': invoice.amount_residual,
                'state': invoice.state,
                'payment_state': invoice.payment_state,
                'invoice_lines': [{
                    'product': line.product_id.name if line.product_id else None,
                    'description': line.name,
                    'quantity': line.quantity,
                    'price_unit': line.price_unit,
                    'price_subtotal': line.price_subtotal,
                } for line in invoice.invoice_line_ids],
            }

            return json_response({'success': True, 'data': data})

        except Exception as e:
            _logger.error(f"Error in get_invoice: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/accounting/payments', type='http', auth='public', methods=['GET', 'POST', 'OPTIONS'], csrf=False, cors='*')
    def get_payments(self, **kwargs):
        """Get payment records - Supports GET and POST"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            # Parse filters from POST body or GET params
            filters = {}
            if request.httprequest.method == 'POST' and request.httprequest.data:
                filters = json.loads(request.httprequest.data.decode('utf-8') if isinstance(request.httprequest.data, bytes) else request.httprequest.data)
            else:
                filters = kwargs

            domain = [('payment_type', '=', 'inbound')]

            if filters.get('state'):
                domain.append(('state', '=', filters.get('state')))
            if filters.get('partner_id'):
                domain.append(('partner_id', '=', int(filters.get('partner_id'))))
            if filters.get('date_from'):
                domain.append(('date', '>=', filters.get('date_from')))
            if filters.get('date_to'):
                domain.append(('date', '<=', filters.get('date_to')))

            payments = request.env['account.payment'].sudo().search(domain, limit=100, order='date desc')

            data = []
            for payment in payments:
                data.append({
                    'id': payment.id,
                    'name': payment.name,
                    'partner': {
                        'id': payment.partner_id.id,
                        'name': payment.partner_id.name,
                    },
                    'date': str(payment.date),
                    'amount': payment.amount,
                    'payment_method': payment.payment_method_line_id.name if payment.payment_method_line_id else None,
                    'state': payment.state,
                })

            return json_response({'success': True, 'data': data, 'count': len(data)})

        except Exception as e:
            _logger.error(f"Error in get_payments: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/accounting/create-invoice', type='http', auth='public', methods=['POST', 'OPTIONS'], csrf=False, cors='*')
    def create_invoice(self, **kwargs):
        """Create invoice for booking"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            data = json.loads(request.httprequest.data.decode('utf-8') if isinstance(request.httprequest.data, bytes) else request.httprequest.data)

            booking_id = data.get('booking_id')
            if not booking_id:
                return json_response({'success': False, 'error': 'booking_id is required'}, status=400)

            booking = request.env['hotel.booking'].sudo().browse(booking_id)
            if not booking.exists():
                return json_response({'success': False, 'error': 'Booking not found'}, status=404)

            # Create invoice from booking
            if hasattr(booking, '_create_invoice'):
                invoice = booking._create_invoice()
                return json_response({
                    'success': True,
                    'data': {
                        'id': invoice.id,
                        'name': invoice.name,
                        'amount_total': invoice.amount_total,
                    },
                    'message': 'Invoice created successfully'
                })
            else:
                return json_response({'success': False, 'error': 'Invoice creation not supported'}, status=400)

        except Exception as e:
            _logger.error(f"Error in create_invoice: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    # ==================== REPORTS ENDPOINTS ====================

    @http.route('/api/hotel/reports/occupancy', type='http', auth='public', methods=['POST', 'OPTIONS'], csrf=False, cors='*')
    def get_occupancy_report(self, **kwargs):
        """Get occupancy report for date range"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            data = json.loads(request.httprequest.data.decode('utf-8') if isinstance(request.httprequest.data, bytes) else request.httprequest.data)

            date_from = data.get('date_from', str(date.today()))
            date_to = data.get('date_to', str(date.today()))

            Room = request.env['hotel.room'].sudo()
            Booking = request.env['hotel.booking'].sudo()

            total_rooms = Room.search_count([])

            bookings = Booking.search([
                ('check_in_date', '<=', date_to),
                ('check_out_date', '>=', date_from),
                ('state', '!=', 'cancelled')
            ])

            occupied_count = len(set(bookings.mapped('room_id.id')))
            occupancy_rate = round((occupied_count / total_rooms * 100), 2) if total_rooms > 0 else 0

            report = {
                'date_from': date_from,
                'date_to': date_to,
                'total_rooms': total_rooms,
                'occupied_rooms': occupied_count,
                'occupancy_rate': occupancy_rate,
                'total_bookings': len(bookings),
                'total_revenue': sum(bookings.mapped('total_amount')),
            }

            return json_response({'success': True, 'data': report})

        except Exception as e:
            _logger.error(f"Error in get_occupancy_report: {str(e)}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/reports/revenue', type='http', auth='public', methods=['GET', 'POST', 'OPTIONS'], csrf=False, cors='*')
    def get_revenue_report(self, **kwargs):
        """Get comprehensive revenue report"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            # Handle both GET and POST
            if request.httprequest.method == 'POST':
                raw_data = request.httprequest.data
                if isinstance(raw_data, bytes):
                    raw_data = raw_data.decode('utf-8')
                params = json.loads(raw_data) if raw_data else {}
            else:
                params = kwargs

            date_from = params.get('date_from')
            date_to = params.get('date_to')
            group_by = params.get('group_by', 'day')

            # Call the reports model
            report_data = request.env['hotel.reports'].sudo().get_revenue_report(
                date_from=date_from,
                date_to=date_to,
                group_by=group_by
            )

            return json_response({'success': True, 'data': report_data})

        except Exception as e:
            import traceback
            _logger.error(f"Error in get_revenue_report: {str(e)}")
            _logger.error(f"Traceback: {traceback.format_exc()}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/reports/guest-analytics', type='http', auth='public', methods=['GET', 'POST', 'OPTIONS'], csrf=False, cors='*')
    def get_guest_analytics(self, **kwargs):
        """Get comprehensive guest analytics report"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            # Handle both GET and POST
            if request.httprequest.method == 'POST':
                raw_data = request.httprequest.data
                if isinstance(raw_data, bytes):
                    raw_data = raw_data.decode('utf-8')
                params = json.loads(raw_data) if raw_data else {}
            else:
                params = kwargs

            date_from = params.get('date_from')
            date_to = params.get('date_to')

            # Call the reports model
            report_data = request.env['hotel.reports'].sudo().get_guest_analytics(
                date_from=date_from,
                date_to=date_to
            )

            return json_response({'success': True, 'data': report_data})

        except Exception as e:
            import traceback
            _logger.error(f"Error in get_guest_analytics: {str(e)}")
            _logger.error(f"Traceback: {traceback.format_exc()}")
            return json_response({'success': False, 'error': str(e)}, status=500)

    @http.route('/api/hotel/reports/occupancy-detailed', type='http', auth='public', methods=['GET', 'POST', 'OPTIONS'], csrf=False, cors='*')
    def get_occupancy_detailed(self, **kwargs):
        """Get detailed occupancy report with daily breakdown"""
        try:
            # Handle preflight OPTIONS request
            if request.httprequest.method == 'OPTIONS':
                return Response(status=200, headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                })

            # Handle both GET and POST
            if request.httprequest.method == 'POST':
                raw_data = request.httprequest.data
                if isinstance(raw_data, bytes):
                    raw_data = raw_data.decode('utf-8')
                params = json.loads(raw_data) if raw_data else {}
            else:
                params = kwargs

            date_from = params.get('date_from')
            date_to = params.get('date_to')

            # Call the reports model
            report_data = request.env['hotel.reports'].sudo().get_occupancy_report(
                date_from=date_from,
                date_to=date_to
            )

            return json_response({'success': True, 'data': report_data})

        except Exception as e:
            import traceback
            _logger.error(f"Error in get_occupancy_detailed: {str(e)}")
            _logger.error(f"Traceback: {traceback.format_exc()}")
            return json_response({'success': False, 'error': str(e)}, status=500)
