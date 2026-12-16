# API Ventes – Projet DevOps de A à Z

Petite API Python (FastAPI) qui sert à apprendre toute la chaîne DevOps :
**code → tests → Docker → Kubernetes → pipeline CI/CD avec approbation**.

```
git push → CI (flake8, pytest, pip-audit, gitleaks) → image Docker (GHCR)
        → déploiement en TEST (Kubernetes) → test de fumée
        → ✋ approbation → déploiement en PRODUCTION → vérification / retour arrière
```

## Contenu du projet

| Fichier / dossier | Rôle |
|---|---|
| `app/main.py` | L'API : `/health`, `/ventes`, `/ventes/total` |
| `tests/test_main.py` | 6 tests unitaires |
| `requirements.txt` | Dépendances de l'application |
| `requirements-dev.txt` | Outils de développement (tests, qualité, sécurité) |
| `.flake8` | Règles de qualité du code |
| `Dockerfile` | Recette de l'image Docker |
| `k8s/deployment.yaml` | Déploiement Kubernetes (2 pods, sondes, ressources, rolling update) |
| `k8s/service.yaml` | Adresse stable pour joindre les pods |
| `.github/workflows/ci-cd.yml` | Le pipeline CI/CD complet (GitHub Actions) |

---

## Étape 0 – Installer les outils (une seule fois)

Ouvre l'**invite de commandes (cmd)** et tape ces commandes une par une :

```
winget install Git.Git
winget install Docker.DockerDesktop
winget install Kubernetes.kubectl
winget install Kubernetes.kind
winget install Microsoft.VisualStudioCode
```

Ensuite : **redémarre l'ordinateur**, puis **ouvre Docker Desktop** et attends qu'il affiche « Engine running ».
Crée aussi un compte gratuit sur https://github.com si tu n'en as pas.

## Étape 1 – Placer le projet

1. Crée le dossier `C:\Users\nour1\Projets`.
2. Décompresse `api-ventes.zip` dedans : tu obtiens `C:\Users\nour1\Projets\api-ventes`.
3. Ouvre ce dossier dans l'Explorateur, clique dans la barre d'adresse, tape `cmd` et appuie sur Entrée.
   Toutes les commandes suivantes se tapent **dans cette fenêtre**.

## Étape 2 – Lancer l'API sur ton ordinateur

```
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
uvicorn app.main:app --reload
```

Ouvre http://127.0.0.1:8000/docs dans ton navigateur : tu peux tester l'API.
Pour l'arrêter : `Ctrl + C`.

## Étape 3 – Qualité et tests (ce que fera la CI)

```
flake8 app tests
pytest -v
pip-audit -r requirements.txt
```

Résultat attendu : aucune erreur flake8, `6 passed`, `No known vulnerabilities found`.

## Étape 4 – Docker

```
docker build -t api-ventes:local .
docker run -d -p 8000:8000 --name api api-ventes:local
```

Ouvre http://127.0.0.1:8000/health → `{"statut":"ok"}`.
Pour arrêter et supprimer le conteneur : `docker rm -f api`

## Étape 5 – Kubernetes en local (avec kind)

```
kind create cluster --name devops
kind load docker-image api-ventes:local --name devops
kubectl apply -f k8s/
kubectl get pods
```

Attends que les 2 pods soient `Running`, puis, dans **une deuxième fenêtre cmd** ouverte dans le même dossier :

```
kubectl port-forward service/api-ventes 8080:80
```

Ouvre http://127.0.0.1:8080/ventes/total.

À essayer pour comprendre :

```
kubectl describe pod <nom-du-pod>
kubectl logs <nom-du-pod>
kubectl delete pod <nom-du-pod>
kubectl get pods
```

→ Kubernetes recrée automatiquement le pod supprimé.

Pour tout supprimer à la fin : `kind delete cluster --name devops`

## Étape 6 – Mettre le projet sur GitHub

1. Sur GitHub : **New repository** → nom `api-ventes` → **Public** → *Create repository* (sans README).
2. Dans ta fenêtre cmd (remplace `TON-COMPTE` par ton nom d'utilisateur GitHub) :

```
git init
git add .
git commit -m "Premier commit : API Ventes avec pipeline CI/CD"
git branch -M main
git remote add origin https://github.com/TON-COMPTE/api-ventes.git
git push -u origin main
```

## Étape 7 – Configurer l'approbation avant la production

Sur GitHub, dans ton dépôt : **Settings → Environments → New environment**
1. Nom : `production` → *Configure environment*.
2. Coche **Required reviewers**, ajoute ton propre nom → *Save protection rules*.

(L'environnement `test` est créé automatiquement, sans approbation.)

## Étape 8 – Regarder le pipeline tourner

Onglet **Actions** de ton dépôt :
1. `CI` (qualité, tests, sécurité) → `build` (image Docker) → `deploy-test` s'exécutent tout seuls.
2. `deploy-prod` s'arrête avec **Waiting for review** → clique **Review deployments** → coche `production` → **Approve and deploy**.

Ton image publiée apparaît dans ton profil GitHub, onglet **Packages**.

## Étape 9 – Expériences à faire (pour vraiment comprendre)

| Expérience | Ce qu'il faut faire | Ce que tu observes |
|---|---|---|
| Casser un test | Dans `app/main.py`, remplace `round(sum(montants), 2)` par `0` puis `git commit` + `git push` | La CI échoue : rien n'est déployé |
| Problème de qualité | Ajoute une ligne `import os` inutile en haut de `app/main.py` | flake8 échoue |
| Nouvelle fonctionnalité | Ajoute une route `/ventes/regions` qui retourne la liste des régions + un test | Tout le pipeline passe, nouvelle version déployée |
| Retour arrière (local) | `kubectl set image deployment/api-ventes api=image-qui-nexiste-pas` puis `kubectl rollout undo deployment/api-ventes` | La version précédente revient |

Remets toujours le code correct après une expérience (`git commit` + `git push`).

---

## Ce que ce projet démontre

- **CI** : qualité (flake8), tests unitaires (pytest), sécurité des dépendances (pip-audit) et des secrets (gitleaks).
- **Artefact versionné** : image Docker taguée avec l'identifiant du commit, publiée dans un registre (GHCR).
- **CD** : déploiement automatique dans un cluster Kubernetes de test, tests de fumée, **approbation humaine** avant la production (livraison continue), mise à jour progressive et retour arrière.
- **Kubernetes** : Deployment avec 2 réplicas, sondes readiness/liveness, requests/limits, Service.
- **Sécurité** : conteneur non root, aucun secret dans le code, `GITHUB_TOKEN` géré par GitHub.

> Note : dans le pipeline, les clusters « test » et « production » sont des clusters kind temporaires créés dans GitHub Actions (simulation gratuite). En entreprise, ce seraient des clusters permanents (AKS sur Azure, EKS sur AWS).
