# Telegram Bot with Firebase and Google Sheets Integration

A production-ready Telegram bot that integrates with Firebase for authentication and Google Sheets for data storage.

## Features

- User authentication via Telegram
- Firebase integration for user management
- Google Sheets integration for data storage
- FastAPI backend for token generation
- Environment-based configuration
- Comprehensive logging

## Prerequisites

- Python 3.8+
- Telegram Bot Token from [@BotFather](https://t.me/botfather)
- Firebase Project with Service Account
- Google Cloud Project with Google Sheets API enabled

## Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd miniapp_bot
   ```

2. **Install dependencies**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   - Copy `.env.example` to `.env`
   - Update the values in `.env` with your configuration

4. **Set up credentials**
   - Place your Firebase service account JSON as `firebase-credentials.json`
   - Place your Google Sheets service account JSON as `google-sheets-credentials.json`
   - Make sure these files are in your `.gitignore`

## Configuration

Edit the `.env` file with your configuration:

```ini
# Bot Configuration
BOT_TOKEN=your_telegram_bot_token
WEBAPP_URL=https://your-production-url.com/

# Firebase Configuration
FIREBASE_CREDENTIALS_PATH=firebase-credentials.json

# Google Sheets Configuration
SHEETS_CREDENTIALS_PATH=google-sheets-credentials.json
SHEET_NAME=your_sheet_name

# Server Configuration
HOST=0.0.0.0
PORT=8000

# Logging
LOG_LEVEL=INFO
DEBUG=false
```

## Running the Application

### Development Mode

```bash
# In one terminal
uvicorn main:fastapi_app --reload

# In another terminal
python -m main
```

### Production Deployment

1. **Using Gunicorn with Uvicorn Workers**
   ```bash
   pip install gunicorn
   gunicorn -k uvicorn.workers.UvicornWorker -w 4 -b :8000 main:fastapi_app
   ```

2. **Using Systemd (Recommended for Linux servers)**
   Create a systemd service file at `/etc/systemd/system/telegram-bot.service`:
   ```ini
   [Unit]
   Description=Telegram Bot Service
   After=network.target

   [Service]
   User=your_username
   WorkingDirectory=/path/to/miniapp_bot
   Environment="PATH=/path/to/venv/bin"
   ExecStart=/path/to/venv/bin/gunicorn -k uvicorn.workers.UvicornWorker -w 4 -b 0.0.0.0:8000 main:fastapi_app
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```

   Then enable and start the service:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable telegram-bot
   sudo systemctl start telegram-bot
   ```

## Security Considerations

1. **Environment Variables**
   - Never commit `.env` files
   - Use a secrets manager in production

2. **Firebase Rules**
   - Set up appropriate security rules in Firebase Console
   - Restrict read/write access as needed

3. **Google Sheets API**
   - Use a service account with least privilege
   - Regularly rotate API keys

## Monitoring

- Check logs: `journalctl -u telegram-bot -f` (if using systemd)
- Health check: `GET /health`

## License

MIT

## Support

For issues and feature requests, please open an issue on the repository.
# botBackend
