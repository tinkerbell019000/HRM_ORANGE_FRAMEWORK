pipeline {
    agent any

    options {
        timeout(time: 60, unit: 'MINUTES')
        timestamps()
    }

    parameters {
        choice(name: 'BROWSER', choices: ['chrome', 'firefox', 'webkit'], description: 'Browser to execute tests on')
        string(name: 'TEST_TARGET', defaultValue: 'tests/', description: 'Specific test file or folder (e.g., tests/test_admin.py)')
    }

    environment {
        IMAGE_NAME     = "hrm-orange-framework"
        IMAGE_TAG      = "${env.BUILD_NUMBER}"
        CONTAINER_NAME = "hrm-orange-run-${env.BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                sh "docker build -t ${IMAGE_NAME}:${IMAGE_TAG} ."
            }
        }

        stage('Run Playwright Tests') {
            steps {
                sh """
                    rm -rf reports && mkdir -p reports
                    docker run --name ${CONTAINER_NAME} \
                        --ipc=host \
                        -e HEADLESS=true \
                        -e BROWSER=${params.BROWSER} \
                        ${IMAGE_NAME}:${IMAGE_TAG} \
                        pytest ${params.TEST_TARGET}
                """
            }
        }
    }

    post {
        always {
            sh """
                docker cp ${CONTAINER_NAME}:/app/reports/. reports/ || true
                docker rm -f ${CONTAINER_NAME} || true
                docker rmi -f ${IMAGE_NAME}:${IMAGE_TAG} || true
            """
            archiveArtifacts artifacts: 'reports/*.html', allowEmptyArchive: true
            publishHTML(target: [
                allowMissing: true,
                alwaysLinkToLastBuild: true,
                keepAll: true,
                reportDir: 'reports',
                reportFiles: 'report.html',
                reportName: 'Playwright Pytest Report'
            ])
        }
    }
}
