import os
import yaml
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
from openai import OpenAI
from jinja2 import Template
import config

class LuxurySalesAgent:
    """
    AI Agent for generating personalized luxury sales scripts
    """
    
    def __init__(self):
        """Initialize the Luxury Sales AI Agent"""
        config.Config.validate_config()
        self.client = OpenAI(api_key=config.Config.OPENAI_API_KEY)
        self.customer_profiles = self._load_customer_profiles()
        self.sales_prompts = self._load_sales_prompts()
        self.html_template = self._load_html_template()
        
    def _load_customer_profiles(self) -> Dict[str, Any]:
        """Load customer profile templates from YAML file"""
        try:
            with open(os.path.join(config.Config.PROFILES_DIR, 'customer_profiles.yaml'), 'r', encoding='utf-8') as file:
                return yaml.safe_load(file)
        except FileNotFoundError:
            raise FileNotFoundError("Customer profiles file not found. Please ensure profiles/customer_profiles.yaml exists.")
    
    def _load_sales_prompts(self) -> Dict[str, Any]:
        """Load sales script prompts from YAML file"""
        try:
            with open(os.path.join(config.Config.PROMPTS_DIR, 'sales_script_prompts.yaml'), 'r', encoding='utf-8') as file:
                return yaml.safe_load(file)
        except FileNotFoundError:
            raise FileNotFoundError("Sales prompts file not found. Please ensure prompts/sales_script_prompts.yaml exists.")
    
    def _load_html_template(self) -> str:
        """Load HTML template for script display"""
        try:
            with open(os.path.join(config.Config.TEMPLATES_DIR, 'sales_script_template.html'), 'r', encoding='utf-8') as file:
                return file.read()
        except FileNotFoundError:
            raise FileNotFoundError("HTML template not found. Please ensure templates/sales_script_template.html exists.")
    
    def analyze_customer_profile(self, customer_data: Dict[str, Any]) -> str:
        """
        Analyze customer data to determine the best archetype match
        
        Args:
            customer_data: Dictionary containing customer information
            
        Returns:
            String representing the best matching customer archetype
        """
        # Simple scoring system to match customer to archetype
        archetype_scores = {}
        
        for archetype, profile in self.customer_profiles['customer_archetypes'].items():
            score = 0
            
            # Budget matching
            if self._budget_matches(customer_data.get('budget_range', ''), profile['budget_range']):
                score += 3
            
            # Style preferences matching
            if 'style_preferences' in customer_data:
                for preference in customer_data['style_preferences']:
                    if any(pref.lower() in profile['characteristics'] for pref in [preference]):
                        score += 2
            
            # Brand preferences matching
            if 'preferred_brands' in customer_data:
                for brand in customer_data['preferred_brands']:
                    if brand in profile['preferred_brands']:
                        score += 2
            
            archetype_scores[archetype] = score
        
        # Return the archetype with highest score, default to classic_conservative
        best_match = max(archetype_scores, key=archetype_scores.get)
        return best_match if archetype_scores[best_match] > 0 else 'classic_conservative'
    
    def _budget_matches(self, customer_budget: str, archetype_budget: str) -> bool:
        """Check if customer budget matches archetype budget range"""
        try:
            # Extract numeric values from budget strings
            customer_num = self._extract_budget_number(customer_budget)
            archetype_num = self._extract_budget_number(archetype_budget)
            
            if customer_num and archetype_num:
                # Check if customer budget falls within archetype range
                if '+' in archetype_budget:  # e.g., "$10,000+"
                    return customer_num >= archetype_num
                elif '-' in archetype_budget:  # e.g., "$2,000 - $15,000"
                    parts = archetype_budget.split('-')
                    min_budget = self._extract_budget_number(parts[0])
                    max_budget = self._extract_budget_number(parts[1])
                    return min_budget <= customer_num <= max_budget
            
            return False
        except:
            return False
    
    def _extract_budget_number(self, budget_str: str) -> Optional[float]:
        """Extract numeric value from budget string"""
        try:
            # Remove currency symbols and commas, extract first number
            import re
            numbers = re.findall(r'[\d,]+', budget_str.replace('$', '').replace(',', ''))
            if numbers:
                return float(numbers[0])
        except:
            pass
        return None
    
    def generate_sales_script(self, customer_data: Dict[str, Any], product_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a personalized sales script for a customer
        
        Args:
            customer_data: Dictionary containing customer information
            product_info: Dictionary containing product information
            
        Returns:
            Dictionary containing the generated sales script components
        """
        # Determine customer archetype
        archetype = self.analyze_customer_profile(customer_data)
        archetype_profile = self.customer_profiles['customer_archetypes'][archetype]
        
        # Prepare the prompt for OpenAI
        system_prompt = self._build_system_prompt(archetype_profile, customer_data)
        user_prompt = self._build_user_prompt(customer_data, product_info, archetype_profile)
        
        try:
            # Generate script using OpenAI
            response = self.client.chat.completions.create(
                model=config.Config.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=config.Config.OPENAI_TEMPERATURE,
                max_tokens=config.Config.OPENAI_MAX_TOKENS
            )
            
            # Parse the response
            script_content = response.choices[0].message.content
            script_components = self._parse_script_response(script_content)
            
            # Add metadata
            script_components.update({
                'customer_name': customer_data.get('name', 'Customer'),
                'customer_archetype': archetype_profile['name'],
                'budget_range': customer_data.get('budget_range', 'Not specified'),
                'style_preferences': ', '.join(customer_data.get('style_preferences', [])),
                'occasion': customer_data.get('occasion', 'Not specified'),
                'communication_style': archetype_profile['communication_style'],
                'archetype_focus': self._get_archetype_focus(archetype),
                'key_value_proposition': self._get_key_value_proposition(archetype),
                'relationship_approach': self._get_relationship_approach(archetype),
                'generation_date': datetime.now().strftime("%B %d, %Y at %I:%M %p")
            })
            
            return script_components
            
        except Exception as e:
            raise Exception(f"Error generating sales script: {str(e)}")
    
    def _build_system_prompt(self, archetype_profile: Dict[str, Any], customer_data: Dict[str, Any]) -> str:
        """Build the system prompt for OpenAI"""
        base_prompt = self.sales_prompts['system_prompts']['base_system']
        archetype_prompt = self.sales_prompts['system_prompts'].get(archetype_profile['name'].lower().replace(' ', '_'), '')
        
        return f"{base_prompt}\n\n{archetype_prompt}"
    
    def _build_user_prompt(self, customer_data: Dict[str, Any], product_info: Dict[str, Any], archetype_profile: Dict[str, Any]) -> str:
        """Build the user prompt for OpenAI"""
        prompt = f"""
        Please generate a personalized luxury sales script for the following customer and product:
        
        Customer Information:
        - Name: {customer_data.get('name', 'Customer')}
        - Archetype: {archetype_profile['name']}
        - Budget Range: {customer_data.get('budget_range', 'Not specified')}
        - Style Preferences: {', '.join(customer_data.get('style_preferences', []))}
        - Occasion: {customer_data.get('occasion', 'Not specified')}
        - Communication Style: {archetype_profile['communication_style']}
        
        Product Information:
        - Name: {product_info.get('name', 'Product')}
        - Brand: {product_info.get('brand', 'Brand')}
        - Category: {product_info.get('category', 'Category')}
        - Key Features: {', '.join(product_info.get('key_features', []))}
        - Price: {product_info.get('price', 'Not specified')}
        
        Please generate the following script components:
        1. Opening Greeting
        2. Product Introduction
        3. Feature Highlighting
        4. Lifestyle Connection
        5. Closing Encouragement
        
        Each component should be personalized to this customer's archetype and preferences.
        Use sophisticated, luxury-appropriate language that matches their communication style.
        """
        
        return prompt
    
    def _parse_script_response(self, script_content: str) -> Dict[str, str]:
        """Parse the OpenAI response into script components"""
        # Simple parsing - look for section headers and extract content
        components = {}
        
        # Default template values
        default_components = {
            'opening_greeting': 'Welcome! I\'m excited to show you something special today.',
            'product_introduction': 'This piece is absolutely stunning and perfect for you.',
            'feature_highlighting': 'The craftsmanship and attention to detail are exceptional.',
            'lifestyle_connection': 'Imagine how this will enhance your lifestyle and confidence.',
            'closing_encouragement': 'This piece was made for someone with your discerning taste.'
        }
        
        # Try to extract sections from the response
        lines = script_content.split('\n')
        current_section = None
        current_content = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check for section headers
            if any(keyword in line.lower() for keyword in ['opening', 'greeting', 'introduction', 'highlighting', 'connection', 'closing', 'encouragement']):
                # Save previous section
                if current_section and current_content:
                    components[current_section] = '\n'.join(current_content).strip()
                
                # Start new section
                if 'opening' in line.lower() or 'greeting' in line.lower():
                    current_section = 'opening_greeting'
                elif 'introduction' in line.lower():
                    current_section = 'product_introduction'
                elif 'highlighting' in line.lower():
                    current_section = 'feature_highlighting'
                elif 'connection' in line.lower():
                    current_section = 'lifestyle_connection'
                elif 'closing' in line.lower() or 'encouragement' in line.lower():
                    current_section = 'closing_encouragement'
                else:
                    current_section = None
                
                current_content = []
            elif current_section:
                current_content.append(line)
        
        # Save last section
        if current_section and current_content:
            components[current_section] = '\n'.join(current_content).strip()
        
        # Fill in missing components with defaults
        for key, default_value in default_components.items():
            if key not in components:
                components[key] = default_value
        
        return components
    
    def _get_archetype_focus(self, archetype: str) -> str:
        """Get the focus area for a specific archetype"""
        focus_map = {
            'luxury_enthusiast': 'exclusivity and investment value',
            'fashion_forward': 'current trends and innovation',
            'classic_conservative': 'timeless quality and heritage',
            'aspirational_luxury': 'building confidence and luxury foundation'
        }
        return focus_map.get(archetype, 'quality and value')
    
    def _get_key_value_proposition(self, archetype: str) -> str:
        """Get the key value proposition for a specific archetype"""
        value_map = {
            'luxury_enthusiast': 'exclusivity and rarity',
            'fashion_forward': 'trendsetting and brand recognition',
            'classic_conservative': 'enduring quality and sophistication',
            'aspirational_luxury': 'accessible luxury and confidence building'
        }
        return value_map.get(archetype, 'quality and craftsmanship')
    
    def _get_relationship_approach(self, archetype: str) -> str:
        """Get the relationship approach for a specific archetype"""
        approach_map = {
            'luxury_enthusiast': 'long-term partnership and exclusive access',
            'fashion_forward': 'trend guidance and style partnership',
            'classic_conservative': 'trusted advisor relationship',
            'aspirational_luxury': 'supportive mentorship and education'
        }
        return approach_map.get(archetype, 'trusted partnership')
    
    def generate_html_script(self, script_data: Dict[str, Any]) -> str:
        """
        Generate HTML version of the sales script
        
        Args:
            script_data: Dictionary containing script components and metadata
            
        Returns:
            HTML string of the formatted sales script
        """
        template = Template(self.html_template)
        return template.render(**script_data)
    
    def save_script_to_file(self, script_data: Dict[str, Any], filename: str = None) -> str:
        """
        Save the generated script to an HTML file
        
        Args:
            script_data: Dictionary containing script components and metadata
            filename: Optional filename, defaults to customer name + timestamp
            
        Returns:
            Path to the saved file
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            customer_name = script_data.get('customer_name', 'customer').replace(' ', '_')
            filename = f"sales_script_{customer_name}_{timestamp}.html"
        
        html_content = self.generate_html_script(script_data)
        
        # Ensure output directory exists
        os.makedirs('output', exist_ok=True)
        filepath = os.path.join('output', filename)
        
        with open(filepath, 'w', encoding='utf-8') as file:
            file.write(html_content)
        
        return filepath
