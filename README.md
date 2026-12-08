# sparxbot

A screenshot-based maths and science answer helper powered by Gemini. It returns the
answer only; it does not fill or submit answers.

## Setup

1. Use Python 3.9 or newer and install the dependency:

   ```sh
   python -m pip install -r requirements.txt
   ```

2. Set your Gemini API key in the environment (do not put it in this repository):

   ```sh
   export GEMINI_API_KEY="your-api-key"
   ```

3. For a screenshot file, run:

   ```sh
   python sparx_tutor.py question.png
   ```

PNG, JPEG, and WebP images are supported. The screenshot is sent to Google's Gemini
API for processing, so avoid including personal or sensitive information.

## Chrome extension

The extension captures only the visible tab when you click its button. It sends the
screenshot to a local Python service, which keeps the Gemini API key out of the
extension. Nothing is entered or submitted on the page.

1. Open `chrome://extensions`, enable **Developer mode**, click **Load unpacked**, and
   select this repository's `extension` folder.
2. Copy the extension ID shown on its card.
3. Set your API key and start the local service, replacing the ID with the copied value:

   ```sh
   export GEMINI_API_KEY="your-api-key"
   python sparx_server.py --extension-id "your-32-character-extension-id"
   ```

4. Open the question in Chrome, click the Sparxbot extension icon, then click **Get
   answer from this tab**. Keep the service running while using the extension.

The service listens only on `127.0.0.1:8765` and accepts requests only from the
configured extension ID. Screenshots are sent to Google's Gemini API; avoid including
personal or sensitive information.

## Chromebook (Linux/Penguin)

The extension works with its Python service running in the Chromebook's Linux
development environment, also called **Penguin**:

1. Turn on **Linux development environment** in Chromebook Settings, then open the
   **Terminal** app.
2. In Penguin, install Python's virtual-environment support if needed, clone this
   repository into **Linux files**, and install the dependency:

   ```sh
   sudo apt update
   sudo apt install -y git python3-venv
   git clone https://github.com/rileythomas2012/sparxbot.git
   cd sparxbot
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

3. In Chromebook Settings, open **Developers > Linux development environment >
   Port forwarding** and add TCP port `8765`. This lets Chrome on the Chromebook
   reach the service in Penguin at `127.0.0.1:8765` without exposing it to your
   network.
4. Load the `extension` folder from **Linux files** at `chrome://extensions`, enable
   **Developer mode**, and copy the extension ID.
5. In the Penguin terminal, activate the environment and start the service (replace
   the example key and extension ID):

   ```sh
   cd ~/sparxbot
   source .venv/bin/activate
   export GEMINI_API_KEY="your-api-key"
   python sparx_server.py --extension-id "your-32-character-extension-id"
   ```

   Keep this terminal open while using the extension in Chrome. If ChromeOS asks to
   allow port forwarding, allow it. Use the same extension ID each time you start
   the service.