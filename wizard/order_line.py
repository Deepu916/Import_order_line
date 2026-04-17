# -*- coding: utf-8 -*-
"""Order Line Model"""
import base64
from io import BytesIO
import openpyxl
from odoo import  fields, models


class OrderLine(models.TransientModel):
    """Order Line Model"""
    _name = 'order.line'

    xls_file = fields.Binary(string="Import Sale Order Lines",required=True)
    sale_order_id = fields.Many2one('sale.order', string="Sale Order Id")

    def action_import(self):
        """Import Sale Order Lines"""
        if not self.xls_file:
            return
        sale_order_line = self.env['sale.order.line']
        data = base64.b64decode(self.xls_file)
        stream = BytesIO(data)
        workbook = openpyxl.load_workbook(stream,data_only=True)
        sheet = workbook.active
        order_lines = []
        unit = self.env['uom.uom'].search([('name', '=', 'Units')])
        print(unit)
        for row in sheet.iter_rows(min_row=2,values_only=True):
            product_name = row[0]
            product_qty = row[1]
            product_unit = row[2]
            product_description = row[3]
            product_price = row[4]
            order_lines.append({'product_id':product_name,
                                    'product_uom_qty':product_qty,
                                    'product_uom_id':product_unit,
                                    'name':product_description,
                                    'price_unit':product_price,
                                    })
        for product in order_lines:
            pro = self.env['product.product'].search([
                ('product_tmpl_id.name', '=', product['product_id'])], limit=1)
            uom = self.env['uom.uom'].search([('name', '=', product['product_uom_id'])], limit=1)
            print(uom)

            # Creating product
            if not pro:
                pro = self.env['product.product'].create({
                    'name': product['product_id'],
                    'type': 'consu',
                    'lst_price': product['price_unit'],
                    'description_sale':product['name'] or 'No description provided',
                })

            # creating UoM
            if  not uom and product['product_uom_id'] != None:
                uom = self.env['uom.uom'].create({
                    'name': product['product_uom_id'],
                    'relative_uom_id': unit.id
                })

            # existing sale order line check
            existing_lines = self.env['sale.order.line'].search(
                [('order_id', '=', self.sale_order_id.id),
                 ('product_id','=',pro.id),('product_uom_id','=',uom.id)])
            if existing_lines:
                existing_lines.product_uom_qty += product['product_uom_qty']
                existing_lines.price_unit = product['price_unit']
            else:
                sale_order_line.create({
                    'order_id': self.sale_order_id.id,
                    'product_id': pro.id,
                    'product_uom_qty': product['product_uom_qty'] or unit.id,
                    'product_uom_id': uom.id or unit.id,
                    'name': product['name'] or 'No description provided',
                    'price_unit': product['price_unit'] or unit.id,
                })
