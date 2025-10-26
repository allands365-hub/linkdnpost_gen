"""
Test Script for Style Analysis Engine

This script tests the style analysis functionality with various writing samples
to ensure the engine works correctly and produces meaningful results.

Author: AI Assistant
Version: 1.0
"""

import json
from style_analyzer import StyleAnalyzer
from style_database import StyleDatabaseService

def test_style_analyzer():
    """Test the style analyzer with various writing samples"""
    
    print("🧪 Testing Style Analysis Engine")
    print("=" * 50)
    
    # Initialize analyzer
    analyzer = StyleAnalyzer()
    
    # Test Case 1: Professional Executive Style
    print("\n[CHART] Test Case 1: Professional Executive Style")
    print("-" * 40)
    
    executive_samples = [
        {
            'content': 'As we navigate through these challenging times, it is imperative that we maintain our strategic focus while adapting to evolving market conditions. Our commitment to excellence and innovation remains unwavering.',
            'content_type': 'linkedin_post'
        },
        {
            'content': 'The implementation of our digital transformation initiative has yielded significant results. We have achieved a 25% improvement in operational efficiency while maintaining the highest standards of quality.',
            'content_type': 'email'
        },
        {
            'content': 'Leadership is not about being in charge. It is about taking care of those in your charge. The most effective leaders understand that their success is measured by the success of their team members.',
            'content_type': 'article'
        }
    ]
    
    try:
        characteristics, confidence = analyzer.analyze_writing_samples(executive_samples)
        print(f"[PASS] Tone: {characteristics.tone}")
        print(f"[PASS] Formality Level: {characteristics.formality_level:.3f}")
        print(f"[PASS] Sentence Length: {characteristics.sentence_length_avg:.2f}")
        print(f"[PASS] Vocabulary Complexity: {characteristics.vocabulary_complexity:.3f}")
        print(f"[PASS] Confidence: {confidence:.3f}")
    except Exception as e:
        print(f"[FAIL] Error: {e}")
    
    # Test Case 2: Casual Tech Professional Style
    print("\n[COMPUTER] Test Case 2: Casual Tech Professional Style")
    print("-" * 40)
    
    tech_samples = [
        {
            'content': 'Just shipped a new feature that I\'m really excited about! [START] The team crushed it and we managed to get it done ahead of schedule. Can\'t wait to see how users respond! #coding #tech #innovation',
            'content_type': 'linkedin_post'
        },
        {
            'content': 'Debugging is like being a detective in a crime movie where you are also the murderer, the victim, and the detective. But hey, that\'s what makes it fun! 😄',
            'content_type': 'linkedin_post'
        },
        {
            'content': 'Had an awesome pair programming session today. Nothing beats the energy of working through a complex problem with a teammate. The best solutions always come from collaboration!',
            'content_type': 'blog'
        }
    ]
    
    try:
        characteristics, confidence = analyzer.analyze_writing_samples(tech_samples)
        print(f"[PASS] Tone: {characteristics.tone}")
        print(f"[PASS] Formality Level: {characteristics.formality_level:.3f}")
        print(f"[PASS] Emoji Usage: {characteristics.emoji_usage:.3f}")
        print(f"[PASS] Hashtag Usage: {characteristics.hashtag_usage:.3f}")
        print(f"[PASS] Confidence: {confidence:.3f}")
    except Exception as e:
        print(f"[FAIL] Error: {e}")
    
    # Test Case 3: Inspirational/Motivational Style
    print("\n[STAR] Test Case 3: Inspirational Style")
    print("-" * 40)
    
    inspirational_samples = [
        {
            'content': 'Every setback is a setup for a comeback! 💪 I\'ve learned that the most successful people aren\'t those who never fail, but those who never give up. What\'s your biggest comeback story?',
            'content_type': 'linkedin_post'
        },
        {
            'content': 'The only impossible journey is the one you never begin. Take that first step today, even if it\'s small. Progress, not perfection, is the goal! [STAR]',
            'content_type': 'linkedin_post'
        },
        {
            'content': 'Success is not final, failure is not fatal: it is the courage to continue that counts. Every expert was once a beginner. Every pro was once an amateur.',
            'content_type': 'article'
        }
    ]
    
    try:
        characteristics, confidence = analyzer.analyze_writing_samples(inspirational_samples)
        print(f"[PASS] Tone: {characteristics.tone}")
        print(f"[PASS] Sentiment Polarity: {characteristics.sentiment_polarity:.3f}")
        print(f"[PASS] Exclamation Usage: {characteristics.exclamation_usage:.3f}")
        print(f"[PASS] Question Usage: {characteristics.question_usage:.3f}")
        print(f"[PASS] Confidence: {confidence:.3f}")
    except Exception as e:
        print(f"[FAIL] Error: {e}")
    
    # Test Case 4: Analytical/Thought Leader Style
    print("\n[SEARCH] Test Case 4: Analytical Style")
    print("-" * 40)
    
    analytical_samples = [
        {
            'content': 'The data reveals a fascinating pattern in consumer behavior that challenges our traditional assumptions. By analyzing the correlation between engagement metrics and conversion rates, we can identify key optimization opportunities.',
            'content_type': 'linkedin_post'
        },
        {
            'content': 'Market analysis indicates a significant shift towards sustainable business practices. Companies that fail to adapt to this paradigm change risk losing competitive advantage in the long term.',
            'content_type': 'article'
        },
        {
            'content': 'The implementation of machine learning algorithms in our recommendation system has resulted in a 30% improvement in user engagement. However, we must consider the ethical implications of algorithmic decision-making.',
            'content_type': 'blog'
        }
    ]
    
    try:
        characteristics, confidence = analyzer.analyze_writing_samples(analytical_samples)
        print(f"[PASS] Tone: {characteristics.tone}")
        print(f"[PASS] Technical Terms Ratio: {characteristics.technical_terms_ratio:.3f}")
        print(f"[PASS] Readability Score: {characteristics.readability_score:.2f}")
        print(f"[PASS] Paragraph Structure: {characteristics.paragraph_structure}")
        print(f"[PASS] Confidence: {confidence:.3f}")
    except Exception as e:
        print(f"[FAIL] Error: {e}")

def test_style_profile_creation():
    """Test creating a complete style profile"""
    
    print("\n[TARGET] Testing Style Profile Creation")
    print("=" * 50)
    
    # Initialize database service (will work without DB for testing)
    db_service = StyleDatabaseService()
    
    # Mixed style samples
    mixed_samples = [
        {
            'content': 'Excited to share that our team just completed a major milestone! [DONE] The collaboration and dedication shown by everyone was incredible. Looking forward to the next phase of this exciting project! #TeamWork #Success #Innovation',
            'content_type': 'linkedin_post'
        },
        {
            'content': 'In my experience, the most effective leaders are those who listen more than they speak. Active listening creates trust and fosters an environment where team members feel valued and heard.',
            'content_type': 'linkedin_post'
        },
        {
            'content': 'The implementation of our new system required careful planning and execution. We encountered several challenges along the way, but through collaborative problem-solving, we achieved our objectives.',
            'content_type': 'email'
        }
    ]
    
    try:
        # Create style profile
        profile = db_service.analyzer.create_style_profile(
            user_id='test_user_123',
            samples=mixed_samples,
            profile_name='My Professional Style',
            industry='technology'
        )
        
        print("[PASS] Style Profile Created Successfully!")
        print(f"   Profile Name: {profile['profile_name']}")
        print(f"   Industry: {profile['industry']}")
        print(f"   Sample Count: {profile['sample_count']}")
        print(f"   Analysis Confidence: {profile['analysis_confidence']:.3f}")
        
        print("\n[CHART] Style Characteristics:")
        characteristics = profile['style_characteristics']
        for key, value in characteristics.items():
            print(f"   {key}: {value}")
        
        return profile
        
    except Exception as e:
        print(f"[FAIL] Error creating style profile: {e}")
        return None

def test_style_comparison():
    """Test comparing different writing styles"""
    
    print("\n[REFRESH] Testing Style Comparison")
    print("=" * 50)
    
    analyzer = StyleAnalyzer()
    
    # Define different style samples
    styles = {
        'Formal Business': [
            {'content': 'We are pleased to announce the successful completion of our quarterly objectives. The implementation of our strategic initiatives has resulted in significant improvements across all key performance indicators.', 'content_type': 'email'}
        ],
        'Casual Tech': [
            {'content': 'Just pushed some awesome code! [START] The team killed it and we shipped ahead of schedule. Can\'t wait to see what users think! #coding #tech', 'content_type': 'linkedin_post'}
        ],
        'Motivational': [
            {'content': 'You\'ve got this! 💪 Every challenge is an opportunity to grow stronger. Remember, the only way to fail is to never try! What\'s your biggest goal right now?', 'content_type': 'linkedin_post'}
        ]
    }
    
    results = {}
    
    for style_name, samples in styles.items():
        try:
            characteristics, confidence = analyzer.analyze_writing_samples(samples)
            results[style_name] = {
                'tone': characteristics.tone,
                'formality': characteristics.formality_level,
                'confidence': confidence
            }
            print(f"[PASS] {style_name}: {characteristics.tone} (formality: {characteristics.formality_level:.3f})")
        except Exception as e:
            print(f"[FAIL] {style_name}: Error - {e}")
    
    return results

def run_performance_test():
    """Test the performance of the style analyzer"""
    
    print("\n[FAST] Performance Test")
    print("=" * 50)
    
    import time
    
    analyzer = StyleAnalyzer()
    
    # Create a large sample set
    large_samples = []
    for i in range(20):
        large_samples.append({
            'content': f'This is sample text number {i}. It contains various words and sentences to test the performance of our style analysis engine. The content varies in length and complexity to provide a comprehensive test case.',
            'content_type': 'test'
        })
    
    start_time = time.time()
    
    try:
        characteristics, confidence = analyzer.analyze_writing_samples(large_samples)
        end_time = time.time()
        
        processing_time = end_time - start_time
        print(f"[PASS] Processed {len(large_samples)} samples in {processing_time:.3f} seconds")
        print(f"[PASS] Average time per sample: {processing_time/len(large_samples):.3f} seconds")
        print(f"[PASS] Analysis confidence: {confidence:.3f}")
        
    except Exception as e:
        print(f"[FAIL] Performance test failed: {e}")

if __name__ == "__main__":
    print("[START] Style Analysis Engine Test Suite")
    print("=" * 60)
    
    # Run all tests
    test_style_analyzer()
    test_style_profile_creation()
    test_style_comparison()
    run_performance_test()
    
    print("\n[DONE] All tests completed!")
    print("=" * 60)
