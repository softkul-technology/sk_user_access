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


class ResUsers(models.Model):
    _inherit = 'res.users'

    res_user_access = fields.Many2one(
        'sk.user.access', string="User Role", index='btree_not_null',
        ondelete='set null',
        help="Assigning a role replaces the user's functional access "
             "groups with the groups configured on the role.")

    @api.model
    def _get_sk_protected_groups(self):
        """Groups never removed when a role is applied: user-type groups
        (Internal / Portal / Public) and technical hidden groups."""
        groups = self.env['res.groups']._get_user_type_groups()
        hidden_category = self.env.ref(
            'base.module_category_hidden', raise_if_not_found=False)
        if hidden_category:
            groups |= self.env['res.groups'].search([
                ('privilege_id.category_id', '=', hidden_category.id)])
        return groups

    def _sk_apply_user_role(self):
        """Replace each user's functional groups by the groups of its role."""
        protected_groups = self._get_sk_protected_groups()
        for user in self.filtered('res_user_access'):
            role_groups = user.res_user_access.user_groups
            if not role_groups:
                raise ValidationError(_(
                    "Please define groups inside the user role \"%s\".",
                    user.res_user_access.display_name))
            old_groups = user.group_ids - protected_groups - role_groups
            commands = [Command.unlink(g.id) for g in old_groups]
            commands += [Command.link(g.id) for g in role_groups]
            user.write({'group_ids': commands})
        return True

    @api.model_create_multi
    def create(self, vals_list):
        users = super().create(vals_list)
        for user in users.filtered('res_user_access'):
            role_groups = user.res_user_access.user_groups
            if role_groups:
                user.write({'group_ids': [
                    Command.link(g.id) for g in role_groups]})
        return users

    def write(self, vals):
        res = super().write(vals)
        if vals.get('res_user_access'):
            self._sk_apply_user_role()
        return res

    @api.model
    def check_user_group(self):
        """Return True when the current user is a Settings administrator."""
        return self.env.user.has_group('base.group_system')
