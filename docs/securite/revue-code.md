# Revue de sécurité du dépôt — 21 décembre 2026

## Périmètre et méthode

Revue manuelle du code Python et des fichiers de configuration disponibles sur GitHub : `app/app.py`, `app/requirements.txt`, `tests/security/test_security.py`, `database/permissions.sql`, `infrastructure/nginx/nexatrack.conf`, `infrastructure/systemd/nexatrack.service` et scripts de supervision. Version du fichier applicatif examinée : blob Git `9b001d2424b7715c6e3f4634032e0c71ca3075a5`.

La syntaxe Python de l'application, de la suite de sécurité et du script d'analyse des événements a été vérifiée par analyse AST, sans exécuter le code. Les trois fichiers ont passé cette vérification. Il ne s'agit pas d'un scan de vulnérabilités.

## Contrôles identifiés

- Paramétrage des requêtes SQL pour les entrées utilisateur examinées.
- Contrôle de propriété et du rôle dans `detail()`, et filtrage des expéditions dans `dashboard()`.
- Vérification CSRF des requêtes POST, renouvellement de session à la connexion, cookies Secure, HttpOnly et SameSite.
- Hachage des mots de passe et lecture des secrets depuis le système de fichiers, hors du code.
- En-têtes HTTP de protection et TLS 1.2/1.3 sur Nginx ; restrictions du service systemd.
- Tests existants ciblant principalement la disponibilité et les autorisations d'accès aux expéditions.

## Points d'amélioration

| Priorité proposée | Constat dans le dépôt | Action et validation à prévoir |
| --- | --- | --- |
| Haute | PostgreSQL utilise `sslmode=require` ; le nom du serveur n'est pas vérifié par ce mode. | Préparer une chaîne de confiance et un certificat adapté, puis utiliser `verify-full`. Tester la connexion valide et le refus d'un certificat incorrect. |
| Haute | Aucun contrôle explicite du nombre de tentatives de connexion n'apparaît dans `login()` ni dans le fichier Nginx fourni. Des règles globales externes au dépôt peuvent exister. | Vérifier les protections réellement actives, prévoir une limitation des essais adaptée et tester son comportement dans le laboratoire. |
| Moyenne | La session transporte le rôle utilisateur ; le code examiné ne relit pas le rôle depuis la base à chaque requête. | Définir une expiration et une politique de révocation des sessions, puis tester un changement d'habilitation. |
| Moyenne | Le rôle SQL possède le droit UPDATE sur `shipments`, alors que l'application présentée ne comporte pas de route de modification. | Vérifier que ce droit est nécessaire, le retirer sinon, puis rejouer les tests. |
| Moyenne | Le flux Nginx–Gunicorn utilise HTTP dans un réseau cloisonné. | Étudier le chiffrement interne et vérifier les restrictions réseau existantes. |
| Moyenne | Les huit tests existants utilisent des sessions contrôlées, essentiellement des GET. | Étendre les tests à l'authentification réelle, à CSRF, à la validation des entrées, à la déconnexion, aux changements d'habilitation et aux parcours HTTPS. |
| À évaluer | Avant remédiation, Flask 3.1.1, psycopg2 2.9.10 et Gunicorn 23.0.0. Flask 3.1.3 est désormais déclaré dans le dépôt. | Auditer les dépendances directes et transitives, ainsi que l'environnement réellement déployé ; ne pas conclure à l'absence de vulnérabilités sans résultat. |

Ces priorités sont des appréciations de revue, pas des scores CVSS ni des vulnérabilités toutes démontrées en exécution. Aucun changement de code applicatif ou de configuration des VM n'a été appliqué à l'issue de cette revue.

## Analyse automatisée à réaliser

Sur le poste de préparation autorisé, hors des segments isolés du laboratoire, depuis une copie du dépôt et dans un environnement Python dédié :

```powershell
python -m venv .venv-audit
.\.venv-audit\Scripts\python.exe -m pip install bandit pip-audit
.\.venv-audit\Scripts\python.exe -m bandit -r app monitoring tests
.\.venv-audit\Scripts\python.exe -m pip_audit -r app/requirements.txt
```

Conserver les versions des outils, leurs résultats et la date d'exécution. Examiner les alertes et faux positifs, identifier les versions corrigées, puis tester les remédiations sur le laboratoire. Le fichier requirements ne représente pas nécessairement toutes les versions installées sur les VM ; comparer avec l'inventaire réel.

**Statut initial :** aucun scan automatisé lors de la revue manuelle. Résultats ultérieurs ci-dessous. La revue ne couvre pas l'historique Git, tous les fichiers ni la configuration active des VM.

## Références techniques

- [OWASP — Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [PostgreSQL — paramètres de connexion libpq](https://www.postgresql.org/docs/15/libpq-connect.html)
- [Bandit — documentation](https://bandit.readthedocs.io/en/latest/start.html)
- [pip-audit — documentation](https://pypi.org/project/pip-audit/)

## SCA — résultat initial et remédiation

Date du contrôle : 21 décembre 2026. Poste de préparation Windows, Python 3.12.10, pip-audit 2.10.1. Commande : `pip-audit -r app/requirements.txt`.

| Élément | Avant remédiation | Après modification du dépôt |
| --- | --- | --- |
| Flask | 3.1.1 | 3.1.3 |
| Lignes signalées par pip-audit | 2 | À mesurer |
| Identifiants distincts observés | 1 | À mesurer |
| Avis | PYSEC-2026-2151 (CVE-2026-27205, GHSA-68rp-wp8r-4726) | Correctif déclaré, nouveau scan nécessaire |

La sortie du scan affiche deux fois le même identifiant pour Flask 3.1.1 ; cela ne démontre pas deux vulnérabilités distinctes. Le correctif éditeur 3.1.3 concerne la gestion de l'en-tête HTTP Vary: Cookie lors de certains accès à la session. Le risque dépend notamment de la configuration de mise en cache. Aucun résultat d'exploitation ni fuite de données n'a été démontré dans le laboratoire.

Sources : [avis éditeur](https://github.com/pallets/flask/security/advisories/GHSA-68rp-wp8r-4726), [avis PYSEC](https://osv.dev/vulnerability/PYSEC-2026-2151).

La version déclarée dans requirements.txt a été mise à jour. Le nouveau scan, la vérification des versions effectivement installées sur NXL-APP-01 et les tests de non-régression restent à effectuer. Le déploiement n'a pas été modifié. Bandit 1.9.4 est installé sur le poste de préparation ; sa sortie complète n'a pas encore été reçue.
