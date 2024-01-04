# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.tools.float_utils import float_round


class HrLeaveChange(models.Model):
    _inherit = 'hr.leave'
    
    custom_hour_from = fields.Selection([
        ('1','1'),('2','2'),
        ('3','3'),('4','4'),
        ('5','5'),('6','6'),
        ('7','7'),('8','8'),
        ('9','9'),('10','10'),
        ('11','11'),('12','12')],string="Hour")
    custom_min_from = fields.Selection([
        ('0','00'),('1','01'),('2','02'),('3','03'),('4','04'),('5','05'),('6','06'),('7','07'),('8','08'),('9','09'),('10','10'),
        ('11','11'),('12','12'),('13','13'),('14','14'),('15','15'),('16','16'),('17','17'),('18','18'),('19','19'),('20','20'),
        ('21','21'),('22','22'),('23','23'),('24','24'),('25','25'),('26','26'),('27','27'),('28','28'),('29','29'),('30','30'),
        ('31','31'),('32','32'),('33','33'),('34','34'),('35','35'),('36','36'),('37','37'),('38','38'),('39','39'),('40','40'),
        ('41','41'),('42','42'),('43','43'),('44','44'),('45','45'),('46','46'),('47','47'),('48','48'),('49','49'),('50','50'),
        ('51','51'),('52','52'),('53','53'),('54','54'),('55','55'),('56','56'),('57','57'),('58','58'),('59','59')],string="Min")
    am_pm_from = fields.Selection([('am', 'AM'),('pm','PM')])
    
    custom_hour_to =  fields.Selection([
        ('1','1'),('2','2'),
        ('3','3'),('4','4'),
        ('5','5'),('6','6'),
        ('7','7'),('8','8'),
        ('9','9'),('10','10'),
        ('11','11'),('12','12')],string="Hour")
    custom_min_to = fields.Selection([
        ('0','00'),('1','01'),('2','02'),('3','03'),('4','04'),('5','05'),('6','06'),('7','07'),('8','08'),('9','09'),('10','10'),
        ('11','11'),('12','12'),('13','13'),('14','14'),('15','15'),('16','16'),('17','17'),('18','18'),('19','19'),('20','20'),
        ('21','21'),('22','22'),('23','23'),('24','24'),('25','25'),('26','26'),('27','27'),('28','28'),('29','29'),('30','30'),
        ('31','31'),('32','32'),('33','33'),('34','34'),('35','35'),('36','36'),('37','37'),('38','38'),('39','39'),('40','40'),
        ('41','41'),('42','42'),('43','43'),('44','44'),('45','45'),('46','46'),('47','47'),('48','48'),('49','49'),('50','50'),
        ('51','51'),('52','52'),('53','53'),('54','54'),('55','55'),('56','56'),('57','57'),('58','58'),('59','59')],string="Min")
    am_pm_to = fields.Selection([('am', 'AM'),('pm','PM')])
    
    request_hour_from = fields.Float(compute="calculate_hour_from")
    request_hour_to = fields.Float(compute="calculate_hour_to")
    
    @api.depends('custom_hour_from','custom_min_from','am_pm_from')   
    def calculate_hour_from(self):   
        for rec in self:
            custom_hour_from=int(rec.custom_hour_from)
            custom_min_from=int(rec.custom_min_from)
            if rec.am_pm_from=="am":
                if custom_hour_from==12:
                    hrc=float((custom_min_from)/60)
                    rec.request_hour_from =str(hrc)
                else:
                    hrc=float((((custom_hour_from)*60)+(custom_min_from)))
                    request_hour_from =float((hrc/60))
                    rec.request_hour_from =str(request_hour_from)
            else:
                if custom_hour_from==12:
                    hrc=float((((custom_hour_from)*60)+(custom_min_from)))
                    request_hour_from =float((hrc/60))
                    rec.request_hour_from =str(request_hour_from)  
                else:
                    hrc=float(((((custom_hour_from+12))*60)+(custom_min_from)))
                    request_hour_from =float((hrc/60))
                    rec.request_hour_from =str(request_hour_from)
         
    @api.depends('custom_hour_to','custom_min_to','am_pm_to')   
    def calculate_hour_to(self):   
        for rec in self:
            custom_hour_to=int(rec.custom_hour_to)
            custom_min_to=int(rec.custom_min_to)
            if rec.am_pm_to=="am":
                if custom_hour_to==12:
                    hrc=float((custom_min_to)/60)
                    rec.request_hour_to =str(hrc)
                    
                    
                else:
                    hrc=float((((custom_hour_to)*60)+(custom_min_to)))
                    request_hour_to =float((hrc/60))
                    rec.request_hour_to =str(request_hour_to)
                    
            else:
                if custom_hour_to==12:
                    hrc=float((((custom_hour_to)*60)+(custom_min_to)))
                    request_hour_to =float((hrc/60))
                    rec.request_hour_to =str(request_hour_to)
                    
                else:
                    hrc=float(((((custom_hour_to+12))*60)+(custom_min_to)))
                    request_hour_to =float((hrc/60))
                    rec.request_hour_to =str(request_hour_to)


    @api.depends('number_of_hours_display', 'number_of_days_display')
    def _compute_duration_display(self):
        for leave in self:
            leave.duration_display = '%g %s' % (
                (float_round(leave.number_of_hours_display, precision_digits=5)
                if leave.leave_type_request_unit == 'hour'
                else float_round(leave.number_of_days_display, precision_digits=6)),
                _('hours') if leave.leave_type_request_unit == 'hour' else _('days'))
