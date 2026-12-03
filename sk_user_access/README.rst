========================
SK User Roles Management
========================

.. |badge1| image:: https://img.shields.io/badge/licence-LGPL--3-blue.png
    :target: http://www.gnu.org/licenses/lgpl-3.0-standalone.html
    :alt: License: LGPL-3

|badge1|

Technical name: ``sk_user_access`` | Odoo version: 19.0

Bundle any number of Odoo security groups into a reusable **User Role** and
assign every access right to a user in one click.

Features
========

* Roles made of security groups from any installed module (standard or custom).
* One-click assignment through the **User Role** field on the user form.
* Switching a user's role replaces the old role's functional groups with the
  new ones; user-type groups (Internal / Portal / Public) and technical hidden
  groups are never removed.
* Adding or removing groups on a role is propagated to all users holding it.
* Role Types to label roles; nine types are created on installation
  (Employee, Line Manager, Program Manager, HR Manager, HR Officer,
  Finance Manager, Finance Reviewer, Asset Manager, Admin).
* One role per role type, enforced by a constraint.

Configuration
=============

#. *Settings > Users & Companies > Role Types*: review or add role types.
#. *Settings > Users & Companies > Roles*: create a role, choose its
   *User Access Type* and add the security *Groups* it should grant.

Usage
=====

#. Open *Settings > Users & Companies > Users* and open an internal user.
#. Pick a value in **User Role** (under the user's name) and save.
#. To change what a role grants, edit its groups in *Roles*; every user with
   that role is updated immediately.

A role must contain at least one group before it can be assigned to an
existing user.

Technical notes
===============

* Models: ``sk.user.type`` (role type), ``sk.user.access`` (role).
* ``res.users`` field: ``res_user_access`` (Many2one to ``sk.user.access``).
* Role management (create / write / delete) is restricted to
  *Settings / Administration* (``base.group_system``); internal users have
  read access.
* Tests: ``odoo-bin -i sk_user_access --test-enable --test-tags /sk_user_access``

Credits
=======

Author
------

* Salman Malik <salmanmalik9475@gmail.com>

Maintainer
----------

Salman Malik — https://ntww.com
