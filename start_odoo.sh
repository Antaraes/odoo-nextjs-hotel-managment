#!/bin/bash

# Start Odoo Server for Hotel Management
cd /Users/minbhonethant/Documents/odoo_technortal_dev/src/odoo19c

echo "Starting Odoo Hotel Management Server..."
echo "Configuration: /Users/minbhonethant/Documents/odoo_technortal_dev/hotel_nextjs_odoo/hotel_management_odoo/odoo.conf"
echo "Database: hotel_management_nextjs"
echo "Port: 8069"
echo ""

python3 odoo-bin -c /Users/minbhonethant/Documents/odoo_technortal_dev/hotel_nextjs_odoo/hotel_management_odoo/odoo.conf
