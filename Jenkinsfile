pipeline {
    agent any

    options {
        disableConcurrentBuilds(abortPrevious: true)
        timeout(time: 30, unit: 'MINUTES')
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
        DOCKER_BUILDKIT = '1'
        BASE_URL = 'https://opensource-demo.orangehrmlive.com/web/index.php'
        PYTHONUNBUFFERED = '1'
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
                    script {
                        def cleanTag = params.GREP_TAG?.trim()?.replaceAll(/^@/, '')
                        def tagArg = cleanTag ? "-m \"${cleanTag}\"" : ""
                        sh """
                            rm -rf "\${WORKSPACE}/reports" && mkdir -p "\${WORKSPACE}/reports"
                            docker rm -f orangehrm-runner 2>/dev/null || true
                            set +e
                            docker run --name orangehrm-runner --ipc=host --shm-size=2g \
                              -u \$(id -u):\$(id -g) \
                              -e HOME=/tmp \
                              -e PYTHONUNBUFFERED="${PYTHONUNBUFFERED}" \
                              -e BASE_URL="${BASE_URL}" \
                              -e ENVIRONMENT="${params.ENVIRONMENT ?: 'qa'}" \
                              -e HEADLESS=true \
                              -e BROWSER="${params.BROWSER ?: 'chromium'}" \
                              -e ORANGEHRM_USERNAME="${ORANGEHRM_USERNAME}" \
                              -e ORANGEHRM_PASSWORD="${ORANGEHRM_PASSWORD}" \
                              orangehrm-tests \
                              pytest -n 4 -p no:cacheprovider --html=reports/report.html --self-contained-html ${tagArg}
                            TEST_EXIT=\$?
                            set -e
                            docker cp orangehrm-runner:/app/reports/. "\${WORKSPACE}/reports/" || true
                            docker rm -f orangehrm-runner 2>/dev/null || true
                            exit \$TEST_EXIT
                        """
                    }
                }
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'reports/**/*', allowEmptyArchive: true
            publishHTML(target: [
                allowMissing: true,
                alwaysLinkToLastBuild: true,
                keepAll: true,
                reportDir: 'reports',
                reportFiles: 'report.html',
                reportName: 'Playwright Pytest HTML Report'
            ])
            sh 'docker image prune -f || true'
        }
    }
}
