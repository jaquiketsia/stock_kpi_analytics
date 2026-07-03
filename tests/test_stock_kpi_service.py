# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestStockKpiService(TransactionCase):
    """Vérifie que stock.kpi.service calcule des KPI corrects et cohérents,
    puisque ce service est le point d'entrée unique utilisé par le
    dashboard, le rapport PDF et l'export Excel.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.service = cls.env['stock.kpi.service']
        cls.company = cls.env.company
        cls.company.stock_kpi_default_surstock_threshold = 50.0

        cls.warehouse = cls.env['stock.warehouse'].search(
            [('company_id', '=', cls.company.id)], limit=1)
        cls.location = cls.warehouse.lot_stock_id

        cls.category_a = cls.env['product.category'].create({'name': 'Catégorie Test A'})
        cls.category_b = cls.env['product.category'].create({'name': 'Catégorie Test B'})

        cls.product_ok = cls.env['product.product'].create({
            'name': 'Produit OK',
            'type': 'product',
            'categ_id': cls.category_a.id,
            'standard_price': 100.0,
        })
        cls.product_rupture = cls.env['product.product'].create({
            'name': 'Produit Rupture',
            'type': 'product',
            'categ_id': cls.category_a.id,
            'standard_price': 200.0,
        })
        cls.product_surstock = cls.env['product.product'].create({
            'name': 'Produit Surstock',
            'type': 'product',
            'categ_id': cls.category_b.id,
            'standard_price': 10.0,
        })

        Quant = cls.env['stock.quant']
        # Produit OK : quantité raisonnable, sous le seuil de surstock
        Quant._update_available_quantity(cls.product_ok, cls.location, 10.0)
        # Produit Rupture : volontairement laissé à 0 (aucun mouvement créé)
        # Produit Surstock : dépasse le seuil global (50)
        Quant._update_available_quantity(cls.product_surstock, cls.location, 80.0)

    def test_product_lines_quantities_and_values(self):
        lines = self.service.get_product_lines(company_id=self.company.id)
        by_name = {l['name']: l for l in lines}

        self.assertIn('Produit OK', by_name)
        self.assertEqual(by_name['Produit OK']['qty'], 10.0)
        self.assertEqual(by_name['Produit OK']['value'], 1000.0)

        self.assertIn('Produit Surstock', by_name)
        self.assertEqual(by_name['Produit Surstock']['qty'], 80.0)

    def test_status_rupture_and_surstock(self):
        lines = self.service.get_product_lines(company_id=self.company.id)
        by_name = {l['name']: l for l in lines}

        self.assertEqual(by_name['Produit OK']['status'], 'ok')
        self.assertEqual(by_name['Produit Surstock']['status'], 'surstock')
        # Produit Rupture n'a aucun quant : il n'apparaît pas dans les lignes
        # (seuls les produits avec un mouvement de stock sont listés), ce qui
        # est le comportement attendu de _get_quant_domain (quantity != 0).
        self.assertNotIn('Produit Rupture', by_name)

    def test_kpi_summary_counts(self):
        kpi = self.service.get_kpi_summary(company_id=self.company.id)
        self.assertEqual(kpi['surstock_count'], 1)
        self.assertGreaterEqual(kpi['total_articles'], 2)
        self.assertGreater(kpi['total_value'], 0)

    def test_category_filter(self):
        lines_a = self.service.get_product_lines(
            category_id=self.category_a.id, company_id=self.company.id)
        names_a = {l['name'] for l in lines_a}
        self.assertIn('Produit OK', names_a)
        self.assertNotIn('Produit Surstock', names_a)

    def test_warehouse_filter(self):
        lines = self.service.get_product_lines(
            warehouse_id=self.warehouse.id, company_id=self.company.id)
        self.assertTrue(len(lines) >= 2)

    def test_category_breakdown_sorted_desc(self):
        breakdown = self.service.get_category_breakdown(company_id=self.company.id)
        values = [b['value'] for b in breakdown]
        self.assertEqual(values, sorted(values, reverse=True))

    def test_orderpoint_overrides_default_threshold(self):
        """Un orderpoint avec un max_qty doit primer sur le seuil global."""
        self.env['stock.warehouse.orderpoint'].create({
            'name': 'OP Produit OK',
            'product_id': self.product_ok.id,
            'location_id': self.location.id,
            'product_min_qty': 0,
            'product_max_qty': 5,
        })
        lines = self.service.get_product_lines(company_id=self.company.id)
        by_name = {l['name']: l for l in lines}
        # Produit OK a 10 en stock, max_qty orderpoint = 5 => doit devenir surstock
        self.assertEqual(by_name['Produit OK']['status'], 'surstock')