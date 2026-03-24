/**
 * Hierarchical Menu Component
 * Handles multi-level menu navigation with expand/collapse functionality
 */
class HierarchicalMenu {
    constructor(containerId, menuId) {
        this.container = document.getElementById(containerId);
        this.menuId = menuId;
        this.currentState = {
            expandedItems: new Set(),
            currentLevel: 1,
            navigationPath: []
        };
        this.menuData = null;
        this.allItems = {};  // Flat map of all items by ID
    }
    
    async initialize() {
        try {
            await this.loadMenuData();
            this.renderLevel1();
        } catch (error) {
            this.showError('Failed to load menu: ' + error.message);
        }
    }
    
    async loadMenuData() {
        const response = await fetch(`/api/menus/${this.menuId}/items`);
        const data = await response.json();
        
        if (!data.success) {
            throw new Error(data.error || 'Failed to load menu data');
        }
        
        this.menuData = data.items;
        this.buildItemsMap(this.menuData);
    }
    
    buildItemsMap(items) {
        for (const item of items) {
            this.allItems[item.id] = item;
            if (item.children && item.children.length > 0) {
                this.buildItemsMap(item.children);
            }
        }
    }
    
    renderLevel1() {
        this.container.innerHTML = '';
        this.currentState.currentLevel = 1;
        this.currentState.navigationPath = [];
        this.currentState.expandedItems.clear();
        
        for (const item of this.menuData) {
            this.container.appendChild(this.createMenuItem(item, 1));
        }
    }
    
    createMenuItem(item, level) {
        const div = document.createElement('div');
        div.className = `level-item level-${level}`;
        div.dataset.itemId = item.id;
        div.dataset.level = level;
        
        const titleSpan = document.createElement('span');
        titleSpan.textContent = item.title;
        div.appendChild(titleSpan);
        
        // Add toggle icon if item has children
        if (item.has_children && item.children && item.children.length > 0) {
            const icon = document.createElement('span');
            icon.className = 'toggle-icon';
            icon.textContent = '▶';
            div.appendChild(icon);
        }
        
        // Add click handler
        div.addEventListener('click', (e) => {
            e.stopPropagation();
            this.handleItemClick(item, level);
        });
        
        return div;
    }
    
    handleItemClick(item, level) {
        // If item is in navigation path, collapse to that level
        const pathIndex = this.currentState.navigationPath.findIndex(p => p.itemId === item.id);
        if (pathIndex !== -1) {
            this.collapseToLevel(level);
            return;
        }
        
        // If item has children, expand it
        if (item.has_children && item.children && item.children.length > 0) {
            this.expandItem(item, level);
        } else {
            // Terminal item - load content
            this.loadContent(item);
        }
    }
    
    expandItem(item, level) {
        this.currentState.expandedItems.add(item.id);
        this.currentState.navigationPath.push({
            itemId: item.id,
            title: item.title,
            level: level
        });
        this.currentState.currentLevel = level + 1;
        
        // Re-render menu
        this.renderExpandedView();
    }
    
    renderExpandedView() {
        this.container.innerHTML = '';
        
        // Render navigation path
        for (const pathItem of this.currentState.navigationPath) {
            const item = this.allItems[pathItem.itemId];
            const div = this.createMenuItem(item, pathItem.level);
            div.classList.add('in-path');
            this.container.appendChild(div);
            
            // If this is the last item in path, show its children
            if (pathItem === this.currentState.navigationPath[this.currentState.navigationPath.length - 1]) {
                if (item.children) {
                    for (const child of item.children) {
                        const childDiv = this.createMenuItem(child, pathItem.level + 1);
                        this.container.appendChild(childDiv);
                    }
                }
            }
        }
    }
    
    collapseToLevel(targetLevel) {
        // Remove items from navigation path that are deeper than target level
        this.currentState.navigationPath = this.currentState.navigationPath.filter(
            p => p.level < targetLevel
        );
        
        if (targetLevel === 1) {
            this.renderLevel1();
        } else {
            this.currentState.currentLevel = targetLevel;
            this.renderExpandedView();
        }
    }
    
    async loadContent(item) {
        if (item.content_type === 'table') {
            await this.showTableOverlay(item.id);
        } else if (item.content_type === 'pdf') {
            window.open(item.content_path, '_blank');
        } else if (item.content_type === 'exe') {
            window.location.href = item.content_path;
        } else if (item.content_type === 'mp4') {
            this.showVideoPlayer(item.content_path);
        } else if (item.content_type === 'url') {
            window.open(item.url || item.content_path, '_blank');
        } else if (item.content_path) {
            window.open(item.content_path, '_blank');
        }
    }
    
    async showTableOverlay(itemId) {
        try {
            const response = await fetch(`/api/menus/items/${itemId}/table-data`);
            const data = await response.json();
            
            if (!data.success) {
                throw new Error(data.error || 'Failed to load table data');
            }
            
            if (data.data.length === 0) {
                alert('No data available for this category.');
                return;
            }
            
            // Create overlay
            const overlay = document.createElement('div');
            overlay.id = 'table-overlay';
            overlay.className = 'table-overlay';
            
            // Create close button
            const closeBtn = document.createElement('button');
            closeBtn.className = 'close-btn';
            closeBtn.textContent = '×';
            closeBtn.onclick = () => this.closeTableOverlay();
            overlay.appendChild(closeBtn);
            
            // Create table
            const table = document.createElement('table');
            table.className = 'overlay-table';
            
            // Group data by category
            const categories = {};
            for (const row of data.data) {
                if (!categories[row.category]) {
                    categories[row.category] = [];
                }
                categories[row.category].push(row);
            }
            
            // Render table
            for (const [category, rows] of Object.entries(categories)) {
                // Category header
                const headerRow = document.createElement('tr');
                const headerCell = document.createElement('th');
                headerCell.colSpan = 4;
                headerCell.textContent = category;
                headerRow.appendChild(headerCell);
                table.appendChild(headerRow);
                
                // Column headers
                const colHeaderRow = document.createElement('tr');
                ['Name/Website', 'Phone', 'Address', 'Map'].forEach(header => {
                    const th = document.createElement('th');
                    th.textContent = header;
                    colHeaderRow.appendChild(th);
                });
                table.appendChild(colHeaderRow);
                
                // Data rows
                for (const row of rows) {
                    const tr = document.createElement('tr');
                    
                    // Name/Website
                    const nameCell = document.createElement('td');
                    if (row.website_url) {
                        const link = document.createElement('a');
                        link.href = row.website_url;
                        link.target = '_blank';
                        link.textContent = row.name;
                        nameCell.appendChild(link);
                    } else {
                        nameCell.textContent = row.name;
                    }
                    tr.appendChild(nameCell);
                    
                    // Phone
                    const phoneCell = document.createElement('td');
                    phoneCell.textContent = row.phone || 'N/A';
                    tr.appendChild(phoneCell);
                    
                    // Address
                    const addressCell = document.createElement('td');
                    addressCell.textContent = row.address || 'N/A';
                    tr.appendChild(addressCell);
                    
                    // Map
                    const mapCell = document.createElement('td');
                    if (row.google_map_link) {
                        const mapLink = document.createElement('a');
                        mapLink.href = row.google_map_link;
                        mapLink.target = '_blank';
                        mapLink.textContent = 'View Map';
                        mapCell.appendChild(mapLink);
                    } else {
                        mapCell.textContent = 'N/A';
                    }
                    tr.appendChild(mapCell);
                    
                    table.appendChild(tr);
                }
            }
            
            overlay.appendChild(table);
            document.body.appendChild(overlay);
            
        } catch (error) {
            alert('Error loading table data: ' + error.message);
        }
    }
    
    closeTableOverlay() {
        const overlay = document.getElementById('table-overlay');
        if (overlay) {
            overlay.remove();
        }
    }
    
    showVideoPlayer(videoPath) {
        // Create simple video player overlay
        const overlay = document.createElement('div');
        overlay.id = 'video-overlay';
        overlay.className = 'table-overlay';
        
        const closeBtn = document.createElement('button');
        closeBtn.className = 'close-btn';
        closeBtn.textContent = '×';
        closeBtn.onclick = () => {
            overlay.remove();
        };
        overlay.appendChild(closeBtn);
        
        const video = document.createElement('video');
        video.controls = true;
        video.style.maxWidth = '80%';
        video.style.maxHeight = '80%';
        video.src = videoPath;
        overlay.appendChild(video);
        
        document.body.appendChild(overlay);
    }
    
    showError(message) {
        this.container.innerHTML = `<div class="error-message">${message}</div>`;
    }
}
