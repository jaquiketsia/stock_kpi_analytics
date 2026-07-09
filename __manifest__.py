# -*- coding: utf-8 -*-
{
    'name': "Stock KPI Analytics",
    'version': '19.0.1.0.0',
    'summary': "Tableaux de bord, rapports et alertes automatiques pour la gestion du stock",
    'description': """
Stock KPI Analytics
====================
Module réutilisable de génération automatique de rapports et de tableaux de
bord pour la gestion du stock et de l'inventaire.

Fonctionnalités
---------------
* Indicateurs clés de performance (valeur du stock, articles, ruptures, surstocks)
* Tableau de bord interactif intégré au menu Analyse d'Inventaire
* Rapport PDF (QWeb) filtrable par entrepôt, catégorie et date
* Export Excel des données de stock
* Alertes automatiques (activité + email) sur ruptures et surstocks
* Seuils configurables en cascade (Global, par Entrepôt, par Article)
* Compatible Odoo Community et Enterprise
    """,
    'category': 'Inventory/Inventory',
    'author': "Jacqueline Moussinga/GLS",
    'license': 'LGPL-3',
    'depends': ['stock', 'stock_account', 'web', 'mail'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/ir_cron_data.xml',
        'data/mail_template_data.xml',
        'wizard/stock_report_wizard_views.xml',
        'report/report_stock_analysis_templates.xml',
        'report/report_stock_analysis_actions.xml',
        'views/res_config_settings_views.xml',
        'views/stock_warehouse_views.xml',  # ◄── Intégration de la vue pour les seuils par dépôt
        'views/stock_kpi_dashboard_views.xml',
    ],
    'demo': [
        'demo/stock_kpi_demo.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'stock_kpi_analytics/static/src/dashboard/**/*',
            'stock_kpi_analytics/static/src/components/**/*',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}