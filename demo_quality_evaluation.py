#!/usr/bin/env python3
"""
Demo script for the Quality Evaluation System
"""

import asyncio
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from services.quality_evaluation_service import QualityEvaluationService

async def demo_quality_evaluation():
    """Demonstrate the quality evaluation system"""
    
    print("🎯 Quality Evaluation System Demo")
    print("=" * 50)
    
    # Initialize the quality evaluation service
    quality_service = QualityEvaluationService()
    
    # Sample sales script
    sample_script = """
    As our most valued VIP client, I'm delighted to share an exclusive opportunity that speaks to your discerning taste.
    
    This limited edition handbag represents the pinnacle of luxury design, crafted with the same attention to detail that has defined our brand for generations. What sets this piece apart is not just its beauty, but the story it tells - a narrative of excellence that resonates with clients who understand true luxury.
    
    For someone who values both tradition and innovation, this handbag offers the perfect balance of timeless elegance and contemporary sophistication. The exclusive materials and craftsmanship ensure that this piece will become a cherished part of your collection.
    
    I'd love to arrange a private viewing where you can experience this piece in person, perhaps over a glass of champagne in our VIP suite.
    """
    
    print(f"📝 Sample Script Length: {len(sample_script)} characters")
    print(f"🤖 Available AI Models: {len(quality_service.available_models)} models")
    print(f"📊 Quality Weights: {quality_service.quality_weights}")
    print()
    
    print("🔍 Running Comprehensive Quality Analysis...")
    print("(This may take 1-2 minutes with real AI models)")
    print()
    
    try:
        # Run comprehensive quality analysis
        quality_report = await quality_service.comprehensive_quality_analysis(
            script_content=sample_script,
            customer_context={
                "name": "Sarah Johnson",
                "segment": "vvip",
                "loyalty_tier": "VIP",
                "annual_spend": 75000,
                "preferences": ["handbags", "exclusive pieces", "heritage items"]
            },
            product_context={
                "category": "handbag",
                "type": "limited_edition",
                "price_range": "premium",
                "materials": ["premium leather", "exclusive hardware"]
            }
        )
        
        print("✅ Quality Analysis Complete!")
        print()
        
        # Display results
        print("📊 QUALITY REPORT")
        print("-" * 30)
        print(f"Overall Quality Score: {quality_report['overall_quality_score']:.3f}/1.0")
        print(f"Quality Classification: {quality_report['quality_classification']}")
        print()
        
        print("🎯 DIMENSION SCORES")
        print("-" * 30)
        for dimension, score in quality_report['dimension_scores'].items():
            print(f"{dimension.replace('_', ' ').title()}: {score:.3f}/1.0")
        print()
        
        print("💡 QUALITY INSIGHTS")
        print("-" * 30)
        for insight in quality_report['quality_insights']:
            print(f"• {insight}")
        print()
        
        if quality_report['recommendations']:
            print("🔧 IMPROVEMENT RECOMMENDATIONS")
            print("-" * 30)
            for rec in quality_report['recommendations']:
                print(f"• {rec['dimension'].replace('_', ' ').title()}: {rec['priority']} priority")
                if 'suggestions' in rec:
                    for suggestion in rec['suggestions'][:2]:  # Show first 2 suggestions
                        print(f"  - {suggestion}")
        print()
        
        # Show performance dashboard
        print("📈 PERFORMANCE DASHBOARD")
        print("-" * 30)
        dashboard = await quality_service.get_quality_dashboard()
        
        print(f"Total Scripts Evaluated: {dashboard['overall_quality_metrics']['total_scripts']}")
        print(f"Average Quality Score: {dashboard['overall_quality_metrics']['average_quality_score']:.3f}")
        print(f"Quality Distribution: {dashboard['overall_quality_metrics']['quality_distribution']}")
        
        if dashboard['quality_insights']['improvement_opportunities']:
            print("\n🚨 IMPROVEMENT OPPORTUNITIES:")
            for opportunity in dashboard['quality_insights']['improvement_opportunities']:
                print(f"• {opportunity}")
        
    except Exception as e:
        print(f"❌ Quality analysis failed: {e}")
        print("This might be due to Ollama not running or models not available.")
        print("The service will fall back to basic quality assessment.")

def demo_simple_quality():
    """Demo with simple quality assessment (no AI models required)"""
    
    print("🎯 Simple Quality Assessment Demo")
    print("=" * 50)
    
    # Sample scripts with different quality levels
    scripts = [
        {
            "content": "Buy this bag. It's good.",
            "expected_quality": "low"
        },
        {
            "content": "This luxury handbag offers exceptional craftsmanship and timeless design, perfect for the discerning client who appreciates both heritage and innovation.",
            "expected_quality": "high"
        },
        {
            "content": "As our valued customer, we're excited to introduce this exclusive piece that embodies our commitment to luxury and excellence.",
            "expected_quality": "medium"
        }
    ]
    
    for i, script_info in enumerate(scripts, 1):
        content = script_info["content"]
        expected = script_info["expected_quality"]
        
        # Simple quality scoring
        length_score = min(len(content) / 100, 1.0)
        word_count = len(content.split())
        word_score = min(word_count / 10, 1.0)
        quality_score = (length_score + word_score) / 2
        
        quality_class = classify_quality_level(quality_score)
        
        print(f"\n📝 Script {i}:")
        print(f"Content: {content[:50]}...")
        print(f"Length: {len(content)} characters, {word_count} words")
        print(f"Quality Score: {quality_score:.3f}/1.0")
        print(f"Classification: {quality_class}")
        print(f"Expected: {expected}")

def classify_quality_level(score: float) -> str:
    """Classify script quality level"""
    if score >= 0.9:
        return "EXCELLENT - Premium quality, ready for high-value customers"
    elif score >= 0.8:
        return "GOOD - High quality, suitable for most customers"
    elif score >= 0.7:
        return "ACCEPTABLE - Good quality, may need minor improvements"
    elif score >= 0.6:
        return "NEEDS_IMPROVEMENT - Moderate quality, requires enhancements"
    else:
        return "POOR - Low quality, needs significant revision"

if __name__ == "__main__":
    print("🚀 Starting Quality Evaluation Demo...")
    print()
    
    # Run simple demo first
    demo_simple_quality()
    
    print("\n" + "=" * 60)
    print()
    
    # Run AI-powered demo
    try:
        asyncio.run(demo_quality_evaluation())
    except KeyboardInterrupt:
        print("\n⏹️ Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        print("Running simple demo instead...")
        demo_simple_quality()
    
    print("\n🎉 Demo complete!")
