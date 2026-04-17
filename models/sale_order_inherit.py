# -*- coding: utf-8 -*-
"""Sale Order Inherit"""
from odoo import   models



class SalesOrderInherit(models.Model):
    """Sales Order Inherit"""
    _inherit = "sale.order"

    def action_import_order_line(self):
        """Import Order Lines Button Action"""
        return{
            'name':'Import Order Lines',
            'type': 'ir.actions.act_window',
            'res_model': 'order.line',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_sale_order_id': self.id},
        }
