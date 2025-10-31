"""
Quick setup script for OneDrive auto-upload configuration
Run this to automatically configure your OneDrive folder paths
"""

import os
import sys

def get_user_profile():
    """Get the current user's profile path"""
    return os.environ.get('USERPROFILE', 'C:\\Users\\User')

def setup_onedrive():
    print("=" * 60)
    print("OneDrive Auto-Upload Configuration Setup")
    print("=" * 60)
    print()
    
    user_profile = get_user_profile()
    username = os.path.basename(user_profile)
    
    print(f"Detected Windows User: {username}")
    print(f"User Profile: {user_profile}")
    print()
    
    # Suggest default paths
    default_onedrive = os.path.join(user_profile, "OneDrive", "Resumes")
    default_processed = os.path.join(default_onedrive, "Processed")
    
    print("Suggested OneDrive paths:")
    print(f"  Watch Folder: {default_onedrive}")
    print(f"  Processed Folder: {default_processed}")
    print()
    
    # Ask user
    use_default = input("Use these default paths? (Y/n): ").strip().lower()
    
    if use_default == 'n' or use_default == 'no':
        watch_folder = input("Enter OneDrive watch folder path: ").strip()
        processed_folder = input("Enter processed folder path: ").strip()
    else:
        watch_folder = default_onedrive
        processed_folder = default_processed
    
    print()
    print("Creating folders...")
    
    # Create the folders
    try:
        os.makedirs(watch_folder, exist_ok=True)
        print(f"✅ Created: {watch_folder}")
    except Exception as e:
        print(f"❌ Error creating watch folder: {e}")
        return
    
    try:
        os.makedirs(processed_folder, exist_ok=True)
        print(f"✅ Created: {processed_folder}")
    except Exception as e:
        print(f"❌ Error creating processed folder: {e}")
        return
    
    print()
    print("Creating .env file...")
    
    # Create .env file
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    env_example_path = os.path.join(os.path.dirname(__file__), '.env.example')
    
    # Read example file
    try:
        with open(env_example_path, 'r') as f:
            env_content = f.read()
    except:
        print("❌ Error reading .env.example file")
        return
    
    # Replace OneDrive paths
    env_content = env_content.replace(
        'ONEDRIVE_WATCH_ENABLED=True',
        'ONEDRIVE_WATCH_ENABLED=True'
    )
    env_content = env_content.replace(
        'ONEDRIVE_WATCH_FOLDER=C:\\Users\\User\\OneDrive\\Resumes',
        f'ONEDRIVE_WATCH_FOLDER={watch_folder}'
    )
    env_content = env_content.replace(
        'ONEDRIVE_PROCESSED_FOLDER=C:\\Users\\User\\OneDrive\\Resumes\\Processed',
        f'ONEDRIVE_PROCESSED_FOLDER={processed_folder}'
    )
    
    # Write .env file
    try:
        with open(env_path, 'w') as f:
            f.write(env_content)
        print(f"✅ Created: {env_path}")
    except Exception as e:
        print(f"❌ Error creating .env file: {e}")
        return
    
    print()
    print("=" * 60)
    print("✅ Setup Complete!")
    print("=" * 60)
    print()
    print("Configuration:")
    print(f"  Watch Folder: {watch_folder}")
    print(f"  Processed Folder: {processed_folder}")
    print()
    print("Next steps:")
    print("  1. Restart the backend server (py app.py)")
    print("  2. Drop resume files into the watch folder")
    print("  3. They will be automatically processed!")
    print()
    print("📚 See ONEDRIVE_AUTO_UPLOAD_GUIDE.md for detailed instructions")
    print()

if __name__ == '__main__':
    try:
        setup_onedrive()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
