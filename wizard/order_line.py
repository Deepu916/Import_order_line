# -*- coding: utf-8 -*-
import base64
from io import BytesIO
import openpyxl
from odoo import  fields, models


class OrderLine(models.TransientModel):
    _name = 'order.line'

    xls_file = fields.Binary(string="Import Sale Order Lines",required=True)
    sale_order_id = fields.Integer(string="Sale Order Id")

    def action_import(self):
        if not self.xls_file:
            return
        sale_order_line = self.env['sale.order.line']
        data = base64.b64decode(self.xls_file)
        stream = BytesIO(data)
        wb = openpyxl.load_workbook(stream,data_only=True)
        sheet = wb.active
        order_lines = []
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
            p = self.env['product.product'].search([('product_tmpl_id.name','=',product['product_id'])], limit=1)
            print(p)
            uom = self.env['uom.uom'].search([('name', '=', product['product_uom_id'])], limit=1)
            print(uom)
            print('Break')
            sale_order_line.create({
                'order_id': self.sale_order_id,
                'product_id':  p.id,
                'product_uom_qty': product['product_uom_qty'],
                'product_uom_id': uom.id,
                'name': product['name'],
                'price_unit': product['price_unit'],
            })
