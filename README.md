# Nexalog Solutions - Projet DevCyber

NexaTrack - Application logistique Flask et PostgreSQL dans une infrastructure segmentee et securisee.



\# Nexalog Solutions — Projet fil rouge DevCyber



\## Architecture, développement et sécurisation d'un système d'information



\*\*Auteur : Abdou BA\*\*  

\*\*Formation : Simplon — DevCyber\*\*  

\*\*Projet : Décembre 2026\*\*



!\[Python](https://img.shields.io/badge/Python-3776AB?logo=python\&logoColor=white)

!\[Flask](https://img.shields.io/badge/Flask-000000?logo=flask)

!\[PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql\&logoColor=white)

!\[Debian](https://img.shields.io/badge/Debian-A81D33?logo=debian)

!\[Git](https://img.shields.io/badge/Git-F05032?logo=git\&logoColor=white)

!\[Cybersecurity](https://img.shields.io/badge/Cybersecurity-2E7D32)

!\[QA](https://img.shields.io/badge/QA-Security\_Testing-blue)



\## 1. Présentation du projet



Nexalog Solutions est une entreprise fictive spécialisée

dans la logistique, composée de 100 collaborateurs.



Ce projet consiste à concevoir, déployer et sécuriser

son système d'information, depuis l'infrastructure réseau

jusqu'à l'application métier NexaTrack.



Il s'inscrit dans une démarche associant administration

système, sécurité réseau, développement sécurisé,

gestion des risques et qualification logicielle.



\## 2. Objectifs



\- Concevoir une infrastructure réseau segmentée.

\- Déployer un environnement Windows et Linux.

\- Centraliser la gestion des identités et des accès.

\- Sécuriser les accès d'administration.

\- Mettre en place une messagerie interne sécurisée.

\- Développer une application métier à trois tiers.

\- Appliquer les principes de défense en profondeur.

\- Auditer les configurations et la sécurité applicative.

\- Corriger les vulnérabilités et vérifier les corrections.

\- Mettre en place une démarche de supervision.

\- Assurer la traçabilité du projet avec Git et GitHub.



\## 3. Architecture globale



```mermaid

flowchart TD

&#x20;   FW\[Firewall pfSense]

&#x20;   FW --- USERS\[USERS]

&#x20;   FW --- SERVERS\[SERVERS]

&#x20;   FW --- DMZ\[DMZ]

&#x20;   FW --- BACKEND\[BACKEND]

&#x20;   FW --- DATABASE\[DATABASE]

&#x20;   FW --- MGMT\[MANAGEMENT]



&#x20;   USERS --- PC\[Poste Windows 11]

&#x20;   SERVERS --- DC\[Active Directory - DNS - DHCP]

&#x20;   SERVERS --- MAIL\[Postfix - Dovecot]

&#x20;   DMZ --- WEB\[Nginx - ModSecurity - HTTPS]

&#x20;   BACKEND --- APP\[Flask - Gunicorn]

&#x20;   DATABASE --- DB\[PostgreSQL]

&#x20;   MGMT --- ADM\[Bastion SSH - Apache Guacamole]



&#x20;   PC -->|HTTPS| WEB

&#x20;   WEB -->|HTTP 8000| APP

&#x20;   APP -->|PostgreSQL TLS 5432| DB

```



\## 4. Environnement technique



| Domaine | Technologies |

|---|---|

| Virtualisation | VMware Workstation |

| Réseau | pfSense, TCP/IP, DHCP, DNS |

| Systèmes | Windows Server, Windows 11, Debian 13 |

| Identités | Active Directory, LDAP, GPO |

| Administration | OpenSSH, Apache Guacamole |

| Pare-feu local | nftables, Windows Defender Firewall |

| Messagerie | Postfix, Dovecot, SMTP, IMAPS |

| Développement | Python, Flask, HTML, CSS |

| Serveur applicatif | Gunicorn |

| Serveur web | Nginx |

| Base de données | PostgreSQL, SQL, psycopg2 |

| Sécurité web | ModSecurity, OWASP CRS |

| Versioning | Git, GitHub |

| Scripting | Bash, PowerShell, Python |



\## 5. Fonctionnalités de NexaTrack



NexaTrack est une application interne de suivi logistique.



\- Authentification des utilisateurs.

\- Gestion des rôles administrateur et utilisateur.

\- Tableau de bord logistique.

\- Consultation des expéditions.

\- Création de nouvelles expéditions.

\- Gestion des statuts.

\- Persistance des données dans PostgreSQL.

\- Endpoint de vérification de disponibilité /health.



\## 6. Mesures de sécurité



\### Sécurité des infrastructures



\- Segmentation en six zones réseau internes.

\- Filtrage interzones avec pfSense.

\- Pare-feu locaux avec nftables.

\- Administration centralisée via un bastion.

\- Politiques de sécurité Active Directory et GPO.

\- Enregistrement des sessions d'administration Guacamole.



\### Sécurité applicative



\- HTTPS et chiffrement TLS.

\- Reverse proxy Nginx.

\- WAF ModSecurity avec OWASP Core Rule Set.

\- Hachage des mots de passe applicatifs.

\- Requêtes SQL paramétrées.

\- Protection CSRF.

\- Cookies de session sécurisés.

\- Gestion des rôles utilisateurs.

\- Séparation des secrets et du code source.

\- Principe du moindre privilège PostgreSQL.



\### Sécurité de la messagerie



\- SMTP authentifié avec STARTTLS.

\- Consultation IMAPS sécurisée.

\- Restriction des flux réseau.

\- Messagerie destinée aux échanges internes.



\## 7. Compétences mobilisées et développées



| Domaine | Compétences |

|---|---|

| Architecture SI | Conception d'une infrastructure multi-tiers et segmentation réseau |

| Administration Linux | Installation, configuration, services systemd et gestion des paquets hors ligne |

| Administration Windows | Active Directory, DNS, DHCP, GPO et gestion des comptes |

| Réseaux | Adressage IP, routage, filtrage, diagnostic TCP/IP |

| Cybersécurité | Durcissement, défense en profondeur et contrôle des accès |

| IAM | Gestion des identités, groupes, rôles et privilèges |

| Développement | Programmation Python, Flask et développement web |

| Bases de données | Modélisation relationnelle, SQL, PostgreSQL et gestion des permissions |

| Sécurité applicative | Authentification, sessions, CSRF, prévention des injections |

| Cryptographie | TLS, certificats, clés SSH et hachage des mots de passe |

| QA et validation | Tests fonctionnels, tests d'intégration et validation des flux |

| Automatisation | Scripts Bash, PowerShell et Python |

| Gestion de versions | Git, commits et traçabilité des évolutions |

| Documentation | Architecture, procédures techniques et preuves de validation |



\## 8. Validation technique



Les validations réalisées comprennent :



\- Résolution DNS interne.

\- Administration des serveurs via SSH.

\- Accès RDP via Apache Guacamole.

\- Envoi et réception de messages chiffrés en TLS 1.3.

\- Connexion applicative à PostgreSQL via TLS.

\- Disponibilité du service NexaTrack.

\- Authentification et consultation du tableau de bord.

\- Filtrage d'une requête XSS de test par le WAF (HTTP 403).



\## 9. Audit et remédiation



Cette phase vise à évaluer la sécurité du laboratoire

dans un périmètre strictement autorisé.



\- Audit réseau et contrôle des flux.

\- Pentest applicatif en boîte grise.

\- Analyse des vulnérabilités.

\- Analyse de code et des dépendances.

\- Correction des défauts identifiés.

\- Tests de sécurité et de non-régression.

\- Supervision et détection des événements.

\- Sensibilisation au phishing en environnement isolé.



Les résultats et preuves seront ajoutés après validation.



\## 10. Avancement



\- \[x] Conception et segmentation réseau

\- \[x] Déploiement Active Directory

\- \[x] Déploiement des serveurs Linux

\- \[x] Bastion d'administration

\- \[x] Messagerie interne sécurisée

\- \[x] Développement de NexaTrack

\- \[x] Architecture applicative trois tiers

\- \[x] Déploiement HTTPS et WAF

\- \[x] Initialisation Git et GitHub

\- \[ ] Audit de sécurité complet

\- \[ ] Remédiation des vulnérabilités

\- \[ ] Tests de non-régression

\- \[ ] Supervision et réponse aux incidents

\- \[ ] Validation du PCA/PRA

\- \[ ] Documentation finale



\## 11. Limites et cadre éthique



Ce projet est réalisé dans un laboratoire pédagogique

isolé, avec des comptes et des données fictifs.



Les certificats autosignés et le chiffrement des flux

internes nécessitent des améliorations avant une

éventuelle utilisation en production.



Aucun secret, mot de passe, certificat privé ni export

de données utilisateurs ne doit être publié dans ce dépôt.



\## 12. Auteur



\*\*Abdou BA\*\*



Ingénieur — Test \& Validation logicielle |

Sécurité applicative



\- GitHub : https://github.com/abdoubadev

\- LinkedIn : https://www.linkedin.com/in/abdouba-abdba/

\- Portfolio QA : https://abdoubadev.github.io/portfolio-QA/



Ce projet illustre ma capacité à associer mes compétences

en réseaux, développement, qualification logicielle

et cybersécurité dans une démarche de sécurisation

complète d'un système d'information.

