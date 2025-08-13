#!/usr/bin/env python3
"""
Command Line Interface for Luxury Sales AI Agent
"""

import argparse
import json
import sys
from datetime import datetime
from luxury_sales_agent import LuxurySalesAgent
import config

def print_banner():
    """Print the application banner"""
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                    💎 Luxury Sales AI Agent 💎              ║
    ║                                                              ║
    ║  Generate personalized selling scripts for luxury customers ║
    ╚══════════════════════════════════════════════════════════════╝
    """)

def get_customer_input():
    """Get customer information from user input"""
    print("\n👤 Customer Information")
    print("=" * 50)
    
    customer_data = {}
    
    customer_data['name'] = input("Customer Name: ").strip()
    if not customer_data['name']:
        print("❌ Customer name is required!")
        sys.exit(1)
    
    # Age range
    print("\nAge Range:")
    age_ranges = ["18-25", "26-35", "36-45", "46-55", "56-65", "65+"]
    for i, age in enumerate(age_ranges, 1):
        print(f"  {i}. {age}")
    
    while True:
        try:
            age_choice = int(input("Select age range (1-6): ")) - 1
            if 0 <= age_choice < len(age_ranges):
                customer_data['age'] = age_ranges[age_choice]
                break
            else:
                print("Please select a valid option (1-6)")
        except ValueError:
            print("Please enter a valid number")
    
    # Gender
    print("\nGender:")
    genders = ["Female", "Male", "Non-binary", "Prefer not to say"]
    for i, gender in enumerate(genders, 1):
        print(f"  {i}. {gender}")
    
    while True:
        try:
            gender_choice = int(input("Select gender (1-4): ")) - 1
            if 0 <= gender_choice < len(genders):
                customer_data['gender'] = genders[gender_choice]
                break
            else:
                print("Please select a valid option (1-4)")
        except ValueError:
            print("Please enter a valid number")
    
    # Budget range
    print("\nBudget Range:")
    budget_ranges = [
        "$500 - $1,000", "$1,000 - $2,000", "$2,000 - $5,000",
        "$5,000 - $10,000", "$10,000 - $20,000", "$20,000+"
    ]
    for i, budget in enumerate(budget_ranges, 1):
        print(f"  {i}. {budget}")
    
    while True:
        try:
            budget_choice = int(input("Select budget range (1-6): ")) - 1
            if 0 <= budget_choice < len(budget_ranges):
                customer_data['budget_range'] = budget_ranges[budget_choice]
                break
            else:
                print("Please select a valid option (1-6)")
        except ValueError:
            print("Please enter a valid number")
    
    # Style preferences
    print("\nStyle Preferences (comma-separated):")
    style_options = ["Classic", "Trendy", "Minimalist", "Bold", "Sophisticated", "Casual", "Formal", "Vintage", "Modern"]
    print(f"Available options: {', '.join(style_options)}")
    style_input = input("Enter style preferences: ").strip()
    customer_data['style_preferences'] = [s.strip() for s in style_input.split(',') if s.strip()]
    
    # Occasion
    print("\nOccasion:")
    occasions = ["Business", "Formal", "Casual", "Special", "Daily wear", "Travel", "Gift"]
    for i, occasion in enumerate(occasions, 1):
        print(f"  {i}. {occasion}")
    
    while True:
        try:
            occasion_choice = int(input("Select occasion (1-7): ")) - 1
            if 0 <= occasion_choice < len(occasions):
                customer_data['occasion'] = occasions[occasion_choice]
                break
            else:
                print("Please select a valid option (1-7)")
        except ValueError:
            print("Please enter a valid number")
    
    # Preferred brands
    print("\nPreferred Brands (comma-separated):")
    print(f"Available brands: {', '.join(config.Config.SUPPORTED_BRANDS)}")
    brand_input = input("Enter preferred brands: ").strip()
    customer_data['preferred_brands'] = [b.strip() for b in brand_input.split(',') if b.strip()]
    
    # Previous purchases
    customer_data['previous_purchases'] = input("\nPrevious Purchases (optional): ").strip()
    
    # Communication style
    print("\nCommunication Style:")
    comm_styles = ["Formal", "Casual", "Professional", "Friendly", "Educational", "Sophisticated"]
    for i, style in enumerate(comm_styles, 1):
        print(f"  {i}. {style}")
    
    while True:
        try:
            style_choice = int(input("Select communication style (1-6): ")) - 1
            if 0 <= style_choice < len(comm_styles):
                customer_data['communication_style'] = comm_styles[style_choice]
                break
            else:
                print("Please select a valid option (1-6)")
        except ValueError:
            print("Please enter a valid number")
    
    return customer_data

def get_product_input():
    """Get product information from user input"""
    print("\n🛍️ Product Information")
    print("=" * 50)
    
    product_info = {}
    
    product_info['name'] = input("Product Name: ").strip()
    if not product_info['name']:
        print("❌ Product name is required!")
        sys.exit(1)
    
    # Brand
    print("\nBrand:")
    for i, brand in enumerate(config.Config.SUPPORTED_BRANDS, 1):
        print(f"  {i}. {brand}")
    
    while True:
        try:
            brand_choice = int(input("Select brand (1-9): ")) - 1
            if 0 <= brand_choice < len(config.Config.SUPPORTED_BRANDS):
                product_info['brand'] = config.Config.SUPPORTED_BRANDS[brand_choice]
                break
            else:
                print("Please select a valid option (1-9)")
        except ValueError:
            print("Please enter a valid number")
    
    # Category
    print("\nCategory:")
    for i, category in enumerate(config.Config.PRODUCT_CATEGORIES, 1):
        print(f"  {i}. {category}")
    
    while True:
        try:
            category_choice = int(input("Select category (1-8): ")) - 1
            if 0 <= category_choice < len(config.Config.PRODUCT_CATEGORIES):
                product_info['category'] = config.Config.PRODUCT_CATEGORIES[category_choice]
                break
            else:
                print("Please select a valid option (1-8)")
        except ValueError:
            print("Please enter a valid number")
    
    product_info['price'] = input("Price (e.g., $5,500): ").strip()
    
    # Key features
    print("\nKey Features (comma-separated):")
    feature_options = [
        "Handcrafted", "Limited Edition", "Exclusive", "Timeless Design", 
        "Premium Materials", "Heritage", "Innovation", "Sustainability", 
        "Customizable", "Investment Value"
    ]
    print(f"Available features: {', '.join(feature_options)}")
    feature_input = input("Enter key features: ").strip()
    product_info['key_features'] = [f.strip() for f in feature_input.split(',') if f.strip()]
    
    product_info['description'] = input("Product Description (optional): ").strip()
    
    # Availability
    print("\nAvailability:")
    availability_options = ["In Stock", "Limited Stock", "Pre-order", "Special Order"]
    for i, avail in enumerate(availability_options, 1):
        print(f"  {i}. {avail}")
    
    while True:
        try:
            avail_choice = int(input("Select availability (1-4): ")) - 1
            if 0 <= avail_choice < len(availability_options):
                product_info['availability'] = availability_options[avail_choice]
                break
            else:
                print("Please select a valid option (1-4)")
        except ValueError:
            print("Please enter a valid number")
    
    # Delivery time
    print("\nDelivery Time:")
    delivery_options = ["Immediate", "1-2 days", "1 week", "2-4 weeks", "Custom"]
    for i, delivery in enumerate(delivery_options, 1):
        print(f"  {i}. {delivery}")
    
    while True:
        try:
            delivery_choice = int(input("Select delivery time (1-5): ")) - 1
            if 0 <= delivery_choice < len(delivery_options):
                product_info['delivery_time'] = delivery_options[delivery_choice]
                break
            else:
                print("Please select a valid option (1-5)")
        except ValueError:
            print("Please enter a valid number")
    
    return product_info

def display_script(script_data):
    """Display the generated sales script in a formatted way"""
    print("\n" + "="*80)
    print("📝 GENERATED SALES SCRIPT")
    print("="*80)
    
    # Customer profile summary
    print(f"\n👤 Customer: {script_data['customer_name']}")
    print(f"🎯 Archetype: {script_data['customer_archetype']}")
    print(f"💰 Budget: {script_data['budget_range']}")
    print(f"🎨 Style: {script_data['style_preferences']}")
    print(f"🎉 Occasion: {script_data['occasion']}")
    print(f"💬 Communication: {script_data['communication_style']}")
    
    print("\n" + "-"*80)
    
    # Script components
    print("\n🎭 SCRIPT COMPONENTS")
    print("-"*80)
    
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
    
    print("\n" + "-"*80)
    
    # Tips
    print("\n💡 KEY TIPS FOR THIS CUSTOMER")
    print("-"*80)
    print(f"🎯 Focus on: {script_data['archetype_focus']}")
    print(f"💎 Key value: {script_data['key_value_proposition']}")
    print(f"🗣️  Language: {script_data['communication_style']}")
    print(f"🤝 Relationship: {script_data['relationship_approach']}")
    
    print(f"\n📅 Generated on: {script_data['generation_date']}")
    print("="*80)

def main():
    """Main CLI function"""
    parser = argparse.ArgumentParser(
        description="Luxury Sales AI Agent - Generate personalized selling scripts",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py                    # Interactive mode
  python cli.py --customer data.json --product product.json  # Use JSON files
  python cli.py --output script.html  # Save as HTML file
        """
    )
    
    parser.add_argument(
        '--customer', 
        help='Path to customer data JSON file'
    )
    parser.add_argument(
        '--product', 
        help='Path to product data JSON file'
    )
    parser.add_argument(
        '--output', 
        help='Output HTML file path'
    )
    parser.add_argument(
        '--json', 
        action='store_true',
        help='Output script as JSON instead of formatted text'
    )
    
    args = parser.parse_args()
    
    # Print banner
    print_banner()
    
    try:
        # Check configuration
        config.Config.validate_config()
        print("✅ Configuration validated successfully")
        
        # Get customer and product data
        if args.customer and args.product:
            # Load from JSON files
            try:
                with open(args.customer, 'r') as f:
                    customer_data = json.load(f)
                with open(args.product, 'r') as f:
                    product_info = json.load(f)
                print("✅ Data loaded from JSON files")
            except Exception as e:
                print(f"❌ Error loading JSON files: {e}")
                sys.exit(1)
        else:
            # Interactive input
            customer_data = get_customer_input()
            product_info = get_product_input()
        
        # Generate script
        print("\n🤖 Generating personalized sales script...")
        agent = LuxurySalesAgent()
        script_data = agent.generate_sales_script(customer_data, product_info)
        
        # Display or save results
        if args.json:
            # Output as JSON
            print(json.dumps(script_data, indent=2))
        else:
            # Display formatted script
            display_script(script_data)
        
        # Save to HTML if requested
        if args.output:
            try:
                filepath = agent.save_script_to_file(script_data, args.output)
                print(f"\n💾 Script saved to: {filepath}")
            except Exception as e:
                print(f"❌ Error saving HTML file: {e}")
        
        # Ask if user wants to save to HTML
        if not args.output:
            save_choice = input("\n💾 Would you like to save this script as HTML? (y/n): ").strip().lower()
            if save_choice in ['y', 'yes']:
                try:
                    filepath = agent.save_script_to_file(script_data)
                    print(f"✅ Script saved to: {filepath}")
                except Exception as e:
                    print(f"❌ Error saving HTML file: {e}")
        
        print("\n🎉 Script generation completed successfully!")
        
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
