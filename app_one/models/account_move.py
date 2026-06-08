from odoo import models, fields ,api
from odoo.exceptions import UserError, ValidationError

class AccountMove (models.Model):
    _inherit = 'account.move'

    def action_do_something(self):
        print("inside action do something")