pipeline {
    agent any

    options {
        timestamps()
        timeout(time: 15, unit: 'MINUTES')
        disableConcurrentBuilds()
    }

    environment {
        BASE_URL = 'https://opensource-demo.orangehrmlive.com/web/index.php'
        HEADLESS = 'true'
        BROWSER = 'chrome'
        PYTHONUNBUFFERED = '1'
        IMAGE_NAME = "hrm-orange-tests:${env.BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Test Image') {
            steps {
                sh 'docker build -t ${IMAGE_NAME} .'
            }
        }

        stage('Run UI Tests') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'orangehrm-credentials',
                    usernameVariable: 'ORANGEHRM_USERNAME',
                    passwordVariable: 'ORANGEHRM_PASSWORD'
                )]) {
                    sh '''
                        mkdir -p reports
                        docker run --rm --ipc=host \
                          -e BASE_URL="${BASE_URL}" \
                          -e HEADLESS="${HEADLESS}" \
                          -e BROWSER="${BROWSER}" \
                          -e ORANGEHRM_USERNAME="${ORANGEHRM_USERNAME}" \
                          -e ORANGEHRM_PASSWORD="${ORANGEHRM_PASSWORD}" \
                          -v "${WORKSPACE}/reports:/app/reports" \
                          ${IMAGE_NAME} pytest -n 6 --dist load
                    '''
                }
            }
        }
    }

    post {
        always {
            sh 'docker rmi -f ${IMAGE_NAME} || true'
            archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true
            publishHTML(target: [
                allowMissing: true,
                alwaysLinkToLastBuild: true,
                keepAll: true,
                reportDir: 'reports',
                reportFiles: 'report.html',
                reportName: 'Playwright Pytest HTML Report'
            ])
        }
        cleanup {
            cleanWs()
        }
    }
}
