# 🎯 Streamlit Frontend - Luxury Sales AI Agent

A modern, user-friendly web interface for the Luxury Sales AI Agent built with Streamlit.

## ✨ Features

- **Dashboard**: Overview of system performance and recent activity
- **Script Generator**: AI-powered sales script creation with customer segmentation
- **Script Library**: Browse and manage generated scripts
- **Analytics**: Performance metrics and customer insights
- **Responsive Design**: Works on desktop and mobile devices

## 🚀 Quick Start

### Option 1: Use the Startup Script (Recommended)

```bash
# Make the script executable (first time only)
chmod +x start_streamlit.sh

# Run the startup script
./start_streamlit.sh
```

### Option 2: Manual Installation

```bash
# Install Streamlit dependencies
pip install -r requirements-streamlit.txt

# Run the Streamlit app
streamlit run streamlit_app.py
```

The frontend will open at `http://localhost:8501`

## 🔧 Prerequisites

1. **Python 3.8+** installed
2. **Backend running** on `http://localhost:8000`
3. **Ollama** running with your preferred model

## 📱 Interface Overview

### Dashboard
- System metrics and KPIs
- Recent activity feed
- Quick access to main features

### Script Generator
- Input form for script parameters
- Customer data integration
- Multiple script variations
- Real-time generation

### Script Library
- Search and filter scripts
- Script metadata and usage stats
- Export and sharing options

### Analytics
- Performance metrics
- Customer segmentation
- Usage trends and patterns

## 🎨 Customization

### Styling
The interface uses custom CSS for a professional look. Modify the CSS in `streamlit_app.py`:

```python
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        /* Customize colors, fonts, etc. */
    }
</style>
""", unsafe_allow_html=True)
```

### Configuration
- Backend URL: Change `BACKEND_URL` in `streamlit_app.py`
- Port: Modify the port in `start_streamlit.sh`
- Theme: Use Streamlit's built-in theming options

## 🧪 Demo Mode

Run the demo version without backend connection:

```bash
streamlit run demo_streamlit.py
```

This provides sample data and demonstrates the interface capabilities.

## 🔍 Troubleshooting

### Common Issues

1. **Backend Connection Failed**
   - Ensure backend is running: `python backend/main.py`
   - Check if port 8000 is available
   - Verify Ollama is running

2. **Streamlit Won't Start**
   - Check Python version: `python --version`
   - Install dependencies: `pip install -r requirements-streamlit.txt`
   - Clear Streamlit cache: `streamlit cache clear`

3. **Port Already in Use**
   - Change port in startup script
   - Kill existing process: `lsof -ti:8501 | xargs kill -9`

### Debug Mode

Run with debug information:

```bash
streamlit run streamlit_app.py --logger.level debug
```

## 📊 Performance

- **Startup Time**: ~2-3 seconds
- **Script Generation**: 5-15 seconds (depends on backend)
- **Memory Usage**: ~100-200 MB
- **Concurrent Users**: 10+ (depends on system resources)

## 🔒 Security

- No sensitive data stored in frontend
- All API calls go through backend
- Session state managed by Streamlit
- HTTPS recommended for production

## 🚀 Production Deployment

For production use:

1. **Environment Variables**
   ```bash
   export STREAMLIT_SERVER_PORT=8501
   export STREAMLIT_SERVER_ADDRESS=0.0.0.0
   ```

2. **Reverse Proxy** (Nginx example)
   ```nginx
   location / {
       proxy_pass http://localhost:8501;
       proxy_http_version 1.1;
       proxy_set_header Upgrade $http_upgrade;
       proxy_set_header Connection "upgrade";
   }
   ```

3. **Process Manager** (PM2 example)
   ```bash
   pm2 start streamlit_app.py --name "luxury-sales-agent"
   ```

## 📚 Additional Resources

- [Streamlit Documentation](https://docs.streamlit.io/)
- [Streamlit Components](https://docs.streamlit.io/library/api-reference)
- [Streamlit Deployment](https://docs.streamlit.io/streamlit-community-cloud)

## 🤝 Contributing

To improve the frontend:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.
