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
        IMAGE_NAME = "hrm-orange-framework"
        IMAGE_TAG  = "${env.BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                bat "docker build -t ${IMAGE_NAME}:${IMAGE_TAG} ."
            }
        }

        stage('Run Playwright Tests') {
            steps {
                bat """
                    if not exist reports mkdir reports
                    docker run --rm --ipc=host -e HEADLESS=true -e BROWSER=${params.BROWSER} -v "%CD%\\reports:/app/reports" ${IMAGE_NAME}:${IMAGE_TAG} pytest ${params.TEST_TARGET}
                """
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'reports/*.html', allowEmptyArchive: true
            publishHTML(target: [
                allowMissing: true,
                alwaysLinkToLastBuild: true,
                keepAll: true,
                reportDir: 'reports',
                reportFiles: 'report.html',
                reportName: 'Playwright Pytest Report'
            ])
            bat "docker rmi -f ${IMAGE_NAME}:${IMAGE_TAG} || exit 0"
        }
    }
}
