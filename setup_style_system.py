"""
Setup Script for Style Analysis System

This script helps set up the style analysis system by:
1. Installing required dependencies
2. Checking database connection
3. Applying database schema
4. Testing the system

Author: AI Assistant
Version: 1.0
"""

import subprocess
import sys
import os
from pathlib import Path

def install_dependencies():
    """Install required Python dependencies"""
    print("📦 Installing Python dependencies...")
    
    try:
        # Install additional dependencies for style analysis
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", 
            "nltk==3.8.1", "textstat==0.7.3", "spacy==3.7.2"
        ])
        print("[PASS] Python dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[FAIL] Failed to install Python dependencies: {e}")
        return False

def download_nltk_data():
    """Download required NLTK data"""
    print("📚 Downloading NLTK data...")
    
    try:
        import nltk
        
        # Download required NLTK data
        nltk_data = [
            'punkt',
            'vader_lexicon', 
            'stopwords',
            'averaged_perceptron_tagger'
        ]
        
        for data in nltk_data:
            try:
                nltk.download(data, quiet=True)
                print(f"[PASS] Downloaded {data}")
            except Exception as e:
                print(f"[WARN]  Warning: Could not download {data}: {e}")
        
        print("[PASS] NLTK data download completed")
        return True
    except ImportError:
        print("[FAIL] NLTK not available, skipping data download")
        return False

def check_spacy_model():
    """Check if spaCy model is available"""
    print("[SEARCH] Checking spaCy model...")
    
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        print("[PASS] spaCy model 'en_core_web_sm' is available")
        return True
    except OSError:
        print("[WARN]  spaCy model 'en_core_web_sm' not found")
        print("   To install: python -m spacy download en_core_web_sm")
        return False
    except ImportError:
        print("[FAIL] spaCy not available")
        return False

def check_database_connection():
    """Check database connection"""
    print("🗄️  Checking database connection...")
    
    try:
        import config
        from supabase import create_client
        
        if not config.SUPABASE_URL or not config.SUPABASE_ANON_KEY:
            print("[FAIL] Supabase credentials not found in config.py")
            print("   Please set SUPABASE_URL and SUPABASE_ANON_KEY")
            return False
        
        # Test connection
        supabase = create_client(
            supabase_url=config.SUPABASE_URL,
            supabase_key=config.SUPABASE_ANON_KEY
        )
        
        # Try a simple query
        result = supabase.table("linkedin_posts").select("id").limit(1).execute()
        print("[PASS] Database connection successful")
        return True
        
    except Exception as e:
        print(f"[FAIL] Database connection failed: {e}")
        print("   Please check your Supabase credentials and ensure the database is accessible")
        return False

def check_database_schema():
    """Check if style analysis schema is applied"""
    print("[SEARCH] Checking database schema...")
    
    try:
        import config
        from supabase import create_client
        
        supabase = create_client(
            supabase_url=config.SUPABASE_URL,
            supabase_key=config.SUPABASE_ANON_KEY
        )
        
        # Check if style tables exist
        tables_to_check = [
            "user_style_profiles",
            "writing_samples", 
            "style_analysis_results",
            "style_templates"
        ]
        
        missing_tables = []
        for table in tables_to_check:
            try:
                result = supabase.table(table).select("id").limit(1).execute()
                print(f"[PASS] Table '{table}' exists")
            except Exception:
                missing_tables.append(table)
                print(f"[FAIL] Table '{table}' not found")
        
        if missing_tables:
            print(f"\n[WARN]  Missing tables: {', '.join(missing_tables)}")
            print("   Please run the style_analysis_schema.sql in your Supabase SQL editor")
            return False
        else:
            print("[PASS] All required tables exist")
            return True
            
    except Exception as e:
        print(f"[FAIL] Schema check failed: {e}")
        return False

def test_style_analyzer():
    """Test the style analyzer"""
    print("🧪 Testing style analyzer...")
    
    try:
        from style_analyzer import StyleAnalyzer
        
        analyzer = StyleAnalyzer()
        
        # Test with sample data
        samples = [
            {
                'content': 'This is a test sample for style analysis. It should work correctly.',
                'content_type': 'test'
            }
        ]
        
        characteristics, confidence = analyzer.analyze_writing_samples(samples)
        print(f"[PASS] Style analyzer working - Tone: {characteristics.tone}, Confidence: {confidence:.3f}")
        return True
        
    except Exception as e:
        print(f"[FAIL] Style analyzer test failed: {e}")
        return False

def test_database_service():
    """Test the database service"""
    print("🗄️  Testing database service...")
    
    try:
        from style_database import StyleDatabaseService
        
        db_service = StyleDatabaseService()
        
        if not db_service.supabase:
            print("[FAIL] Database service not connected")
            return False
        
        # Test getting templates (should work even if empty)
        templates = db_service.get_style_templates()
        print(f"[PASS] Database service working - Found {len(templates)} templates")
        return True
        
    except Exception as e:
        print(f"[FAIL] Database service test failed: {e}")
        return False

def print_setup_instructions():
    """Print setup instructions"""
    print("\n" + "="*60)
    print("📋 SETUP INSTRUCTIONS")
    print("="*60)
    print()
    print("1. Database Schema:")
    print("   - Open your Supabase dashboard")
    print("   - Go to SQL Editor")
    print("   - Run the content of 'style_analysis_schema.sql'")
    print("   - This will create all required tables")
    print()
    print("2. Environment Variables:")
    print("   - Make sure your .env file has:")
    print("     SUPABASE_URL=your_supabase_url")
    print("     SUPABASE_ANON_KEY=your_supabase_anon_key")
    print("     GROQ_API_KEY=your_groq_api_key")
    print()
    print("3. Optional - spaCy Model:")
    print("   - For better analysis: python -m spacy download en_core_web_sm")
    print()
    print("4. Test the System:")
    print("   - Run: python test_api_endpoints.py")
    print("   - Or start the server: python main.py")
    print()

def main():
    """Main setup function"""
    print("[START] Style Analysis System Setup")
    print("="*60)
    print()
    
    # Track setup results
    results = {}
    
    # Install dependencies
    results['dependencies'] = install_dependencies()
    print()
    
    # Download NLTK data
    results['nltk_data'] = download_nltk_data()
    print()
    
    # Check spaCy model
    results['spacy_model'] = check_spacy_model()
    print()
    
    # Check database connection
    results['database'] = check_database_connection()
    print()
    
    # Check database schema
    results['schema'] = check_database_schema()
    print()
    
    # Test components
    results['analyzer'] = test_style_analyzer()
    print()
    
    results['db_service'] = test_database_service()
    print()
    
    # Summary
    print("[CHART] Setup Summary")
    print("-" * 30)
    for component, success in results.items():
        status = "[PASS]" if success else "[FAIL]"
        print(f"{status} {component.replace('_', ' ').title()}")
    
    # Overall status
    all_success = all(results.values())
    if all_success:
        print("\n[DONE] Setup completed successfully!")
        print("   You can now run: python main.py")
    else:
        print("\n[WARN]  Setup completed with some issues")
        print_setup_instructions()
    
    return all_success

if __name__ == "__main__":
    main()
