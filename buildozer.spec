name: DILIGENT SIGNAL GOLD - 24/7 Scanner & APK Builder

on:
  schedule:
    - cron: '*/15 * * * 1-5'
  push:
    branches: [ main ]
  workflow_dispatch:

permissions:
  contents: write

jobs:
  cloud-signal-scanner:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install requests
      - run: python scanner.py
      - name: Save Signals to Cloud JSON
        run: |
          if [ -f signals.json ]; then
            git config user.name "DiligentSignalGold-Bot"
            git config user.email "bot@users.noreply.github.com"
            git add signals.json
            git diff --quiet && git diff --staged --quiet || (git commit -m "Update DILIGENT SIGNAL GOLD XAUUSDc signals" && git push)
          fi

  build-android-apk:
    if: github.event_name == 'push' || github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-22.04
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.10'
      - name: Install Android Build Dependencies
        run: |
          sudo apt-get update
          sudo apt-get install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev cmake libffi-dev libssl-dev lld
          pip install --upgrade "pip<24.1" "setuptools<70.0.0" wheel
          pip install buildozer==1.5.0 cython==0.29.36 virtualenv
      - name: Compile APK
        run: |
          if ! buildozer -v android debug > buildozer.log 2>&1; then
            echo "=== GRADLE / EXACT ERROR LINES ==="
            grep -nE "Execution failed|FAILURE:|What went wrong|Could not|ERROR:|STDERR:|Exception:|Caused by:" buildozer.log | tail -n 60
            exit 1
          fi
      - name: Upload Build Log on Failure
        if: failure()
        uses: actions/upload-artifact@v4
        with:
          name: buildozer-error-log
          path: buildozer.log
      - name: Upload APK
        uses: actions/upload-artifact@v4
        with:
          name: DILIGENT-SIGNAL-GOLD-APK
          path: bin/*.apk
