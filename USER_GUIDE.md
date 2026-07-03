📘 GUIDE UTILISATEUR : MODULE STOCK KPI ANALYTICS
Ce guide pratique explique comment utiliser le tableau de bord et piloter les alertes de stock dans Odoo 19.

1. Consulter le Tableau de Bord des KPI
Pour suivre l'état de vos stocks en temps réel :

Allez dans le menu Inventaire ➔ Analyse ➔ Tableau de bord KPI.

Ce que vous voyez : Des graphiques et des indicateurs clairs mettant en évidence les articles en Surstock (jaune) et en Rupture de stock (rouge).

2. Forcer une Mise à Jour Manuelle
Bien que le système analyse les stocks automatiquement toutes les nuits, vous pouvez actualiser les données à tout moment :

Cliquez sur le bouton "Mettre à jour" situé en haut du tableau de bord.

Les indicateurs et les listes d'anomalies se recalculent instantanément avec les dernières ventes et réceptions.

3. Générer le Rapport PDF Paramétrable
Pour extraire un état des lieux sur-mesure pour vos réunions :

Cliquez sur le bouton "Imprimer l'analyse de stock" (ou via l'assistant/wizard dédié).

Paramétrez votre recherche : Dans la fenêtre qui s'ouvre, sélectionnez vos filtres :

Plage de dates (ex: du 01/06 au 30/06)

Catégorie d'articles spécifique

Entrepôt (ex: Dépôt Douala)

Cliquez sur "Générer le PDF". Un document propre et mis en page se télécharge automatiquement.

4. Recevoir les Alertes Automatiques par Email
Fonctionnement : Chaque matin, une tâche d'arrière-plan vérifie l'état de l'entrepôt.

Si des anomalies graves sont détectées, un e-mail récapitulatif listant les 10 articles les plus critiques (Ruptures/Surstocks) est envoyé directement dans votre boîte de réception.

Note : Assurez-vous que le serveur de messagerie sortant (SMTP) est configuré dans les paramètres d'Odoo pour recevoir ces e-mails.