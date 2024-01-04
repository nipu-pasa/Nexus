from odoo import models,fields,api
from datetime import datetime



class CrmLead(models.Model):
    _inherit="crm.lead"

    #Customer Informations
    email_crm=fields.Char(string='Email',related="partner_id.email",readonly=False)
    mobile_crm=fields.Char(string='Mobile',related="partner_id.mobile",readonly=False)
    gender=fields.Selection(string="Gender",related ="partner_id.gender",readonly=False)
    occupation_id = fields.Many2one(string="Occupation",related="partner_id.occupation_id",readonly=False)
    age_group_crm=fields.Selection(string='Age-Group',related="partner_id.age_group",readonly=False)
    
    #Address Info
    country_crm=fields.Many2one(string="Country",related="partner_id.country_id",readonly=False)
    city_crm=fields.Char(string='Area',related="partner_id.city",readonly=False)
    street_crm=fields.Char(string='Pocket Area',related="partner_id.street",readonly=False)
    ward_no=fields.Integer(string='Ward Number',related="partner_id.ward_no",readonly=False)
    tole=fields.Char(string='Tole',related="partner_id.street2",readonly=False)
    
    
    #Additional Informations
    use_vehicle_family=fields.Selection([
        ('yes', 'YES'), ('no', 'NO')],string='Using Vehicle in Family?')
    customer_voice=fields.Char(string='Customer Voice')

    
    #Test-Ride Informations
    date_test_ride=fields.Date(string="Date of Test Ride")
    plan_test_ride=fields.Date(string="Plan of Test Ride")
    avg_range=fields.Float(string="Average Range of Customer")
    test_ride_location=fields.Char(string="Test Ride Location")
    test_ride_status=fields.Selection([
        ('yes', 'YES'), ('no', 'NO')],string='Test Ride Status')
    
    # Customer Enquiry
    mode_of_purchase=fields.Selection([
        ('cash', 'Cash'), ('finance', 'Finance'),('exchange','Exchange'),('self_credit','Self-Credit')],string='Mode Of Purchase')
    type_of_enquiry=fields.Selection([
        ('hot', 'Hot'), ('warm', 'Warm'),('cold','Cold')],string='Type Of Enquiry')
    test_ride_done=fields.Selection([
        ('yes', 'YES'), ('no', 'NO')],string='Test Ride Done')
    generated_enquiry=fields.Many2one('product.product','Generated Enquiry')
    showroom_enquiry=fields.Many2one('product.product','Showroom Enquiry')
    color_of_enquiry=fields.Selection([
        ('cosmic_black', 'Cosmic Black'), 
        ('true_red', 'True Red'),
        ('salt_green','Salt Green'),
        ('steel_white','Steel White'),
        ('lunar_grey','Lunar Grey'),
        ('space_grey','Space Grey'),
        ],string='Color')
    
    #Existing Vehicle
    brand_existing=fields.Many2one('product.brand','Brand')
    model_existing=fields.Many2one('product.product','Model')
    
    @api.model
    def year_selection(self):
        year = 2000 # replace 2000 with your a start year
        year_list = []
        while year != datetime.now().year + 1: # to get current year as end year
            year_list.append((str(year), str(year)))
            year += 1
        return year_list

    year_existing = fields.Selection(
        selection='year_selection',
        string="Year",
        default=str(datetime.now().year), # current year
    )
    
    #Valuation
    company_id = fields.Many2one('res.company', store=True, copy=False,
                                string="Company",
                                default=lambda self: self.env.user.company_id.id)
    currency_id = fields.Many2one('res.currency', string="Currency",
                                 related='company_id.currency_id',
                                 default=lambda
                                 self: self.env.user.company_id.currency_id.id)
    expected_price=fields.Monetary(string='Expected Price')
    offered_price=fields.Monetary(string='Offered Price')
    


