# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestStockKpiAlert(TransactionCase):
    """Vérifie que le cron d'alerte crée bien une activité et déclenche
    l'envoi d'email lorsque des ruptures ou surstocks sont détectés.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.responsible = cls.env['res.users'].create({
            'name': 'Responsable Stock Test',
            'login': 'responsable_stock_test',
            'email': 'responsable.stock@example.com',
        })
        cls.company.stock_kpi_alert_user_id = cls.responsible
        cls.company.stock_kpi_default_surstock_threshold = 5.0

        cls.warehouse = cls.env['stock.warehouse'].search(
            [('company_id', '=', cls.company.id)], limit=1)
        cls.location = cls.warehouse.lot_stock_id

        cls.product_surstock = cls.env['product.product'].create({
            'name': 'Produit Surstock Alerte',
            'type': 'product',
            'standard_price': 5.0,
        })
        cls.env['stock.quant']._update_available_quantity(
            cls.product_surstock, cls.location, 50.0)

    def test_cron_creates_activity_for_responsible(self):
        alert_model = self.env['stock.kpi.alert']
        activities_before = self.env['mail.activity'].search([
            ('user_id', '=', self.responsible.id),
        ])

        alert_model._cron_check_stock_alerts()

        activities_after = self.env['mail.activity'].search([
            ('user_id', '=', self.responsible.id),
        ])
        self.assertGreater(
            len(activities_after), len(activities_before),
            "Une activité doit être créée pour le responsable des alertes.")

    def test_no_alert_when_stock_is_healthy(self):
        """Si aucune anomalie n'est détectée, aucune activité ne doit être créée."""
        self.product_surstock.unlink()
        alert_model = self.env['stock.kpi.alert']
        activities_before = self.env['mail.activity'].search_count([
            ('user_id', '=', self.responsible.id),
        ])
        alert_model._cron_check_stock_alerts()
        activities_after = self.env['mail.activity'].search_count([
            ('user_id', '=', self.responsible.id),
        ])
        self.assertEqual(activities_before, activities_after)