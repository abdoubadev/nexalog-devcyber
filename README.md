# Nexalog Solutions — DevCyber

**NexaTrack | Architecture, développement sécurisé, tests logiciels et cybersécurité**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?logo=flask&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Debian](https://img.shields.io/badge/Debian-A81D33?logo=debian&logoColor=white)
![QA](https://img.shields.io/badge/Tests%20de%20s%C3%A9curit%C3%A9-8%2F8-2E7D32)
![Statut](https://img.shields.io/badge/Projet-laboratoire%20en%20validation-D97706)

## Présentation

Nexalog Solutions est une PME logistique fictive de 100 collaborateurs. Ce projet fil rouge DevCyber consiste à concevoir, déployer et sécuriser son système d'information, du réseau à l'application métier **NexaTrack**.

Le projet associe infrastructure virtualisée, administration système et réseau, gestion des identités, développement sécurisé, audit, qualification logicielle, supervision, sensibilisation et continuité d'activité.

> **Périmètre pédagogique :** machines, comptes et données fictifs, sous contrôle de l'apprenant. Aucun test offensif ne doit viser Internet, une organisation réelle ou un système non autorisé. Les résultats décrivent les essais effectués dans ce laboratoire, pas une certification de conformité ni une aptitude à la production. État de la documentation : 22 décembre 2026.

## Architecture logique

![Architecture logique de Nexalog Solutions, segmentation et bastion Guacamole](docs/architecture/nexalog-architecture.svg)

![Flux réseau, administration, application et supervision](docs/architecture/nexalog-flux.svg)

[Source modifiable Draw.io](docs/architecture/nexalog.drawio) — deux onglets : architecture réseau et flux de sécurité. Version 1.0 du 22 décembre 2026 : les aperçus vectoriels et le fichier Draw.io représentent le même modèle, avec les six connexions Guacamole validées (deux RDP et quatre SSH).

### Plan d'adressage

Domaine : `nexalog.test`. Sept VM internes et une VM pfSense, sur VMware Workstation. Chaque réseau interne possède une passerelle `.1`.

| Zone | Réseau | Machines et services |
| --- | --- | --- |
| MANAGEMENT | 10.10.60.0/24 | NXL-ADM-01 (10.10.60.10) : bastion Guacamole, SSH, mini-SOC et copies de sauvegarde ; PC physique 10.10.60.2 |
| USERS | 10.10.10.0/24 | NXL-PC-01 (10.10.10.110, bail observé) : Windows 11 intégré au domaine, navigateur et Thunderbird |
| SERVERS | 10.10.20.0/24 | NXL-DC-01 (10.10.20.10) : AD DS, DNS, DHCP, GPO ; NXL-MAIL-01 (10.10.20.20) : Postfix et Dovecot |
| DMZ | 10.10.30.0/24 | NXL-WEB-01 (10.10.30.10) : Nginx, ModSecurity / OWASP CRS, HTTPS et supervision |
| BACKEND | 10.10.40.0/24 | NXL-APP-01 (10.10.40.10) : Flask, Gunicorn, NexaTrack |
| DATABASE | 10.10.50.0/24 | NXL-DB-01 (10.10.50.10) : PostgreSQL |

### Principaux flux

| Source → destination | Protocole | Usage et état |
| --- | --- | --- |
| Poste utilisateur → WEB | HTTPS 443 | Accès fonctionnel à NexaTrack |
| WEB → APP | HTTP 8000 | Reverse proxy sur réseau cloisonné ; flux interne non chiffré |
| APP → DB | PostgreSQL TLS 5432 | Chiffrement configuré avec `sslmode=require` ; identité du serveur non vérifiée |
| Poste utilisateur → MAIL | SMTP 587 STARTTLS / IMAPS 993 | Envoi authentifié et réception chiffrée |
| Poste utilisateur → DC | AD / DNS | Gestion du domaine et résolution interne |
| PC administrateur → ADM | HTTPS 443 / SSH 22 | Guacamole et maintenance SSH par clé |
| Guacamole → Debian | SSH 22 | WEB, APP, DB et MAIL : connexions SSH réussies via Guacamole |
| Guacamole → Windows | RDP 3389 / NLA | DC et PC : connexions RDP réussies après remédiation |

Le filtrage suit le principe de moindre privilège. Les essais depuis NXL-PC-01 ont notamment montré que le backend et la base n'étaient pas directement joignables. Le WAN VMware NAT est conservé. L'accès Internet de NXL-PC-01, initialement ouvert pour préparer les composants, est maintenu par choix pour simuler un poste d'entreprise. Il passe par le filtrage pfSense ; le laboratoire reste segmenté, mais n'est pas entièrement hors ligne. Le brief exige un laboratoire isolé : ce choix et le contrôle final de l'absence d'exposition des services internes doivent être justifiés. Aucun pentest ni exercice de phishing ne vise des systèmes externes.

### Bastion Guacamole : validation des accès

| Cible | Adresse | Protocole | Résultat |
| --- | --- | --- | --- |
| NXL-PC-01 | 10.10.10.110 | RDP 3389 / NLA | Connexion réussie |
| NXL-DC-01 | 10.10.20.10 | RDP 3389 / NLA | Connexion réussie |
| NXL-WEB-01 | 10.10.30.10 | SSH 22 | Connexion réussie |
| NXL-APP-01 | 10.10.40.10 | SSH 22 | Connexion réussie |
| NXL-DB-01 | 10.10.50.10 | SSH 22 | Connexion réussie |
| NXL-MAIL-01 | 10.10.20.20 | SSH 22 | Connexion réussie |

Le diagnostic du poste Windows a isolé un flux absent dans la chaîne `forward` de nftables sur ADM. Deux règles ciblées pour le trafic RDP de guacd vers le poste et son retour établi ont été ajoutées et sauvegardées dans la configuration persistante. Le test TCP 3389 est passé d'inaccessible à accessible, puis l'ouverture du bureau Windows a été confirmée. Pour le DC, le flux TCP était déjà accessible ; la connexion a réussi après modification du mot de passe AD. NLA et le contrôle du certificat restent configurés. Les six connexions sont confirmées individuellement ; leur usage simultané, la relecture des enregistrements et le renouvellement de la sauvegarde Guacamole restent des contrôles distincts.

## Technologies et compétences

| Domaine | Technologies / pratiques |
| --- | --- |
| Réseau et virtualisation | VMware Workstation, pfSense, TCP/IP, DNS, DHCP, segmentation |
| Systèmes | Windows Server, Windows 11, Debian 13, systemd, nftables, Windows Defender Firewall |
| Identités et accès | Active Directory, GPO, groupes, privilèges, OpenSSH, Guacamole 1.6.0, Docker Compose |
| Messagerie | Postfix, Dovecot, Thunderbird, SMTP AUTH / STARTTLS, IMAPS |
| Développement | Python, Flask, HTML, CSS, SQL, psycopg2, Gunicorn |
| Sécurité Web | Nginx, TLS, ModSecurity, OWASP Core Rule Set, CSRF, contrôle d'accès |
| Données | PostgreSQL, schéma relationnel, permissions, sauvegarde / restauration |
| QA, supervision et versioning | unittest, client de test Flask, Bash, PowerShell, Python, journaux, Git / GitHub |

## NexaTrack : application métier sécurisée

- Authentification applicative, distincte des comptes AD, et gestion de rôles utilisateur / administrateur.
- Tableau de bord, consultation et création des expéditions, statuts et propriétaire de chaque expédition.
- Requêtes SQL paramétrées, hachage des mots de passe via Werkzeug, protections CSRF, limitation de taille des entrées, cookies Secure / HttpOnly / SameSite.
- Contrôle d'autorisation côté serveur : un utilisateur ordinaire ne peut consulter que ses expéditions ; l'administrateur dispose d'un accès global.
- Secrets conservés hors du dépôt, utilisateur de service dédié, permissions PostgreSQL limitées.
- Page de sensibilisation interne, sans formulaire de collecte d'identifiants, et route `/health`.

## Audit, remédiation et qualification

Les essais en boîte grise ont été menés uniquement sur les cibles fictives autorisées. Les deux écarts initiaux documentés concernaient l'accès horizontal non autorisé (IDOR) et la confiance du certificat HTTPS.

| Vérification | Avant / après | Résultat observé |
| --- | --- | --- |
| Autorisation sur les expéditions | Une expédition d'un autre utilisateur était accessible en HTTP 200 | Contrôle propriétaire / rôle ajouté ; accès interdit HTTP 404, événement `ACCESS_DENIED` |
| HTTPS | Certificat de laboratoire non reconnu par le poste | Certificat public vérifié et configuré dans le magasin de confiance ; pas de contournement de la validation TLS |
| WAF | Requête de contrôle autorisée, requête XSS de test filtrée | HTTP 403 pour l'entrée hostile |
| Segmentation | Tentatives depuis USERS vers APP et DB | Connexions TCP 8000 et 5432 bloquées |
| Authentification / erreurs | Accès anonyme, entrée inhabituelle, ressource inexistante | Pas de contournement constaté dans les scénarios testés |

Le contrôle objet côté serveur corrige le défaut, indépendamment du WAF : le WAF filtre les requêtes, mais ne connaît pas la propriété métier de chaque expédition.

### Tests automatisés de sécurité et de non-régression

Script : [tests/security/test_security.py](tests/security/test_security.py).

| Scénario | Résultat attendu |
| --- | --- |
| Disponibilité et base de données | HTTP 200, base OK |
| Accès sans authentification | Redirection ou refus (302 / 401 / 403) |
| Utilisateur demo1 : sa propre expédition | HTTP 200 |
| Utilisateur demo1 : expédition de demo2 | HTTP 404 |
| Utilisateur demo2 : sa propre expédition | HTTP 200 |
| Utilisateur demo2 : expédition de demo1 | HTTP 404 |
| Administrateur : deux expéditions | HTTP 200 dans les deux cas |
| Ressource inexistante | HTTP 404 |

**Résultat observé après remédiation : 8/8 réussis, 0 échec, 0,544 s (100 % des scénarios exécutés).** Après ajout de la fonctionnalité de sensibilisation : 8/8 réussis en 0,571 s.

Ces tests sont des tests d'intégration Flask avec des sessions contrôlées et la base PostgreSQL réelle du laboratoire. Ils ne traversent pas Nginx, le WAF ou TLS et ne testent pas une ouverture de session réelle. Les essais manuels réseau / HTTPS / WAF complètent cette couverture. Le taux de réussite ne mesure ni toute la sécurité de l'application ni une couverture de code exhaustive.

## Messagerie et sensibilisation

La messagerie interne utilise deux comptes fictifs de test. L'envoi authentifié via SMTP STARTTLS et la réception IMAPS ont été validés. Thunderbird, sur NXL-PC-01, a permis de visualiser le courriel de sensibilisation reçu dans la boîte du compte de test.

- Message interne contenant un lien HTTPS vers `/sensibilisation`.
- Informations de prévention et bouton de signalement.
- Journaux `AWARENESS_PAGE_VIEW` et `AWARENESS_REPORTED`.
- Aucune collecte de mot de passe ni envoi hors du domaine fictif.

Les événements dénombrés ne constituent pas des statistiques par salarié : il s'agit d'actions de test, éventuellement répétées. Le taux d'ouverture, de clic unique et de saisie n'a pas été mesuré au niveau d'une véritable population.

## Supervision, détection et sauvegarde

| Composant | Mise en œuvre et résultat |
| --- | --- |
| Mini-SOC | Collecte manuelle des journaux WAF et applicatifs sur ADM ; analyse Python et alertes à partir des accès refusés et requêtes bloquées |
| Analyse observée | 3 accès refusés, 1 blocage WAF, 5 consultations de sensibilisation et 5 signalements dans les extraits collectés |
| Disponibilité | Script HTTPS `/health` avec validation du certificat, timer systemd toutes les 60 s |
| Incident simulé | Arrêt contrôlé de NexaTrack : erreur HTTP 502, alerte, puis retour OK après relance. 28 s entre les deux contrôles manuels observés, et non durée totale d'indisponibilité. |
| Sauvegarde NexaTrack | `pg_dump -Fc`, empreinte SHA256, copie sur ADM et restauration dans une base de test séparée. 3 utilisateurs et 2 expéditions dans les deux bases. |
| Sauvegarde Guacamole | Dump PostgreSQL, archives de configuration et d'enregistrements, règles de filtrage ; restauration de la base testée : 2 utilisateurs et 1 connexion à la date du dump. |
| Continuité | PCA/PRA documenté ; objectifs proposés RTO 4 h / RPO 24 h, non mesurés. Une restauration complète des VM sur un autre hôte n'est pas démontrée. |

Le mini-SOC est un dispositif pédagogique à collecte manuelle, pas un SIEM temps réel. Les sauvegardes copiées vers ADM restent sur le même hôte physique ; une copie indépendante hors hôte est à prévoir.

## Gouvernance et limites du projet

Une [charte informatique autonome](docs/gouvernance/charte-informatique.md) a été rédigée pour les collaborateurs fictifs : usage des ressources, comptes et mots de passe, supports amovibles, messagerie, protection des données, signalement, sauvegardes, règles de contrôle et traçabilité. Les conditions de déploiement réel, notamment l'information des salariés et la conservation des traces, nécessiteraient une validation appropriée.

| État | Périmètre |
| --- | --- |
| Réalisé | Segmentation, AD et GPO, messagerie, stack Web/WAF, remédiation applicative, tests de sécurité, sensibilisation, supervision, sauvegarde et restauration des bases, charte |
| Réalisé | Bastion Guacamole : 6/6 connexions individuelles fonctionnelles (2 RDP et 4 SSH), incidents RDP corrigés |
| À terminer | Audit AD PingCastle avant/après exigé par le brief ; contrôle final du filtrage et des accès directs, justification du maintien d'Internet sur NXL-PC-01 ; qualification des accès simultanés et relecture des enregistrements Guacamole ; renouvellement de sa sauvegarde ; analyse Bandit complète et nouveau scan SCA après correctif/déploiement |
| Améliorations | Vérification de l'identité PostgreSQL, TLS entre front et backend, PKI adaptée, centralisation continue des journaux, sauvegarde hors hôte et tests de restauration complète |

Une [revue manuelle de sécurité du code](docs/securite/revue-code.md) complète ces résultats : vérification syntaxique Python, contrôles identifiés, points d'amélioration et procédure d'analyse Bandit / pip-audit. Un contrôle SCA initial a signalé un avis sur Flask 3.1.1 ; la version 3.1.3 est désormais déclarée dans le dépôt. Le nouveau scan, la vérification du déploiement réel, les tests de non-régression après mise à jour et l'exploitation des résultats Bandit restent à documenter.

## Structure du dépôt

```text
nexalog-devcyber/
├── app/
│   ├── app.py
│   └── requirements.txt
├── database/
│   ├── schema.sql
│   └── permissions.sql
├── docs/
│   ├── architecture/
│   │   ├── nexalog.drawio
│   │   ├── nexalog-architecture.svg
│   │   └── nexalog-flux.svg
│   ├── gouvernance/charte-informatique.md
│   └── securite/revue-code.md
├── infrastructure/
│   ├── nginx/nexatrack.conf
│   ├── nftables/nftables-{30,40,50}.conf
│   └── systemd/nexatrack.service
├── monitoring/
│   ├── analyse_securite.py
│   ├── check_nexatrack.sh
│   ├── nexatrack-healthcheck.service
│   └── nexatrack-healthcheck.timer
├── tests/
│   ├── mail/test_messagerie.py
│   └── security/test_security.py
├── .gitignore
└── README.md
```

Repère de version : tag `v1.0-pre-audit` (état antérieur aux corrections). Les phases suivantes sont tracées dans les commits du dépôt. Ne pas déployer cette ancienne version vulnérable hors du laboratoire.

## Reproduire les validations dans son propre laboratoire autorisé

Ce dépôt contient le code et des exemples de configurations, pas les images VMware, certificats, mots de passe, fichiers de sauvegarde ni toutes les configurations de l'infrastructure. Il ne constitue pas un installateur automatique. Adapter les IP, chemins, comptes et règles à un laboratoire isolé.

### 1. Prérequis NexaTrack

- VM WEB, APP et DB configurées comme dans le schéma.
- Python 3 et dépendances de [app/requirements.txt](app/requirements.txt), PostgreSQL 17 (schéma exporté depuis PostgreSQL 17.12).
- Base `nexatrack`, rôle `nexatrack_app` créé par l'administrateur de base, schéma [database/schema.sql](database/schema.sql) appliqué à une base vierge, puis [database/permissions.sql](database/permissions.sql).
- Comptes et expéditions de test initialisés dans un environnement contrôlé. La fonction `seed()` demande trois mots de passe au clavier et nécessite des permissions d'initialisation supplémentaires ; ces permissions doivent être retirées avant l'exploitation. Ne pas exécuter la fonction sur des données de production. Les tests supposent notamment que les expéditions 1 et 2 appartiennent respectivement à demo1 et demo2.
- Les fichiers `/etc/nexatrack/secret-key` et `/etc/nexatrack/db-password` doivent être créés localement, protégés et lisibles uniquement par les comptes autorisés. Ne jamais les copier dans Git.
- Certificat public et clé privée TLS installés localement sous les chemins définis dans [infrastructure/nginx/nexatrack.conf](infrastructure/nginx/nexatrack.conf), configuration WAF et paquetages associés installés, service Gunicorn configuré sur APP. Examiner les fichiers nftables fournis avant application, sans remplacer aveuglément le filtrage existant.

Depuis un poste de préparation autorisé, télécharger le dépôt, puis transférer le code vers les VM prévues sans ouvrir Internet au laboratoire :

```bash
git clone https://github.com/abdoubadev/nexalog-devcyber.git
cd nexalog-devcyber
```

### 2. Exécuter les tests de sécurité

Sur **NXL-APP-01**, depuis le répertoire du dépôt lisible par l'utilisateur de service, avec les dépendances disponibles et les données de test initialisées :

```bash
sudo -u nexatrack env PYTHONPATH="$PWD/app" python3 "$PWD/tests/security/test_security.py"
```

Résultat attendu : `Ran 8 tests` puis `OK`. Le script utilise la base réelle du laboratoire ; il ne remplace pas un test de bout en bout via HTTPS.

### 3. Exécuter le test de messagerie

Sur **NXL-ADM-01**, utiliser Python 3 et le script [test_messagerie.py](tests/mail/test_messagerie.py).

**Certificat public requis** : placer une copie du certificat TLS public de NXL-MAIL-01 dans le dossier personnel de l'utilisateur qui exécute le script, sous le nom exact `~/nxl-mail.crt`. Récupérer le certificat auprès de l'administrateur du serveur ou via un canal de transfert de confiance. Il ne s'agit pas de la clé privée.

Contrôler le nom du certificat, son expiration et son empreinte avant de l'utiliser :

```bash
openssl x509 -in "$HOME/nxl-mail.crt" -noout -subject -issuer -dates -fingerprint -sha256
```

Pour le certificat du laboratoire testé, le nom attendu était `nxl-mail-01.nexalog.test`. Comparer l'empreinte obtenue à celle recueillie directement sur le serveur de confiance ; ne pas accepter de certificat non vérifié. Le script établit une résolution dédiée du nom vers 10.10.20.20 et vérifie TLS via le certificat public fourni.

```bash
python3 tests/mail/test_messagerie.py
```

Le script demande les deux mots de passe fictifs avec `getpass`, sans les afficher. Résultats attendus : SMTP authentifié, envoi OK, IMAPS authentifié, réception OK. Le test recherche le sujet du message dans la boîte ; pour une vérification stricte d'une nouvelle livraison, utiliser une boîte de test maîtrisée ou un identifiant de message unique.

### 4. Contrôler la disponibilité et analyser les événements

Sur **NXL-WEB-01**, avec le certificat public NexaTrack vérifié à l'emplacement `/etc/ssl/certs/nexatrack.crt` :

```bash
bash monitoring/check_nexatrack.sh
sudo systemctl list-timers nexatrack-healthcheck.timer --no-pager
sudo journalctl -u nexatrack-healthcheck.service -n 10 --no-pager
```

Sur **NXL-ADM-01**, avec les deux exports de journaux du laboratoire, `nexatrack-security.log` et `nexatrack-waf.log`, conservés dans le dossier privé `~/soc/logs` :

```bash
python3 monitoring/analyse_securite.py "$HOME/soc/logs"
```

Le script affiche les compteurs et signale les refus / blocages détectés. Aucun journal réel ou enregistrement Guacamole ne doit être publié.

## Hygiène du dépôt public

Ne publier ni mots de passe, ni clés privées, ni fichiers d'environnement secrets, ni dumps de bases, ni exports de comptes ou journaux, ni enregistrements de sessions. Seuls des exemples de configuration, des données fictives non sensibles, du code et la documentation du laboratoire sont destinés à ce dépôt. Le fichier `.gitignore` limite les ajouts accidentels, mais ne retire pas les fichiers déjà suivis ni les secrets de l'historique Git.

## Auteur

**Abdou BA — Ingénieur, Test & Validation logicielle | Sécurité applicative**

- [GitHub](https://github.com/abdoubadev)
- [LinkedIn](https://www.linkedin.com/in/abdouba-abdba/)
- [Portfolio QA](https://abdoubadev.github.io/portfolio-QA/)

Ce projet mobilise mon expérience en réseaux et mes compétences en développement, automatisation des tests et sécurité applicative, dans une démarche associant ingénierie, qualification logicielle et défense en profondeur.
