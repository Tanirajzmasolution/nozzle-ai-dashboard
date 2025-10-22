import os
import shutil

def fix_model_names():
    model_dir = "models"
    
    print("🔧 Fixing model file names...")
    print(f"📁 Checking directory: {os.path.abspath(model_dir)}")
    
    if not os.path.exists(model_dir):
        print("❌ Models directory not found!")
        return
    
    files = os.listdir(model_dir)
    print(f"📄 Files found: {files}")
    
    # Find the files
    iso_files = [f for f in files if 'isolation_forest' in f.lower()]
    scaler_files = [f for f in files if 'scaler' in f.lower()]
    
    if not iso_files:
        print("❌ No isolation forest models found!")
        return
    
    if not scaler_files:
        print("❌ No scaler files found!")
        return
    
    # Get the latest files
    latest_iso = sorted(iso_files)[-1]
    latest_scaler = sorted(scaler_files)[-1]
    
    print(f"🔄 Copying {latest_iso} → isolation_forest.pkl")
    print(f"🔄 Copying {latest_scaler} → scaler.pkl")
    
    # Copy files with correct names
    shutil.copy2(f"{model_dir}/{latest_iso}", f"{model_dir}/isolation_forest.pkl")
    shutil.copy2(f"{model_dir}/{latest_scaler}", f"{model_dir}/scaler.pkl")
    
    print("✅ Model files copied with correct names!")
    print("🔄 Please restart the service")

if __name__ == "__main__":
    fix_model_names()