# 📦 Module Odoo 19 : Gestion Analytique et Décisionnelle du Stock (`stock_kpi_analytics`)

## 1. Présentation du Projet
### 1.1 Contexte & Problématique
Dans les systèmes ERP modernes comme Odoo, les données de stock existent mais restent dispersées et peu exploitées sous forme d’indicateurs synthétiques. Une mauvaise visibilité des niveaux de stock peut entraîner des ruptures, des surstocks et des pertes financières. 
Ce module réutilisable répond à la problématique suivante : **Comment transformer les données brutes de stock en indicateurs clés de performance (KPI), tableaux de bord et rapports automatisés afin d’améliorer la prise de décision ?**

### 1.2 Objectif Général
Concevoir et développer un module Odoo réutilisable de génération automatique de rapports et de tableaux de bord pour la gestion du stock et de l'inventaire. Le module ne crée pas de données de stock : il interroge les modèles existants, effectue des calculs dynamiques et affiche les résultats.

---

## 2. Périmètre Fonctionnel
Le module s'articule autour des axes fonctionnels suivants :
*   **📈 Indicateurs Clés de Performance (KPI) :** Calcul en temps réel de la valeur totale du stock, du nombre total d'articles en stock, du volume d'articles en rupture de stock et d'articles en surstock.
*   **📊 Tableau de Bord Centralisé :** Présentation des indicateurs visuels à travers des cartes KPI (widgets de synthèse) et des graphiques simples de visualisation du stock sur une vue dédiée (composants OWL).
*   **📄 Rapports Automatiques :** Génération de rapports PDF via le moteur de rendu QWeb à une date donnée, entièrement filtrables par entrepôt et par catégorie de produit.
*   **🔍 Filtres et Regroupements :** Possibilité de filtrer et regrouper dynamiquement toutes les données selon l'entrepôt et la catégorie de produit.
*   **⏰ Alertes Automatiques & Tâches Planifiées :** Détection et génération automatique d'alertes visuelles pour les articles en rupture ou en surstock, déclenchées en arrière-plan via des tâches planifiées (`ir.cron`).
*   **📥 Export des Données :** Fonctionnalité d'exportation des données du tableau de bord et des rapports générés directement au format Excel.

---

## 3. Arborescence Complète du Module (47 fichiers)
Voici la structure exacte et exhaustive des fichiers composant le module `stock_kpi_analytics` :

```text
stock_kpi_analytics/
├── __init__.py
├── __manifest__.py
├── controllers/
│   ├── __init__.py
│   └── stock_export_controller.py
├── data/
│   ├── ir_cron_data.xml
│   └── mail_template_data.xml
├── demo/
│   └── stock_kpi_demo.xml
├── i18n/
│   └── stock_kpi_analytics.pot
├── models/
│   ├── __init__.py
│   ├── res_config_settings.py
│   ├── stock_kpi_alert.py
│   └── stock_kpi_service.py
├── report/
│   ├── __init__.py
│   ├── report_stock_analysis_actions.xml
│   ├── report_stock_analysis_templates.xml
│   └── stock_analysis_report.py
├── security/
│   ├── ir.model.access.csv
│   └── security.xml
├── static/
│   └── src/
│       ├── components/
│       │   ├── alerts_panel/
│       │   │   ├── alerts_panel.js
│       │   │   ├── alerts_panel.scss
│       │   │   └── alerts_panel.xml
│       │   └── kpi_card/
│       │       ├── kpi_card.js
│       │       ├── kpi_card.scss
│       │       └── kpi_card.xml
│       └── dashboard/
│           ├── stock_kpi_dashboard.js
│           ├── stock_kpi_dashboard.scss
│           └── stock_kpi_dashboard.xml
├── tests/
│   ├── __init__.py
│   ├── test_stock_kpi_alert.py
│   ├── test_stock_kpi_service.py
│   └── test_stock_report_wizard.py
├── views/
│   ├── res_config_settings_views.xml
│   └── stock_kpi_dashboard_views.xml
└── wizard/
    ├── __init__.py
    ├── stock_report_wizard.py
    └── stock_report_wizard_views.xml

4. Prérequis Système : Installation de Wkhtmltopdf (Obligatoire pour les PDF)
Pour générer correctement les rapports PDF QWeb, le gestionnaire système doit obligatoirement installer l'utilitaire Wkhtmltopdf sur le serveur hébergeant Odoo.

Sous Windows (Environnement de Développement) :
Téléchargez l'installateur officiel (version recommandée compatible avec votre architecture x64) depuis le site officiel : wkhtmltopdf.org.

Lancez l'installation et notez le chemin d'accès (par exemple : C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe).

Connecter à Odoo : Ajoutez le dossier bin de wkhtmltopdf à la variable d'environnement PATH de Windows, ou spécifiez son chemin directement dans votre fichier odoo.conf si nécessaire.

Redémarrez le serveur Odoo pour appliquer les changements.

5. Procédure d'Installation du Module
Placez le dossier stock_kpi_analytics dans le répertoire de vos modules personnalisés (customs_addons).

Assurez-vous que votre fichier de configuration odoo.conf inclut le chemin dans le paramètre :
addons_path = addons, custom_addons

Redémarrez votre serveur Odoo 19.

Activez le Mode Développeur dans l'interface web d'Odoo.

Allez dans le menu Applications ➔ Mettre à jour la liste des modules.

Recherchez stock_kpi_analytics et cliquez sur Installer.

6. Critères de Réussite & Validation
Le module est validé et considéré comme pleinement fonctionnel selon les critères suivants :

[x] Les KPI (valeur, articles, ruptures, surstocks) sont calculés de manière exacte et dynamique depuis les modèles natifs (stock.quant, product.product, etc.).

[x] Le tableau de bord en OWL est fluide, lisible et affiche correctement les graphiques de synthèse.

[x] Les rapports PDF QWeb se génèrent à la demande via l'assistant (wizard) selon les filtres sélectionnés (Entrepôt, Catégorie, Date).

[x] L'export Excel extrait correctement l'état actuel des stocks.

[x] Les alertes automatiques (cron) se déclenchent sans erreur système et les e-mails sont planifiés.