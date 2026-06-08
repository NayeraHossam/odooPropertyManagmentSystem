from odoo import models, fields ,api
from odoo.exceptions import UserError, ValidationError

class Property (models.Model):
    _name = 'property'
    _inherit = ['mail.thread','mail.activity.mixin']

    ref = fields.Char(default='New',readonly=1)
    name = fields.Char(required=1,default='new',size=20)
    description = fields.Text(tracking=1)
    postcode = fields.Char(required=1)
    date_availability = fields.Date(tracking=1)
    expected_selling_date = fields.Date(tracking=1)
    is_late = fields.Boolean()
    expected_price = fields.Float()
    selling_price = fields.Float()
    diff = fields.Float(compute='_compute_diff',readonly=0)
    bedrooms = fields.Integer()
    living_area = fields.Integer()
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()
    garden_orientation = fields.Selection([
        ('north', 'North'),
        ('south', 'South'),
        ('east', 'East'),
        ('west', 'West'),
    ],)
    active = fields.Boolean(default=True)
    owner_id = fields.Many2one('owner')
    owner_address=fields.Char(related='owner_id.address', readonly=0)
    owner_phone = fields.Char(related='owner_id.phone')
    tag_ids  = fields.Many2many('tag')
    line_ids = fields.One2many('property.line','property_id')


    state = fields.Selection([
        ('draft', 'Draft'),
        ('pending', 'Pending'),
        ('sold', 'Sold'),
        ('closed','Closed')
    ],default='draft')

    _sql_constraints = [
        ('unique_name','unique(name)','this name exists')
    ]
    @api.depends('expected_price','selling_price')
    def _compute_diff(self):
        for rec in self:
            #print("inside _compute_diff")
            rec.diff = rec.expected_price - rec.selling_price

    @api.onchange('expected_price')
    def _onchange_expected_price(self):
        for rec in self:
            print("inside onchange expected price")
            return {
                'warning': {'title':'warning','message':'please enter a vaild price','type':'notification'}
            }

    @api.constrains('bedrooms')
    def check_bedrooms(self):
        for rec in self:
            if rec.bedrooms == 0:
                raise ValidationError('Please enter a valid bedrooms')

    def action_draft(self):
        for rec in self:
            rec.create_history_record(rec.state,'draft')
            rec.write({
                'state':'draft'
            })
    def action_pending(self):
        for rec in self:
            rec.create_history_record(rec.state,'pending')
            rec.write({
                'state':'pending'
            })
    def action_sold(self):
        for rec in self:
            rec.create_history_record(rec.state, 'sold')
            rec.write({
                'state':'sold'
            })
    def action_closed(self):
        for rec in self:
            rec.create_history_record(rec.state, 'closed')
            rec.state = 'closed'

    def check_expected_selling_date(self):
        property_ids = self.search([])
        for rec in property_ids:
            if rec.expected_selling_date and rec.expected_selling_date < fields.date.today():
                rec.is_late = True

    def action(self):
        print(self.env['owner'].create({
            'name':'owner4',

        }))
    @api.model
    def create(self,vals):#sequence
        res = super(Property,self).create(vals)
        if res.ref == 'New':
            res.ref=self.env['ir.sequence'].next_by_code('property_seq')
        return res

    def create_history_record(self,old_state,new_state):
        for rec in self:
            rec.env['property.history'].create({
                'user_id': rec.env.uid,
                'property_id': rec.id,
                'old_state': old_state,
                'new_state': new_state,
            })

    def action_open_related_owner(self):
        action=self.env['ir.actions.actions']._for_xml_id('app_one.owner_action')
        view_id = self.env.ref('app_one.owner_view_form')
        action['res_id']=self.owner_id.id
        action['view']=[[view_id,'form']]
        return action


class PropertyLine(models.Model):
    _name = 'property.line'


    property_id = fields.Many2one('property')
    area = fields.Float()
    description = fields.Char()