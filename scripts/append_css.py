import os

css_to_add = """
/* App Layout Container */
.app-container {
    display: flex;
    min-height: 100vh;
}

/* Sidebar Styling */
.sidebar {
    width: 260px;
    background-color: #ffffff;
    border-right: 1px solid rgba(0, 0, 0, 0.05);
    padding: 24px;
    position: fixed;
    height: 100vh;
    overflow-y: auto;
    box-shadow: 2px 0 10px rgba(0,0,0,0.02);
    z-index: 1001;
}

/* Main Content Area */
.main-content {
    flex-grow: 1;
    margin-left: 260px;
    background-color: #F5F5F7;
    min-height: 100vh;
}

/* Sidebar Navigation Links */
.nav-link-custom {
    color: #1d1d1f !important;
    padding: 12px 16px !important;
    border-radius: 8px !important;
    margin-bottom: 8px !important;
    transition: background-color 0.2s ease, color 0.2s ease;
    font-weight: 500;
}

.nav-link-custom:hover {
    background-color: #f0f0f5 !important;
}

.nav-link-custom.active {
    background-color: #007AFF !important;
    color: white !important;
    box-shadow: 0 4px 12px rgba(0, 122, 255, 0.3) !important;
}
"""

with open("assets/custom.css", "a") as f:
    f.write(css_to_add)

print("CSS appended.")
