import webbrowser
import time
import threading
import sys
from app import app, init_db

def open_browser():
    # wait for server to start
    time.sleep(2)
    try:
        webbrowser.open('http://127.0.0.1:5000')
    except Exception as e:
        print(f"Could not open browser: {e}")

if __name__ == '__main__':
    try:
        print("Initializing database...")
        init_db()
        
        print("Starting Community Contribution Tracking System...")
        print("Opening browser at http://127.0.0.1:5000")
        print("Keep this window open while using the system.")
        print("Press Ctrl+C to quit")
        print("-" * 50)
        
        # open browser in background thread
        threading.Thread(target=open_browser, daemon=True).start()
        
        # run flask without debug mode for production
        app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)
        
    except Exception as e:
        print(f"\nERROR: {e}")
        print("\nPress Enter to exit...")
        input()
        sys.exit(1)
