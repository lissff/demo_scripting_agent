import streamlit as st
import yaml
import json
from datetime import datetime
from luxury_sales_agent import LuxurySalesAgent
import config

# Page configuration
st.set_page_config(
    page_title="Luxury Sales AI Agent",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for luxury styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
        color: white;
        padding: 2rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        text-align: center;
    }
    .stButton > button {
        background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(52, 152, 219, 0.4);
    }
    .customer-card {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        border-left: 5px solid #3498db;
        box-shadow: 0 5px 20px rgba(0,0,0,0.08);
        margin-bottom: 1rem;
    }
    .product-card {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        border-left: 5px solid #e74c3c;
        box-shadow: 0 5px 20px rgba(0,0,0,0.08);
        margin-bottom: 1rem;
    }
    .script-section {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #27ae60;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Main application function"""
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>💎 Luxury Sales AI Agent</h1>
        <p>Generate personalized selling scripts for luxury customers</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Check if OpenAI API key is set
        if not config.Config.OPENAI_API_KEY:
            st.error("⚠️ OpenAI API key not found!")
            st.info("Please set the OPENAI_API_KEY environment variable")
            st.code("export OPENAI_API_KEY='your-api-key-here'")
            return
        
        st.success("✅ OpenAI API configured")
        
        # Model settings
        st.subheader("AI Model Settings")
        temperature = st.slider("Creativity Level", 0.0, 1.0, 0.7, 0.1)
        max_tokens = st.slider("Response Length", 1000, 4000, 2000, 500)
        
        # Update config
        config.Config.OPENAI_TEMPERATURE = temperature
        config.Config.OPENAI_MAX_TOKENS = max_tokens
        
        st.subheader("📊 Usage Statistics")
        if 'script_count' not in st.session_state:
            st.session_state.script_count = 0
        st.metric("Scripts Generated", st.session_state.script_count)
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("👤 Customer Information")
        
        # Customer data input
        customer_data = {}
        
        customer_data['name'] = st.text_input("Customer Name", placeholder="Enter customer's name")
        
        customer_data['age'] = st.selectbox(
            "Age Range",
            ["18-25", "26-35", "36-45", "46-55", "56-65", "65+"]
        )
        
        customer_data['gender'] = st.selectbox("Gender", ["Female", "Male", "Non-binary", "Prefer not to say"])
        
        customer_data['budget_range'] = st.selectbox(
            "Budget Range",
            ["$500 - $1,000", "$1,000 - $2,000", "$2,000 - $5,000", 
             "$5,000 - $10,000", "$10,000 - $20,000", "$20,000+"]
        )
        
        customer_data['style_preferences'] = st.multiselect(
            "Style Preferences",
            ["Classic", "Trendy", "Minimalist", "Bold", "Sophisticated", "Casual", "Formal", "Vintage", "Modern"]
        )
        
        customer_data['occasion'] = st.selectbox(
            "Occasion",
            ["Business", "Formal", "Casual", "Special", "Daily wear", "Travel", "Gift"]
        )
        
        customer_data['preferred_brands'] = st.multiselect(
            "Preferred Brands",
            config.Config.SUPPORTED_BRANDS
        )
        
        customer_data['previous_purchases'] = st.text_area(
            "Previous Purchases (Optional)",
            placeholder="Describe any previous luxury purchases or shopping history..."
        )
        
        customer_data['communication_style'] = st.selectbox(
            "Communication Style",
            ["Formal", "Casual", "Professional", "Friendly", "Educational", "Sophisticated"]
        )
    
    with col2:
        st.header("🛍️ Product Information")
        
        # Product data input
        product_info = {}
        
        product_info['name'] = st.text_input("Product Name", placeholder="e.g., Classic Flap Bag")
        
        product_info['brand'] = st.selectbox("Brand", config.Config.SUPPORTED_BRANDS)
        
        product_info['category'] = st.selectbox("Category", config.Config.PRODUCT_CATEGORIES)
        
        product_info['price'] = st.text_input("Price", placeholder="e.g., $5,500")
        
        product_info['key_features'] = st.multiselect(
            "Key Features",
            ["Handcrafted", "Limited Edition", "Exclusive", "Timeless Design", "Premium Materials", 
             "Heritage", "Innovation", "Sustainability", "Customizable", "Investment Value"]
        )
        
        product_info['description'] = st.text_area(
            "Product Description (Optional)",
            placeholder="Describe the product, its story, and what makes it special..."
        )
        
        # Additional product details
        st.subheader("Additional Details")
        product_info['availability'] = st.selectbox("Availability", ["In Stock", "Limited Stock", "Pre-order", "Special Order"])
        product_info['delivery_time'] = st.selectbox("Delivery Time", ["Immediate", "1-2 days", "1 week", "2-4 weeks", "Custom"])
    
    # Generate script button
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 Generate Personalized Sales Script", use_container_width=True):
            if not customer_data['name'] or not product_info['name']:
                st.error("Please fill in both customer name and product name to generate a script.")
            else:
                generate_script(customer_data, product_info)
    
    # Display generated script
    if 'generated_script' in st.session_state:
        st.markdown("---")
        st.header("📝 Generated Sales Script")
        
        script_data = st.session_state.generated_script
        
        # Customer profile summary
        with st.expander("👤 Customer Profile Summary", expanded=True):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Archetype", script_data['customer_archetype'])
                st.metric("Budget", script_data['budget_range'])
            with col2:
                st.metric("Style", script_data['style_preferences'])
                st.metric("Occasion", script_data['occasion'])
            with col3:
                st.metric("Communication", script_data['communication_style'])
        
        # Script sections
        st.subheader("🎭 Script Components")
        
        # Opening Greeting
        with st.expander("Opening Greeting", expanded=True):
            st.markdown(f"**{script_data['opening_greeting']}**")
        
        # Product Introduction
        with st.expander("Product Introduction", expanded=True):
            st.markdown(f"**{script_data['product_introduction']}**")
        
        # Feature Highlighting
        with st.expander("Feature Highlighting", expanded=True):
            st.markdown(f"**{script_data['feature_highlighting']}**")
        
        # Lifestyle Connection
        with st.expander("Lifestyle Connection", expanded=True):
            st.markdown(f"**{script_data['lifestyle_connection']}**")
        
        # Closing Encouragement
        with st.expander("Closing Encouragement", expanded=True):
            st.markdown(f"**{script_data['closing_encouragement']}**")
        
        # Tips section
        st.subheader("💡 Key Tips for This Customer")
        col1, col2 = st.columns(2)
        with col1:
            st.info(f"**Focus on:** {script_data['archetype_focus']}")
            st.info(f"**Key value:** {script_data['key_value_proposition']}")
        with col2:
            st.info(f"**Language:** {script_data['communication_style']}")
            st.info(f"**Relationship:** {script_data['relationship_approach']}")
        
        # Action buttons
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            if st.button("💾 Save as HTML"):
                save_script_to_file(script_data)
        with col2:
            if st.button("🔄 Generate New Script"):
                st.session_state.pop('generated_script', None)
                st.rerun()
        with col3:
            if st.button("📊 View Analytics"):
                show_analytics()

def generate_script(customer_data, product_info):
    """Generate a personalized sales script"""
    
    try:
        with st.spinner("🤖 AI is crafting your personalized sales script..."):
            # Initialize the agent
            agent = LuxurySalesAgent()
            
            # Generate the script
            script_data = agent.generate_sales_script(customer_data, product_info)
            
            # Store in session state
            st.session_state.generated_script = script_data
            
            # Update counter
            st.session_state.script_count += 1
            
            st.success("✅ Sales script generated successfully!")
            
    except Exception as e:
        st.error(f"❌ Error generating script: {str(e)}")
        st.info("Please check your OpenAI API key and try again.")

def save_script_to_file(script_data):
    """Save the generated script to an HTML file"""
    
    try:
        agent = LuxurySalesAgent()
        filepath = agent.save_script_to_file(script_data)
        
        st.success(f"✅ Script saved successfully!")
        st.info(f"File saved to: {filepath}")
        
        # Provide download link
        with open(filepath, 'r', encoding='utf-8') as file:
            html_content = file.read()
        
        st.download_button(
            label="📥 Download HTML File",
            data=html_content,
            file_name=f"sales_script_{script_data['customer_name'].replace(' ', '_')}.html",
            mime="text/html"
        )
        
    except Exception as e:
        st.error(f"❌ Error saving script: {str(e)}")

def show_analytics():
    """Show usage analytics and insights"""
    
    st.subheader("📊 Analytics & Insights")
    
    # Simple analytics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Scripts", st.session_state.script_count)
    
    with col2:
        if st.session_state.script_count > 0:
            st.metric("Success Rate", "100%")
        else:
            st.metric("Success Rate", "0%")
    
    with col3:
        st.metric("Session Duration", "Active")
    
    # Customer archetype distribution (mock data for now)
    st.subheader("🎯 Customer Archetype Insights")
    
    # This would typically come from a database
    archetype_data = {
        "Luxury Enthusiast": 35,
        "Fashion Forward": 28,
        "Classic Conservative": 22,
        "Aspirational Luxury": 15
    }
    
    st.bar_chart(archetype_data)
    
    st.info("💡 **Tip:** Use these insights to better understand your customer base and tailor your approach accordingly.")

if __name__ == "__main__":
    main()
