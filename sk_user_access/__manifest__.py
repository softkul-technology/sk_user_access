# -*- coding: utf-8 -*-
################################################################################
#
#    Copyright (C) 2026-TODAY Salman Malik
#
#    Author: Softkul Technology
#    Email: softkultechnology@gmail.com
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Lesser General Public License (LGPL-3)
#    as published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
#    GNU Lesser General Public License for more details.
#
#    You should have received a copy of the GNU Lesser General Public License
#    along with this program. If not, see <https://www.gnu.org/licenses/>.
#
################################################################################
{
    'name': "SK User Roles Management",
    'version': '19.0.1.0.0',
    'category': 'Extra Tools',
    'summary': "Backend user access & role management: bundle security groups into "
               "roles, assign access rights and permissions in one click, and auto-sync users",
    'description': """
SK User Roles Management
========================
Group any number of Odoo security groups into a reusable *User Role* and
assign that role to a user from the user form. All groups of the role are
applied at once, and any change to a role's groups is pushed to every user
holding that role.
    """,
    'author': "Softkul Technology",
    'maintainer': "Softkul Technology",
    'support': "softkultechnology@gmail.com",
    'website': "https://ntww.com",
    'license': 'LGPL-3',
    'depends': ['base', 'contacts'],
    'data': [
        'security/ir.model.access.csv',
        'data/sk_user_type_data.xml',
        'views/sk_user_type_views.xml',
        'views/sk_user_access_views.xml',
        'views/res_users_views.xml',
        'views/sk_user_access_menus.xml',
    ],
    'images': ['static/description/cover.gif', 'static/description/banner.png'],
    'installable': True,
    'application': False,
    'auto_install': False,
}
