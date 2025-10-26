"""
Debug Script for Supabase Connection Issues

This script helps diagnose why Supabase connection is failing.

Author: AI Assistant
Version: 1.0
"""

import os
import sys
from dotenv import load_dotenv

def check_env_file():
    """Check if .env file exists and is readable"""
    print("[SEARCH] Checking .env file...")
    
    env_file = ".env"
    if not os.path.exists(env_file):
        print(f"[FAIL] .env file not found in current directory: {os.getcwd()}")
        return False
    
    print(f"[PASS] .env file found: {os.path.abspath(env_file)}")
    
    # Check file permissions
    if not os.access(env_file, os.R_OK):
        print(f"[FAIL] .env file is not readable")
        return False
    
    print("[PASS] .env file is readable")
    return True

def check_env_variables():
    """Check if environment variables are loaded correctly"""
    print("\n[SEARCH] Checking environment variables...")
    
    # Load .env file
    load_dotenv()
    
    # Check each variable
    variables = {
        "SUPABASE_URL": os.getenv("SUPABASE_URL"),
        "SUPABASE_ANON_KEY": os.getenv("SUPABASE_ANON_KEY"),
        "SUPABASE_SERVICE_ROLE_KEY": os.getenv("SUPABASE_SERVICE_ROLE_KEY"),
        "GROQ_API_KEY": os.getenv("GROQ_API_KEY")
    }
    
    all_present = True
    for var_name, var_value in variables.items():
        if var_value:
            # Mask the key for security
            if "KEY" in var_name:
                masked_value = var_value[:8] + "..." + var_value[-4:] if len(var_value) > 12 else "***"
                print(f"[PASS] {var_name}: {masked_value}")
            else:
                print(f"[PASS] {var_name}: {var_value}")
        else:
            print(f"[FAIL] {var_name}: Not set or empty")
            all_present = False
    
    return all_present

def check_config_import():
    """Check if config.py can import the variables"""
    print("\n[SEARCH] Checking config.py import...")
    
    try:
        import config
        print("[PASS] config.py imported successfully")
        
        # Check each variable from config
        config_vars = {
            "SUPABASE_URL": config.SUPABASE_URL,
            "SUPABASE_ANON_KEY": config.SUPABASE_ANON_KEY,
            "SUPABASE_SERVICE_ROLE_KEY": config.SUPABASE_SERVICE_ROLE_KEY,
            "GROQ_API_KEY": config.GROQ_API_KEY
        }
        
        all_present = True
        for var_name, var_value in config_vars.items():
            if var_value:
                if "KEY" in var_name:
                    masked_value = var_value[:8] + "..." + var_value[-4:] if len(var_value) > 12 else "***"
                    print(f"[PASS] config.{var_name}: {masked_value}")
                else:
                    print(f"[PASS] config.{var_name}: {var_value}")
            else:
                print(f"[FAIL] config.{var_name}: None or empty")
                all_present = False
        
        return all_present
        
    except Exception as e:
        print(f"[FAIL] Error importing config.py: {e}")
        return False

def test_supabase_connection():
    """Test actual Supabase connection"""
    print("\n[SEARCH] Testing Supabase connection...")
    
    try:
        from supabase import create_client
        
        # Get credentials from config
        import config
        
        if not config.SUPABASE_URL or not config.SUPABASE_ANON_KEY:
            print("[FAIL] Supabase credentials not available in config")
            return False
        
        print(f"[PASS] Supabase URL: {config.SUPABASE_URL}")
        print(f"[PASS] Anon Key: {config.SUPABASE_ANON_KEY[:8]}...{config.SUPABASE_ANON_KEY[-4:]}")
        
        # Try to create client
        print("[REFRESH] Creating Supabase client...")
        supabase = create_client(
            supabase_url=config.SUPABASE_URL,
            supabase_key=config.SUPABASE_ANON_KEY
        )
        print("[PASS] Supabase client created successfully")
        
        # Try a simple query
        print("[REFRESH] Testing database connection...")
        result = supabase.table("linkedin_posts").select("id").limit(1).execute()
        print("[PASS] Database connection successful")
        print(f"[PASS] Query returned {len(result.data)} rows")
        
        return True
        
    except ImportError as e:
        print(f"[FAIL] Supabase library not installed: {e}")
        print("   Run: pip install supabase")
        return False
    except Exception as e:
        print(f"[FAIL] Supabase connection failed: {e}")
        print(f"   Error type: {type(e).__name__}")
        return False

def check_supabase_url_format():
    """Check if Supabase URL format is correct"""
    print("\n[SEARCH] Checking Supabase URL format...")
    
    try:
        import config
        
        if not config.SUPABASE_URL:
            print("[FAIL] SUPABASE_URL is not set")
            return False
        
        url = config.SUPABASE_URL
        
        # Check if it's a valid URL
        if not url.startswith("https://"):
            print(f"[FAIL] SUPABASE_URL should start with 'https://': {url}")
            return False
        
        # Check if it contains supabase.co
        if "supabase.co" not in url:
            print(f"[FAIL] SUPABASE_URL should contain 'supabase.co': {url}")
            return False
        
        # Check if it has the correct format
        if not url.endswith(".supabase.co"):
            print(f"[FAIL] SUPABASE_URL should end with '.supabase.co': {url}")
            return False
        
        print(f"[PASS] SUPABASE_URL format looks correct: {url}")
        return True
        
    except Exception as e:
        print(f"[FAIL] Error checking URL format: {e}")
        return False

def check_anon_key_format():
    """Check if Supabase anon key format is correct"""
    print("\n[SEARCH] Checking Supabase anon key format...")
    
    try:
        import config
        
        if not config.SUPABASE_ANON_KEY:
            print("[FAIL] SUPABASE_ANON_KEY is not set")
            return False
        
        key = config.SUPABASE_ANON_KEY
        
        # Check if it's a JWT token (should start with 'eyJ')
        if not key.startswith("eyJ"):
            print(f"[FAIL] SUPABASE_ANON_KEY should be a JWT token starting with 'eyJ': {key[:10]}...")
            return False
        
        # Check minimum length (JWT tokens are usually long)
        if len(key) < 100:
            print(f"[FAIL] SUPABASE_ANON_KEY seems too short: {len(key)} characters")
            return False
        
        print(f"[PASS] SUPABASE_ANON_KEY format looks correct: {key[:10]}...")
        return True
        
    except Exception as e:
        print(f"[FAIL] Error checking key format: {e}")
        return False

def print_env_file_content():
    """Print the content of .env file (masked)"""
    print("\n[SEARCH] .env file content (masked):")
    print("-" * 40)
    
    try:
        with open(".env", "r") as f:
            lines = f.readlines()
        
        for i, line in enumerate(lines, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                print(f"{i:2}: {line}")
            else:
                if "=" in line:
                    key, value = line.split("=", 1)
                    if "KEY" in key.upper():
                        masked_value = value[:8] + "..." + value[-4:] if len(value) > 12 else "***"
                        print(f"{i:2}: {key}={masked_value}")
                    else:
                        print(f"{i:2}: {key}={value}")
                else:
                    print(f"{i:2}: {line}")
                    
    except Exception as e:
        print(f"[FAIL] Error reading .env file: {e}")

def main():
    """Main debug function"""
    print("🐛 Supabase Connection Debug Tool")
    print("=" * 50)
    
    # Track results
    results = []
    
    # Check .env file
    results.append(("Env File", check_env_file()))
    
    # Check environment variables
    results.append(("Env Variables", check_env_variables()))
    
    # Check config import
    results.append(("Config Import", check_config_import()))
    
    # Check URL format
    results.append(("URL Format", check_supabase_url_format()))
    
    # Check key format
    results.append(("Key Format", check_anon_key_format()))
    
    # Test connection
    results.append(("Connection", test_supabase_connection()))
    
    # Print .env content
    print_env_file_content()
    
    # Summary
    print("\n[CHART] Debug Summary")
    print("=" * 30)
    for test_name, success in results:
        status = "[PASS]" if success else "[FAIL]"
        print(f"{status} {test_name}")
    
    # Overall status
    all_passed = all(result[1] for result in results)
    if all_passed:
        print("\n[DONE] All checks passed! Supabase should be working.")
    else:
        print("\n[WARN]  Some checks failed. See details above.")
        print("\n[IDEA] Common solutions:")
        print("1. Check .env file is in the correct directory")
        print("2. Verify Supabase URL format: https://your-project.supabase.co")
        print("3. Verify anon key is a valid JWT token")
        print("4. Check Supabase project is active and accessible")
        print("5. Try regenerating the anon key in Supabase dashboard")

if __name__ == "__main__":
    main()
