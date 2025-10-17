import asyncio
from io import BytesIO
from flask import Flask, request, send_file

from playwright.async_api import async_playwright

app = Flask(__name__)

# This is your secret API key. In a real app, this would be stored more securely.
SECRET_API_KEY = "my-super-secret-key"

async def take_screenshot(url):
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()
            await page.goto(url, timeout=60000)
            screenshot_bytes = await page.screenshot(type='png')
            await browser.close()
            return screenshot_bytes
    except Exception as e:
        print(f"!! An error occurred in take_screenshot: {e}")
        return None

@app.route('/v1/screenshot', methods=['POST'])
def screenshot():
    # Check for the API key in the request headers
    api_key = request.headers.get('X-API-Key')
    if not api_key or api_key != SECRET_API_KEY:
        return {"error": "Unauthorized. Invalid or missing API Key."}, 401

    url = request.json.get('url')
    if not url:
        return {"error": "URL is required"}, 400

    screenshot_bytes = asyncio.run(take_screenshot(url))

    if screenshot_bytes:
        return send_file(
            BytesIO(screenshot_bytes),
            mimetype='image/png',
            as_attachment=True,
            download_name='screenshot.png'
        )
    else:
        return {"error": "Failed to generate screenshot. Check server logs."}, 500

@app.route('/')
def home():
    return "Screenshot API is ready. Send a POST request to /v1/screenshot"

