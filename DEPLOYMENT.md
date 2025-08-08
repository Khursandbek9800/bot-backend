# DigitalOcean App Platform Deployment Guide

This guide will help you deploy your Telegram bot to DigitalOcean's App Platform.

## Prerequisites

1. A DigitalOcean account
2. A GitHub/GitLab account with your code repository
3. Docker installed locally (for testing the container)

## Step 1: Push to GitHub

1. Initialize a git repository if you haven't already:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   ```

2. Create a new repository on GitHub and push your code:
   ```bash
   git remote add origin <your-github-repo-url>
   git branch -M main
   git push -u origin main
   ```

## Step 2: Prepare for Deployment

1. **Environment Variables**:
   - Log in to DigitalOcean Console
   - Go to your App Platform
   - Navigate to Settings > App-Level Environment Variables
   - Add all variables from your `.env` file

2. **Secrets**:
   - For sensitive files (`firebase-credentials.json` and `google-sheets-credentials.json`):
     - Go to Settings > App-Level Environment Variables
     - Add each file as a base64-encoded environment variable:
       ```bash
       # On macOS/Linux
       base64 -i firebase-credentials.json | pbcopy
       
       # Add as FIREBASE_CREDENTIALS_BASE64
       ```
     - Add a build command to decode these files:
       ```bash
       echo $FIREBASE_CREDENTIALS_BASE64 | base64 -d > firebase-credentials.json && \
       echo $SHEETS_CREDENTIALS_BASE64 | base64 -d > google-sheets-credentials.json
       ```

## Step 3: Deploy to DigitalOcean

1. Go to [DigitalOcean App Platform](https://cloud.digitalocean.com/apps)
2. Click "Create App"
3. Choose "GitHub" as the source
4. Select your repository and branch
5. Configure the app:
   - **Build Command**: (leave empty, we're using the Dockerfile)
   - **Run Command**: (leave empty, defined in Dockerfile)
   - **HTTP Port**: 8000
   - **Environment Variables**: Add all from your `.env` file
6. Under "Resources", select "Basic" and choose the appropriate size
7. Click "Next" and then "Deploy"

## Step 4: Configure Webhook URL

1. Once deployed, get your app's URL (it will be something like `https://your-app-name.ondigitalocean.app`)
2. Update your Telegram bot's webhook:
   ```bash
   curl -F "url=https://your-app-name.ondigitalocean.app/webhook" \
        -F "secret_token=YOUR_SECRET_TOKEN" \
        https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook
   ```

## Step 5: Monitor Your Application

1. In DigitalOcean, go to your app's "Metrics" tab to monitor performance
2. Check the "Logs" tab for any issues
3. Set up alerts in the "Alerts" section

## Updating Your App

1. Push changes to your GitHub repository
2. DigitalOcean will automatically detect changes and redeploy your app
3. Monitor the deployment in the DigitalOcean dashboard

## Scaling

1. Go to your app in DigitalOcean
2. Navigate to "Components"
3. Click on your service
4. Adjust the scaling settings as needed

## Custom Domain (Optional)

1. Go to your app in DigitalOcean
2. Navigate to "Settings" > "Domains"
3. Add your custom domain and follow the instructions to configure DNS

## Backup and Recovery

1. Regular backups of your Firebase database (if used)
2. Export Google Sheets data periodically
3. Consider setting up DigitalOcean Spaces for file storage if needed

## Troubleshooting

- Check application logs in the DigitalOcean dashboard
- Verify environment variables are set correctly
- Ensure your Docker container starts locally before deploying
- Check the health check endpoint at `/health`

## Security Considerations

- Use HTTPS for all connections
- Regularly rotate API keys and tokens
- Keep dependencies updated
- Monitor for suspicious activity

## Support

For issues with DigitalOcean App Platform, refer to their [documentation](https://docs.digitalocean.com/products/app-platform/).
