# -*- coding: utf-8 -*-
{
    'name': 'Hotel Management System',
    'version': '19.0.1.0.0',
    'category': 'Hospitality',
    'summary': 'Complete Hotel Management Solution with REST API',
    'description': """
        Hotel Management System
        =======================
        * Room Management
        * Booking & Reservations
        * Guest Management
        * Check-in/Check-out
        * Folio Management
        * Housekeeping
        * Billing & Invoicing
        * Staff Management
        * REST API for Next.js Frontend
    """,
    'author': 'Your Company',
    'website': 'https://yourcompany.com',
    'depends': [
        'base',
        'contacts',
        'account',
        'sale',
        'product',
        'hr',
        'maintenance',
    ],
    'data': [
        # Security
        'security/hotel_security.xml',
        'security/ir.model.access.csv',

        # Data
        'data/accounting_data.xml',
        'data/sequences.xml',
        'data/room_type_data.xml',
    ],
    'demo': [
        'demo/demo_data.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
