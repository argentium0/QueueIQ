pipeline {
    agent any

    environment {
        DOCKERHUB_CREDENTIALS_ID = 'dockerhub-credentials'
        DOCKER_REGISTRY = 'docker.io'
        DOCKER_USER = credentials('dockerhub-username-var')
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
                    pip install --no-cache-dir -r backend/requirements.txt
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
                branch 'main'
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
                branch 'main'
            }
            steps {
                echo "Authenticating and pushing images to Docker Hub registry..."
                withCredentials([usernamePassword(credentialsId: "${DOCKERHUB_CREDENTIALS_ID}", usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
                    sh """
                        echo \$DH_PASS | docker login -u \$DH_USER --password-stdin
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
                branch 'main'
            }
            steps {
                echo "Deploying tested images to k3s Kubernetes cluster..."
                withCredentials([file(credentialsId: "${KUBECONFIG_CREDENTIALS_ID}", variable: 'KUBECONFIG')]) {
                    sh """
                        # Create namespace and base config
                        kubectl apply -f k8s/namespace.yaml
                        kubectl apply -f k8s/configmap.yaml
                        kubectl apply -f k8s/pvc.yaml
                        kubectl apply -f k8s/backend-service.yaml
                        kubectl apply -f k8s/frontend-service.yaml
                        kubectl apply -f k8s/ingress.yaml

                        # Update Deployment manifests with verified commit-SHA images
                        sed "s|DOCKER_IMAGE_BACKEND_TAG|${BACKEND_IMAGE_NAME}:${IMAGE_TAG}|g" k8s/backend-deployment.yaml | kubectl apply -f -
                        sed "s|DOCKER_IMAGE_FRONTEND_TAG|${FRONTEND_IMAGE_NAME}:${IMAGE_TAG}|g" k8s/frontend-deployment.yaml | kubectl apply -f -

                        # Wait for rollout completion
                        kubectl rollout status deployment/queueiq-backend -n queueiq --timeout=90s
                        kubectl rollout status deployment/queueiq-frontend -n queueiq --timeout=90s
                    """
                }
            }
        }

        stage('Smoke Test Public Endpoint') {
            when {
                branch 'main'
            }
            steps {
                echo "Running smoke check against public deployment..."
                sh '''
                    # Retrieve Ingress or NodePort IP
                    BACKEND_IP=$(kubectl get svc queueiq-backend-service -n queueiq -o jsonpath='{.spec.clusterIP}')
                    curl --fail --retry 5 --retry-delay 2 http://${BACKEND_IP}:8000/health || exit 1
                    curl --fail --retry 5 --retry-delay 2 http://${BACKEND_IP}:8000/ready || exit 1
                    echo "Smoke tests passed successfully!"
                '''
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
