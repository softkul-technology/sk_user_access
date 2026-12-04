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
from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.fields import Command


class SkUserAccess(models.Model):
    """A user role: a named bundle of security groups.

    Assigning a role to a user (``res.users.res_user_access``) gives the user
    all groups of the role. Adding or removing groups on a role is propagated
    to every user that holds the role.
    """
    _name = 'sk.user.access'
    _description = "SK User Role"
    _rec_name = 'user_access_type'
    _order = 'user_access_type'

    @api.model
    def _get_assignable_groups_domain(self):
        """Groups a role may contain: everything except the user-type groups
        (Internal / Portal / Public) and the technical *hidden* groups."""
        user_type_groups = self.env['res.groups']._get_user_type_groups()
        domain = [('id', 'not in', user_type_groups.ids)]
        hidden_category = self.env.ref(
            'base.module_category_hidden', raise_if_not_found=False)
        if hidden_category:
            domain += [
                '|', ('privilege_id', '=', False),
                ('privilege_id.category_id', '!=', hidden_category.id),
            ]
        return domain

    user_access_type = fields.Many2one(
        'sk.user.type', string="User Access Type", required=True,
        ondelete='restrict')
    user_groups = fields.Many2many(
        'res.groups', 'sk_user_access_res_groups_rel',
        'access_id', 'group_id', string="Groups",
        domain=lambda self: self._get_assignable_groups_domain())
    user_ids = fields.One2many(
        'res.users', 'res_user_access', string="Users")
    company_id = fields.Many2one(
        'res.company', string="Company",
        default=lambda self: self.env.company)

    @api.depends('user_access_type.name')
    def _compute_display_name(self):
        for rec in self:
            rec.display_name = rec.user_access_type.display_name or ''

    @api.constrains('user_access_type')
    def _check_unique_user_access_type(self):
        for rec in self:
            duplicate = self.search_count([
                ('id', '!=', rec.id),
                ('user_access_type', '=', rec.user_access_type.id),
            ], limit=1)
            if duplicate:
                raise ValidationError(
                    _("User Access Type \"%s\" is already used by another "
                      "role. It must be unique.",
                      rec.user_access_type.display_name))

    def write(self, vals):
        """Propagate group changes of a role to the users holding it."""
        if 'user_groups' not in vals:
            return super().write(vals)
        old_groups = {rec.id: rec.user_groups for rec in self}
        res = super().write(vals)
        for rec in self:
            users = self.env['res.users'].with_context(
                active_test=False).search([('res_user_access', '=', rec.id)])
            if not users:
                continue
            added = rec.user_groups - old_groups[rec.id]
            removed = old_groups[rec.id] - rec.user_groups
            commands = [Command.unlink(g.id) for g in removed]
            commands += [Command.link(g.id) for g in added]
            if commands:
                users.write({'group_ids': commands})
        return res
