pipeline {
    agent any

    options {
        disableConcurrentBuilds(abortPrevious: true)
        timeout(time: 30, unit: 'MINUTES')
    }

    environment {            
        DOCKER_BUILDKIT = '1'
        BASE_URL = "https://opensource-demo.orangehrmlive.com/"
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
                    credentialsId: 'orangehrm-login-creds',
                    usernameVariable: 'HRM_USER',
                    passwordVariable: 'HRM_PASS'
                )]) {
                    sh '''
                        docker run --rm \
                        --shm-size=2g \
                        -e BASE_URL="$BASE_URL" \
                        -v "$WORKSPACE/report_output:/app/report_output" \
                        orangehrm-tests \
                        pytest -n 4 --headless --username="$HRM_USER" --password="$HRM_PASS"
                    '''
                }
            }
        }
    }
    post {
        always {
            archiveArtifacts artifacts: 'report_output/**/*', allowEmptyArchive: true
        }
    }
}

 