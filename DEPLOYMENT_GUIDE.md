# 🚀 Deployment Guide: MCP News Extractor

## **Option A: Streamlit + Render (Free Hosting)**

### **Step 1: Deploy Backend to Render**

1. **Sign up for Render** at [render.com](https://render.com)
2. **Create a new Web Service**
3. **Connect your GitHub repository**
4. **Configure the service:**
   - **Name**: `mcp-news-server`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn news_server:app --host 0.0.0.0 --port $PORT`
   - **Plan**: Free

5. **Set Environment Variables:**
   - `NEWS_API_KEY`: Your NewsAPI key
   - `OPENAI_API_KEY`: Your OpenAI API key

6. **Deploy** and wait for build to complete
7. **Copy the Render URL** (e.g., `https://mcp-news-server.onrender.com`)

### **Step 2: Deploy Frontend to Streamlit Cloud**

1. **Sign up for Streamlit Cloud** at [share.streamlit.io](https://share.streamlit.io)
2. **Connect your GitHub repository**
3. **Configure the app:**
   - **Main file path**: `mcp_client.py`
   - **Python version**: 3.9
4. **Deploy**

### **Step 3: Update Frontend Configuration**

After deploying to Streamlit Cloud, you'll need to update the `BASE_URL` in your Streamlit app:

```python
# Change this line in mcp_client.py
BASE_URL = "https://your-render-app-name.onrender.com"  # Replace with your actual Render URL
```

## **Alternative: Manual Render Setup**

If you prefer not to use the `render.yaml` file:

1. Go to [render.com](https://render.com)
2. Click "New +" → "Web Service"
3. Connect your GitHub repo
4. Fill in the details manually using the values from `render.yaml`

## **Important Notes**

- **Free Tier Limits**: Render free tier sleeps after 15 minutes of inactivity
- **API Keys**: Never commit API keys to your repository
- **CORS**: The backend is configured to allow all origins for development
- **Environment Variables**: Set these in Render's dashboard, not in code

## **Testing Your Deployment**

1. Test the backend: Visit your Render URL + `/health`
2. Test the frontend: Use your Streamlit Cloud URL
3. Make sure the frontend can connect to the backend

## **Troubleshooting**

- **Build Failures**: Check the build logs in Render
- **Connection Issues**: Verify the `BASE_URL` is correct
- **API Errors**: Check that environment variables are set correctly
- **CORS Issues**: The backend should handle CORS automatically

## **Next Steps After Deployment**

1. Test the application thoroughly
2. Monitor usage to stay within free tier limits
3. Consider upgrading to paid plans if you need more resources
4. Set up monitoring and logging if needed
