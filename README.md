# India Stocks AI Desk

Smooth multi-AI dashboard for monitoring Indian stocks (NSE) with Claude, ChatGPT, and Grok.

## Features
- Market overview (Nifty 50, Bank Nifty, Nifty IT, Sensex)
- Custom watchlist
- Multi-AI research chat (switch between Grok, Claude, ChatGPT)
- Quick research buttons
- Dark theme inspired by Google Finance

## How to Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the app:
   ```bash
   streamlit run india_stocks_ai_desk.py
   ```

3. In the sidebar, paste your API keys:
   - **Grok**: https://console.x.ai
   - **Claude**: https://console.anthropic.com
   - **ChatGPT**: https://platform.openai.com

4. Start asking questions about Indian stocks.

## Notes
- Data comes from Yahoo Finance (delayed).
- API keys are only used in your session (not stored).
- For best results, use Grok for real-time sentiment, Claude for careful analysis, and ChatGPT for clear explanations.

## Optional: Deploy Online
You can deploy this free on [Streamlit Community Cloud](https://share.streamlit.io) by uploading the files to a GitHub repo.
