"""
Menu Service Layer
Handles menu data operations, hierarchy construction, and Excel import
"""
import sqlite3
from database import get_db
import openpyxl
from typing import List, Dict, Tuple, Optional


class MenuService:
    """Service layer for menu operations"""
    
    def get_menu_structure(self, menu_id: int) -> Optional[Dict]:
        """Retrieve menu structure with metadata"""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM menu_structures WHERE id = ?', (menu_id,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return dict(result)
        return None
    
    def get_all_menu_structures(self) -> List[Dict]:
        """Get all active menu structures"""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM menu_structures WHERE is_active = 1 ORDER BY sort_order, title')
        results = cursor.fetchall()
        conn.close()
        return [dict(row) for row in results]
    
    def get_menu_hierarchy(self, menu_id: int) -> List[Dict]:
        """Build hierarchical menu tree"""
        conn = get_db()
        cursor = conn.cursor()
        
        # Get all menu items for this structure
        cursor.execute('''
            SELECT * FROM menu_items 
            WHERE menu_structure_id = ? AND is_visible = 1
            ORDER BY level, sort_order, title
        ''', (menu_id,))
        items = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        # Build tree structure
        items_by_id = {item['id']: item for item in items}
        
        # Add children array to each item
        for item in items:
            item['children'] = []
        
        # Build parent-child relationships
        root_items = []
        for item in items:
            if item['parent_id'] is None:
                root_items.append(item)
            else:
                parent = items_by_id.get(item['parent_id'])
                if parent:
                    parent['children'].append(item)
                    parent['has_children'] = 1
        
        return root_items
    
    def get_menu_item(self, item_id: int) -> Optional[Dict]:
        """Get single menu item with content info"""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM menu_items WHERE id = ?', (item_id,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return dict(result)
        return None
    
    def get_table_data(self, item_id: int) -> List[Dict]:
        """Get table overlay data for menu item"""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM table_overlay_data 
            WHERE menu_item_id = ? 
            ORDER BY category, sort_order, name
        ''', (item_id,))
        results = cursor.fetchall()
        conn.close()
        return [dict(row) for row in results]
    
    def validate_menu_structure(self, menu_data: List[Dict]) -> Tuple[bool, List[str]]:
        """
        Validate menu structure
        Returns (success, errors)
        """
        errors = []
        
        # Check level constraints (1-5)
        for item in menu_data:
            level = item.get('level', 0)
            if level < 1 or level > 5:
                errors.append(f"Invalid level {level} for item '{item.get('title')}'. Must be 1-5.")
        
        # Check for circular references
        items_by_id = {item.get('id'): item for item in menu_data if item.get('id')}
        for item in menu_data:
            visited = set()
            current = item
            while current and current.get('parent_id'):
                if current['parent_id'] in visited:
                    errors.append(f"Circular reference detected for item '{item.get('title')}'")
                    break
                visited.add(current.get('id'))
                current = items_by_id.get(current['parent_id'])
        
        # Validate parent-child level relationships
        for item in menu_data:
            if item.get('parent_id'):
                parent = items_by_id.get(item['parent_id'])
                if parent:
                    if item['level'] != parent['level'] + 1:
                        errors.append(
                            f"Level mismatch: '{item.get('title')}' (level {item['level']}) "
                            f"parent '{parent.get('title')}' (level {parent['level']})"
                        )
        
        return len(errors) == 0, errors
    
    def import_from_excel(self, file_path: str, menu_structure_id: int) -> Tuple[bool, str]:
        """
        Import menu structure from Excel file
        Excel format: Each column represents a level (LEVEL 1, LEVEL 2, etc.)
        Returns (success, message)
        """
        try:
            workbook = openpyxl.load_workbook(file_path)
            sheet = workbook.active
            
            conn = get_db()
            cursor = conn.cursor()
            
            # Read header row to find level columns
            headers = [cell.value for cell in sheet[1]]
            
            # Find level columns
            level_columns = {}
            for idx, header in enumerate(headers):
                if header and 'LEVEL' in str(header).upper():
                    # Extract level number
                    level_num = None
                    if '1' in str(header):
                        level_num = 1
                    elif '2' in str(header):
                        level_num = 2
                    elif '3' in str(header):
                        level_num = 3
                    elif '4' in str(header):
                        level_num = 4
                    elif '5' in str(header):
                        level_num = 5
                    
                    if level_num:
                        level_columns[level_num] = idx
            
            if not level_columns:
                return False, "No level columns found in Excel file"
            
            # Track items by (level, title) for parent lookup
            items_map = {}
            imported_count = 0
            
            # Process each row
            for row_idx, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
                if not row:
                    continue
                
                # Track parent for each level
                current_parents = {}
                
                # Process each level in order
                for level in sorted(level_columns.keys()):
                    col_idx = level_columns[level]
                    title = row[col_idx] if col_idx < len(row) else None
                    
                    # Clean up title
                    if title:
                        title = str(title).strip()
                    
                    # Skip empty cells
                    if not title or title == ' ':
                        continue
                    
                    # Check if this item already exists
                    item_key = (level, title)
                    if item_key in items_map:
                        # Item already exists, use it as parent for next level
                        current_parents[level] = items_map[item_key]
                        continue
                    
                    # Find parent (previous level in this row)
                    parent_id = None
                    if level > 1:
                        parent_id = current_parents.get(level - 1)
                    
                    # Determine if this is likely a terminal item
                    # Check if there are any items at deeper levels in this row
                    has_children = False
                    for deeper_level in range(level + 1, 6):
                        if deeper_level in level_columns:
                            deeper_col = level_columns[deeper_level]
                            if deeper_col < len(row) and row[deeper_col]:
                                deeper_title = str(row[deeper_col]).strip()
                                if deeper_title and deeper_title != ' ':
                                    has_children = True
                                    break
                    
                    # Insert menu item
                    cursor.execute('''
                        INSERT INTO menu_items 
                        (menu_structure_id, title, level, parent_id, has_children, 
                         sort_order, is_visible)
                        VALUES (?, ?, ?, ?, ?, ?, 1)
                    ''', (menu_structure_id, title, level, parent_id, 1 if has_children else 0, imported_count))
                    
                    item_id = cursor.lastrowid
                    items_map[item_key] = item_id
                    current_parents[level] = item_id
                    imported_count += 1
            
            conn.commit()
            conn.close()
            
            return True, f"Successfully imported {imported_count} menu items"
            
        except FileNotFoundError:
            return False, f"File not found: {file_path}"
        except Exception as e:
            return False, f"Error importing Excel file: {str(e)}"
    
    def create_menu_structure(self, name: str, title: str, description: str = None) -> int:
        """Create a new menu structure"""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO menu_structures (name, title, description)
            VALUES (?, ?, ?)
        ''', (name, title, description))
        menu_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return menu_id
