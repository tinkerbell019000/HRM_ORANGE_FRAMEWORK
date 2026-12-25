pipeline {
    agent any

    options {
        timestamps()
        timeout(time: 20, unit: 'MINUTES')
        disableConcurrentBuilds()
    }

    environment {
        BASE_URL = 'https://opensource-demo.orangehrmlive.com/web/index.php'
        HEADLESS = 'true'
        BROWSER = 'chrome'
        PYTHONUNBUFFERED = '1'
        IMAGE_NAME = "hrm-orange-tests:${env.BUILD_NUMBER}"
        CONTAINER_NAME = "hrm-orange-runner-${env.BUILD_NUMBER}"
    }

    stages {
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
                        docker run --name ${CONTAINER_NAME} --ipc=host --shm-size=2g \
                          -e BASE_URL="${BASE_URL}" \
                          -e HEADLESS="${HEADLESS}" \
                          -e BROWSER="${BROWSER}" \
                          -e ORANGEHRM_USERNAME="${ORANGEHRM_USERNAME}" \
                          -e ORANGEHRM_PASSWORD="${ORANGEHRM_PASSWORD}" \
                          ${IMAGE_NAME} pytest -n 3 --dist load -vv
                    '''
                }
            }
        }
    }

    post {
        always {
            sh '''
                docker cp ${CONTAINER_NAME}:/app/reports/. reports/ || true
                docker rm -f ${CONTAINER_NAME} || true
                docker rmi -f ${IMAGE_NAME} || true
            '''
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
