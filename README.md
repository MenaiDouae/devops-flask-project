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

Le pipeline GitHub Actions (`.github/workflows/ci.yml`) se lance à chaque Pull Request vers `develop` ou `main`.

| Job | Rôle | Outils |
|---|---|---|
| quality | Qualité du code et des dépendances | ruff, pytest (couverture minimale 70 %), bandit, pip-audit |
| security | Détection de secrets et de vulnérabilités | gitleaks, Trivy |
| docker | Construction et scan de l'image, publication sur GHCR (sur `main`) | Docker, Trivy |

Un hook pre-commit (ruff et gitleaks) bloque aussi les erreurs en local, avant le push.

```mermaid
flowchart LR
    PR[Pull request] --> Q[quality]
    PR --> S[security]
    Q --> D[docker]
    S --> D
    D --> M[Fusion autorisée]
```

