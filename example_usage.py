#!/usr/bin/env python3
"""
Example usage of the Luxury Sales AI Agent
This script demonstrates how to use the agent programmatically
"""

import os
import json
from luxury_sales_agent import LuxurySalesAgent

def main():
    """Example usage of the Luxury Sales AI Agent"""
    
    print("💎 Luxury Sales AI Agent - Example Usage")
    print("=" * 50)
    
    # Check if OpenAI API key is set
    if not os.getenv('OPENAI_API_KEY'):
        print("❌ Please set your OpenAI API key first:")
        print("export OPENAI_API_KEY='your-api-key-here'")
        return
    
    # Example customer data
    customer_data = {
        "name": "Sarah Johnson",
        "age": "36-45",
        "gender": "Female",
        "budget_range": "$5,000 - $10,000",
        "style_preferences": ["Classic", "Sophisticated", "Timeless"],
        "occasion": "Business",
        "preferred_brands": ["Chanel", "Louis Vuitton", "Hermès"],
        "previous_purchases": "Has purchased several luxury handbags and jewelry pieces",
        "communication_style": "Professional"
    }
    
    # Example product information
    product_info = {
        "name": "Classic Flap Bag",
        "brand": "Chanel",
        "category": "handbags",
        "price": "$8,500",
        "key_features": [
            "Handcrafted",
            "Timeless Design", 
            "Premium Materials",
            "Heritage",
            "Investment Value"
        ],
        "description": "The iconic Classic Flap Bag, handcrafted in France using the finest materials",
        "availability": "In Stock",
        "delivery_time": "1-2 days"
    }
    
    print(f"\n👤 Customer: {customer_data['name']}")
    print(f"💰 Budget: {customer_data['budget_range']}")
    print(f"🎨 Style: {', '.join(customer_data['style_preferences'])}")
    print(f"🎉 Occasion: {customer_data['occasion']}")
    
    print(f"\n🛍️ Product: {product_info['name']}")
    print(f"🏷️  Brand: {product_info['brand']}")
    print(f"💵 Price: {product_info['price']}")
    print(f"✨ Features: {', '.join(product_info['key_features'])}")
    
    try:
        print("\n🤖 Generating personalized sales script...")
        
        # Initialize the agent
        agent = LuxurySalesAgent()
        
        # Generate the sales script
        script_data = agent.generate_sales_script(customer_data, product_info)
        
        print("✅ Script generated successfully!")
        
        # Display key information
        print(f"\n🎯 Customer Archetype: {script_data['customer_archetype']}")
        print(f"💬 Communication Style: {script_data['communication_style']}")
        
        # Display script components
        print("\n📝 Generated Script Components:")
        print("-" * 40)
        
        print(f"\n🔸 Opening Greeting:")
        print(f"   {script_data['opening_greeting']}")
        
        print(f"\n🔸 Product Introduction:")
        print(f"   {script_data['product_introduction']}")
        
        print(f"\n🔸 Feature Highlighting:")
        print(f"   {script_data['feature_highlighting']}")
        
        print(f"\n🔸 Lifestyle Connection:")
        print(f"   {script_data['lifestyle_connection']}")
        
        print(f"\n🔸 Closing Encouragement:")
        print(f"   {script_data['closing_encouragement']}")
        
        # Display tips
        print("\n💡 Key Tips:")
        print("-" * 40)
        print(f"🎯 Focus on: {script_data['archetype_focus']}")
        print(f"💎 Key value: {script_data['key_value_proposition']}")
        print(f"🤝 Relationship: {script_data['relationship_approach']}")
        
        # Save to HTML file
        print("\n💾 Saving script to HTML file...")
        filepath = agent.save_script_to_file(script_data)
        print(f"✅ Script saved to: {filepath}")
        
        # Generate HTML content for preview
        html_content = agent.generate_html_script(script_data)
        print(f"📄 HTML content length: {len(html_content)} characters")
        
        # Example of customizing the script
        print("\n🎨 Example of script customization:")
        print("You can modify the script_data dictionary and regenerate HTML:")
        
        # Modify a script component
        modified_script = script_data.copy()
        modified_script['opening_greeting'] = "Good afternoon, Sarah! Welcome to our luxury boutique. I'm delighted to assist you today."
        
        # Generate modified HTML
        modified_html = agent.generate_html_script(modified_script)
        print(f"✅ Modified script generated with custom opening greeting")
        
        print("\n🎉 Example completed successfully!")
        print("\nTo run the web interface: streamlit run app.py")
        print("To use the CLI: python cli.py")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nTroubleshooting tips:")
        print("1. Check your OpenAI API key is set correctly")
        print("2. Ensure you have sufficient API credits")
        print("3. Verify all dependencies are installed")
        print("4. Check the configuration files are present")

if __name__ == "__main__":
    main()
