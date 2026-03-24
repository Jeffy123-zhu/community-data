"""
Script to import menu data from Excel files
Run this to populate the menu structures
"""
from database import init_db
from menu_service import MenuService
import os

def main():
    # Initialize database
    print("Initializing database...")
    init_db()
    
    menu_service = MenuService()
    
    # Create menu structures
    print("\nCreating menu structures...")
    
    # 1. Directory (Jack's data) - placeholder
    directory_id = menu_service.create_menu_structure(
        name='directory',
        title='Directory - Jack\'s data',
        description='Community directory and resources'
    )
    print(f"Created Directory menu (ID: {directory_id})")
    
    # 2. Community Engagement
    community_id = menu_service.create_menu_structure(
        name='community-engagement',
        title='Community Engagement',
        description='Community engagement programs and activities'
    )
    print(f"Created Community Engagement menu (ID: {community_id})")
    
    # 3. TeleCenter Services
    telecenter_id = menu_service.create_menu_structure(
        name='telecenter-services',
        title='TeleCenter Services',
        description='TeleCenter services and facilities'
    )
    print(f"Created TeleCenter Services menu (ID: {telecenter_id})")
    
    # Import from Excel files
    print("\nImporting menu data from Excel files...")
    
    # Check for Excel files in Downloads folder
    downloads_path = os.path.expanduser('~/Downloads')
    
    community_excel = os.path.join(downloads_path, 'IAC Menu COMMUNITY ENGAGEMENNT.xlsx')
    if os.path.exists(community_excel):
        print(f"\nImporting Community Engagement from: {community_excel}")
        success, message = menu_service.import_from_excel(community_excel, community_id)
        print(f"  {message}")
    else:
        print(f"  Warning: File not found: {community_excel}")
    
    telecenter_excel = os.path.join(downloads_path, 'IAC Menu TeleCenter Services.xlsx')
    if os.path.exists(telecenter_excel):
        print(f"\nImporting TeleCenter Services from: {telecenter_excel}")
        success, message = menu_service.import_from_excel(telecenter_excel, telecenter_id)
        print(f"  {message}")
    else:
        print(f"  Warning: File not found: {telecenter_excel}")
    
    print("\n✓ Menu import complete!")
    print("\nYou can now run the application and see the menus on the homepage.")

if __name__ == '__main__':
    main()
