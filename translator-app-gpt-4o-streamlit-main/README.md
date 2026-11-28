# Translator App - Offline

## Setup

1. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```
2. Start the app:
   ```powershell
   python -m streamlit run src/main.py
   ```

The app uses Argos Translate models locally and requires no API key or paid service.
Connect to the internet to download the model catalog and the language model packages
you need. After installation, translations run offline and your text stays on your device.
Available languages depend on the open-source models. Long translations use local CPU
and memory and may take longer.

## Deploy to Render

1. Push this project to a GitHub repository.
2. In Render, choose **New → Blueprint**, connect the repository, and deploy the
   `render.yaml` blueprint.

The included blueprint uses Render's free web-service plan. Free services can spin down,
and their local files are not retained across restarts, so downloaded translation models
may need to be installed again. Use a paid service with a persistent disk if model files
must remain available across restarts.