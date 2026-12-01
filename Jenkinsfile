
pipeline {
    agent any

    environment {
        PROJECT_NAME = 'ServerWatch'
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Checking out ServerWatch source code'
                git branch: 'master',
                    url: 'https://github.com/sngouda/ServerWatch.git'
            }
        }

        stage('Environment Check') {
            steps {
                sh '''
                    echo "Checking installed tools..."
                    python3 --version
                    git --version
                    docker --version
                    docker compose version
                '''
            }
        }

        stage('Python Validation') {
            steps {
                sh '''
                    echo "Validating Python files..."
                    python3 -m py_compile backend/app.py
                    python3 -m py_compile backend/database/connection.py
                    python3 -m py_compile backend/routes/health.py
                    python3 -m py_compile backend/routes/servers.py
                    python3 -m py_compile frontend/app.py
                '''
            }
        }

        stage('Prepare CI Build') {
    steps {
        sh '''
            mkdir -p secrets
            printf 'ci-placeholder' > secrets/db_password.txt
            echo "Temporary CI secret file created."
        '''
    }
}

        stage('Dependency Check') {
            steps {
                sh '''
                    echo "Checking dependency files..."
                    test -s backend/requirements.txt
                    test -s frontend/requirements.txt
                    echo "Dependency files are present."
                '''
            }
        }

        stage('Docker Compose Validation') {
            steps {
                sh '''
                    echo "Validating Docker Compose configuration..."
                    docker compose config -q
                '''
            }
        }

        stage('Docker Build') {
            steps {
                sh '''
                    echo "Building ServerWatch images..."
                    docker compose build
                '''
            }
        }
    }

    post {
        success {
            echo 'ServerWatch CI Pipeline completed successfully!'
        }

        failure {
            echo 'ServerWatch CI Pipeline failed. Check the console output.'
        }
    }
}
