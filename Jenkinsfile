pipeline {
    agent any

    options {
        timestamps()
        timeout(time: 10, unit: 'MINUTES')
        disableConcurrentBuilds()
    }

    environment {
        BASE_URL = '"https://opensource-demo.orangehrmlive.com/web/index.php"'
        HEADLESS = 'true'
        BROWSER = 'chrome'
        PYTHONUNBUFFERED = '1'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Setup Environment') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                    playwright install chromium
                    playwright install-deps chromium || true
                '''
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
                        . .venv/bin/activate
                        mkdir -p reports
                        pytest
                    '''
                }
            }
        }
    }

    post {
        always {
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
