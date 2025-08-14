# 💎 Luxury Sales AI Agent

An intelligent AI-powered system that helps luxury store sales associates generate personalized selling scripts for customers based on their preferences, style, and purchasing behavior.

## 🌟 Features

- **AI-Powered Script Generation**: Uses Ollama models to create sophisticated, personalized sales scripts
- **Customer Segmentation**: Advanced customer behavior analysis and segmentation
- **Personalized Communication**: Adapts language and approach based on customer preferences
- **Multiple Interfaces**: Streamlit web interface and command-line interface
- **Professional Templates**: Beautiful HTML output with luxury branding
- **Configurable System**: Easy customization of prompts, profiles, and AI parameters

## 🏗️ Architecture

The system is built with a modular architecture that separates concerns:

```
ScriptingAgent/
├── config.py                 # Configuration and settings
├── luxury_sales_agent.py     # Core AI agent logic
├── streamlit_app.py          # Streamlit web interface
├── cli.py                    # Command-line interface
├── backend/                  # FastAPI backend services
│   ├── main.py              # Backend server
│   ├── api/                 # API endpoints
│   ├── services/            # Business logic services
│   └── models/              # Data models
├── profiles/                 # Customer profile templates
│   └── customer_profiles.yaml
├── prompts/                  # AI prompt templates
│   └── sales_script_prompts.yaml
├── templates/                # HTML output templates
│   └── sales_script_template.html
├── requirements.txt          # Python dependencies
├── requirements-streamlit.txt # Streamlit-specific dependencies
└── README.md                 # This file
```

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd ScriptingAgent

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-streamlit.txt
```

### 2. Configuration

Set your Ollama configuration in the backend:

```bash
# Make sure Ollama is running with your preferred model
ollama run llama2:13b
```

### 3. Start the Backend

```bash
# Start the FastAPI backend
python backend/main.py
```

The backend will be available at `http://localhost:8000`

### 4. Run the Streamlit Frontend

```bash
# Option 1: Use the startup script
./start_streamlit.sh

# Option 2: Manual start
streamlit run streamlit_app.py
```

The web interface will open in your browser at `http://localhost:8501`

### 5. Use the Command Line Interface

```bash
python cli.py
```

## 🎯 Customer Archetypes

The system recognizes four main luxury customer archetypes:

### 1. **Luxury Enthusiast**
- **Characteristics**: High-net-worth, values exclusivity and rarity
- **Focus**: Investment value, craftsmanship, heritage
- **Communication**: Sophisticated and detailed
- **Budget**: $10,000+

### 2. **Fashion Forward**
- **Characteristics**: Trend-conscious, experimental with styles
- **Focus**: Current trends, innovation, brand recognition
- **Communication**: Energetic and trend-focused
- **Budget**: $2,000 - $15,000

### 3. **Classic Conservative**
- **Characteristics**: Traditional, timeless taste, quality-focused
- **Focus**: Heritage, enduring value, sophistication
- **Communication**: Respectful and traditional
- **Budget**: $5,000 - $20,000

### 4. **Aspirational Luxury**
- **Characteristics**: New to luxury, seeking guidance
- **Focus**: Building confidence, entry-level luxury
- **Communication**: Educational and supportive
- **Budget**: $500 - $3,000

## 🛠️ Usage

### Web Interface (Recommended)

1. **Open the app**: Run `streamlit run app.py`
2. **Enter customer information**: Fill in customer details, preferences, and budget
3. **Enter product information**: Specify product details, features, and pricing
4. **Generate script**: Click "Generate Personalized Sales Script"
5. **Review and customize**: Examine the generated script and make adjustments
6. **Save or download**: Export as HTML for use in sales presentations

### Command Line Interface

#### Interactive Mode
```bash
python cli.py
```

#### Using JSON Files
```bash
python cli.py --customer customer.json --product product.json
```

#### Save as HTML
```bash
python cli.py --output script.html
```

#### Output as JSON
```bash
python cli.py --json
```

### Example JSON Input

**customer.json:**
```json
{
  "name": "Sarah Johnson",
  "age": "36-45",
  "gender": "Female",
  "budget_range": "$5,000 - $10,000",
  "style_preferences": ["Classic", "Sophisticated"],
  "occasion": "Business",
  "preferred_brands": ["Chanel", "Louis Vuitton"],
  "communication_style": "Professional"
}
```

**product.json:**
```json
{
  "name": "Classic Flap Bag",
  "brand": "Chanel",
  "category": "handbags",
  "price": "$8,500",
  "key_features": ["Handcrafted", "Timeless Design", "Premium Materials"],
  "availability": "In Stock"
}
```

## 🔧 Configuration

### Environment Variables

- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `OPENAI_MODEL`: AI model to use (default: gpt-4)
- `OPENAI_TEMPERATURE`: Creativity level 0.0-1.0 (default: 0.7)
- `OPENAI_MAX_TOKENS`: Maximum response length (default: 2000)

### Customizing Profiles and Prompts

Edit the YAML files in the `profiles/` and `prompts/` directories to customize:

- Customer archetype definitions
- Sales script prompts
- Communication styles
- Product preferences
- Brand associations

## 📊 Output

### Script Components

Each generated script includes:

1. **Opening Greeting**: Personalized welcome and introduction
2. **Product Introduction**: Product presentation with key features
3. **Feature Highlighting**: Detailed craftsmanship and quality points
4. **Lifestyle Connection**: How the product fits the customer's life
5. **Closing Encouragement**: Gentle push toward purchase decision

### HTML Output

Scripts are saved as professional HTML files with:

- Luxury styling and branding
- Customer profile summary
- Script components in expandable sections
- Key tips and recommendations
- Professional formatting for presentations

## 🎨 Customization

### Adding New Customer Archetypes

Edit `profiles/customer_profiles.yaml`:

```yaml
new_archetype:
  name: "New Archetype Name"
  description: "Description of this customer type"
  characteristics:
    - "Characteristic 1"
    - "Characteristic 2"
  communication_style: "Style description"
  budget_range: "$X - $Y"
  preferred_brands: ["Brand1", "Brand2"]
```

### Modifying AI Prompts

Edit `prompts/sales_script_prompts.yaml` to adjust:

- System prompts for different archetypes
- Script templates
- Personalization elements
- Emotional triggers

### Customizing HTML Templates

Modify `templates/sales_script_template.html` to:

- Change styling and colors
- Add company branding
- Modify layout and sections
- Include additional information

## 🔒 Security & Privacy

- **API Keys**: Never commit API keys to version control
- **Customer Data**: All data is processed locally and not stored permanently
- **OpenAI**: Data sent to OpenAI is subject to their privacy policy

## 🚨 Troubleshooting

### Common Issues

1. **OpenAI API Key Error**
   - Ensure `OPENAI_API_KEY` environment variable is set
   - Check that the API key is valid and has sufficient credits

2. **Import Errors**
   - Verify all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version compatibility (Python 3.8+ recommended)

3. **Template Errors**
   - Ensure all YAML files are properly formatted
   - Check file paths in configuration

4. **Streamlit Issues**
   - Clear browser cache
   - Restart the Streamlit server

### Getting Help

- Check the error messages for specific details
- Verify configuration files are properly formatted
- Ensure all required files are present in the correct directories

## 📈 Future Enhancements

- **Database Integration**: Store customer profiles and purchase history
- **Analytics Dashboard**: Track script performance and conversion rates
- **Multi-language Support**: Generate scripts in different languages
- **Voice Integration**: Convert scripts to speech for training
- **Mobile App**: Native mobile application for sales associates
- **CRM Integration**: Connect with existing customer relationship systems

## 🤝 Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for:

- Bug fixes
- New features
- Documentation improvements
- Performance optimizations

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- OpenAI for providing the AI capabilities
- Streamlit for the web framework
- The luxury retail community for insights and feedback

---

**Built with ❤️ for luxury retail professionals**

For support or questions, please open an issue in the repository.
