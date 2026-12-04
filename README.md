# ServerWatch – DevOps Deployment Project

A containerized server monitoring application deployed using Docker, Docker Compose, Jenkins CI and Kubernetes (Minikube).

This project demonstrates practical DevOps workflows, including containerization, CI automation, Kubernetes orchestration, persistent storage, service discovery, secrets management and application deployment.

## 1. Project Overview

ServerWatch is a web-based server status management application built using independently deployable frontend and backend Flask applications with PostgreSQL as the database.

The primary objective of this project is to understand how applications are packaged, built, tested, deployed and managed using DevOps tools.

**Current deployment environment:** Local Kubernetes using Minikube.

## 2. Technology Stack

| Category | Technologies |
|---|---|
| Operating System | Ubuntu Linux |
| Version Control | Git, GitHub |
| Frontend | Python Flask, HTML, CSS, JavaScript |
| Backend | Python Flask REST API |
| Database | PostgreSQL 16 |
| Containerization | Docker |
| Container Orchestration | Docker Compose, Kubernetes |
| Local Kubernetes Cluster | Minikube |
| CI Automation | Jenkins |
| Kubernetes Configuration | YAML |
| Container Registry | Local Docker image storage |

## 3. Architecture

The application consists of three independently deployed components.

```text
                  User Browser
                       |
                       v
               Frontend (Flask)
                  Port 5001
                       |
                Reverse Proxy
                       |
                       v
               Backend (Flask)
                  Port 5000
                       |
                       v
                PostgreSQL
                  Port 5432
```

### Kubernetes Architecture

```text
                 Minikube Cluster
                 Namespace: serverwatch
                         |
          +--------------+--------------+
          |              |              |
          v              v              v
      Frontend        Backend       PostgreSQL
      Deployment     Deployment     StatefulSet
          |              |              |
          v              v              v
       Service        Service        Headless
       NodePort       ClusterIP       Service
                                         |
                                         v
                                  PersistentVolumeClaim
                                         |
                                         v
                                   Persistent Storage
```

The frontend communicates with the backend through Kubernetes internal service discovery using:

`http://serverwatch-backend:5000`

The backend communicates with PostgreSQL using the internal service name:

`serverwatch-db:5432`

## 4. DevOps Implementation

### Phase 1 – Version Control with Git and GitHub

- Initialized a Git repository for ServerWatch.
- Connected the local repository to GitHub.
- Committed and pushed application source code.
- Added `.gitignore` to exclude sensitive files and unnecessary directories.
- Excluded database password files, virtual environments and Python cache files from version control.

GitHub Repository: https://github.com/sngouda/ServerWatch

### Phase 2 – Docker Containerization

Created separate Dockerfiles for the frontend and backend.

Implemented:

- Docker image creation for frontend and backend.
- Python 3.12 slim base images.
- Dependency installation during image builds.
- Container port configuration.
- `.dockerignore` to reduce unnecessary build context.
- Docker container execution and troubleshooting.

### Phase 3 – Docker Compose

Used Docker Compose to manage the application containers.

Implemented:

- Frontend and backend services.
- Custom Docker network for inter-container communication.
- PostgreSQL connectivity through Docker networking.
- Environment variable configuration.
- Docker secrets using file-based password mounting.
- Container restart policies.

Database credentials are stored outside the Git repository.

### Phase 4 – Jenkins Continuous Integration

Installed and configured Jenkins locally on Ubuntu.

Created a Jenkins Pipeline using a `Jenkinsfile`.

Implemented the following CI stages:

1. **Checkout:** Retrieves source code from GitHub.
2. **Environment Check:** Verifies Python, Git and Docker installations.
3. **Python Validation:** Checks Python files using `py_compile`.
4. **Dependency Check:** Validates dependency files.
5. **Prepare CI Build:** Creates a temporary placeholder secret file for CI validation.
6. **Docker Compose Validation:** Validates the Compose configuration.
7. **Docker Build:** Builds frontend and backend images.

Configured Jenkins Poll SCM using:

`H/5 * * * *`

This checks the GitHub repository periodically and triggers a new build when changes are detected.

**CI pipeline verification:** Successfully executed Jenkins builds and verified automatic build triggering after GitHub commits.

### Phase 5 – Kubernetes with Minikube

Set up a local Kubernetes cluster using Minikube with the Docker driver.

Created a dedicated namespace:

`serverwatch`

Deployed the application components using Kubernetes manifests.

**Kubernetes resources implemented:**

| Resource | Purpose |
|---|---|
| Namespace | Isolates ServerWatch resources |
| Deployment | Manages frontend and backend pods |
| StatefulSet | Manages PostgreSQL |
| Service | Enables internal application communication |
| NodePort | Exposes the frontend |
| PersistentVolumeClaim | Provides persistent database storage |
| Secret | Stores database credentials |
| ServiceAccount | Creates a dedicated Jenkins identity |
| Role | Defines namespace-level permissions |
| RoleBinding | Assigns permissions to the ServiceAccount |

### Phase 6 – Kubernetes Secrets and Persistent Storage

Implemented Kubernetes Secret management for database credentials.

- Created `serverwatch-db-secret`.
- Mounted the secret into the PostgreSQL and backend containers.
- Used file-based password configuration.
- Created a 2Gi PersistentVolumeClaim for PostgreSQL.
- Verified that PostgreSQL uses persistent storage.

### Phase 7 – Kubernetes Image Management

Built application images locally and transferred them into Minikube's Docker image store.

Implemented:

- Docker image builds.
- Image export using `docker save`.
- Image transfer using `docker cp`.
- Image import using `docker load`.
- Local image deployment using `imagePullPolicy: Never`.

This allowed Kubernetes to deploy locally built images without pulling them from a public container registry.

### Phase 8 – Application Deployment and Verification

Successfully deployed all three application components.

| Component | Kubernetes Resource | Status |
|---|---|---|
| Frontend | Deployment | Running |
| Backend | Deployment | Running |
| PostgreSQL | StatefulSet | Running |

Verified the following:

- Frontend dashboard access through Kubernetes port forwarding.
- Frontend-to-backend communication using a reverse proxy.
- Backend-to-PostgreSQL connectivity.
- REST API responses.
- Server registration.
- Manual TCP health checks.
- Health-check history persistence in PostgreSQL.

### Phase 9 – Jenkins Kubernetes RBAC Preparation

Created a dedicated Kubernetes ServiceAccount:

`jenkins-deployer`

Configured:

- Namespace-scoped Role.
- RoleBinding.
- Deployment and StatefulSet permissions.
- Service and persistent volume claim permissions.
- Read access to pods, logs and events.

Verified namespace isolation using `kubectl auth can-i`.

Jenkins was not yet fully integrated with Kubernetes deployment automation.

## 5. Troubleshooting Experience

During implementation, several practical DevOps issues were investigated and resolved:

- Docker daemon and Docker context configuration.
- PostgreSQL container and volume recovery.
- Docker network connectivity.
- Database initialization and schema verification.
- Jenkins Docker permissions.
- Jenkins Poll SCM configuration.
- Minikube kubelet and node readiness.
- Kubernetes DNS and kube-proxy connectivity.
- Kubernetes image pull errors.
- Container runtime and local image availability.
- Kubernetes Secret volume mount conflicts.
- Frontend-to-backend communication across Kubernetes Services.
- Local port conflicts during port forwarding.

These troubleshooting exercises provided practical experience with Linux administration, container networking, Kubernetes workloads, service discovery and application debugging.

## 6. Current Project Status

| Area | Status |
|---|---|
| Git and GitHub | Completed |
| Docker containerization | Completed |
| Docker Compose deployment | Completed |
| Jenkins CI pipeline | Completed |
| Jenkins automatic Git polling | Verified |
| Minikube cluster setup | Completed |
| Kubernetes frontend deployment | Completed |
| Kubernetes backend deployment | Completed |
| PostgreSQL StatefulSet | Completed |
| Persistent storage | Verified |
| Kubernetes Secrets | Configured |
| Application integration testing | Successful |
| Jenkins Kubernetes deployment integration | Pending |

## 7. Skills Demonstrated

- Linux command-line operations.
- Git version control and GitHub workflows.
- Docker image creation and container management.
- Docker Compose orchestration.
- Jenkins Pipeline and CI automation.
- Jenkins Poll SCM.
- Kubernetes Deployments and StatefulSets.
- Kubernetes Services and DNS-based service discovery.
- PersistentVolumes and PersistentVolumeClaims.
- Kubernetes Secrets and RBAC.
- YAML-based infrastructure configuration.
- Container networking.
- Application deployment and troubleshooting.

## 8. Repository Structure

```text
ServerWatch/
│
├── backend/
│   ├── app.py
│   ├── database/
│   ├── routes/
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── app.py
│   ├── static/
│   ├── templates/
│   ├── requirements.txt
│   └── Dockerfile
│
├── database/
│   └── init.sql
│
├── k8s/
│   ├── postgres-pvc.yaml
│   ├── postgres.yaml
│   ├── postgres-service.yaml
│   ├── backend.yaml
│   ├── frontend.yaml
│   └── jenkins-rbac.yaml
│
├── compose.yaml
├── Jenkinsfile
└── .gitignore
```

## 9. Project Objective

The main objective of ServerWatch is to gain practical experience with the DevOps lifecycle, from source code management and containerization to continuous integration and Kubernetes deployment.

The project is being developed incrementally, with an emphasis on understanding infrastructure, deployment workflows, automation and troubleshooting rather than adding unnecessary application complexity.

**Note:** This documentation describes the implementation completed so far. Cloud deployment and automated Jenkins-to-Kubernetes deployment are not yet included.
