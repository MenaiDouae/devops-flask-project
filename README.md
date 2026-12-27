# DevOps Flask Project
![CI](https://github.com/MenaiDouae/devops-flask-project/actions/workflows/ci.yml/badge.svg)
## Description
Collaborative DevOps project focused on building,
testing, securing and deploying a Flask application.

## Technologies
- Python / Flask
- Git and GitHub
- Pytest
- Docker
- CI/CD

## Team
DevOps project team.





## Pipeline CI/CD

Le workflow GitHub Actions `.github/workflows/ci.yml` se lance sur les Pull Requests vers `develop` ou `main`, ainsi que sur les pushes vers `main`.

| Job | Rôle | Outils |
|---|---|---|
| quality | Qualité du code et des dépendances | ruff, pytest (couverture minimale 70 %), bandit, pip-audit |
| security | Détection de secrets et de vulnérabilités | gitleaks, Trivy |
| docker | Construction et scan de l'image, publication sur GHCR (sur `main`) | Docker, Trivy |
| terraform | Formatage, initialisation sans backend, validation et scan de l'infrastructure | Terraform, Trivy |
| deploy | Déploiement temporaire sur le runner GitHub et test de santé, uniquement sur un push vers `main` | Terraform, curl |

`docker` dépend de `quality` et `security`. `deploy` dépend de `docker` et `terraform`; sa condition est `github.ref == 'refs/heads/main' && github.event_name == 'push'`. Sur `main`, il applique l'infrastructure, attend cinq secondes, teste `/health`, puis `always()` déclenche la tentative de `terraform destroy`, même si une étape précédente échoue. Cette condition garantit la tentative de nettoyage, mais pas la réussite de la destruction. Ce déploiement CI est temporaire : les ressources gérées sont détruites après le test. L'image publiée sur GHCR n'est pas supprimée.

Le hook `pre-commit` exécute Ruff et Gitleaks en local avant un commit.

```mermaid
flowchart LR
    PR[Pull request vers develop ou main] --> Q[quality]
    PR --> S[security]
    Q --> D[docker]
    S --> D
    PR --> T[terraform]
    Push[Push vers main] --> Q
    Push --> S
    Push --> T
    D --> Deploy[deploy (push vers main uniquement)]
    T --> Deploy
    Deploy --> Health[Test /health]
    Health --> Cleanup[terraform destroy]
```

## Infrastructure Terraform

Terraform utilise le fournisseur Docker `kreuzwerker/docker`, version verrouillée **3.9.0** dans `infra/.terraform.lock.hcl`. Il crée un réseau Docker, récupère l'image et lance un conteneur Flask. Le conteneur écoute sur le port interne 5000; `external_port` publie ce service sur le port choisi de la machine.

| Fichier | Rôle |
|---|---|
| `infra/main.tf` | Configuration Terraform, fournisseur Docker, réseau, image et conteneur |
| `infra/variables.tf` | Variables d'image, d'environnement et de port externe |
| `infra/outputs.tf` | Affiche l'URL locale de l'application |
| `infra/.terraform.lock.hcl` | Verrouille la version et les empreintes du fournisseur Docker |

| Variable | Rôle | Valeur par défaut |
|---|---|---|
| `image` | Référence de l'image Docker | Aucune; variable obligatoire |
| `environment` | Suffixe des noms du réseau et du conteneur | `staging` |
| `external_port` | Port publié sur l'hôte | `8080` |

L'image publique du projet est `ghcr.io/menaidouae/devops-flask-project:latest`.

### Prérequis et vérifications locales (Windows PowerShell)

Installer Docker Desktop avec son moteur Linux démarré et Terraform (version minimale 1.5). Depuis le dépôt :

```powershell
cd C:\Users\Pc\devops-flask-project\infra
terraform init
terraform fmt -check -recursive
terraform validate
```

Télécharger l'image publique puis préparer et appliquer staging :

```powershell
docker pull ghcr.io/menaidouae/devops-flask-project:latest
terraform workspace select default
terraform plan -var="image=ghcr.io/menaidouae/devops-flask-project:latest" -var="environment=staging" -var="external_port=8083"
terraform apply -var="image=ghcr.io/menaidouae/devops-flask-project:latest" -var="environment=staging" -var="external_port=8083"
```

Si le workspace `production` n'existe pas encore, le créer une fois avec `terraform workspace new production`. Pour appliquer la production locale :

```powershell
terraform workspace select production
terraform plan -var="image=ghcr.io/menaidouae/devops-flask-project:latest" -var="environment=production" -var="external_port=8081"
terraform apply -var="image=ghcr.io/menaidouae/devops-flask-project:latest" -var="environment=production" -var="external_port=8081"
```

Le port par défaut reste 8080. Pendant les tests locaux, ce port était occupé par `javaw.exe`; aucun processus ni service d'un autre projet n'a été arrêté. Staging a donc été testé sur 8083 et production locale sur 8081.

### Workspaces, isolation et contrôles

Le workspace `default` héberge staging et `production` héberge l'environnement local de production. Terraform sépare leurs états : `infra/terraform.tfstate` pour `default` et `infra/terraform.tfstate.d/production/terraform.tfstate` pour `production`. Les noms utilisent la variable `environment`, ce qui produit deux réseaux et deux conteneurs distincts :

- `tp-devops-net-staging` et `tp-devops-app-staging`;
- `tp-devops-net-production` et `tp-devops-app-production`.

Les deux environnements ont été exécutés simultanément; chaque environnement a créé trois ressources Terraform (réseau, image et conteneur). Vérifier les workspaces, conteneurs et réseaux :

```powershell
terraform workspace list
docker ps --filter "name=tp-devops-app"
docker network ls --filter "name=tp-devops-net"
```

Tester les deux routes de santé :

```powershell
curl.exe -i http://localhost:8083/health
curl.exe -i http://localhost:8081/health
```

Les deux routes ont répondu HTTP 200 avec `{"status":"ok"}`.

### Nettoyage local ciblé

Inspecter l'état puis le plan de destruction de chaque workspace. La commande `terraform destroy` affiche un plan et demande une confirmation; vérifier qu'il ne contient que les ressources de l'environnement sélectionné.

```powershell
cd C:\Users\Pc\devops-flask-project\infra

terraform workspace select production
terraform state list
terraform plan -destroy -var="image=ghcr.io/menaidouae/devops-flask-project:latest" -var="environment=production" -var="external_port=8081"
terraform destroy -var="image=ghcr.io/menaidouae/devops-flask-project:latest" -var="environment=production" -var="external_port=8081"

terraform workspace select default
terraform state list
terraform plan -destroy -var="image=ghcr.io/menaidouae/devops-flask-project:latest" -var="environment=staging" -var="external_port=8083"
terraform destroy -var="image=ghcr.io/menaidouae/devops-flask-project:latest" -var="environment=staging" -var="external_port=8083"
```

Après chaque destruction, contrôler `terraform state list`, `docker ps -a --filter "name=tp-devops-app"` et `docker network ls --filter "name=tp-devops-net"`. `keep_locally = true` conserve l'image Docker sur l'hôte après le retrait de l'environnement; le runner GitHub éphémère est ensuite nettoyé. L'image publiée dans GHCR reste disponible.

### Résultats et difficultés rencontrées

- `terraform init`, `terraform fmt -check -recursive`, `terraform validate` et `terraform plan` ont réussi dans le terminal Windows. Le fournisseur Docker utilisé était la version 3.9.0 et le téléchargement de l'image GHCR a réussi.
- En local, staging sur 8083 et production sur 8081 ont fonctionné simultanément. Les deux routes `/health` ont retourné HTTP 200 et `{"status":"ok"}`. Chaque environnement avait son propre état, son réseau et son conteneur; trois ressources ont été créées puis trois ressources détruites dans chaque environnement.
- Le port 8080 était occupé par `javaw.exe`. Le test staging a utilisé 8083 sans arrêter ce processus ni modifier un autre projet.
- Dans l'environnement d'exécution Codex, le plugin Terraform Docker a rencontré une erreur TLS interne lors de la connexion RPC. Les opérations Terraform ont été exécutées dans le terminal Windows fonctionnel, sans désactiver la vérification TLS.
- Le hook pre-commit Ruff et Gitleaks a réussi.
- La PR #28 a été intégrée dans `develop`, puis la PR #29 a été fusionnée dans `main`. Le workflow CI-CD #20 a réussi ses cinq jobs en deux minutes; le job `deploy` a pris 22 secondes. Son apply a créé trois ressources, le test de santé sur `localhost:8080` a réussi avec `{"status":"ok"}` (le log ne précise pas le code HTTP), puis Terraform a détruit les trois ressources gérées. L'image créée localement reste conservée par `keep_locally = true` jusqu'au nettoyage du runner; l'image GHCR n'est pas supprimée.

## Commandes Docker

Récupérer l'image publiée sur GHCR :

```bash
docker pull ghcr.io/menaidouae/devops-flask-project:latest
```

Lancer le conteneur, puis vérifier http://localhost:5000/health :

```bash
docker run --rm -p 5000:5000 ghcr.io/menaidouae/devops-flask-project:latest
```
