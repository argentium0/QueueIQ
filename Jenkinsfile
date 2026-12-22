pipeline {
    agent any

    environment {
        DOCKERHUB_CREDENTIALS_ID = 'dockerhub-credentials'
        DOCKER_REGISTRY = 'docker.io'
        DOCKER_USER = 'argentium0'
        BACKEND_IMAGE_NAME = "${DOCKER_USER}/queueiq-backend"
        FRONTEND_IMAGE_NAME = "${DOCKER_USER}/queueiq-frontend"
        IMAGE_TAG = "${env.GIT_COMMIT ? env.GIT_COMMIT.take(7) : 'latest'}"
        KUBECONFIG_CREDENTIALS_ID = 'k8s-kubeconfig'
    }

    stages {
        stage('Checkout') {
            steps {
                echo "Checking out repository source code..."
                checkout scm
            }
        }

        stage('Run Unit & Integration Tests') {
            steps {
                echo "Executing backend Pytest suite with isolated temporary database..."
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --no-cache-dir -r backend/requirements.txt pytest httpx
                    pytest tests -v
                '''
            }
        }

        stage('Build & Lint Frontend') {
            steps {
                echo "Building and validating frontend React assets..."
                sh '''
                    cd frontend
                    npm ci
                    npm run build
                '''
            }
        }

        stage('Build Container Images') {
            when {
                anyOf {
                    branch 'main'
                    expression { env.BRANCH_NAME == null }
                }
            }
            steps {
                echo "Building Docker container images tagged with Git commit SHA: ${IMAGE_TAG}..."
                sh """
                    docker build -t ${BACKEND_IMAGE_NAME}:${IMAGE_TAG} -t ${BACKEND_IMAGE_NAME}:latest -f backend/Dockerfile .
                    docker build -t ${FRONTEND_IMAGE_NAME}:${IMAGE_TAG} -t ${FRONTEND_IMAGE_NAME}:latest -f frontend/Dockerfile .
                """
            }
        }

        stage('Push Images to Docker Hub') {
            when {
                anyOf {
                    branch 'main'
                    expression { env.BRANCH_NAME == null }
                }
            }
            steps {
                echo "Authenticating and pushing images to Docker Hub registry..."
                withCredentials([usernamePassword(credentialsId: "${DOCKERHUB_CREDENTIALS_ID}", usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
                    sh """
                        echo "\$DH_PASS" | docker login -u "\$DH_USER" --password-stdin
                        docker push ${BACKEND_IMAGE_NAME}:${IMAGE_TAG}
                        docker push ${BACKEND_IMAGE_NAME}:latest
                        docker push ${FRONTEND_IMAGE_NAME}:${IMAGE_TAG}
                        docker push ${FRONTEND_IMAGE_NAME}:latest
                    """
                }
            }
        }

        stage('Deploy to Kubernetes') {
            when {
                anyOf {
                    branch 'main'
                    expression { env.BRANCH_NAME == null }
                }
            }
            steps {
                echo "Deploying tested images (${IMAGE_TAG}) to k3s Kubernetes cluster..."
                withCredentials([file(credentialsId: "${KUBECONFIG_CREDENTIALS_ID}", variable: 'KUBECONFIG')]) {
                    sh """
                        kubectl apply -f k8s/namespace.yaml
                        kubectl apply -f k8s/configmap.yaml
                        kubectl apply -f k8s/pvc.yaml
                        kubectl apply -f k8s/backend-service.yaml
                        kubectl apply -f k8s/frontend-service.yaml
                        kubectl apply -f k8s/https-redirect.yaml
                        kubectl apply -f k8s/ingress.yaml
                        kubectl apply -f k8s/backend-deployment.yaml
                        kubectl apply -f k8s/frontend-deployment.yaml

                        # Pin both deployments to the newly built commit-SHA images
                        kubectl set image deployment/queueiq-backend backend=${BACKEND_IMAGE_NAME}:${IMAGE_TAG} -n queueiq
                        kubectl set image deployment/queueiq-frontend frontend=${FRONTEND_IMAGE_NAME}:${IMAGE_TAG} -n queueiq

                        # Wait for rollout completion
                        kubectl rollout status deployment/queueiq-backend -n queueiq --timeout=120s
                        kubectl rollout status deployment/queueiq-frontend -n queueiq --timeout=120s
                    """
                }
            }
        }

        stage('Smoke Test Public Endpoint') {
            when {
                anyOf {
                    branch 'main'
                    expression { env.BRANCH_NAME == null }
                }
            }
            steps {
                echo "Running smoke checks against live Kubernetes deployment..."
                withCredentials([file(credentialsId: "${KUBECONFIG_CREDENTIALS_ID}", variable: 'KUBECONFIG')]) {
                    sh '''
                        kubectl get pods -n queueiq -o wide
                        curl --fail --silent --retry 5 --retry-delay 2 -k https://127.0.0.1/services | grep -q "Document Verification"
                        curl --fail --silent --retry 5 --retry-delay 2 -k https://127.0.0.1/metrics | grep -q "queueiq_active_counters"
                        echo "Smoke tests passed successfully!"
                    '''
                }
            }
        }
    }

    post {
        failure {
            echo "Pipeline failed! Initiating rollback if failure occurred during or after deployment..."
            script {
                try {
                    withCredentials([file(credentialsId: "${KUBECONFIG_CREDENTIALS_ID}", variable: 'KUBECONFIG')]) {
                        sh '''
                            echo "Rolling back backend deployment..."
                            kubectl rollout undo deployment/queueiq-backend -n queueiq || true
                            echo "Rolling back frontend deployment..."
                            kubectl rollout undo deployment/queueiq-frontend -n queueiq || true
                        '''
                    }
                } catch (Exception e) {
                    echo "Rollback step skipped or failed: ${e.getMessage()}"
                }
            }
        }
        always {
            cleanWs()
        }
    }
}
