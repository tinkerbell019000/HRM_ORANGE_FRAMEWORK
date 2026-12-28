
```groovy
pipeline {
    agent any
    options {
        timestamps()
        timeout(time: 30, unit: 'MINUTES')
        disableConcurrentBuilds()
    }
    parameters {
        choice(
            name: 'ENVIRONMENT',
            choices: ['qa', 'staging', 'dev'],
            description: 'Target environment'
        )
        choice(
            name: 'BROWSER',
            choices: ['chromium', 'firefox', 'webkit'],
            description: 'Browser to run'
        )
        string(
            name: 'GREP_TAG',
            defaultValue: '',
            description: 'Optional pytest marker/tag to run (e.g., smoke)'
        )
    }
    environment {
        DEMO_HOST = 'opensource-demo.orangehrmlive.com'
        BASE_URL = "https://${env.DEMO_HOST}/web/index.php"
        HEADLESS = 'true'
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
                    script {
                        def cleanTag = params.GREP_TAG?.trim()?.replaceAll(/^@/, '')
                        def tagArg = cleanTag ? "-m \"${cleanTag}\"" : ""
                        sh """
                            mkdir -p reports
                            docker rm -f ${CONTAINER_NAME} 2>/dev/null || true
                            docker run --name ${CONTAINER_NAME} --ipc=host --shm-size=2g \
                              -e BASE_URL="${BASE_URL}" \
                              -e ENVIRONMENT="${params.ENVIRONMENT ?: 'qa'}" \
                              -e HEADLESS="${HEADLESS}" \
                              -e BROWSER="${params.BROWSER ?: 'chromium'}" \
                              -e PYTHONUNBUFFERED="${PYTHONUNBUFFERED}" \
                              -e ORANGEHRM_USERNAME="${ORANGEHRM_USERNAME}" \
                              -e ORANGEHRM_PASSWORD="${ORANGEHRM_PASSWORD}" \
                              ${IMAGE_NAME} pytest -n 3 --dist load ${tagArg}
                        """
                    }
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