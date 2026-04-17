# -*- coding: utf-8 -*-
{
    'name': 'Import Order Lines',
    'version': '19.0.0.1.0',
    'summary': 'Import Order Lines',
    'application': True,
    'depends': ['sale','product'],
    'data': [
        'security/ir.model.access.csv',
        'wizard/order_line_views.xml',
        'views/sale_order_inherit_views.xml',
    ]
}
