# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestStockReportWizard(TransactionCase):
    """Vérifie que le wizard retourne bien une action de rapport PDF
    et une action d'URL pour l'export Excel, sans erreur.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.warehouse = cls.env['stock.warehouse'].search([], limit=1)
        cls.category = cls.env['product.category'].search([], limit=1)

    def test_action_print_pdf_returns_report_action(self):
        wizard = self.env['stock.report.wizard'].create({
            'warehouse_id': self.warehouse.id,
            'category_id': self.category.id,
        })
        action = wizard.action_print_pdf()
        self.assertEqual(action.get('report_name'),
                          'stock_kpi_analytics.report_stock_analysis_document')

    def test_action_export_excel_returns_url_action(self):
        wizard = self.env['stock.report.wizard'].create({
            'warehouse_id': self.warehouse.id,
        })
        action = wizard.action_export_excel()
        self.assertEqual(action['type'], 'ir.actions.act_url')
        self.assertIn('/stock_kpi_analytics/export_excel', action['url'])
        self.assertIn(f'warehouse_id={self.warehouse.id}', action['url'])

    def test_wizard_default_date_is_today(self):
        wizard = self.env['stock.report.wizard'].create({})
        self.assertTrue(wizard.date_analysis)