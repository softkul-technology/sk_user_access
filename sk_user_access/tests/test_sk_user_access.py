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
from odoo.exceptions import ValidationError
from odoo.fields import Command
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestSkUserAccess(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        Groups = cls.env['res.groups']
        cls.group_a = Groups.create({'name': 'SK Test Group A'})
        cls.group_b = Groups.create({'name': 'SK Test Group B'})
        cls.group_c = Groups.create({'name': 'SK Test Group C'})
        cls.type_1 = cls.env['sk.user.type'].create({'name': 'SK Type 1'})
        cls.type_2 = cls.env['sk.user.type'].create({'name': 'SK Type 2'})
        cls.role_1 = cls.env['sk.user.access'].create({
            'user_access_type': cls.type_1.id,
            'user_groups': [Command.set((cls.group_a | cls.group_b).ids)],
        })
        cls.role_2 = cls.env['sk.user.access'].create({
            'user_access_type': cls.type_2.id,
            'user_groups': [Command.set(cls.group_c.ids)],
        })

    def _new_user(self, **vals):
        return self.env['res.users'].create({
            'name': 'SK Role User', 'login': 'sk_role_user', **vals})

    def test_display_name(self):
        self.assertEqual(self.role_1.display_name, 'SK Type 1')

    def test_create_user_with_role(self):
        user = self._new_user(res_user_access=self.role_1.id)
        self.assertIn(self.group_a, user.group_ids)
        self.assertIn(self.group_b, user.group_ids)
        self.assertIn(self.env.ref('base.group_user'), user.group_ids)

    def test_switch_role(self):
        user = self._new_user(res_user_access=self.role_1.id)
        user.res_user_access = self.role_2
        self.assertIn(self.group_c, user.group_ids)
        self.assertNotIn(self.group_a, user.group_ids)
        self.assertNotIn(self.group_b, user.group_ids)
        # user type group is never removed
        self.assertIn(self.env.ref('base.group_user'), user.group_ids)

    def test_role_group_change_propagates(self):
        user = self._new_user(res_user_access=self.role_1.id)
        self.role_1.write({'user_groups': [
            Command.unlink(self.group_b.id), Command.link(self.group_c.id)]})
        self.assertIn(self.group_c, user.group_ids)
        self.assertNotIn(self.group_b, user.group_ids)

    def test_role_without_groups(self):
        empty_type = self.env['sk.user.type'].create({'name': 'SK Empty'})
        empty_role = self.env['sk.user.access'].create(
            {'user_access_type': empty_type.id})
        user = self._new_user()
        with self.assertRaises(ValidationError):
            user.res_user_access = empty_role

    def test_unique_role_type(self):
        with self.assertRaises(ValidationError):
            self.env['sk.user.access'].create(
                {'user_access_type': self.type_1.id})

    def test_check_user_group(self):
        self.assertTrue(self.env['res.users'].check_user_group())
