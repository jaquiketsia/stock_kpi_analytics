# 📨 Guide de Configuration d'Exploitation : Système d'Alertes et Messagerie

Ce document technique est destiné au gestionnaire des stocks et à l'administrateur du système. Il détaille l'ensemble des étapes obligatoires pour rendre opérationnel le moteur d'alertes automatiques (Ruptures et Surstocks) et permettre l'envoi effectif des e-mails depuis la plateforme Odoo.

---

## 🛠️ Étape 1 : Élimination des Blocages de Domaine (Alias Système)

Par défaut, Odoo génère des notifications internes avec un domaine fictif (`@example.com`), ce qui provoque le rejet systématique des e-mails par les serveurs distants (Statut : *Échec de l'envoi*).

1. Connectez-vous sur l'instance Odoo avec un compte Administrateur.
2. Accédez au menu **Paramètres > Paramètres généraux**.
3. Faites défiler la page jusqu'à la section **Messagerie (Discuss)**.
4. Repérez le champ **Domaine alias** (généralement pré-rempli avec `example.com`).
5. Remplacez-le par le domaine officiel de l'entreprise ou un domaine local générique (ex: `votre-entreprise.com` ou `localhost.com`).
6. Cliquez sur le bouton **Sauvegarder** en haut à gauche.

---

## 🔌 Étape 2 : Configuration du Serveur de Messagerie Sortant (SMTP)

Pour qu'Odoo puisse acheminer les e-mails d'alertes vers l'extérieur, il doit être connecté à un relais de messagerie valide.

### Accès au menu technique :
1. Dans les **Paramètres généraux**, descendez tout en bas et cliquez sur **Activer le mode développeur**.
2. Revenez tout en haut, puis allez dans le menu **Technique > Serveurs de messagerie sortants** (sous la catégorie *Suivi de la messagerie*).
3. Cliquez sur le bouton **Nouveau**.

### Renseignement des paramètres SMTP :
* **Description :** `Serveur Envoi Alertes KPI`
* **Priorité :** `10`
* **Serveur SMTP :** *L'adresse du fournisseur de messagerie* (ex: `smtp.gmail.com`, `smtp.office365.com` ou l'adresse du serveur d'entreprise).
* **Port :** `465` (avec SSL/TLS) ou `587` (avec STARTTLS).
* **Sécurité :** Sélectionnez `SSL/TLS` ou `STARTTLS` selon le fournisseur choisi.
* **Nom d'utilisateur :** L'adresse e-mail professionnelle configurée pour l'envoi (ex: `notifications@votre-entreprise.com`).
* **Mot de passe :** Le mot de passe de messagerie (ou un mot de passe d'application si la double authentification est activée).

### Validation :
* Cliquez impérativement sur le bouton **Tester la connexion** situé en haut à gauche.
* Un message de confirmation doit apparaître. Si le test réussit, le canal d'envoi est validé.

---

## 👤 Étape 3 : Affectation du Responsable des Alertes KPI

Le module exécute une cascade de décision pour trouver le seuil critique (par catégorie de produit ou par entrepôt) puis envoie l'alerte à l'adresse e-mail du profil utilisateur configuré comme responsable.

1. Allez dans le module **Inventaire > Configuration > Paramètres**.
2. Faites défiler la page jusqu'à la section spécifique dédiée au module **Stock KPI Analytics**.
3. Dans le champ de sélection **Responsable des alertes KPI**, choisissez l'utilisateur qui doit centraliser les rapports d'anomalies de stock (ex: `Administrator`).
4. Cliquez sur **Sauvegarder**.

> ⚠️ **Important :** Vérifiez que la fiche de cet utilisateur (**Paramètres > Utilisateurs et Sociétés > Utilisateurs**) contient bien une adresse e-mail réelle, valide et consultée dans le champ **Courriel** (ex: `gestionnaire-stock@votre-entreprise.com`).

---

## 🔄 Étape 4 : Maintenance et Suivi des Flux d'E-mails

En cas de doute sur la bonne distribution d'une alerte de stock, le gestionnaire peut auditer la file d'attente d'Odoo :

1. Allez dans **Paramètres > Technique > E-mails**.
2. La liste de tous les e-mails générés par le système s'affiche avec leur statut :
   * **Sortant :** En cours de traitement par le planificateur de tâches d'Odoo.
   * **Envoyé :** Le mail a quitté Odoo avec succès et a été accepté par le serveur SMTP.
   * **Échec de l'envoi :** Une erreur de communication est survenue.
3. En cas d'échec (couleur rouge), ouvrez l'e-mail concerné et consultez l'onglet **Motif de l'échec** pour obtenir le rapport d'erreur technique brut (ex: problème d'authentification, mot de passe incorrect, refus de connexion).
4. Après correction de la configuration, cliquez sur **Réessayer** pour relancer l'envoi de l'alerte de stock en attente.