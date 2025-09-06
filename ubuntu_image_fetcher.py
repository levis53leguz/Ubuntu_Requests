import requests
import os
from urllib.parse import urlparse
import hashlib

def create_directory(directory_name="Fetched_Images"):
    """Create directory to store fetched images if it doesn't exist."""
    os.makedirs(directory_name, exist_ok=True)
    return directory_name

def get_filename_from_url(url):
    """Extract filename from URL or generate a default one."""
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)
    if not filename:
        filename = "downloaded_image.jpg"
    return filename

def get_file_hash(content):
    """Generate a hash of the file content to prevent duplicates."""
    return hashlib.md5(content).hexdigest()

def fetch_image(url, save_dir, existing_hashes):
    """Fetch a single image from a URL and save it to the directory."""
    try:
        headers = {
            "User-Agent": "UbuntuImageFetcher/1.0 (+https://github.com/)"
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()  # Raise exception for bad HTTP status
        
        # Check content type
        if 'image' not in response.headers.get('Content-Type', ''):
            print(f"✗ Skipped URL (not an image): {url}")
            return
        
        file_hash = get_file_hash(response.content)
        if file_hash in existing_hashes:
            print(f"✗ Duplicate image detected, skipping: {url}")
            return
        
        filename = get_filename_from_url(url)
        filepath = os.path.join(save_dir, filename)
        
        # If file exists, avoid overwriting by appending a number
        counter = 1
        original_filepath = filepath
        while os.path.exists(filepath):
            filepath = os.path.join(save_dir, f"{os.path.splitext(filename)[0]}_{counter}{os.path.splitext(filename)[1]}")
            counter += 1
        
        # Save image
        with open(filepath, 'wb') as f:
            f.write(response.content)
        
        existing_hashes.add(file_hash)
        print(f"✓ Successfully fetched: {os.path.basename(filepath)}")
        print(f"✓ Image saved to {filepath}\n")
        
    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error for URL {url}: {e}")
    except Exception as e:
        print(f"✗ An error occurred for URL {url}: {e}")

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    save_dir = create_directory()
    existing_hashes = set()  # To prevent duplicates
    
    # Ask user for one or multiple URLs
    urls_input = input("Please enter image URLs separated by commas: ")
    urls = [url.strip() for url in urls_input.split(",") if url.strip()]
    
    for url in urls:
        fetch_image(url, save_dir, existing_hashes)
    
    print("Connection strengthened. Community enriched.")

if __name__ == "__main__":
    main()
