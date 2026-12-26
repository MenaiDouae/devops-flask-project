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
