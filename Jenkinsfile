pipeline {
    agent any

    options {
        disableConcurrentBuilds(abortPrevious: true)
        timeout(time: 30, unit: 'MINUTES')
    }

    environment {            
        DOCKER_BUILDKIT = '1'
        BASE_URL = "https://opensource-demo.orangehrmlive.com/web/index.php"
    }

    stages {
        stage('Build Test Image') {
            steps {
                sh 'docker build -t orangehrm-tests .'
            }
        }

        stage('Run Playwright Tests') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'orangehrm-credentials',
                    usernameVariable: 'ORANGEHRM_USERNAME',
                    passwordVariable: 'ORANGEHRM_PASSWORD'
                )]) {
                    sh '''
                        rm -rf "${WORKSPACE}/reports" && mkdir -p "${WORKSPACE}/reports"
                        docker run --rm --ipc=host \
                        -u $(id -u):$(id -g) \
                        -e HOME=/tmp \
                        -e BASE_URL="${BASE_URL}" \
                        -e HEADLESS=true \
                        -e BROWSER=chromium \
                        -e ORANGEHRM_USERNAME="${ORANGEHRM_USERNAME}" \
                        -e ORANGEHRM_PASSWORD="${ORANGEHRM_PASSWORD}" \
                        -v "${WORKSPACE}/reports:/app/reports" \
                        orangehrm-tests \
                        pytest -n 4 --html=reports/report.html --self-contained-html
                        docker cp orangehrm-runner:/app/reports/. "${WORKSPACE}/reports/" || true
                        docker rm -f orangehrm-runner || true
                        exit $EXIT_CODE
                    '''
                }
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'reports/**/*', allowEmptyArchive: true
            sh 'docker image prune -f || true'
        }
    }
}
