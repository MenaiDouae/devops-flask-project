# Post-Mortem – P8 : Gestion des incidents et rollback

## 1. Objectif

Cette expérience a pour objectif de simuler une panne de l'application Flask, de vérifier sa détection par Prometheus, puis de tester sa récupération normale et son redéploiement à l'aide de Terraform.

## 2. Environnement technique

- Application : DevOps Flask Project
- Conteneur initial : devops-flask-project-app-1
- Conteneur Prometheus : devops-flask-project-prometheus-1
- Docker Compose et Docker
- Terraform
- Image stable : v1.0.0
- Commit de référence : 809925d909abeae82bdba4c77bdf4e7378a6179a

## 3. Déroulement des opérations

### 3.1 Première simulation de panne

L'application Flask a été arrêtée avec Docker Compose.

Prometheus a détecté l'indisponibilité de l'application avec la métrique :

`up{instance="app:5000"} = 0`

### 3.2 Récupération normale

L'application a été redémarrée avec Docker Compose.

Les vérifications ont confirmé :
- Conteneur Flask opérationnel.
- Route /health : HTTP 200 OK.
- Prometheus : up = 1.

### 3.3 Deuxième simulation de panne

Une deuxième interruption a été réalisée afin de tester la récupération par Terraform.

Prometheus a de nouveau détecté l'indisponibilité : up = 0.

L'ancien conteneur Flask a ensuite été supprimé de manière contrôlée, tout en conservant Prometheus et le réseau Docker.

### 3.4 Rollback avec Terraform

Terraform a été utilisé pour redéployer l'application à partir de l'image stable v1.0.0.

Résultat de l'exécution :

`Apply complete! Resources: 2 added, 0 changed, 0 destroyed.`

Les ressources créées sont :
- docker_image.app
- docker_container.app

Le nouveau conteneur est `tp-devops-app-rollback`.

Il est connecté au réseau `devops-flask-project_default` avec l'alias DNS `app`.

## 4. Vérifications après rollback

Les tests suivants ont été réalisés :

| Vérification | Résultat |
|---|---|
| Conteneur Docker | Up (healthy) |
| Route /health | HTTP 200 OK |
| Route /about | HTTP 200 OK |
| Version de l'application | 1.0.0 |
| Réseau Docker | devops-flask-project_default |
| Alias réseau | app |
| Prometheus | up = 1 |

## 5. Conclusion

Le scénario a permis de démontrer la détection d'une panne par Prometheus, la récupération normale de l'application et son redéploiement avec Terraform à partir d'une version stable.

La disponibilité de l'application a été vérifiée après le rollback à travers les routes HTTP et la métrique Prometheus.

## 6. Chronologie

La chronologie détaillée des événements et les horodatages validés seront complétés par l'équipe.



### 6.1 Observation de Prometheus (C – Tasnim)

Les horaires ci-dessous sont lus sur les captures Prometheus prises sur le PC de référence ; l'horloge de ce PC est à l'heure locale (UTC+1). Seules les heures visibles sur une capture sont indiquées : les heures de saisie des commandes `stop` et `start` n'ont pas été relevées.

| Heure | Événement | Valeur de `up` |
|---|---|---|
| 14:06 | État normal avant la simulation | 1 |
| 21:25 | Première panne détectée par Prometheus | 0 |
| 22:09 | Récupération normale constatée | 1 |
| 22:16 | Deuxième arrêt, pour le rollback | 0 |
| 22:33 | `/health` et `/about` en HTTP 200, version 1.0.0 | n/a |
| 22:36 | Application restaurée par Terraform, vue par Prometheus | 1 |
| 23:02 | Vérification finale après nettoyage Terraform et restauration de l'application initiale (Docker Compose) | 1 |

Pendant la simulation, nous avons surveillé la requête `up{instance="app:5000"}` dans Prometheus, qui interroge l'application toutes les 5 secondes. Prometheus a détecté la première panne à 21:25 (`up = 0`), puis a constaté la récupération normale à 22:09 (`up = 1`). Il a ensuite détecté la deuxième interruption, volontaire, à 22:16, puis le retour de l'application à 22:36, cette fois avec le conteneur déployé par Terraform à partir de l'image v1.0.0. La première interruption observée a duré environ 44 minutes et la seconde environ 20 minutes. Après le rollback, les routes `/health` et `/about` répondaient en HTTP 200 (version 1.0.0), ce qui confirme que Prometheus retrouve bien l'application via l'alias réseau `app`.

Limite et amélioration : les heures exactes de saisie des commandes `stop` et `start` n'ont pas été relevées, ce qui empêche de calculer précisément le délai de détection. Lors d'une prochaine simulation, il faudra noter l'heure de chaque commande, et réaliser l'arrêt de l'application et la surveillance sur la même machine afin d'avoir des horodatages cohérents.